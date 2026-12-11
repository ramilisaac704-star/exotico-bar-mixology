#!/usr/bin/env python3
"""Convierte cada imagen fija en un plano con movimiento de cámara 3D (paralaje por profundidad).

Uso: python parallax.py <carpeta_imagenes> <carpeta_planos>
Ejecutar con el Python de ComfyUI (torch, transformers, opencv).
Los tiempos salen de montaje.json (segundos de la narración), no de pulsos musicales.
La velocidad del movimiento es constante por segundo: un plano corto no se mueve más rápido.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from transformers import pipeline

HERE = Path(__file__).resolve().parent
SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS = cfg["fps"]; END = cfg["marca_entra_s"]
W, H = 1080, 1920
SW, SH = 1296, 2268

# por segundo: zoom, desplazamiento del plano cercano en px (x, y); z0 = zoom inicial
MOV = {
    "avance":    dict(z0=1.06, dz=0.022,  sx=3.2,  sy=1.6),
    "retroceso": dict(z0=1.16, dz=-0.022, sx=-3.2, sy=-1.6),
    "dron":      dict(z0=1.06, dz=0.026,  sx=0.0,  sy=6.0),
    "lateral_d": dict(z0=1.10, dz=0.004,  sx=8.0,  sy=0.0),
    "lateral_i": dict(z0=1.10, dz=0.004,  sx=-8.0, sy=0.0),
    "orbita":    dict(z0=1.09, dz=0.010,  sx=7.0,  sy=2.2),
}

depth_pipe = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
sel = cfg.get("seleccion", {})

def pick(img_id):
    if img_id in sel:
        return SRC / sel[img_id]
    files = sorted(SRC.glob(f"{img_id}_s*.png"))
    if not files:
        sys.exit(f"Falta la imagen {img_id}")
    return files[0]

xs, ys = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
planos = cfg["planos"]; edl = []
for k, (t0, img_id, mov, *extra) in enumerate(planos):
    opt = extra[0] if extra else {}
    name = opt.get("plano", img_id)
    t1 = planos[k + 1][0] if k + 1 < len(planos) else END
    f0, f1 = round(t0 * FPS), round(t1 * FPS); n = f1 - f0
    path = pick(img_id)
    edl.append({"plano": name, "imagen": path.name, "movimiento": mov, "entra": round(f0 / FPS, 3), "sale": round(f1 / FPS, 3)})
    out, stamp = OUT / f"{name}.mp4", OUT / f"{name}.json"
    meta = {"imagen": path.name, "n": n, "mov": mov, "opt": opt}
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    img = Image.open(path).convert("RGB")
    d = np.array(depth_pipe(img)["depth"], dtype=np.float32)
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)                    # 1 = cerca
    src = cv2.resize(np.array(img)[:, :, ::-1], (SW, SH), interpolation=cv2.INTER_LANCZOS4)
    dep = cv2.GaussianBlur(cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC), (0, 0), 9)
    focus = float(np.median(dep))
    m = MOV[mov]; dur = n / FPS; cy = opt.get("cy", 0.5)
    z0 = opt.get("z0", m["z0"]); z1 = z0 + m["dz"] * dur
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "13",
                           "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    kk = SH / H
    for i in range(n):
        u = i / max(n - 1, 1)
        e = u * u * (3 - 2 * u) * 0.35 + u * 0.65                     # arranque y frenado suaves, sin pararse
        z = z0 + (z1 - z0) * e
        sx = m["sx"] * dur * (e - 0.5); sy = m["sy"] * dur * (e - 0.5)
        bx = (xs - W / 2) / z * kk + SW / 2
        by = (ys - H / 2) / z * kk + SH * cy
        dd = cv2.remap(dep, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) - focus
        fr = cv2.remap(src, bx + sx * dd * 2.2, by + sy * dd * 2.2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    stamp.write_text(json.dumps(meta))
    print("plano", name, n, "fotogramas", mov, flush=True)

(HERE / "edl.json").write_text(json.dumps({"fps": FPS, "cuerpo_s": round(round(END * FPS) / FPS, 3), "planos": edl}, ensure_ascii=False, indent=2))
print("cuerpo", END, "s")
