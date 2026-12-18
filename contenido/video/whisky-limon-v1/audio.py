#!/usr/bin/env python3
"""Mezcla del reel: la voz de Isaac al frente (limpieza ligera, sin tocar velocidad ni tono) y música lounge
de fondo, estable, que baja de forma suave mientras habla. Sin efectos de sonido. Final a -14 LUFS.

Uso: python audio.py <voz.mp3> <musica.mp3> <salida.wav>
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import pyloudnorm as pyln
import soundfile as sf

VOZ, MUS, OUT = [Path(a) for a in sys.argv[1:4]]
TOTAL = 97.0
SR = 48000; N = int(TOTAL * SR)
med = pyln.Meter(SR)

def dec(f, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(f), "-vn"] + (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def a_largo(x):
    x = x[:N]
    return np.vstack([x, np.zeros((N - len(x), 2), np.float32)]) if len(x) < N else x

db = lambda v: 10 ** (v / 20)

# 1. Voz: quita graves de manejo, suaviza sibilantes y compacta un poco la dinámica
LIMPIA = "highpass=f=75,deesser=i=0.35,acompressor=threshold=0.125:ratio=2.2:attack=12:release=160:makeup=1.6,alimiter=limit=0.95:level=false"
voz = a_largo(dec(VOZ, LIMPIA))
LV = med.integrated_loudness(voz)
env = np.abs(sosfilt(butter(2, 7, fs=SR, output="sos"), np.abs(voz.mean(1))))
habla = np.clip(env / (env.max() * 0.22), 0, 1)
# la música no sube en cada pausa corta: se mantiene baja 0,4 s alrededor de cada palabra y el cambio es lento
PASO = SR // 100
h = maximum_filter1d(habla[::PASO], size=80)
h = uniform_filter1d(uniform_filter1d(h, size=40), size=40)
habla = np.interp(np.arange(N), np.arange(len(h)) * PASO, h)

# 2. Música: entra con la voz, crece muy poco hacia el cierre y se despide al final
mus = a_largo(dec(MUS))
tt = np.arange(N) / SR
nivel = np.interp(tt, [0, 60, 89.5, 95.0, TOTAL], [-1.5, -1.0, 0.0, 1.5, 1.5])
fin_m = np.clip((TOTAL - tt) / 2.4, 0, 1)
ini_m = np.clip(tt / 0.25, 0, 1)
LM = med.integrated_loudness(mus)
base = LV - 13.0 - LM                       # con nivel 0 la música queda 13 LU por debajo de la voz
duck = 1 - 0.35 * habla
m = mus * (db(base + nivel) * duck * fin_m * ini_m)[:, None].astype(np.float32)

mix = voz + m
tmp = OUT.with_suffix(".pre.wav")
sf.write(tmp, mix, SR, subtype="FLOAT")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
mm = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}"
                f":measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample={SR}", str(OUT)], check=True)
tmp.unlink()
print("voz LUFS", round(LV, 1), "música base", round(base, 1), "->", OUT)
