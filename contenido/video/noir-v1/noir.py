#!/usr/bin/env python3
"""Etalonaje «Noir & Oro»: el mundo en blanco y negro tonificado; solo sobreviven
los ámbar, naranjas, rojos y dorados (las bebidas). `color` (0–1) devuelve el color completo.

Uso como módulo:  out = grade(frame_bgr_uint8, color=0.0)
Uso en línea de comandos:
  python noir.py entrada.mp4 salida.mp4 '[[0,0],[1,0]]'     # curva de color: [fracción, mezcla]
  python noir.py --still entrada.png salida.png 0.0
"""
import json, subprocess, sys
import numpy as np, cv2


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


TONE_SH = np.array([1.00, 1.00, 1.03], np.float32)    # sombras: neutras, un punto frías (BGR)
TONE_HI = np.array([0.86, 0.97, 1.06], np.float32)    # luces: doradas (BGR)
LUT = np.clip(np.interp(np.linspace(0, 1, 256), [0, 0.08, 0.5, 0.92, 1], [0, 0.035, 0.5, 0.95, 0.985]), 0, 1).astype(np.float32)


def grade(frame, color=0.0):
    f = frame.astype(np.float32) / 255.0
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV_FULL).astype(np.float32)
    h, s, v = hsv[..., 0] * (360 / 255), hsv[..., 1] / 255, hsv[..., 2] / 255
    # Ventana de tono: rojos, naranjas, ámbar y dorados (0–46°), con bordes suaves
    hw = np.where(h < 180, 1 - _smooth(h, 46, 56), _smooth(h, 332, 346))
    # La piel ronda 0,35–0,56 de saturación; las bebidas pasan de 0,7: el umbral las separa
    m = hw * _smooth(s, 0.6, 0.78) * _smooth(v, 0.2, 0.36)
    m = cv2.GaussianBlur(m, (0, 0), 2.2)
    m = np.clip(np.maximum(m * 1.15, color), 0, 1)[..., None]
    lum = (0.114 * f[..., 0] + 0.587 * f[..., 1] + 0.299 * f[..., 2])
    lum = LUT[np.clip(lum * 255, 0, 255).astype(np.uint8)]
    w = lum[..., None]
    mono = lum[..., None] * (TONE_SH * (1 - w) + TONE_HI * w)
    # Color conservado: un poco más rico y con el mismo contraste que el mono
    g = f.mean(axis=2, keepdims=True)
    # En el color completo, azules y morados (luces LED) se apagan para no romper el negro y oro
    cool = (_smooth(h, 185, 205) * (1 - _smooth(h, 315, 335)))[..., None]
    chroma = 1.22 * (1 - 0.78 * cool)
    rich = np.clip(g + (f - g) * chroma, 0, 1)
    rich = LUT[np.clip(rich * 255, 0, 255).astype(np.uint8)]
    out = mono * (1 - m) + rich * m
    return np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)


def curve_at(curve, u):
    for (u0, a0), (u1, a1) in zip(curve, curve[1:]):
        if u <= u1:
            return a0 if u1 == u0 else a0 + (a1 - a0) * _smooth(np.float32((u - u0) / (u1 - u0)), 0, 1)
    return curve[-1][1]


def grade_video(src, dst, curve):
    W, H = 1080, 1920
    n = int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_frames", "-of", "csv=p=0", src], check=True, capture_output=True, text=True).stdout)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30",
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "11", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    for k in range(n):
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        enc.stdin.write(grade(fr, float(curve_at(curve, k / max(n - 1, 1)))).tobytes())
    enc.stdin.close(); enc.wait(); dec.stdout.close(); dec.wait()


if __name__ == "__main__":
    if sys.argv[1] == "--still":
        cv2.imwrite(sys.argv[3], grade(cv2.imread(sys.argv[2]), float(sys.argv[4])))
    else:
        grade_video(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]))
