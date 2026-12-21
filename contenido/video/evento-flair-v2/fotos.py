#!/usr/bin/env python3
"""Fotos en movimiento (estilo documental): cada foto real se encuadra en 9:16 y recibe un movimiento de cámara
con paralaje por profundidad (Depth Anything V2 Small, Apache-2.0). La IA solo estima la profundidad:
no genera ni cambia nada de la foto. El desplazamiento es pequeño para no deformar caras ni cuerpos.

Uso: python fotos.py <carpeta_png> <carpeta_luts> <salida>
Ejecutar con el Python de ComfyUI (torch, transformers, opencv). Las fotos se pasan antes a PNG con la orientación
EXIF aplicada (la HEIC del iPhone se convierte con pillow-heif).
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from transformers import pipeline

HERE = Path(__file__).resolve().parent
SRC, LUTS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 16
P = cfg["planos"]
W, H = 1080, 1920
SW, SH = 1296, 2304

MOV = {
    "avance":    dict(z=(1.03, 1.11), sx=(-4, 4),   sy=(-3, 3)),
    "lateral_d": dict(z=(1.07, 1.10), sx=(-11, 11), sy=(0, 0)),
}

def frames(i):
    t0 = 0.0 if i == 0 else P[i][0] + OFF
    t1 = (P[i + 1][0] + OFF) if i + 1 < len(P) else cfg["total"]
    return round(t1 * FPS) - round(t0 * FPS)

depth_pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))

for i, p in enumerate(P):
    sid = p[1]
    if not sid.startswith("f"):
        continue
    fc = cfg["fotos"][sid]
    n = frames(i) + COLA
    look = "recuerdo" if sid in cfg["recuerdo"] else "evento"
    out = OUT / f"p{i:02d}.mp4"; stamp = OUT / f"p{i:02d}.json"
    meta = {"foto": sid, "n": n, **fc, "lut": look}
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    img = np.array(Image.open(SRC / f"{sid}.png").convert("RGB"))
    ih, iw = img.shape[:2]
    if iw / ih > 9 / 16:
        w0, h0 = ih * 9 / 16, ih
    else:
        w0, h0 = iw, iw * 16 / 9
    w, h = int(w0 / fc["z"]), int(h0 / fc["z"])
    x = int(min(max(fc["cx"] * iw - w / 2, 0), iw - w))
    y = int(min(max(fc["cy"] * ih - h / 2, 0), ih - h))
    crop = img[y:y + h, x:x + w]
    d = np.array(depth_pipe(Image.fromarray(crop))["depth"], dtype=np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    src = cv2.resize(crop[:, :, ::-1], (SW, SH), interpolation=cv2.INTER_LANCZOS4 if w < SW else cv2.INTER_AREA)
    if w < SW:                                    # ampliación: un toque de nitidez para compensar
        bl = cv2.GaussianBlur(src, (0, 0), 1.2)
        src = cv2.addWeighted(src, 1.35, bl, -0.35, 0)
    dep = cv2.GaussianBlur(cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC), (0, 0), 11)
    focus = float(np.median(dep))
    m = MOV[fc["mov"]]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-vf", f"lut3d={LUTS / (look + '.cube')}", "-c:v", "libx264",
                           "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    k = SH / H
    for j in range(n):
        u = j / max(n - 1, 1)
        u = u * u * (3 - 2 * u) * 0.35 + u * 0.65
        z = m["z"][0] + (m["z"][1] - m["z"][0]) * u
        sx = m["sx"][0] + (m["sx"][1] - m["sx"][0]) * u
        sy = m["sy"][0] + (m["sy"][1] - m["sy"][0]) * u
        bx = (xs - W / 2) / z * k + SW / 2
        by = (ys - H / 2) / z * k + SH / 2
        dd = cv2.remap(dep, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - focus
        fr = cv2.remap(src, bx + sx * dd * 2.0, by + sy * dd * 2.0, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    stamp.write_text(json.dumps(meta))
    print("foto", i, sid, n, [w, h, x, y], flush=True)
print("fotos listas")
