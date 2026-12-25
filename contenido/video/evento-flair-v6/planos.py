#!/usr/bin/env python3
"""Prepara cada plano real del evento (v6): HDR (HLG) a SDR, encuadre 9:16 y color. Nada más.

Uso: python planos.py <carpeta_originales> <carpeta_luts> <salida> [indices...]

Lo que cambia respecto a la v5 (Ramil vio «gelatinosas» algunas tomas):
- Sin estabilización: la estabilización por flujo óptico deformaba la imagen de las Ray-Ban (obturador
  progresivo) y daba el efecto gelatina.
- Sin cámara lenta ni rampas: todo el material está grabado a 30 fps y ralentizarlo obliga a inventar
  fotogramas intermedios (minterpolate), que deforman fondos, manos y caras. Cada plano usa solo los
  fotogramas originales, a velocidad real. Si un plano pide otra velocidad, el script se detiene.
- Un solo paso de ffmpeg por plano: recorte fijo, HLG→SDR, escala a 1080×1920 y la LUT de color.

Cada plano sale con COLA fotogramas extra para las transiciones. Las fotos y el congelado los prepara fotos.py.
No hay imágenes de IA: todo es material real, solo recortado y coloreado.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC, LUTS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SOLO = {int(a) for a in sys.argv[4:]}
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 16
P = cfg["planos"]
HLG = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
ESCALA = "scale=1080:1920:flags=lanczos,format=yuv420p"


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
    if src.startswith("f") or (SOLO and i not in SOLO):
        continue
    ent, vel, z0, z1, cx, cy = p[2], p[3], p[4], p[5], p[6], p[7]
    if abs(vel - 1.0) > 1e-6:
        sys.exit(f"plano {i}: velocidad {vel}; la v6 solo usa velocidad real (sin interpolar fotogramas)")
    f = SRC / cfg["fuentes"][src]
    SW, SH = dimensiones(f)
    n = frames(i) + COLA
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
    meta = {"src": src, "ent": ent, "n": n, "crop": [w, h, x, y], "lut": look, "ver": 6}
    stamp = OUT / f"p{i:02d}.json"
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    vf = [f"crop={w}:{h}:{x}:{y}"] + ([HLG] if src in cfg["hlg"] else []) + [ESCALA, f"fps={FPS}", f"lut3d={lut}"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-t", f"{n / FPS + 0.5:.3f}", "-i", str(f),
                    "-vf", ",".join(vf), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], check=True)
    stamp.write_text(json.dumps(meta))
    print("plano", i, src, ent, n, [w, h, x, y], flush=True)
print("planos reales listos")
