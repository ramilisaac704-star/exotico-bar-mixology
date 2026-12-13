#!/usr/bin/env python3
"""Deja una voz grabada con el celular sonando "de estudio".

Uso:
    /opt/estudio/bin/python herramientas/voz_pro.py VOZ_ORIGINAL.(m4a|mp3|wav|mp4) VOZ_LIMPIA.wav [--suave] [--sin-ruido]

Cadena (en este orden):
    1. Reducción de ruido de fondo (aire acondicionado, calle, nevera). Se omite con --sin-ruido.
    2. Filtro de graves (corta golpes y retumbe por debajo de 80 Hz).
    3. Compresor suave (iguala partes fuertes y flojas).
    4. Ecualización: un poco menos de "caja" (300 Hz) y algo más de presencia (3-5 kHz).
    5. De-esser sencillo (baja las "eses" agresivas).
    6. Volumen final a -16 LUFS (voz sola), lista para mezclar con mezclar.py.

Para audios de ElevenLabs no hace falta reducir ruido: usa --sin-ruido.
"""
import argparse, subprocess
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("entrada"); ap.add_argument("salida")
ap.add_argument("--suave", action="store_true", help="procesado más ligero (voces ya limpias)")
ap.add_argument("--sin-ruido", action="store_true", help="no aplicar reducción de ruido")
a = ap.parse_args()

SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.entrada, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).copy()

if not a.sin_ruido:
    import noisereduce as nr
    x = nr.reduce_noise(y=x, sr=SR, stationary=True, prop_decrease=0.6 if a.suave else 0.85).astype(np.float32)

from pedalboard import Pedalboard, HighpassFilter, Compressor, PeakFilter, HighShelfFilter, Limiter
k = 0.5 if a.suave else 1.0
board = Pedalboard([
    HighpassFilter(cutoff_frequency_hz=80),
    Compressor(threshold_db=-20, ratio=1 + 2 * k, attack_ms=8, release_ms=120),
    PeakFilter(cutoff_frequency_hz=300, gain_db=-2.5 * k, q=1.0),
    PeakFilter(cutoff_frequency_hz=4000, gain_db=2.5 * k, q=0.8),
    HighShelfFilter(cutoff_frequency_hz=10000, gain_db=1.5 * k),
    PeakFilter(cutoff_frequency_hz=7000, gain_db=-3 * k, q=2.5),   # de-esser estático
])
y = board(x[None, :], SR)[0]

import warnings
import pyloudnorm as pyln
med = pyln.Meter(SR)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")   # los picos los controla el limitador de abajo
    y = pyln.normalize.loudness(y, med.integrated_loudness(y), -16.0).astype(np.float32)
# El Limiter de pedalboard sube la salida hasta 0 dBFS; se compensa para dejar los picos en -1.5 dBFS
y = Limiter(threshold_db=-1.5, release_ms=80)(y[None, :], SR)[0] * 10 ** (-1.5 / 20)
# Ajuste final: -16 LUFS sin pasar los picos de -1.5 dBFS
g = min(-16.0 - med.integrated_loudness(y), -1.5 - 20 * np.log10(np.abs(y).max() + 1e-9))
y = np.clip(y * 10 ** (g / 20), -0.98, 0.98).astype(np.float32)

import soundfile as sf
sf.write(a.salida, y, SR, subtype="PCM_24")
print(f"Listo: {a.salida}  ({len(y) / SR:.1f} s, -16 LUFS)")
