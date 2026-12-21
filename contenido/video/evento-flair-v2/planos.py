#!/usr/bin/env python3
"""Prepara cada plano real del evento: HDR (HLG) a SDR, encuadre 9:16, cámara lenta y color.

Uso: python planos.py <carpeta_originales> <carpeta_luts> <salida> [indices...]
- Las gafas Ray-Ban Meta y el iPhone graban en HLG: se convierten a SDR (tonemap hable) antes del color.
- El encuadre sale de la ventana 9:16 más grande del original, con el zoom menor del plano (min(z0, z1))
  centrado en (cx, cy); montar.py hace después el movimiento suave de z0 a z1.
- Todo el material es de 30 fps: la cámara lenta interpola fotogramas por movimiento (minterpolate).
- Cada plano sale con COLA fotogramas extra para las transiciones.
- La interpolación se hace a la resolución del recorte si es menor que 1080 de ancho (más rápido), y después se escala.
- Las fotos (f*) las prepara fotos.py y las imágenes de IA (ev*) parallax.py.
"""
import json, subprocess, sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, LUTS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SOLO = {int(a) for a in sys.argv[4:]}
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 16
P = cfg["planos"]
HLG = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"

def frames(i):
    t0 = 0.0 if i == 0 else P[i][0] + OFF
    t1 = (P[i + 1][0] + OFF) if i + 1 < len(P) else cfg["total"]
    return round(t1 * FPS) - round(t0 * FPS)

def par(v):
    return int(round(v / 2)) * 2

_dim = {}
def dimensiones(f):
    if f not in _dim:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height:stream_side_data=rotation", "-of", "json", str(f)],
                           capture_output=True, text=True, check=True)
        s = json.loads(r.stdout)["streams"][0]
        w, h = s["width"], s["height"]
        rot = 0
        for sd in s.get("side_data_list", []):
            rot = int(sd.get("rotation", 0))
        if abs(rot) == 90:
            w, h = h, w
        _dim[f] = (w, h)
    return _dim[f]

for i, p in enumerate(P):
    src = p[1]
    if src.startswith(("f", "ev")) or (SOLO and i not in SOLO):
        continue
    f = SRC / cfg["fuentes"][src]
    SW, SH = dimensiones(f)
    n = frames(i) + COLA
    ent, vel, z0, z1, cx, cy = p[2], p[3], p[4], p[5], p[6], p[7]
    zb = min(z0, z1)
    if SW / SH > 9 / 16:
        w0, h0 = SH * 9 / 16, SH
    else:
        w0, h0 = SW, SW * 16 / 9
    w, h = par(w0 / zb), par(h0 / zb)
    x = min(max(par(cx * SW - w / 2), 0), SW - w)
    y = min(max(par(cy * SH - h / 2), 0), SH - h)
    look = "recuerdo" if src in cfg["recuerdo"] else "evento"
    lut = LUTS / f"{look}.cube"
    out = OUT / f"p{i:02d}.mp4"
    meta = {"src": src, "ent": ent, "vel": vel, "n": n, "crop": [w, h, x, y], "lut": look}
    stamp = OUT / f"p{i:02d}.json"
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    dur_src = n / FPS * vel + 0.6
    vf = [f"crop={w}:{h}:{x}:{y}"]
    if src in cfg["hlg"]:
        vf.append(HLG)
    escala = "scale=1080:1920:flags=lanczos,format=yuv420p"
    if w > 1080 or vel >= 0.999:
        vf.append(escala)
    if vel < 0.999:
        f2 = Fraction(FPS) / Fraction(vel).limit_denominator(100)
        vf.append(f"minterpolate=fps={f2.numerator}/{f2.denominator}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
        vf.append(f"setpts=PTS*{float(1 / vel):.6f}")
        if w <= 1080:
            vf.append(escala)
    vf += [f"fps={FPS}", f"lut3d={lut}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-t", f"{dur_src:.3f}", "-i", str(f),
                    "-vf", ",".join(vf), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], check=True)
    stamp.write_text(json.dumps(meta))
    print("plano", i, src, ent, vel, n, [w, h, x, y], flush=True)
print("planos reales listos")
