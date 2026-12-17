#!/usr/bin/env python3
"""Mezcla del reel: voz original al frente (limpieza ligera, sin tocar velocidad ni tono), música que crece
por etapas (filtro + nivel) y efectos sutiles de la biblioteca. Final a -14 LUFS.
El audio del clip no se usa: en la peluquería sonaba música de fondo todo el tiempo.

Uso: python audio.py <voz.mp3> <musica.mp3> <clip.mp4> <efectos> <salida.wav>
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

def dec(f, ss=0.0, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + ["-i", str(f), "-vn"] + \
          (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def poner(dst, x, t0, g=1.0):
    i = int(round(t0 * SR))
    if i >= N: return
    n = min(len(x), N - i)
    dst[i:i + n] += x[:n] * g

db = lambda v: 10 ** (v / 20)

# 1. Voz (sin tocar su velocidad ni su tono)
# limpieza: quita graves de manejo, suaviza sibilantes y compacta un poco la dinámica
LIMPIA = "highpass=f=75,deesser=i=0.35,acompressor=threshold=0.125:ratio=2.2:attack=12:release=160:makeup=1.6,alimiter=limit=0.95:level=false"
voz = np.zeros((N, 2), np.float32); poner(voz, dec(VOZ, af=LIMPIA), OFF)
LV = med.integrated_loudness(voz[int(OFF * SR):int((OFF + cfg["fin_marca"] + 6) * SR)])
env = np.abs(sosfilt(butter(2, 7, fs=SR, output="sos"), np.abs(voz.mean(1))))
habla = np.clip(env / (env.max() * 0.22), 0, 1)

# 2. Música que crece: mezcla de versiones filtradas (paso bajo) con automatización de nivel
mus = dec(MUS)[:N]
if len(mus) < N: mus = np.vstack([mus, np.zeros((N - len(mus), 2), np.float32)])
versiones = {f: sosfiltfilt(butter(2, f, fs=SR, output="sos"), mus, axis=0).astype(np.float32) for f in (600, 1400, 3200)}
versiones[20000] = mus
#        tiempo narración, nivel dB, corte Hz
AUTO = [(-0.4, -5, 1400), (2.8, -6, 1400), (5.6, -7, 600), (12.9, -6, 1400), (22.6, -5, 3200), (27.3, -4, 20000),
        (39.2, -3, 20000), (51.2, -3.5, 20000), (54.7, -2, 20000), (61.3, -1, 20000), (68.0, 0, 20000), (72.4, 0.5, 20000),
        (77.0, -1, 20000), (84.9, 1.0, 20000), (91.2, 1.5, 20000), (95.0, 1.5, 20000)]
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

real = np.zeros((N, 2), np.float32)                      # sin audio del clip (música ajena de fondo)

# 4. Efectos (biblioteca del proyecto). (tiempo narración, archivo, dB); en risers el tiempo es el final
E = lambda n: SFX / n
EF = [
    (-0.4, "kit-exotico/barra-vapor-nitrogeno.mp3", -13), (-0.35, "kit-exotico/impacto-sub-drop.mp3", -10),
    (0.95, "kit-exotico/transicion-whoosh-suave.mp3", -15), (2.85, "kit-exotico/transicion-reverse-swell.mp3", -18),
    (5.55, "kit-exotico/brillo-destello-magico.mp3", -19),
    (12.9, "kit-exotico/barra-servir-liquido.mp3", -12), (15.5, "kit-exotico/barra-servir-liquido.mp3", -14),
    (16.6, "kit-exotico/barra-hielo-en-vaso.mp3", -11),
    (22.55, "kit-exotico/transicion-whoosh-suave.mp3", -16), (25.2, "botellas-y-liquidos/salpicadura-01.mp3", -15),
    (27.5, "kit-exotico/transicion-riser-corto.mp3", -17), (27.4, "kit-exotico/brillo-ding-oro.mp3", -19),
    (29.4, "kit-exotico/barra-servir-liquido.mp3", -11), (32.2, "kit-exotico/barra-servir-liquido.mp3", -14),
    (39.15, "kit-exotico/transicion-whoosh-rapido.mp3", -14), (39.25, "kit-exotico/barra-coctelera.mp3", -15),
    (40.8, "kit-exotico/barra-servir-liquido.mp3", -15), (43.6, "kit-exotico/barra-servir-liquido.mp3", -13),
    (49.4, "kit-exotico/barra-servir-liquido.mp3", -13),
    (61.25, "kit-exotico/transicion-swoosh-brillante.mp3", -16), (61.3, "kit-exotico/brillo-destello-magico.mp3", -20),
    (68.0, "kit-exotico/barra-vapor-nitrogeno.mp3", -11), (70.2, "kit-exotico/barra-vapor-nitrogeno.mp3", -15),
    (75.4, "kit-exotico/barra-vapor-nitrogeno.mp3", -14),
    (76.95, "kit-exotico/transicion-whoosh-suave.mp3", -17), (79.45, "vidrio-y-brindis/vidrio-toque-02.mp3", -17),
    (84.95, "kit-exotico/transicion-riser-tension.mp3", -18), (84.85, "kit-exotico/impacto-cinematico.mp3", -15),
    (85.85, "kit-exotico/brillo-ding-oro.mp3", -19), (89.5, "kit-exotico/brillo-destello-magico.mp3", -20),
    (91.0, "kit-exotico/texto-click-suave.mp3", -18),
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
