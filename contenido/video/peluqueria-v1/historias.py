"""Historias de Instagram (1080 × 1920) para que la gente responda, hechas con fotogramas reales del evento.

Uso: python historias.py <clip_4k.mp4> <reel.mp4> <lut.cube> <fuentes> <sello.png> <salida_dir>

1. Adelanto del Reel (video de 13 s, hasta «Y quiero que observes algo.»), con «Míralo completo en mi perfil».
2. ¿Sandía o piña? Cuál va primero en el vaso (responden con un emoji).
3. Trivia: qué lleva la mezcla amarilla (A, B o C; la respuesta está en el Reel).
4. Sonrisa real del dueño + «¿Qué celebrarías con una barra privada?».
5. Llamada a la acción: escribir «EVENTO» por mensaje o WhatsApp.

La API de Instagram no permite stickers interactivos (encuestas, preguntas): la interacción es por respuesta a la historia.
El texto evita la franja superior (perfil) y la inferior (barra de respuesta).
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CLIP, REEL, LUT, FONTS, SELLO, OUT = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]), sys.argv[5], Path(sys.argv[6])
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1080, 1920
ORO, ORO_CL, CREMA, NEGRO = (217, 173, 82), (243, 215, 140), (244, 234, 214), (10, 8, 6)
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def fotograma(t, z, cx, cy):
    """Fotograma del 4K vertical (2160 × 3840) recortado con zoom z centrado en (cx, cy), con la LUT."""
    cw, ch = round(2160 / z / 2) * 2, round(3840 / z / 2) * 2
    x = min(max(round(cx * 2160 - cw / 2), 0), 2160 - cw)
    y = min(max(round(cy * 3840 - ch / 2), 0), 3840 - ch)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", CLIP, "-frames:v", "1", "-vf",
                          f"crop={cw}:{ch}:{x}:{y},scale={W}:{H}:flags=lanczos,lut3d={LUT}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    return Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3))


def fuente(nombre, tam, peso=None):
    f = ImageFont.truetype(str(FONTS / nombre), tam)
    if peso:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f


def emoji(c, tam):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), c, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * tam / im.height), tam), Image.LANCZOS)


def linea(capa, y, partes, esp=0):
    """Dibuja una línea centrada hecha de partes: (texto, fuente, color) o ("emoji", carácter, alto)."""
    d = ImageDraw.Draw(capa)
    piezas = []
    for p in partes:
        if p[0] == "emoji":
            im = emoji(p[1], p[2]); piezas.append(("e", im, im.width))
        else:
            txt, f, col = p
            ancho = sum(d.textlength(c, font=f) for c in txt) + esp * max(len(txt) - 1, 0)
            piezas.append(("t", p, ancho))
    gap = 14
    total = sum(a for _, _, a in piezas) + gap * (len(piezas) - 1)
    x = (W - total) / 2
    for tipo, p, ancho in piezas:
        if tipo == "e":
            capa.alpha_composite(p, (round(x), round(y)))
        else:
            txt, f, col = p
            xx = x
            for c in txt:
                d.text((xx, y), c, font=f, fill=col + (255,))
                xx += d.textlength(c, font=f) + esp
        x += ancho + gap


def componer(fondo, capa, sombra=0.6):
    """Pega la capa de texto con un halo oscuro suave para que se lea sobre cualquier fondo."""
    a = capa.split()[3].filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(12))
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0)); halo.putalpha(a.point(lambda v: int(v * sombra)))
    im = fondo.convert("RGBA"); im.alpha_composite(halo); im.alpha_composite(capa)
    return im.convert("RGB")


def velo(im, perfil):
    """Oscurece por filas: perfil(y) en 0..1 es cuánto se oscurece cada fila."""
    a = np.asarray(im).astype(np.float32)
    y = np.arange(H, dtype=np.float32)[:, None, None] / H
    return Image.fromarray(np.clip(a * (1 - perfil(y)), 0, 255).astype(np.uint8))


def caja(capa, x0, y0, x1, y1, r=26, relleno=(12, 10, 8, 170), borde=ORO + (230,), ancho=3):
    ImageDraw.Draw(capa).rounded_rectangle([x0, y0, x1, y1], r, fill=relleno, outline=borde, width=ancho)


CINZEL, CORM, CORMI, OUTFIT = "Cinzel.ttf", "Cormorant.ttf", "CormorantItalic.ttf", "Outfit.ttf"

# ---------- 2. ¿Sandía o piña? ----------
rojo = fotograma(13.4, 2.0, 0.40, 0.55).crop((0, 560, W, 560 + 960))
amarillo = fotograma(45.4, 1.8, 0.35, 0.52).crop((0, 600, W, 600 + 960))
im = Image.new("RGB", (W, H)); im.paste(rojo, (0, 0)); im.paste(amarillo, (0, 960))
im = velo(im, lambda y: 0.18 + 0.30 * np.exp(-((y - 0.5) / 0.08) ** 2))
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(capa)
d.line([(0, 960), (W, 960)], fill=ORO + (255,), width=4)
caja(capa, 70, 845, W - 70, 1075, relleno=(10, 8, 6, 215))
linea(capa, 872, [("¿CUÁL VA PRIMERO", fuente(CINZEL, 54, 700), ORO_CL)], esp=3)
linea(capa, 948, [("EN TU VASO?", fuente(CINZEL, 54, 700), ORO_CL)], esp=3)
linea(capa, 1012, [("Sandía o piña", fuente(CORMI, 42, 500), CREMA)])
linea(capa, 270, [("emoji", "🍉", 64), ("SANDÍA", fuente(CINZEL, 50, 700), CREMA)], esp=4)
linea(capa, 1500, [("emoji", "🍍", 64), ("PIÑA", fuente(CINZEL, 50, 700), CREMA)], esp=4)
linea(capa, 1600, [("Respóndeme con", fuente(OUTFIT, 40, 500), CREMA), ("emoji", "🍉", 44),
                   ("o", fuente(OUTFIT, 40, 500), CREMA), ("emoji", "🍍", 44)])
componer(im, capa).save(OUT / "historia-2-sandia-o-pina.jpg", quality=92)

# ---------- 3. Trivia ----------
im = fotograma(35.8, 1.9, 0.30, 0.55)
im = velo(im, lambda y: 0.40 + 0.25 * np.exp(-((y - 0.55) / 0.25) ** 2))
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
linea(capa, 300, [("TRIVIA DE BARRA", fuente(CINZEL, 40, 700), ORO)], esp=8)
ImageDraw.Draw(capa).line([(W / 2 - 120, 365), (W / 2 + 120, 365)], fill=ORO + (230,), width=3)
linea(capa, 400, [("¿Qué lleva mi", fuente(CORM, 84, 600), CREMA)])
linea(capa, 490, [("mezcla amarilla?", fuente(CORM, 84, 600), CREMA)])
ops = [("A", "Ron, piña y cordial de miel"), ("B", "Tequila, limón y agave"), ("C", "Vodka, naranja y granadina")]
for k, (letra, txt) in enumerate(ops):
    y0 = 720 + k * 150
    caja(capa, 110, y0, W - 110, y0 + 112)
    d = ImageDraw.Draw(capa)
    d.ellipse([140, y0 + 20, 212, y0 + 92], fill=ORO + (255,))
    fl = fuente(CINZEL, 44, 700)
    d.text((176 - d.textlength(letra, font=fl) / 2, y0 + 26), letra, font=fl, fill=NEGRO + (255,))
    d.text((240, y0 + 30), txt, font=fuente(OUTFIT, 42, 500), fill=CREMA + (255,))
linea(capa, 1250, [("Respóndeme A, B o C", fuente(OUTFIT, 48, 600), CREMA)])
linea(capa, 1330, [("La respuesta está en mi último Reel", fuente(OUTFIT, 36, 400), ORO_CL), ("emoji", "🎬", 40)])
componer(im, capa).save(OUT / "historia-3-trivia.jpg", quality=92)

# ---------- 4. La sonrisa ----------
im = fotograma(56.8, 1.45, 0.50, 0.40)
im = velo(im, lambda y: np.clip((y - 0.52) / 0.30, 0, 1) ** 1.3 * 0.78)
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
linea(capa, 1185, [("Para mí, la mixología comienza", fuente(CORMI, 58, 500), CREMA)])
linea(capa, 1253, [("cuando alguien disfruta.", fuente(CORMI, 58, 500), CREMA)])
ImageDraw.Draw(capa).line([(W / 2 - 110, 1345), (W / 2 + 110, 1345)], fill=ORO + (230,), width=3)
linea(capa, 1375, [("¿Qué celebrarías con", fuente(OUTFIT, 50, 600), ORO_CL)])
linea(capa, 1440, [("una barra privada?", fuente(OUTFIT, 50, 600), ORO_CL)])
linea(capa, 1530, [("Respóndeme", fuente(OUTFIT, 40, 500), CREMA), ("emoji", "👇", 44)])
componer(im, capa).save(OUT / "historia-4-celebrarias.jpg", quality=92)

# ---------- 5. Llamada a la acción ----------
im = fotograma(51.4, 1.0, 0.5, 0.5)
im = velo(im, lambda y: np.maximum(np.clip((0.26 - y) / 0.16, 0, 1) * 0.72, np.clip((y - 0.70) / 0.10, 0, 1) * 0.82))
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
linea(capa, 255, [("EXÓTICO BAR & MIXOLOGY", fuente(CINZEL, 38, 700), ORO)], esp=5)
linea(capa, 312, [("Barra privada de coctelería", fuente(CORMI, 48, 500), CREMA)])
linea(capa, 1385, [("¿TIENES UN EVENTO?", fuente(CINZEL, 66, 700), ORO_CL)], esp=3)
linea(capa, 1475, [("Escríbeme «EVENTO» por mensaje", fuente(OUTFIT, 42, 600), CREMA), ("emoji", "👇", 42)])
linea(capa, 1545, [("WhatsApp 829-320-9581 · Punta Cana · Bávaro · toda RD", fuente(OUTFIT, 30, 400), ORO_CL)])
componer(im, capa).save(OUT / "historia-5-evento.jpg", quality=92)

# ---------- 1. Adelanto del Reel (video) ----------
capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
caja(capa, 150, 235, W - 150, 405, relleno=(10, 8, 6, 200))
linea(capa, 258, [("NUEVO REEL", fuente(CINZEL, 40, 700), ORO)], esp=8)
linea(capa, 322, [("Míralo completo en mi perfil", fuente(OUTFIT, 40, 500), CREMA), ("emoji", "👆", 42)])
banner = OUT / "_banner.png"; capa.save(banner)
FIN = 13.2
subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", str(FIN), "-i", REEL, "-loop", "1", "-t", str(FIN), "-i", str(banner),
                "-filter_complex", f"[1]format=rgba,fade=in:st=0.3:d=0.5:alpha=1[b];[0][b]overlay=0:0,fade=out:st={FIN - 0.4}:d=0.4[v];"
                f"[0:a]afade=out:st={FIN - 0.5}:d=0.5[a]",
                "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "8M", "-bufsize", "12M",
                "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
                str(OUT / "historia-1-nuevo-reel.mp4")], check=True)
banner.unlink()
print("historias listas en", OUT)
