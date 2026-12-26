#!/usr/bin/env python3
"""Monta el reel «nivel 1 → nivel 10»: cortes en el golpe con zoom que se asienta, gancho arriba,
rótulo de nivel en dorado y pregunta final. Uso: python montar.py <planos> <fuentes> <musica.wav> <salida.mp4>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = Path(__file__).resolve().parent
PL, FONTS, MUS, SAL = [Path(a) for a in sys.argv[1:5]]
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, TOTAL, P = cfg["fps"], cfg["total"], cfg["planos"]
W, H = 1080, 1920; NT = round(TOTAL * FPS)
F = [round(p[0] * FPS) for p in P] + [NT]
ORO_C, ORO, ORO_O, CREMA = (243, 215, 140), (217, 173, 82), (156, 111, 31), (244, 234, 214)

def fuente(n, t, peso=None):
    f = ImageFont.truetype(str(FONTS / n), t)
    if peso:
        try: f.set_variation_by_axes([peso])
        except Exception: pass
    return f

def capa(txt, f, oro=False, esp=0, col=CREMA):
    w = int(sum(f.getlength(c) for c in txt) + esp * (len(txt) - 1)) + 60; a, d = f.getmetrics()
    m = Image.new("L", (w, a + d + 60), 0); dr = ImageDraw.Draw(m); x = 30
    for c in txt: dr.text((x, 30), c, font=f, fill=255); x += f.getlength(c) + esp
    if oro:
        t = np.linspace(0, 1, m.size[1])[:, None]; c1, c2, c3 = map(np.array, (ORO_C, ORO, ORO_O))
        col_a = np.where(t < .5, c1 + (c2 - c1) * t / .5, c2 + (c3 - c2) * (t - .5) / .5)
        rgb = np.broadcast_to(col_a[:, None, :], (m.size[1], w, 3)).astype(np.uint8)
    else:
        rgb = np.full((m.size[1], w, 3), col, np.uint8)
    img = Image.fromarray(np.dstack([rgb, np.array(m)]), "RGBA")
    som = Image.new("RGBA", img.size, (0, 0, 0, 0))
    som.putalpha(m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(min(255, v * 1.6))))
    som.alpha_composite(img)
    out = np.zeros((som.size[1], W, 4), np.uint8); x0 = (W - w) // 2
    out[:, max(0, x0):x0 + w] = np.array(som)[:, max(0, -x0):max(0, -x0) + min(w, W)]
    return out

def pegar(fr, a, y, al, esc=1.0):
    if al <= 0.003: return
    if esc != 1.0:
        h0, w0 = a.shape[:2]; a2 = cv2.resize(a, (int(w0 * esc), int(h0 * esc)), interpolation=cv2.INTER_LINEAR)
        x0 = (a2.shape[1] - W) // 2; a = a2[:, x0:x0 + W] if x0 >= 0 else np.pad(a2, ((0, 0), (-x0, W - a2.shape[1] + x0), (0, 0)))
        y -= (a.shape[0] - h0) // 2
    y0, y1 = max(0, y), min(H, y + a.shape[0]); s = a[y0 - y:y1 - y]
    k = s[..., 3:4].astype(np.float32) / 255 * al
    fr[y0:y1] = (fr[y0:y1] * (1 - k) + s[..., :3][..., ::-1] * k).astype(np.uint8)

ease = lambda x: (lambda x: x * x * (3 - 2 * x))(min(max(x, 0.0), 1.0))
ven = lambda t, a, b, di=.2, do=.2: ease((t - a) / di) * (1 - ease((t - (b - do)) / do))
fC, fS, fO = fuente("Cinzel.ttf", 64, 600), fuente("Outfit.ttf", 60, 600), fuente("Outfit.ttf", 40, 600)
fN, fNum = fuente("Cinzel.ttf", 58, 500), fuente("Cinzel.ttf", 190, 700)
GANCHO = [capa("¿QUÉ NIVEL DE BARTENDER", fS, esp=3), capa("TIENE TU EVENTO?", fS, esp=3, col=ORO_C)]
NIV = [(capa("NIVEL", fN, oro=True, esp=14), capa(p[9], fNum, oro=True), capa(p[10], fO, esp=10)) for p in P]
FIN = [capa("¿Cuál quieres", fC), capa("en tu evento?", fC, oro=True), capa("@exotico_mixology", fO, esp=2)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.5 * np.clip((((xx - W / 2) / (W * .62)) ** 2 + ((yy - H * .5) / (H * .6)) ** 2) - .35, 0, 1))[..., None]
TOP = (1 - 0.45 * np.clip(1 - yy / 520, 0, 1))[..., None]; BAJO = (1 - 0.5 * np.clip((yy - 1050) / 600, 0, 1))[..., None]
T_FIN = P[-1][0] + 1.5

class L:
    def __init__(s, p): s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); s.u = np.zeros((H, W, 3), np.uint8)
    def leer(s):
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.u = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        return s.u.copy()
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", str(MUS), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k", "-c:v", "libx264", "-preset", "slow",
                        "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", f"{TOTAL:.3f}", str(SAL)], stdin=subprocess.PIPE)
lec = None
for f in range(NT):
    i = max(k for k in range(len(P)) if F[k] <= f); j = f - F[i]; p = P[i]
    if j == 0: lec = L(PL / f"p{i:02d}.mp4")
    fr = lec.leer(); n = F[i + 1] - F[i]
    z = (p[4] + (p[5] - p[4]) * j / max(n - 1, 1)) / min(p[4], p[5])
    if p[8] == "golpe" and j < 8: z *= 1 + 0.06 * (1 - j / 8) ** 2
    if z > 1.0001: fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    t = f / FPS; x = fr.astype(np.float32)
    luz = cv2.resize(np.clip(x - 175, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    x += cv2.resize(cv2.GaussianBlur(luz, (0, 0), 3.5), (W, H)) * 0.45
    x *= VIG; x *= TOP; x *= BAJO
    if t >= T_FIN: x *= 1 - 0.35 * ease((t - T_FIN) / 0.4)
    fr = np.clip(x, 0, 255).astype(np.uint8)
    if t < F[2] / FPS:                                   # gancho, desde el primer fotograma
        al = 1 - ease((t - (F[2] / FPS - .25)) / .25)
        pegar(fr, GANCHO[0], 150, al); pegar(fr, GANCHO[1], 240, al)
    t0, t1 = p[0], min(F[i + 1] / FPS, T_FIN if i == len(P) - 1 else 99)
    a = ven(t, t0, t1, .12, .15); e = 1 + 0.25 * (1 - ease((t - t0) / .18))
    nv, nu, et = NIV[i]
    pegar(fr, nv, 1215, a); pegar(fr, nu, 1265, a, e); pegar(fr, et, 1500, a * ease((t - t0 - .1) / .2))
    if t >= T_FIN:
        for k, (c, y) in enumerate(zip(FIN, (1250, 1335, 1500))):
            pegar(fr, c, y, ease((t - T_FIN - .12 * k) / .3))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); print("LISTO", SAL)
