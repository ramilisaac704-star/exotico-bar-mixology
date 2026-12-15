"""Portada del reel: fotograma real del lanzado + titular de marca.

Uso: python portada.py <plano.mp4> <segundo> <fuentes> <salida.jpg>
El texto queda dentro del recorte 4:5 que Instagram muestra en la cuadrícula.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PLANO, SEG, FONTS, SALIDA = sys.argv[1], float(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
W, H = 1080, 1920
ORO, ORO_CL, CREMA = (217, 173, 82), (243, 215, 140), (244, 234, 214)

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SEG), "-i", PLANO, "-frames:v", "1",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255

# viñeta y velo inferior para que el titular respire
y, x = np.mgrid[0:H, 0:W]
r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.42) / (H * 0.62)) ** 2)
img *= np.clip(1.15 - 0.55 * r ** 2, 0.25, 1)[..., None]
velo = np.clip((y - H * 0.50) / (H * 0.30), 0, 1) ** 1.4
img *= (1 - 0.82 * velo)[..., None]
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))

def fuente(nombre, tam, peso=None):
    f = ImageFont.truetype(str(FONTS / nombre), tam)
    if peso:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f

def centrado(d, yy, texto, f, color, esp=0, sombra=True):
    ancho = sum(d.textlength(c, font=f) for c in texto) + esp * (len(texto) - 1)
    xx = (W - ancho) / 2
    for c in texto:
        if sombra:
            d.text((xx + 3, yy + 4), c, font=f, fill=(0, 0, 0, 170))
        d.text((xx, yy), c, font=f, fill=color)
        xx += d.textlength(c, font=f) + esp

capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(capa)
centrado(d, 1150, "SERVICIO", fuente("Cinzel.ttf", 118, 700), ORO_CL + (255,), esp=10)
centrado(d, 1278, "PRIVADO", fuente("Cinzel.ttf", 118, 700), ORO + (255,), esp=10)
d.line([(W / 2 - 150, 1428), (W / 2 + 150, 1428)], fill=ORO + (230,), width=3)
centrado(d, 1446, "Así nace una de mis creaciones", fuente("CormorantItalic.ttf", 64, 500), CREMA + (255,))
centrado(d, 1548, "EXÓTICO BAR & MIXOLOGY", fuente("Cinzel.ttf", 34, 600), ORO + (255,), esp=6)

sombra = capa.split()[3].filter(ImageFilter.GaussianBlur(10))
halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
halo.putalpha(sombra.point(lambda v: int(v * 0.55)))
im = im.convert("RGBA")
im.alpha_composite(halo)
im.alpha_composite(capa)
im.convert("RGB").save(SALIDA, quality=93)
print("portada", SALIDA)
