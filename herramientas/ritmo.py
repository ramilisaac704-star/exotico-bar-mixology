#!/usr/bin/env python3
"""Calcula el tempo y los golpes (beats) de una canción para cortar el video al ritmo.

Uso:
    /opt/estudio/bin/python herramientas/ritmo.py CANCION.mp3 [--desde 0] [--hasta 60] [--cada 4]

Imprime el BPM y la lista de tiempos (en segundos) donde caen los golpes fuertes.
Con --cada 4 da un golpe de cada 4 (inicio de compás aprox.), ideal para cambios de plano.
Guarda también CANCION.beats.json y CANCION.beats.txt (marcadores, uno por línea).
Los .txt se pueden importar como marcadores en Audacity (Archivo > Importar > Etiquetas).
"""
import argparse, json
from pathlib import Path
import numpy as np
import librosa

ap = argparse.ArgumentParser()
ap.add_argument("cancion")
ap.add_argument("--desde", type=float, default=0.0)
ap.add_argument("--hasta", type=float, default=None)
ap.add_argument("--cada", type=int, default=1, help="quedarse con 1 de cada N golpes")
a = ap.parse_args()

dur = None if a.hasta is None else a.hasta - a.desde
y, sr = librosa.load(a.cancion, sr=22050, mono=True, offset=a.desde, duration=dur)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr, units="time")
tempo = float(np.atleast_1d(tempo)[0])
# Fuerza de cada golpe, para elegir el arranque de compás más marcado
env = librosa.onset.onset_strength(y=y, sr=sr)
fuerza = env[np.clip(librosa.time_to_frames(beats, sr=sr), 0, len(env) - 1)]
fase = int(np.argmax([fuerza[k::a.cada].mean() if len(fuerza[k::a.cada]) else 0 for k in range(a.cada)])) if a.cada > 1 else 0
marcas = [round(float(t) + a.desde, 3) for t in beats[fase::a.cada]]

print(f"BPM ≈ {tempo:.0f}   (un golpe cada {60 / tempo:.3f} s)")
print(f"{len(marcas)} marcas:", ", ".join(f"{t:.2f}" for t in marcas[:40]), "..." if len(marcas) > 40 else "")
base = Path(a.cancion).with_suffix("")
Path(f"{base}.beats.json").write_text(json.dumps({"bpm": round(tempo, 1), "marcas": marcas}, indent=1))
Path(f"{base}.beats.txt").write_text("".join(f"{t:.3f}\t{t:.3f}\t{i + 1}\n" for i, t in enumerate(marcas)))
print("Guardado:", f"{base}.beats.json", "y", f"{base}.beats.txt")
