#!/usr/bin/env python3
"""Imágenes del catálogo de WhatsApp Business (1080 × 1080, el formato que el catálogo muestra en su cuadrícula).
Cada una usa un fotograma real de los trabajos de Ramil, con identidad negra y dorada.
Uso: python imagenes.py <dir_fotos con srcNN.jpg> <fuentes> <sello.png> <salida> [--ia]
Con --ia las fotos son imágenes cuadradas generadas con IA (SDXL) y se usan enteras, sin recorte."""
import sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, FONTS, SELLO, OUT = [Path(a) for a in sys.argv[1:5]]
IA = "--ia" in sys.argv
S = 1080
ORO_C, ORO, ORO_O, CREMA = (243, 215, 140), (217, 173, 82), (156, 111, 31), (244, 234, 214)
# número, nombre (líneas), frase, recorte (cx, cy, fracción del ancho)
A = [("01", ["EXPERIENCIA", "TODO INCLUIDO"], "Nosotros nos encargamos de todo", (.50, .38, 1.0)),
     ("02", ["SERVICIO PROFESIONAL", "DE BARRA"], "Tú pones los ingredientes, nosotros el talento", (.75, .38, .74)),
     ("03", ["MODALIDAD", "COMPARTIDA"], "Organización y flexibilidad", (.55, .42, 1.0)),
     ("04", ["BARRA MÓVIL", "PARA EVENTOS"], "La barra llega a tu celebración", (.50, .63, 1.0)),
     ("05", ["MENÚ", "PERSONALIZADO"], "Cócteles creados para tu evento", (.50, .38, 1.0)),
     ("06", ["SHOWTENDING", "& FLAIR"], "La barra se convierte en espectáculo", (.50, .42, 1.0)),
     ("07", ["MIXOLOGÍA", "MOLECULAR"], "Humo, aromas y efectos visuales", (.50, .40, 1.0)),
     ("08", ["ESTACIÓN DE", "BIENVENIDA"], "El primer brindis de tus invitados", (.80, .45, .70)),
     ("09", ["COCTELERÍA", "SIN ALCOHOL"], "Creativa y para todo público", (.55, .60, .62)),
     ("10", ["EXPERIENCIAS", "POR HORAS"], "Nuestro servicio, el tiempo que necesites", (.50, .28, 1.0))]

def fuente(n, t): return ImageFont.truetype(str(FONTS / n), t)
def oro(mask):
    h, w = mask.shape; t = np.linspace(0, 1, h)[:, None]; c1, c2, c3 = map(np.array, (ORO_C, ORO, ORO_O))
    cc = np.where(t < .5, c1 + (c2 - c1) * t / .5, c2 + (c3 - c2) * (t - .5) / .5)
    return np.broadcast_to(cc[:, None, :], (h, w, 3)).astype(np.float32)
def escribir(base, txt, f, y, col=None, esp=0, sombra=True):
    """Texto centrado sobre base (float RGB). col None = degradado dorado."""
    w = int(sum(f.getlength(c) for c in txt) + esp * max(len(txt) - 1, 0)); a, d = f.getmetrics()
    m = Image.new("L", (S, a + d + 40), 0); dr = ImageDraw.Draw(m); x = (S - w) / 2
    for c in txt: dr.text((x, 20), c, font=f, fill=255); x += f.getlength(c) + esp
    mk = np.array(m, np.float32)[..., None] / 255; y0 = y - 20; h = mk.shape[0]
    roi = base[y0:y0 + h]
    if sombra:
        sm = np.array(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255
        roi *= 1 - 0.75 * sm
    color = oro(mk[..., 0]) if col is None else np.array(col, np.float32)
    roi[:] = roi * (1 - mk) + color * mk
fN, fT, fF, fP, fNum = (fuente("Cinzel.ttf", 62), fuente("Cinzel.ttf", 22), fuente("CormorantItalic.ttf", 44),
                        fuente("Outfit.ttf", 22), fuente("Cinzel.ttf", 26))
sello = Image.open(SELLO).convert("RGBA").resize((118, 118), Image.LANCZOS); sel = np.array(sello, np.float32)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
GRAD = np.clip((yy - 430) / 520, 0, 1)[..., None] ** 1.2
VIG = (1 - 0.35 * np.clip(((xx - S / 2) / (S * .7)) ** 2 + ((yy - S * .45) / (S * .7)) ** 2 - .25, 0, 1))[..., None]
OUT.mkdir(parents=True, exist_ok=True)
for num, nombre, frase, (cx, cy, fr) in A:
    im = cv2.imread(str(SRC / f"src{num}.jpg"))[..., ::-1].astype(np.float32)
    if IA: cx, cy, fr = .5, .5, 1.0
    h, w = im.shape[:2]; lado = int(w * fr); x0 = int((w - lado) * cx); y0 = int(np.clip(h * cy - lado / 2, 0, h - lado))
    im = cv2.resize(im[y0:y0 + lado, x0:x0 + lado], (S, S), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.addWeighted(im, 1.45, cv2.GaussianBlur(im, (0, 0), 2.2), -0.45, 0)             # nitidez suave
    im = np.clip(im, 0, 255); lum = im.mean(2, keepdims=True); im = np.clip(lum + (im - lum) * 1.05, 0, 255)                           # color: algo de saturación
    im = np.clip((im / 255) ** 1.04 * 255 * np.array([1.03, 1.0, 0.95]), 0, 255)              # tono cálido
    im = im * VIG * (1 - 0.93 * GRAD)
    im[..., :] = im
    a = sel[..., 3:4] / 255; im[44:162, S - 162:S - 44] = im[44:162, S - 162:S - 44] * (1 - a) + sel[..., :3] * a
    escribir(im, num, fNum, 690, esp=6)
    im[735:737, S // 2 - 40:S // 2 + 40] = np.array(ORO, np.float32)
    escribir(im, nombre[0], fN, 765, esp=4); escribir(im, nombre[1], fN, 840, esp=4)
    escribir(im, frase, fF, 925, col=CREMA)
    escribir(im, "EXÓTICO  BAR & MIXOLOGY", fT, 1000, col=ORO, esp=6, sombra=False)
    b = 24; c = np.array(ORO, np.float32) * 0.85                                              # marco dorado fino
    im[b:b + 2, b:S - b] = c; im[S - b - 2:S - b, b:S - b] = c; im[b:S - b, b:b + 2] = c; im[b:S - b, S - b - 2:S - b] = c
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(OUT / f"{num}-{'-'.join(nombre).lower().replace(' ', '-').replace('&', 'y').replace('í', 'i').replace('ó', 'o').replace('ú', 'u').replace('á', 'a')}.jpg", quality=93)
    print("ok", num)
