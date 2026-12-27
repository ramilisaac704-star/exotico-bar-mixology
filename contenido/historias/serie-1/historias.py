#!/usr/bin/env python3
"""Serie de 5 historias de Instagram (9:16, 7 s cada una) con material real de la carpeta de Drive.
Los textos quedan fuera de las franjas que tapa la interfaz de historias (arriba 250 px, abajo 340 px).
La música es «Latin Industries» desde su subida, en tramos seguidos: las historias suenan encadenadas.
Uso: python historias.py <drive> <fuentes> <sello.png> <musica.mp3> <salida_dir>"""
import subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DRV, FONTS, SELLO, MUS, OUT = [Path(a) for a in sys.argv[1:6]]
W, H, FPS, D = 1080, 1920, 30, 7.0
N = round(D * FPS)
ORO_C, ORO, ORO_O, CREMA = (243, 215, 140), (217, 173, 82), (156, 111, 31), (244, 234, 214)
SRC = {**{f"r{k:02d}": f"ramil_isaac-20261226-00{k:02d}.mp4" for k in range(1, 16)}, "im": "IMG_3744.MOV.mp4"}
GRADO = ("eq=contrast=1.08:saturation=1.08:gamma=0.98,curves=all='0/0 0.06/0.03 0.25/0.21 0.5/0.5 0.75/0.79 0.94/0.95 1/0.98',"
         "colorbalance=rs=-0.04:gs=-0.01:bs=0.05:rm=0.02:bm=-0.02:rh=0.06:gh=0.025:bh=-0.05,unsharp=5:5:0.45:5:5:0.0")

def toma(src, t0, vel, z, cy, w=W, h=H, cx=0.5):
    """Fotogramas (N, h, w, 3) de una fuente: recorte al formato pedido, cámara lenta interpolada si vel < 1."""
    dur = D * vel + 0.3
    f = [f"trim=start={t0}:duration={dur}", "setpts=PTS-STARTPTS"]
    if vel < 1:
        f += [f"minterpolate=fps={FPS / vel:.3f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", f"setpts=PTS/{vel}"]
    f += [f"fps={FPS}",
          f"crop='min(iw,ih*{w}/{h})/{z}':'min(ih,iw*{h}/{w})/{z}':'(iw-ow)*{cx}':'(ih-oh)*{cy}'",
          f"scale={w}:{h}:flags=lanczos", GRADO, "tpad=stop_mode=clone:stop_duration=3"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(DRV / SRC[src]), "-vf", ",".join(f), "-frames:v", str(N),
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, h, w, 3)[:N]

def fuente(n, t, peso=None):
    f = ImageFont.truetype(str(FONTS / n), t)
    if peso:
        try: f.set_variation_by_axes([peso])
        except Exception: pass
    return f

def capa(txt, f, oro=False, esp=0, col=CREMA):
    """Línea centrada (H_linea, W, 4) RGBA con sombra suave; dorado en degradado si oro."""
    w = int(sum(f.getlength(c) for c in txt) + esp * (len(txt) - 1)) + 60; a, d = f.getmetrics()
    m = Image.new("L", (w, a + d + 60), 0); dr = ImageDraw.Draw(m); x = 30
    for c in txt: dr.text((x, 30), c, font=f, fill=255); x += f.getlength(c) + esp
    if oro:
        t = np.linspace(0, 1, m.size[1])[:, None]; c1, c2, c3 = map(np.array, (ORO_C, ORO, ORO_O))
        cc = np.where(t < .5, c1 + (c2 - c1) * t / .5, c2 + (c3 - c2) * (t - .5) / .5)
        rgb = np.broadcast_to(cc[:, None, :], (m.size[1], w, 3)).astype(np.uint8)
    else:
        rgb = np.full((m.size[1], w, 3), col, np.uint8)
    img = Image.fromarray(np.dstack([rgb, np.array(m)]), "RGBA")
    som = Image.new("RGBA", img.size, (0, 0, 0, 0))
    som.putalpha(m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(min(255, v * 1.6))))
    som.alpha_composite(img)
    out = np.zeros((som.size[1], W, 4), np.uint8); x0 = (W - w) // 2
    out[:, x0:x0 + w] = np.array(som)
    return out

def pegar(fr, a, y, al):
    if al <= 0.003: return
    y0, y1 = max(0, y), min(H, y + a.shape[0]); s = a[y0 - y:y1 - y]
    k = s[..., 3:4].astype(np.float32) / 255 * al
    fr[y0:y1] = (fr[y0:y1] * (1 - k) + s[..., :3][..., ::-1] * k).astype(np.uint8)

ease = lambda x: (lambda x: x * x * (3 - 2 * x))(min(max(x, 0.0), 1.0))
fT, fTg = fuente("Cinzel.ttf", 92, 600), fuente("Cinzel.ttf", 130, 700)
fS, fSb, fP = fuente("Outfit.ttf", 46, 400), fuente("Outfit.ttf", 54, 600), fuente("Cinzel.ttf", 50, 500)
fI = fuente("CormorantItalic.ttf", 66)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.45 * np.clip((((xx - W / 2) / (W * .62)) ** 2 + ((yy - H * .5) / (H * .6)) ** 2) - .35, 0, 1))[..., None]
sello = Image.open(SELLO).convert("RGBA").resize((300, 300), Image.LANCZOS)
SELLO_A = np.zeros((300, W, 4), np.uint8); SELLO_A[:, (W - 300) // 2:(W + 300) // 2] = np.array(sello)

def banda(x, y0, y1, k=0.55):
    """Oscurece suavemente una franja horizontal para que el texto se lea."""
    m = np.clip(np.minimum((yy[:, :1] - y0) / 120 + 1, (y1 - yy[:, :1]) / 120 + 1), 0, 1)[..., None]
    return x * (1 - k * m)

# ---------- las cinco historias: (nombre, función que da el fondo, textos [(capa, y, t_entrada)]) ----------
def h1():   # ¿Humo o fuego?: pantalla partida
    a = toma("r12", 2.6, 0.6, 1.15, 0.12, h=H // 2); b = toma("r05", 0.4, 0.55, 1.05, 0.45, h=H // 2)
    return np.concatenate([a, b], 1), [(capa("HUMO", fTg, oro=True, esp=8), 560, .2), (capa("o", fuente("CormorantItalic.ttf", 110)), 875, .5),
            (capa("FUEGO", fTg, oro=True, esp=8), 1090, .8),
            (capa("¿Cuál quieres en tu evento?", fSb), 1440, 1.4), (capa("Respóndeme", fS), 1520, 1.7)], (420, 1620)
def h2():   # el proceso de un cóctel con humo
    return toma("r12", 0.0, 1.0, 1.15, 0.56), [(capa("ASÍ NACE", fT, oro=True, esp=6), 300, .2),
            (capa("UN CÓCTEL CON HUMO", fP, esp=6), 425, .5), (capa("Ahumado al momento,", fS), 1430, 2.2),
            (capa("frente a tus invitados", fS), 1495, 2.4)], (250, 560)
def h3():   # detalle en cámara lenta
    return toma("r01", 7.5, 0.45, 1.06, 0.40), [(capa("Los detalles", fI), 1330, .6),
            (capa("HACEN LA DIFERENCIA", fP, oro=True, esp=6), 1420, 1.0)], (1250, 1560)
def h4():   # evento + invitación
    return toma("r10", 0.0, 1.0, 1.06, 0.42), [(capa("¿TIENES UN EVENTO", fP, esp=5), 300, .2),
            (capa("EN 2027?", fT, oro=True, esp=8), 380, .5),
            (capa("Bodas · Cumpleaños · Empresas", fS), 1350, 1.6), (capa("Eventos privados", fS), 1415, 1.8),
            (capa("Reserva tu fecha", fI), 1490, 2.4)], (250, 560)
def h5():   # tarjeta de marca y contacto
    v = toma("r09", 8.5, 1.0, 1.05, 0.45)
    peq = [cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5) for f in v]
    v = np.stack([(cv2.resize(p, (W, H)) * 0.32).astype(np.uint8) for p in peq])
    return v, [(SELLO_A, 330, .1), (capa("EXÓTICO", fT, oro=True, esp=14), 680, .4),
            (capa("BAR & MIXOLOGY", fS, esp=10), 815, .6),
            (capa("Coctelería clásica y de autor", fS), 960, 1.0), (capa("Showtending · Molecular", fS), 1025, 1.2),
            (capa("Barras para eventos", fS), 1090, 1.4),
            (capa("WHATSAPP", fS, esp=8, col=ORO), 1250, 1.9), (capa("829-320-9581", fT), 1300, 2.0),
            (capa("Punta Cana · Bávaro · toda RD", fS), 1460, 2.3)], None

OUT.mkdir(parents=True, exist_ok=True)
SOLO = {int(a) for a in sys.argv[6:]}
for k, h in enumerate([h1, h2, h3, h4, h5], 1):
    if SOLO and k not in SOLO: continue
    fondo, textos, bnd = h()
    m0 = 165.117 + (k - 1) * D
    aud = OUT / f".a{k}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{m0}", "-t", f"{D}", "-i", str(MUS), "-af",
                    "afade=t=in:d=0.15,afade=t=out:st=6.6:d=0.4,loudnorm=I=-14:TP=-1.5", "-ar", "48000", str(aud)], check=True)
    sal = OUT / f"historia-{k}.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(aud), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(sal)], stdin=subprocess.PIPE)
    for j in range(N):
        t = j / FPS; x = fondo[j].astype(np.float32)
        z = 1 + 0.04 * t / D                          # acercamiento lento
        x = cv2.warpAffine(x, np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        luz = cv2.resize(np.clip(x - 175, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        x += cv2.resize(cv2.GaussianBlur(luz, (0, 0), 3.5), (W, H)) * 0.4
        x *= VIG
        if bnd: x = banda(x, *bnd, 0.55 * ease(t / 0.4))
        if k == 1:                                     # línea dorada entre las dos mitades
            x[H // 2 - 2:H // 2 + 2] = np.array(ORO[::-1], np.float32) * ease(t / 0.5)
        fr = np.clip(x * ease(t / 0.25) * (1 - ease((t - (D - 0.3)) / 0.3)), 0, 255).astype(np.uint8)
        for c, y, te in textos:
            pegar(fr, c, y + int(14 * (1 - ease((t - te) / 0.35))), ease((t - te) / 0.35) * (1 - ease((t - (D - 0.3)) / 0.3)))
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(); aud.unlink()
    print("listo", sal, flush=True)
