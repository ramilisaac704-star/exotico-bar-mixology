#!/usr/bin/env python3
"""Prepara los planos reales: recorte exacto, cámara lenta interpolada y color de lujo (LUT).

Uso: python planos.py <carpeta_clips_1080> <lut.cube> <salida>
<carpeta_clips_1080> contiene c5682.mp4, c5683.mp4 y c5684.mp4 (iPhone HDR ya pasado a SDR 1080x1920, 30 fps).
Cada plano sale con COLA fotogramas extra para las transiciones.
"""
import json, subprocess, sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, LUT, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 10
P = cfg["planos"]

def frames(i):
    t0 = 0.0 if i == 0 else P[i][0] + OFF
    t1 = (P[i + 1][0] if i + 1 < len(P) else cfg["fin_marca"]) + OFF
    return round(t1 * FPS) - round(t0 * FPS)

for i, p in enumerate(P):
    if p[1].startswith("ia"):
        continue
    n = frames(i) + COLA
    clip, ent, vel = p[1], p[2], p[3]
    out = OUT / f"p{i:02d}.mp4"
    meta = {"clip": clip, "ent": ent, "vel": vel, "n": n}
    stamp = OUT / f"p{i:02d}.json"
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    dur_src = n / FPS * vel + 0.5
    vf = []
    if vel < 1:
        f2 = Fraction(FPS) / Fraction(vel).limit_denominator(100)
        vf.append(f"minterpolate=fps={f2.numerator}/{f2.denominator}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
        vf.append(f"setpts=PTS*{float(1 / vel):.6f}")
    vf.append(f"lut3d={LUT}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-t", f"{dur_src:.3f}", "-i", str(SRC / f"{clip}.mp4"),
                    "-vf", ",".join(vf), "-r", str(FPS), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], check=True)
    stamp.write_text(json.dumps(meta))
    print("plano", i, clip, ent, vel, n, flush=True)
print("planos reales listos")
