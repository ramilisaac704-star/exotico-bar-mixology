#!/usr/bin/env python3
"""Convierte cada ilustración de IA (grabado claro sobre fondo gris) en un grabado de tinta dorada
sobre negro y calcula su «mapa de trazo»: el orden en que se dibuja cada píxel en el video.

- Color: la luminancia se lleva a un degradado de oro (oscuro → oro → oro claro → crema).
- Transparencia: el fondo gris del modelo queda en 0, así el grabado flota sobre el negro de la marca.
- Mapa de trazo: un barrido de arriba abajo con borde irregular; las líneas fuertes salen antes
  que el sombreado, como cuando alguien entinta primero el contorno y luego rellena.

Uso: python preparar.py <carpeta_ia> <carpeta_salida> [foto_real.webp]
Con foto_real genera también la versión en dos tonos de oro de la foto (procesado de color, sin IA).
"""
import sys
from pathlib import Path
import numpy as np, cv2

IA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
FOTO = Path(sys.argv[3]) if len(sys.argv) > 3 else None
OUT.mkdir(parents=True, exist_ok=True)

# degradado de oro de la marca (RGB): negro cálido → oro oscuro → oro → oro claro → crema
PARADAS = [(0.00, (26, 18, 8)), (0.28, (156, 111, 31)), (0.62, (217, 173, 82)), (0.86, (243, 215, 140)), (1.00, (252, 240, 214))]

def oro(L):
    ts = np.array([p[0] for p in PARADAS])
    cs = np.array([p[1] for p in PARADAS], np.float32)
    out = np.empty(L.shape + (3,), np.float32)
    for c in range(3):
        out[..., c] = np.interp(L, ts, cs[:, c])
    return out

def ruido(h, w, escala, semilla):
    r = np.random.default_rng(semilla).random((max(2, h // escala), max(2, w // escala))).astype(np.float32)
    r = cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
    r = cv2.GaussianBlur(r, (0, 0), escala / 2)
    return (r - r.min()) / (r.max() - r.min() + 1e-6)

def mapa_trazo(L, alfa, semilla, angulo=12):
    h, w = L.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.deg2rad(angulo)
    barrido = (yy * np.cos(a) + xx * np.sin(a))
    # el barrido se limita a la zona con tinta para que el dibujo empiece en el primer fotograma
    m = alfa > 0.06
    if m.any():
        lo, hi = np.percentile(barrido[m], 1), np.percentile(barrido[m], 99)
    else:
        lo, hi = barrido.min(), barrido.max()
    barrido = np.clip((barrido - lo) / (hi - lo + 1e-6), 0, 1)
    borde = barrido + 0.16 * (ruido(h, w, 48, semilla) - 0.5) + 0.06 * (ruido(h, w, 10, semilla + 1) - 0.5)
    # fuerza de línea: contraste local (las líneas del grabado frente a su entorno)
    loc = L - cv2.GaussianBlur(L, (0, 0), 6)
    fuerza = np.clip(loc / (np.percentile(loc, 99) + 1e-6), 0, 1)
    fuerza = cv2.GaussianBlur(fuerza, (0, 0), 1.2)
    # contorno: 0 – 0,72 del recorrido; sombreado: 0,22 – 1
    orden = np.where(fuerza > 0.35, 0.72 * borde, 0.22 + 0.78 * borde)
    orden = orden * (0.92 + 0.08 * ruido(h, w, 4, semilla + 2))
    return np.clip(orden, 0, 1).astype(np.float32)

def guardar(nombre, L, semilla, angulo=12):
    L = np.clip(L, 0, 1)
    alfa = np.clip(L * 1.35, 0, 1)
    col = oro(L)
    orden = mapa_trazo(L, alfa, semilla, angulo)
    np.savez_compressed(OUT / f"{nombre}.npz", col=col.astype(np.float16), alfa=alfa.astype(np.float16),
                        orden=orden.astype(np.float16))
    vista = (col * alfa[..., None]).astype(np.uint8)[..., ::-1]
    cv2.imwrite(str(OUT / f"{nombre}.jpg"), vista, [cv2.IMWRITE_JPEG_QUALITY, 88])

ESCENAS = {"destileria"}     # ilustraciones con fondo de paisaje (no un objeto aislado)

def grabado(png):
    img = cv2.imread(str(png), cv2.IMREAD_COLOR).astype(np.float32) / 255
    L = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = L.shape
    b = 40
    borde = np.concatenate([L[:b].ravel(), L[-b:].ravel(), L[:, :b].ravel(), L[:, -b:].ravel()])
    if np.median(borde) > 0.45:
        # grabado clásico (líneas oscuras sobre papel claro): se invierte y queda como esgrafiado dorado
        L = 1 - L
        borde = 1 - borde
    fondo = np.percentile(borde, 60)
    alto = np.percentile(L, 99.7)
    L = np.clip((L - fondo - 0.035) / (alto - fondo - 0.035), 0, 1) ** 0.95
    # bordes del cuadro: se desvanecen para que nunca se vea el corte de la imagen
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]) / (0.07 * w)
    L *= np.clip(d, 0, 1) ** 1.5
    if png.stem not in ESCENAS:
        return L
    # en las escenas con paisaje, un óvalo suave: se funden con el negro en vez de cortarse
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    L *= np.clip((1.04 - r) / 0.3, 0, 1) ** 1.2
    return L

if __name__ == "__main__":
    for k, png in enumerate(sorted(IA.glob("*.png"))):
        if (OUT / f"{png.stem}.npz").exists():
            continue
        guardar(png.stem, grabado(png), 100 + k)
        print("ok", png.stem, flush=True)
    if FOTO and not (OUT / "isaac_boceto.npz").exists():
        f = cv2.imread(str(FOTO), cv2.IMREAD_COLOR)
        f = cv2.resize(f, (960, 1200), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        # la foto real en dos tonos de oro (contraste local para que la figura se lea sobre el fondo oscuro);
        # en el video se «dibuja» igual que las ilustraciones y después pasa a la foto en color
        g = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(g).astype(np.float32) / 255
        L = np.clip(cv2.GaussianBlur(g, (0, 0), 0.8), 0, 1) ** 1.1
        guardar("isaac_boceto", L, 999, angulo=0)
        # la foto real con virado cálido (el mismo de la serie), para el fundido final
        x = cv2.resize(cv2.imread(str(FOTO), cv2.IMREAD_COLOR), (960, 1200), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        x = np.clip((x - 0.02) / 0.98, 0, 1) ** 1.05
        x[..., 2] *= 1.04; x[..., 0] *= 0.92
        cv2.imwrite(str(OUT / "isaac_foto.png"), np.clip(x * 255, 0, 255).astype(np.uint8))
        print("ok isaac", flush=True)
