#!/usr/bin/env python3
"""Portada del reel: fotograma real del evento (Ramil en su estación) con el lema de la marca.
Los textos quedan dentro del recorte 3:4 que Instagram muestra en la cuadrícula del perfil.

Uso: python portada.py <plano.mp4> <segundo> <fuentes> <sello.png> <salida.jpg>
"""
import subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PL, T, FONTS, SELLO, OUT = Path(sys.argv[1]), float(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
W, H = 1080, 1920
ORO, ORO_C, ORO_O, CREMA = (217, 173, 82), (243, 215, 140), (156, 111, 31), (244, 234, 214)

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{T:.3f}", "-i", str(PL), "-frames:v", "1", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32)
bl = cv2.GaussianBlur(fr, (0, 0), 1.1); fr = fr * 1.28 - bl * 0.28
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.40) / (H * 0.60)) ** 2)
fr *= np.clip(1 - 0.5 * np.clip(r - 0.38, 0, None) ** 1.5, 0.4, 1)[..., None]
fr *= (1 - np.clip((yy - 1080) / 480, 0, 1) ** 1.2 * 0.82)[..., None]        # base oscura para el texto
fr *= (1 - np.clip((380 - yy) / 380, 0, 1) ** 1.5 * 0.55)[..., None]
img = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).convert("RGBA")

def fuente(n, t, p):
    f = ImageFont.truetype(str(FONTS / n), t)
    try: f.set_variation_by_axes([p])
    except Exception: pass
    return f

def ancho(txt, f, esp):
    return sum(f.getlength(c) for c in txt) + esp * (len(txt) - 1)

def capa(txt, f, esp=0, oro=False, col=CREMA):
    w = int(ancho(txt, f, esp)) + 40; a, d = f.getmetrics(); h = a + d + 40
    m = Image.new("L", (w, h), 0); dr = ImageDraw.Draw(m); x = 20
    for c in txt:
        dr.text((x, 20), c, font=f, fill=255); x += f.getlength(c) + esp
    if oro:
        t = np.linspace(0, 1, h)[:, None]
        c1, c2, c3 = np.array(ORO_C), np.array(ORO), np.array(ORO_O)
        colr = np.where(t < 0.5, c1 + (c2 - c1) * (t / 0.5), c2 + (c3 - c2) * ((t - 0.5) / 0.5))
        rgb = np.broadcast_to(colr[:, None, :], (h, w, 3)).astype(np.uint8)
    else:
        rgb = np.broadcast_to(np.array(col, np.uint8), (h, w, 3))
    out = Image.fromarray(np.dstack([rgb, np.array(m)]), "RGBA")
    som = Image.new("RGBA", out.size, (0, 0, 0, 0))
    som.putalpha(m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(min(255, v * 1.3))))
    som.alpha_composite(out)
    return som

def centrar(c, y):
    img.alpha_composite(c, ((W - c.size[0]) // 2, int(y)))

centrar(capa("EVENTO PRIVADO", fuente("Cinzel.ttf", 32, 600), 9, col=ORO), 1262)
centrar(capa("No solo preparo cócteles.", fuente("Cormorant.ttf", 76, 600)), 1318)
centrar(capa("Creo experiencias.", fuente("CormorantItalic.ttf", 112, 600), oro=True), 1404)
d = ImageDraw.Draw(img)
d.line([(W // 2 - 120, 1586), (W // 2 + 120, 1586)], fill=ORO + (230,), width=2)
centrar(capa("EXÓTICO BAR & MIXOLOGY", fuente("Cinzel.ttf", 30, 500), 8), 1600)
img.convert("RGB").save(OUT, quality=93)
print("portada", OUT)
