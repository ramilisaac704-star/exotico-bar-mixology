#!/usr/bin/env python3
"""Mezcla del reel del evento: la narración manda; la música acompaña y crece en el flair. Final a -14 LUFS.

Uso: python audio.py <voz.mp3> <carpeta_musica> <carpeta_efectos> <salida.wav>

Música (Kevin MacLeod, CC BY 4.0):
- «Funkorama» desde el inicio hasta la presentación. Su tramo suave (la pausa del tema) cae en «una barra no tiene
  por qué ser aburrida» y el tema vuelve completo justo cuando empieza el flair («Un poquito de espectáculo»).
- «Inspired» desde «Y si todavía no me conocen»: presentación, retrospectiva y cierre.
Sin whoosh, risers ni sonidos de transición (el dueño los encontró molestos). Solo cinco sonidos reales y muy bajos
(hielo y vertidos) sobre acciones que se ven en pantalla.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import pyloudnorm as pyln
import soundfile as sf

HERE = Path(__file__).resolve().parent
VOZ, MUS, SFX, OUT = [Path(a) for a in sys.argv[1:5]]
cfg = json.loads((HERE / "montaje.json").read_text())
OFF, TOTAL = cfg["voz_offset"], cfg["total"]
M = cfg["musica"]
SR = 48000; N = int(TOTAL * SR)
med = pyln.Meter(SR)
db = lambda v: 10 ** (v / 20)
tt = np.arange(N) / SR

def dec(f, ss=0.0, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + ["-i", str(f), "-vn"] + \
          (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def poner(dst, x, t0, g=1.0):
    i = int(round(t0 * SR))
    if i >= N: return
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    dst[i:i + n] += x[:n] * g

def curva(puntos):
    """Automatización en dB por tiempo de video: [(t, dB), ...] con interpolación lineal."""
    return np.interp(tt, [p[0] for p in puntos], [p[1] for p in puntos])

# 1. Voz (sin tocar velocidad ni tono)
LIMPIA = "highpass=f=75,deesser=i=0.35,acompressor=threshold=0.125:ratio=2.2:attack=12:release=160:makeup=1.6,alimiter=limit=0.95:level=false"
voz = np.zeros((N, 2), np.float32); poner(voz, dec(VOZ, af=LIMPIA), OFF)
LV = med.integrated_loudness(voz[int(OFF * SR):int((OFF + 142) * SR)])
env = np.abs(sosfilt(butter(2, 7, fs=SR, output="sos"), np.abs(voz.mean(1))))
habla = np.clip(env / (env.max() * 0.22), 0, 1)
PASO = SR // 100
h = maximum_filter1d(habla[::PASO], size=80)
h = uniform_filter1d(uniform_filter1d(h, size=40), size=40)
habla = np.interp(np.arange(N), np.arange(len(h)) * PASO, h)
duck = 1 - 0.35 * habla

# 2. Música A (Funkorama): el regreso completo del tema (drop) cae en el primer plano de flair
v = lambda t_voz: t_voz + OFF
A_OFF = M["a_drop"] - v(M["drop_voz"])              # segundo del tema = segundo del video + A_OFF
a = dec(MUS / M["a"], ss=A_OFF, t=v(M["cambio_voz"]) + 3.0)
mus_a = np.zeros((N, 2), np.float32); poner(mus_a, a, 0.0)
LA = med.integrated_loudness(a[int(5 * SR):int(60 * SR)])
fin_a = np.clip((v(M["cambio_voz"]) + 1.4 - tt) / 2.6, 0, 1) ** 1.5      # se apaga en ~2,6 s
ini_a = np.clip(tt / 1.2, 0, 1)
nivel_a = curva([(0, -1.0), (v(33.0), -1.0), (v(36.0), 1.5), (v(51.5), 1.5), (v(52.0), 2.5), (v(81.0), 2.5), (TOTAL, 2.5)])
mus_a *= (db(LV - 13.5 - LA + nivel_a) * duck * fin_a * ini_a)[:, None].astype(np.float32)

# 3. Música B (Inspired): entra suave con la presentación
b = dec(MUS / M["b"], t=TOTAL - v(M["cambio_voz"]) + 2)
mus_b = np.zeros((N, 2), np.float32); poner(mus_b, b, v(M["cambio_voz"]) - 1.0)
LB = med.integrated_loudness(b[int(5 * SR):int(50 * SR)])
ini_b = np.clip((tt - (v(M["cambio_voz"]) - 1.0)) / 2.4, 0, 1) ** 1.5
fin_b = np.clip((TOTAL - tt) / 2.8, 0, 1)
nivel_b = curva([(0, -1.0), (v(114.5), -1.0), (v(116.0), 0.5), (v(132.8), 0.5), (v(134.0), 2.0),
                 (v(141.7), 2.0), (v(142.6), 5.0), (TOTAL, 5.0)])
mus_b *= (db(LV - 14.0 - LB + nivel_b) * duck * ini_b * fin_b)[:, None].astype(np.float32)

# 4. Sonidos reales muy bajos, solo donde se ve la acción (tiempo de voz, archivo, segundo inicial, duración)
EF = [(19.85, "kit-exotico/barra-hielo-en-vaso.mp3", 0.30, 1.25),   # cervezas entrando al hielo
      (23.70, "kit-exotico/barra-hielo-en-vaso.mp3", 0.35, 1.20),   # pala en el hielo
      (46.30, "kit-exotico/barra-servir-liquido.mp3", 0.30, 1.70),  # jugo con el medidor
      (100.65, "kit-exotico/barra-servir-liquido.mp3", 0.35, 1.90), # vertido alto (recuerdo)
      (108.55, "kit-exotico/barra-servir-liquido.mp3", 0.35, 1.50)] # segundo vertido alto
sfx = np.zeros((N, 2), np.float32)
for t0, f, ss, dur in EF:
    x = dec(SFX / f, ss=ss, t=dur)
    k = int(0.06 * SR); r = int(0.35 * SR)
    x[:k] *= np.linspace(0, 1, k)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]
    lx = med.integrated_loudness(np.vstack([x, np.zeros((SR // 2, 2), np.float32)]))
    poner(sfx, x, v(t0), db(LV - 19.0 - lx))

mix = voz + mus_a + mus_b + sfx
tmp = OUT.with_suffix(".pre.wav")
sf.write(tmp, mix, SR, subtype="FLOAT")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
mm = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}"
                f":measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample={SR}", str(OUT)], check=True)
print("voz LUFS", round(LV, 1), "A", round(LA, 1), "B", round(LB, 1), "tema A desde", round(A_OFF, 2), "s ->", OUT)
