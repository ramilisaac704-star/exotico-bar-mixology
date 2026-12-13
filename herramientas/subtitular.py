#!/usr/bin/env python3
"""Transcribe una voz (mp3/wav/mp4) con marcas de tiempo por palabra y genera subtítulos.

Uso:
    /opt/estudio/bin/python herramientas/subtitular.py VOZ.mp3 [carpeta_salida] [--modelo small] [--palabras 5]

Crea en la carpeta de salida (por defecto, junto al audio):
    transcripcion.json   palabras con inicio/fin (para animaciones sincronizadas)
    subtitulos.srt       subtítulos listos para CapCut, Premiere, DaVinci o Instagram
    texto.txt            el texto corrido, para revisar o hacer el caption

Corta los subtítulos en frases cortas (máx. N palabras y 32 caracteres), respetando
pausas y puntuación, que es lo que se lee bien en un reel vertical.
"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("audio")
ap.add_argument("salida", nargs="?")
ap.add_argument("--modelo", default="small", help="tiny, base, small, medium, large-v3 (más grande = más preciso y lento)")
ap.add_argument("--palabras", type=int, default=5, help="máximo de palabras por subtítulo")
ap.add_argument("--idioma", default="es")
a = ap.parse_args()

src = Path(a.audio)
out = Path(a.salida) if a.salida else src.parent
out.mkdir(parents=True, exist_ok=True)

import subprocess
import numpy as np
from faster_whisper import WhisperModel
# Se decodifica con ffmpeg (acepta mp3, m4a, wav, mp4, mov...) y se pasa el audio ya listo a Whisper
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.float32)
modelo = WhisperModel(a.modelo, device="cpu", compute_type="int8")
segs, info = modelo.transcribe(audio, language=a.idioma, word_timestamps=True, vad_filter=True)
pal = []
for s in segs:
    for w in s.words or []:
        t = w.word.strip()
        if t:
            pal.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
print(f"{len(pal)} palabras, {info.duration:.1f} s")
(out / "transcripcion.json").write_text(json.dumps(pal, ensure_ascii=False, indent=1))
(out / "texto.txt").write_text(" ".join(p["w"] for p in pal) + "\n")

# Agrupar en subtítulos cortos
grupos, act = [], []
for i, p in enumerate(pal):
    act.append(p)
    fin_frase = p["w"][-1] in ".?!…,;:"
    pausa = i + 1 < len(pal) and pal[i + 1]["s"] - p["e"] > 0.3
    largo = len(" ".join(x["w"] for x in act)) > 26
    if fin_frase or pausa or len(act) >= a.palabras or largo or i == len(pal) - 1:
        grupos.append(act); act = []

def ts(t):
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"

srt = []
for k, g in enumerate(grupos, 1):
    fin = g[-1]["e"] + 0.15
    if k < len(grupos):
        fin = min(fin, grupos[k][0]["s"])
    srt.append(f"{k}\n{ts(g[0]['s'])} --> {ts(fin)}\n{' '.join(x['w'] for x in g)}\n")
(out / "subtitulos.srt").write_text("\n".join(srt))
print("Listo:", out / "subtitulos.srt", f"({len(grupos)} subtítulos)")
print("Revisa nombres propios y marcas en el .srt antes de usarlo.")
