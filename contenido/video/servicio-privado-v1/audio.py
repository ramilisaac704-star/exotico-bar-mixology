#!/usr/bin/env python3
"""Mezcla del comercial: voz original al frente, música que crece por etapas (filtro + nivel),
sonido real de los clips (coctelera, vertidos, humo) y efectos de la biblioteca. Final a -14 LUFS.

Uso: python audio.py <voz.mp3> <musica.mp3> <clips_1080> <efectos> <salida.wav>
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
import pyloudnorm as pyln

HERE = Path(__file__).resolve().parent
VOZ, MUS, CLIPS, SFX, OUT = [Path(a) for a in sys.argv[1:6]]
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, TOTAL = cfg["fps"], cfg["voz_offset"], cfg["total"]
P = cfg["planos"]
SR = 48000; N = int(TOTAL * SR)
med = pyln.Meter(SR)

def dec(f, ss=0.0, t=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + ["-i", str(f), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def poner(dst, x, t0, g=1.0):
    i = int(round(t0 * SR))
    if i >= N: return
    n = min(len(x), N - i)
    dst[i:i + n] += x[:n] * g

db = lambda v: 10 ** (v / 20)

# 1. Voz (sin tocar su velocidad ni su tono)
voz = np.zeros((N, 2), np.float32); poner(voz, dec(VOZ), OFF)
LV = med.integrated_loudness(voz[int(OFF * SR):int((OFF + 126) * SR)])
env = np.abs(sosfilt(butter(2, 7, fs=SR, output="sos"), np.abs(voz.mean(1))))
habla = np.clip(env / (env.max() * 0.22), 0, 1)

# 2. Música que crece: mezcla de versiones filtradas (paso bajo) con automatización de nivel
mus = dec(MUS)[:N]
if len(mus) < N: mus = np.vstack([mus, np.zeros((N - len(mus), 2), np.float32)])
versiones = {f: sosfiltfilt(butter(2, f, fs=SR, output="sos"), mus, axis=0).astype(np.float32) for f in (600, 1400, 3200)}
versiones[20000] = mus
#        tiempo narración, nivel dB, corte Hz
AUTO = [(-0.4, -7, 600), (5.2, -6, 1400), (13.7, -5, 1400), (23.2, -4.5, 3200), (49.3, -3, 3200), (57.0, -2, 20000),
        (62.95, -1, 20000), (70.6, 0, 20000), (81.4, 0, 20000), (88.0, -1, 20000), (89.0, -8, 600), (90.85, 0.5, 20000),
        (100.0, 0.5, 20000), (106.6, 1.0, 20000), (117.6, 1.5, 20000), (129.4, 1.5, 20000)]
tt = np.arange(N) / SR
ks = [a[0] + OFF for a in AUTO]
nivel = np.interp(tt, ks, [a[1] for a in AUTO])
corte = np.interp(tt, ks, [np.log(a[2]) for a in AUTO])
cortes = sorted(versiones)
lc = np.log(np.array(cortes, float))
m = np.zeros((N, 2), np.float32)
for k, f in enumerate(cortes):
    # peso triangular en escala logarítmica entre cortes vecinos
    izq = lc[k - 1] if k > 0 else lc[k] - 1; der = lc[k + 1] if k + 1 < len(lc) else lc[k] + 1
    w = np.clip(np.minimum((corte - izq) / (lc[k] - izq), (der - corte) / (der - lc[k])), 0, 1)
    if k == 0: w = np.where(corte <= lc[0], 1.0, w)
    if k == len(lc) - 1: w = np.where(corte >= lc[-1], 1.0, w)
    m += versiones[f] * w[:, None].astype(np.float32)
fin_m = np.clip((TOTAL - tt) / 2.4, 0, 1)
ini_m = np.clip(tt / 0.25, 0, 1)
LM = med.integrated_loudness(mus[:int(100 * SR)])
base = LV - 13.0 - LM                                     # a nivel 0 dB la música queda 13 LU bajo la voz
duck = 1 - 0.42 * habla
m *= (db(base + nivel) * duck * fin_m * ini_m)[:, None].astype(np.float32)

# 3. Sonido real de los clips (solo planos a velocidad normal marcados con audio)
real = np.zeros((N, 2), np.float32)
F = [0.0] + [p[0] + OFF for p in P[1:]] + [cfg["fin_marca"] + OFF]
for i, p in enumerate(P):
    if p[1].startswith("ia") or not p[8] or p[3] != 1.0:
        continue
    d = F[i + 1] - F[i]
    x = dec(CLIPS / f"{p[1]}.mp4", p[2], d + 0.05)[:int(d * SR)]
    nf = int(0.04 * SR); x[:nf] *= np.linspace(0, 1, nf)[:, None]; x[-nf:] *= np.linspace(1, 0, nf)[:, None]
    poner(real, x, F[i])
real *= (db(-5) * (1 - 0.35 * habla))[:, None].astype(np.float32)

# 4. Efectos (biblioteca del proyecto). (tiempo narración, archivo, dB); en risers el tiempo es el final
E = lambda n: SFX / n
EF = [
    (-0.4, "kit-exotico/barra-vapor-nitrogeno.mp3", -12), (-0.35, "kit-exotico/impacto-sub-drop.mp3", -9),
    (1.65, "kit-exotico/transicion-swoosh-brillante.mp3", -13), (3.1, "kit-exotico/barra-servir-liquido.mp3", -12),
    (5.05, "kit-exotico/transicion-whoosh-suave.mp3", -12), (5.2, "kit-exotico/brillo-destello-magico.mp3", -17),
    (13.75, "kit-exotico/transicion-reverse-swell.mp3", -16),
    (23.05, "kit-exotico/transicion-whoosh-suave.mp3", -13),
    (31.95, "kit-exotico/texto-pop.mp3", -19), (32.55, "kit-exotico/texto-pop.mp3", -19), (33.8, "kit-exotico/texto-pop.mp3", -19),
    (49.15, "kit-exotico/transicion-whoosh-rapido.mp3", -13),
    (53.5, "kit-exotico/brillo-destello-magico.mp3", -20),
    (56.85, "kit-exotico/transicion-whoosh-rapido.mp3", -13), (58.05, "kit-exotico/barra-hielo-en-vaso.mp3", -8),
    (62.95, "kit-exotico/transicion-riser-corto.mp3", -15), (62.9, "kit-exotico/impacto-golpe-seco.mp3", -12),
    (62.95, "kit-exotico/barra-coctelera.mp3", -16),
    (70.45, "kit-exotico/transicion-whoosh-rapido.mp3", -13), (72.55, "kit-exotico/barra-servir-liquido.mp3", -9),
    (77.35, "kit-exotico/barra-burbujas-fizz.mp3", -12), (79.05, "kit-exotico/barra-servir-liquido.mp3", -9),
    (81.3, "kit-exotico/brillo-ding-oro.mp3", -17), (81.4, "kit-exotico/barra-servir-liquido.mp3", -11),
    (90.85, "kit-exotico/transicion-reverse-swell.mp3", -14),
    (90.8, "kit-exotico/impacto-cinematico.mp3", -14), (90.9, "kit-exotico/barra-vapor-nitrogeno.mp3", -11),
    (95.0, "kit-exotico/barra-vapor-nitrogeno.mp3", -13),
    (100.0, "kit-exotico/brillo-destello-magico.mp3", -18),
    (106.45, "kit-exotico/transicion-whoosh-suave.mp3", -13),
    (113.35, "kit-exotico/texto-pop.mp3", -19), (113.95, "kit-exotico/texto-pop.mp3", -19),
    (117.55, "kit-exotico/transicion-riser-tension.mp3", -16), (117.45, "kit-exotico/impacto-grave.mp3", -13),
    (121.55, "kit-exotico/brillo-ding-oro.mp3", -16), (124.6, "kit-exotico/texto-click-suave.mp3", -16),
]
sfx = np.zeros((N, 2), np.float32)
for t0, f, g in EF:
    x = dec(E(f))
    if "riser" in f or "reverse-swell" in f:           # para risers el tiempo indicado es donde TERMINAN
        t0 = t0 - len(x) / SR
    poner(sfx, x, t0 + OFF, db(g))

mix = voz + m + real + sfx
tmp = OUT.with_suffix(".pre.wav")
import soundfile as sf
sf.write(tmp, mix, SR, subtype="FLOAT")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
mm = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}"
                f":measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample={SR}", str(OUT)], check=True)
print("voz LUFS", round(LV, 1), "música base", round(base, 1), "->", OUT)
