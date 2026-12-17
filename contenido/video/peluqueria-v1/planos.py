#!/usr/bin/env python3
"""Prepara los planos reales desde el original 4K a 60 fps: encuadre, cámara lenta y color de lujo (LUT).

Uso: python planos.py <clip_4k.mp4> <lut.cube> <salida>
Cada plano de montaje.json es [t, "c", entrada, velocidad, z0, z1, cx, cy, audio, transición]:
- el encuadre se recorta del 4K con el zoom menor (min(z0, z1)) centrado en (cx, cy), así hasta 2x se mantiene
  la resolución nativa; montar.py hace después el movimiento suave de z0 a z1;
- con velocidad 0,5 la cámara lenta usa los 60 fotogramas reales del móvil (sin inventar fotogramas);
  por debajo de 0,5 se interpolan.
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
SW, SH = 2160, 3840                      # 4K vertical tras la rotación

def frames(i):
    t0 = 0.0 if i == 0 else P[i][0] + OFF
    t1 = (P[i + 1][0] if i + 1 < len(P) else cfg["fin_marca"]) + OFF
    return round(t1 * FPS) - round(t0 * FPS)

def par(v):
    return int(round(v / 2)) * 2

for i, p in enumerate(P):
    if p[1].startswith("ia"):
        continue
    n = frames(i) + COLA
    ent, vel, z0, z1, cx, cy = p[2], p[3], p[4], p[5], p[6], p[7]
    zb = min(z0, z1)
    w, h = par(SW / zb), par(SH / zb)
    x = min(max(par(cx * SW - w / 2), 0), SW - w)
    y = min(max(par(cy * SH - h / 2), 0), SH - h)
    out = OUT / f"p{i:02d}.mp4"
    meta = {"ent": ent, "vel": vel, "n": n, "crop": [w, h, x, y], "lut": LUT.name}
    stamp = OUT / f"p{i:02d}.json"
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    dur_src = n / FPS * vel + 0.5
    vf = [f"crop={w}:{h}:{x}:{y}", "scale=1080:1920:flags=lanczos"]
    if vel < 0.5:
        f2 = Fraction(FPS) / Fraction(vel).limit_denominator(100)
        vf.append(f"minterpolate=fps={f2.numerator}/{f2.denominator}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    if vel != 1:
        vf.append(f"setpts=PTS*{float(1 / vel):.6f}")
    vf += [f"fps={FPS}", f"lut3d={LUT}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-t", f"{dur_src:.3f}", "-i", str(SRC),
                    "-vf", ",".join(vf), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], check=True)
    stamp.write_text(json.dumps(meta))
    print("plano", i, ent, vel, n, [w, h, x, y], flush=True)
print("planos reales listos")
