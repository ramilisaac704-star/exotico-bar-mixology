"""Portada del reel: fotograma real + titular de marca.

Uso: python portada.py <plano.mp4> <segundo> <fuentes> <salida.jpg> [línea1 línea2 frase] [--y0 N] [--escala F]
Por defecto: DEGRADADO / TROPICAL / «Sandía, piña, ron y miel», bloque de texto desde y=1150 a escala 1.
--y0 y --escala bajan y reducen el bloque para dejar a la vista lo importante del fotograma.
El texto debe quedar dentro del recorte 3:4 de la cuadrícula de Instagram (y 240–1680).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

args = sys.argv[1:]
def opcion(nombre, defecto):
    if nombre in args:
        i = args.index(nombre); v = float(args[i + 1]); del args[i:i + 2]; return v
    return defecto
Y0, ESC = opcion("--y0", 1150), opcion("--escala", 1.0)
PLANO, SEG, FONTS, SALIDA = args[0], float(args[1]), Path(args[2]), args[3]
T1, T2, FRASE = (args[4:7] + ["DEGRADADO", "TROPICAL", "Sandía, piña, ron y miel"][len(args[4:7]):])
W, H = 1080, 1920
ORO, ORO_CL, CREMA = (217, 173, 82), (243, 215, 140), (244, 234, 214)

raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(SEG), "-i", PLANO, "-frames:v", "1",
                      "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
img = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255

# viñeta y velo inferior para que el titular respire
y, x = np.mgrid[0:H, 0:W]
r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H * 0.42) / (H * 0.62)) ** 2)
img *= np.clip(1.15 - 0.55 * r ** 2, 0.25, 1)[..., None]
velo = np.clip((y - (Y0 - 0.15 * H * ESC)) / (H * 0.30 * ESC), 0, 1) ** 1.4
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
def yy(dy):
    return Y0 + dy * ESC
def tam(n):
    return max(1, round(n * ESC))
centrado(d, yy(0), T1, fuente("Cinzel.ttf", tam(118), 700), ORO_CL + (255,), esp=10 * ESC)
centrado(d, yy(128), T2, fuente("Cinzel.ttf", tam(118), 700), ORO + (255,), esp=10 * ESC)
d.line([(W / 2 - 150 * ESC, yy(278)), (W / 2 + 150 * ESC, yy(278))], fill=ORO + (230,), width=3)
centrado(d, yy(296), FRASE, fuente("CormorantItalic.ttf", tam(64), 500), CREMA + (255,))
centrado(d, yy(398), "EXÓTICO BAR & MIXOLOGY", fuente("Cinzel.ttf", tam(34) if ESC >= 0.9 else 30, 600), ORO + (255,), esp=6 * ESC)

sombra = capa.split()[3].filter(ImageFilter.GaussianBlur(10))
halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
halo.putalpha(sombra.point(lambda v: int(v * 0.55)))
im = im.convert("RGBA")
im.alpha_composite(halo)
im.alpha_composite(capa)
im.convert("RGB").save(SALIDA, quality=93)
print("portada", SALIDA)
