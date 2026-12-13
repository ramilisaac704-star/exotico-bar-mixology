#!/usr/bin/env python3
"""Mezcla profesional para reels: voz al frente, música que baja sola cuando hablas,
efectos en momentos exactos y volumen final al estándar de Instagram/TikTok (-14 LUFS).

Uso básico:
    /opt/estudio/bin/python herramientas/mezclar.py --voz VOZ.mp3 --musica contenido/audio/musica/tropical-latino/Pamgaea.mp3 -o mezcla.wav

Con efectos (archivo@segundo, y opcionalmente :dB de ganancia):
    ... --efecto contenido/audio/efectos/kit-exotico/transicion-whoosh-suave.mp3@0.2 \\
        --efecto contenido/audio/efectos/vidrio-y-brindis/vidrio-03.mp3@12.5:-6

Ponerle la mezcla a un video (sustituye su audio):
    ... --video mi_video.mp4 -o mi_video_final.mp4

Opciones:
    --musica-db -13     cuántos LU queda la música por debajo de la voz (más negativo = más baja)
    --duck 0.45         cuánto baja la música mientras hablas (0 = nada, 0.8 = mucho)
    --inicio-musica 30  empezar la canción en el segundo 30 (para saltar intros)
    --duracion 60       duración total; por defecto, la de la voz + 1.5 s (o la del video)
    --sin-musica / sin voz: puedes omitir --voz o --musica
"""
import argparse, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

ap = argparse.ArgumentParser()
ap.add_argument("--voz"); ap.add_argument("--musica"); ap.add_argument("--video")
ap.add_argument("--efecto", action="append", default=[])
ap.add_argument("--musica-db", type=float, default=-13.0)
ap.add_argument("--duck", type=float, default=0.45)
ap.add_argument("--inicio-musica", type=float, default=0.0)
ap.add_argument("--duracion", type=float)
ap.add_argument("--lufs", type=float, default=-14.0)
ap.add_argument("-o", "--salida", required=True)
a = ap.parse_args()
if not (a.voz or a.musica):
    sys.exit("Necesito al menos --voz o --musica")

SR = 48000
tmp = Path(tempfile.mkdtemp())

def dec(f, ss=0.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", str(f), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True, check=True).stdout)

import pyloudnorm as pyln
med = pyln.Meter(SR)
def lufs(x):
    v = med.integrated_loudness(x)
    return v if np.isfinite(v) else -70.0

voz = dec(a.voz) if a.voz else None
T = a.duracion or (dur(a.video) if a.video else (len(voz) / SR + 1.5 if voz is not None else dur(a.musica) - a.inicio_musica))
N = int(T * SR)
def ajusta(x):
    y = np.zeros((N, 2), np.float32); y[:min(N, len(x))] = x[:N]; return y

mix = np.zeros((N, 2), np.float32)
if voz is not None:
    voz = ajusta(voz); mix += voz
if a.musica:
    mus = ajusta(dec(a.musica, a.inicio_musica))
    ref = lufs(voz) if voz is not None else -16.0
    gan = ref + a.musica_db - lufs(mus)
    curva = np.ones(N, np.float32)
    if voz is not None and a.duck > 0:
        env = np.abs(sosfilt(butter(2, 8, fs=SR, output="sos"), np.abs(voz.mean(1))))
        curva = 1.0 - a.duck * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    t = np.arange(N) / SR
    fade = np.clip(t / 0.6, 0, 1) * np.clip((T - t) / 2.5, 0, 1)
    mix += mus * (10 ** (gan / 20) * curva * fade)[:, None]
    print(f"Música {a.musica_db:+.0f} LU bajo la voz (ganancia {gan:+.1f} dB), duck {a.duck}")

for e in a.efecto:
    ruta, _, resto = e.rpartition("@")
    t0, _, db = resto.partition(":")
    x = dec(ruta) * 10 ** ((float(db) if db else 0.0) / 20)
    i = int(float(t0) * SR)
    if i < N:
        mix[i:i + len(x)] += x[:N - i]
    print(f"Efecto {Path(ruta).name} en {float(t0):.2f} s")

pre = tmp / "pre.wav"
import soundfile as sf
sf.write(pre, mix, SR, subtype="FLOAT")
# Normalización en dos pasadas (EBU R128), pico real -1.5 dBTP
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
filtro = (f"loudnorm=I={a.lufs}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,aresample={SR}")
salida = Path(a.salida)
if a.video:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-i", str(pre), "-map", "0:v:0", "-map", "1:a:0", "-af", filtro,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(T), "-movflags", "+faststart", str(salida)], check=True)
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af", filtro, str(salida)], check=True)
print(f"Listo: {salida}  ({T:.1f} s, {a.lufs} LUFS)")
