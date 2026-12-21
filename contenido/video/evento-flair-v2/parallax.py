#!/usr/bin/env python3
"""Convierte cada imagen de IA en un plano con movimiento de cámara 3D (paralaje por profundidad).

Uso: python parallax.py <carpeta_imagenes> <lut.cube> <salida>
Planos de IA en montaje.json: [t, "ev01", movimiento, ...]; la imagen es <carpeta>/ev01_s<semilla>.png (tomas.json)
o la que indique "seleccion".
Ejecutar con el Python de ComfyUI (torch, transformers, opencv). Profundidad: Depth Anything V2 Small (Apache-2.0).
La duración de cada plano sale de montaje.json (+ COLA fotogramas para transiciones).
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from transformers import pipeline

HERE = Path(__file__).resolve().parent
SRC, LUT, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 16
P = cfg["planos"]
W, H = 1080, 1920
SW, SH = 1296, 2268

MOV = {
    "dron":      dict(z=(1.06, 1.18), sx=(0, 0),     sy=(-14, 14)),
    "avance":    dict(z=(1.05, 1.17), sx=(-5, 5),    sy=(-3, 3)),
    "retroceso": dict(z=(1.17, 1.06), sx=(5, -5),    sy=(3, -3)),
    "lateral_d": dict(z=(1.09, 1.12), sx=(-20, 20),  sy=(0, 0)),
    "lateral_i": dict(z=(1.12, 1.09), sx=(20, -20),  sy=(0, 0)),
    "orbita":    dict(z=(1.08, 1.13), sx=(-18, 18),  sy=(-5, 5)),
}

def frames(i):
    t0 = 0.0 if i == 0 else P[i][0] + OFF
    t1 = (P[i + 1][0] if i + 1 < len(P) else cfg["total"] - OFF) + OFF
    return round(t1 * FPS) - round(t0 * FPS)

depth_pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
sel = cfg.get("seleccion", {})
xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

for i, p in enumerate(P):
    if not p[1].startswith("ev"):
        continue
    sid, mov = p[1], p[2]
    n = frames(i) + COLA
    files = [SRC / sel[sid]] if sid in sel else sorted(SRC.glob(f"{sid}_s*.png"))
    if not files:
        print("FALTA", sid, flush=True); continue
    path = files[-1]
    out = OUT / f"p{i:02d}.mp4"; stamp = OUT / f"p{i:02d}.json"
    meta = {"imagen": path.name, "n": n, "mov": mov}
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    img = Image.open(path).convert("RGB")
    d = np.array(depth_pipe(img)["depth"], dtype=np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    src = cv2.resize(np.array(img)[:, :, ::-1], (SW, SH), interpolation=cv2.INTER_LANCZOS4)
    dep = cv2.GaussianBlur(cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC), (0, 0), 9)
    focus = float(np.median(dep))
    m = MOV[mov]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-vf", f"lut3d={LUT}", "-c:v", "libx264", "-preset", "fast", "-crf", "12",
                           "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    k = SH / H
    for j in range(n):
        u = j / max(n - 1, 1)
        u = u * u * (3 - 2 * u) * 0.35 + u * 0.65          # arranque y final suaves
        z = m["z"][0] + (m["z"][1] - m["z"][0]) * u
        sx = m["sx"][0] + (m["sx"][1] - m["sx"][0]) * u
        sy = m["sy"][0] + (m["sy"][1] - m["sy"][0]) * u
        bx = (xs - W / 2) / z * k + SW / 2
        by = (ys - H / 2) / z * k + SH / 2
        dd = cv2.remap(dep, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - focus
        fr = cv2.remap(src, bx + sx * dd * 2.2, by + sy * dd * 2.2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    stamp.write_text(json.dumps(meta))
    print("plano", i, sid, path.name, n, mov, flush=True)
print("planos IA listos")
