#!/usr/bin/env python3
"""Monta la presentación comercial: planos al pulso de la música, acercamientos lentos, viñeta, grano,
subtítulos por palabra y rótulos de marca en negro y dorado (nombre, años de experiencia, trayectoria,
sello, pilares, servicios, con quién colabora y cierre con contacto).

Uso: python montar.py <planos> <fuentes> <sello.png> <mezcla.wav> <salida.mp4> [t_ini t_fin]
Con t_ini/t_fin renderiza solo ese tramo y sin audio (para revisar).
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
PL, FONTS, SELLO, MEZCLA, SALIDA = [Path(a) for a in sys.argv[1:6]]
rango = [float(sys.argv[6]), float(sys.argv[7])] if len(sys.argv) > 7 else None
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, TOTAL = cfg["fps"], cfg["voz_offset"], cfg["total"]
P = cfg["planos"]
W, H = 1080, 1920
NT = round(TOTAL * FPS)
ORO, ORO_C, ORO_O, CREMA = (217, 173, 82), (243, 215, 140), (156, 111, 31), (244, 234, 214)
F = [round(p[0] * FPS) for p in P] + [NT]
FOTO = lambda i: P[i][1] in cfg["fotos"]
CIERRE = P[-1][0]

# ---------- tipografía ----------
def fuente(nombre, tam, peso):
    f = ImageFont.truetype(str(FONTS / nombre), tam)
    try:
        f.set_variation_by_axes([peso])
    except Exception:
        pass
    return f

def ancho(txt, f, esp=0):
    return sum(f.getlength(c) for c in txt) + esp * max(len(txt) - 1, 0) if esp else f.getlength(txt)

def texto(img, xy, txt, f, color, esp=0):
    d = ImageDraw.Draw(img); x, y = xy
    if not esp:
        d.text((x, y), txt, font=f, fill=color); return
    for c in txt:
        d.text((x, y), c, font=f, fill=color); x += f.getlength(c) + esp

def degradado_oro(mask):
    h = mask.size[1]
    t = np.linspace(0, 1, h)[:, None]
    c1, c2, c3 = np.array(ORO_C), np.array(ORO), np.array(ORO_O)
    col = np.where(t < 0.5, c1 + (c2 - c1) * (t / 0.5), c2 + (c3 - c2) * ((t - 0.5) / 0.5))
    rgb = np.broadcast_to(col[:, None, :], (h, mask.size[0], 3)).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, np.array(mask)]), "RGBA")

def capa_oro(txt, f, esp=0):
    w = int(ancho(txt, f, esp)) + 20; asc, desc = f.getmetrics()
    m = Image.new("L", (w, asc + desc + 20), 0); texto(m, (10, 10), txt, f, 255, esp)
    return degradado_oro(m)

def capa_txt(txt, f, col, esp=0):
    w = int(ancho(txt, f, esp)) + 20; asc, desc = f.getmetrics()
    img = Image.new("RGBA", (w, asc + desc + 20), (0, 0, 0, 0)); texto(img, (10, 10), txt, f, col + (255,), esp)
    return img

def con_sombra(img, r=10, k=1.5):
    al = img.split()[3]
    som = Image.new("RGBA", img.size, (0, 0, 0, 0))
    som.putalpha(al.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * k))))
    som.alpha_composite(img)
    return som

def fila(capa, x=None):
    a = Image.new("RGBA", (W, capa.size[1]), (0, 0, 0, 0))
    a.alpha_composite(capa, ((W - capa.size[0]) // 2 if x is None else x, 0))
    return np.array(a)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

XS = np.arange(W, dtype=np.float32)
def pegar(fr, a, y, alfa, dy=0, barrido=1.0):
    """barrido < 1: el rótulo se descubre de izquierda a derecha con borde suave."""
    if alfa <= 0.003 or barrido <= 0.0: return
    y = int(y + dy); h = a.shape[0]
    y0, y1 = max(0, y), min(H, y + h)
    if y1 <= y0: return
    sub = a[y0 - y:y1 - y]
    al = sub[..., 3:4].astype(np.float32) / 255 * alfa
    if barrido < 1.0:
        al = al * np.clip((barrido * (W + 260) - XS) / 260, 0, 1)[None, :, None]
    roi = fr[y0:y1, :sub.shape[1]]
    roi[:] = (roi * (1 - al) + sub[..., :3][..., ::-1] * al).astype(np.uint8)

def entra(t, t0, d=0.45):
    return ease((t - t0) / d)

def ventana(t, a, b, din=0.35, dout=0.35):
    return ease((t - a) / din) * (1 - ease((t - (b - dout)) / dout))

# ---------- subtítulos ----------
pal = []
for s in json.loads((HERE / "transcripcion.json").read_text()):
    for w in s["words"]:
        pal.append({"w": w["w"].strip(), "s": w["s"] + OFF, "e": w["e"] + OFF})
FIX = {"cocteles": "cócteles", "Mixology,": "Mixology,", "showtending,": "showtending,"}
for k, w in enumerate(pal):
    w["w"] = FIX.get(w["w"], w["w"])
    if w["w"] == "y" and k > 0 and pal[k - 1]["w"] == "Bar":
        w["w"] = "&"
# tramos en los que un rótulo ya dice la frase: sin subtítulo
OCULTO = [(6.3, 10.3), (11.5, 14.45), (24.3, 26.62), (29.4, 33.1), (37.6, 44.9), (46.5, 51.15), (65.3, 99)]
oculto = lambda t: any(a <= t < b for a, b in OCULTO)
ORO_PAL = {"diferente", "experiencia", "creatividad,", "espectáculo", "experiencias", "detalle.", "extraordinario.",
           "recuerden.", "especial", "trabajo"}
DEBIL = {"de", "la", "el", "los", "las", "y", "que", "para", "con", "en", "a", "al", "del", "un", "una", "sus", "su",
         "se", "lo", "no", "más", "por", "es", "me", "mi", "tu", "o", "sino", "tus"}
MAXC = 28

def grupos(ws):
    out, act = [], []
    for i, w in enumerate(ws):
        nxt = ws[i + 1] if i + 1 < len(ws) else None
        act.append(w)
        largo = len(" ".join(x["w"] for x in act))
        corta = (w["w"][-1] in ".?!,;" or nxt is None or (nxt and nxt["s"] - w["e"] > 0.4)
                 or (nxt and largo + 1 + len(nxt["w"]) > MAXC and w["w"].lower() not in DEBIL))
        if corta and (len(act) >= 2 or w["w"][-1] in ".?!" or nxt is None or nxt["s"] - w["e"] > 0.4):
            out.append(act); act = []
    if act: out.append(act)
    return out

visibles = [w for w in pal if not oculto(w["s"])]
SUBS = []
# grupos dentro de tramos continuos de palabras visibles
tramo = []
for w in visibles:
    if tramo and (w["s"] - tramo[-1]["e"] > 1.2):
        SUBS += grupos(tramo); tramo = []
    tramo.append(w)
SUBS += grupos(tramo)
SUBS = [[g[0]["s"], g[-1]["e"] + 0.25, g] for g in SUBS]
for k in range(len(SUBS) - 1):
    SUBS[k][1] = min(SUBS[k][1], SUBS[k + 1][0] - 0.02)
for s in SUBS:
    for a, b in OCULTO:
        if s[0] < a < s[1]: s[1] = a

f_sub = fuente("Outfit.ttf", 52, 500)
def limpio(p): return p.lower()
cache_sub = {}
def capa_sub(g):
    key = id(g)
    if key in cache_sub: return cache_sub[key]
    palabras = [w["w"] for w in g]
    esp = f_sub.getlength(" ")
    tot = sum(f_sub.getlength(p) for p in palabras) + esp * (len(palabras) - 1)
    img = Image.new("RGBA", (W, 110), (0, 0, 0, 0))
    x = (W - tot) / 2
    for p in palabras:
        col = ORO if limpio(p) in ORO_PAL else CREMA
        ImageDraw.Draw(img).text((x, 20), p, font=f_sub, fill=col + (255,))
        x += f_sub.getlength(p) + esp
    a = np.array(con_sombra(img, r=8, k=1.1))
    cache_sub[key] = a
    return a

# ---------- rótulos ----------
CIN = lambda tam, peso=600: fuente("Cinzel.ttf", tam, peso)
OUT = lambda tam, peso=500: fuente("Outfit.ttf", tam, peso)
NOMBRE = fila(con_sombra(capa_oro("RAMIL NÚÑEZ", CIN(84), 6)), 78)
ROL = fila(con_sombra(capa_txt("BARTENDER · MIXÓLOGO", OUT(38), CREMA, 5)), 84)
CINCO = fila(con_sombra(capa_oro("5", CIN(230, 500)), r=14))
ANOS = fila(con_sombra(capa_txt("AÑOS DE EXPERIENCIA", CIN(44), CREMA, 6)))
TRAY = [(17.40, fila(con_sombra(capa_txt("HOTELES", CIN(50), CREMA, 10)))),
        (18.20, fila(con_sombra(capa_txt("BARRAS", CIN(50), CREMA, 10)))),
        (18.62, fila(con_sombra(capa_oro("EVENTOS PRIVADOS", CIN(50), 10))))]
sello = Image.open(SELLO).convert("RGBA")
SELLO_M = fila(sello.resize((330, 330), Image.LANCZOS))
SELLO_C = fila(sello.resize((300, 300), Image.LANCZOS))
MAR = fila(con_sombra(capa_oro("EXÓTICO", CIN(100, 500), 14)))
MAR2 = fila(con_sombra(capa_txt("BAR & MIXOLOGY", CIN(36, 500), CREMA, 12)))
PILARES = [(29.95, "CREATIVIDAD"), (30.80, "TÉCNICA"), (31.52, "PRESENTACIÓN"), (32.12, "ESPECTÁCULO")]
PIL = [(t, fila(con_sombra(capa_oro(w, CIN(80), 8), r=12, k=1.8))) for t, w in PILARES]
PIL_FIN = 33.35

def lista(items, cab):
    f = CIN(46)
    return (fila(con_sombra(capa_txt(cab, OUT(30, 400), ORO, 9))),
            [(t, fila(con_sombra(capa_txt(w, f, CREMA, 4))), fila(con_sombra(capa_oro(w, f, 4)))) for t, w in items])
SERV = lista([(37.72, "COCTELERÍA CLÁSICA"), (39.08, "CÓCTELES DE AUTOR"), (40.08, "SHOWTENDING"),
              (40.78, "MIXOLOGÍA MOLECULAR"), (42.08, "BARRAS PERSONALIZADAS")], "SERVICIOS")
SERV_T = (37.55, 44.85)
COLAB = lista([(46.60, "HOTELES"), (47.48, "RESTAURANTES"), (48.20, "EMPRESAS"),
               (49.00, "ORGANIZADORES DE EVENTOS"), (50.08, "CLIENTES PARTICULARES")], "COLABORO CON")
COLAB_T = (46.45, 51.15)

C_NOM = fila(con_sombra(capa_oro("RAMIL NÚÑEZ", CIN(88), 8)))
C_ROL = fila(capa_txt("BARTENDER & MIXÓLOGO", OUT(34), CREMA, 6))
C_MAR = fila(capa_oro("EXÓTICO", CIN(70, 500), 12))
C_MAR2 = fila(capa_txt("BAR & MIXOLOGY", CIN(28, 500), CREMA, 10))
C_FRASE = fila(capa_oro("Hagamos algo extraordinario", fuente("CormorantItalic.ttf", 74, 600)))
C_WA = fila(capa_txt("WHATSAPP", CIN(28, 600), ORO, 8))
C_TEL = fila(capa_txt("829-320-9581", OUT(66, 500), CREMA, 2))
C_IG = fila(capa_txt("@exotico_mixology", OUT(34, 300), (210, 200, 180)))
C_ZONA = fila(capa_txt("PUNTA CANA · BÁVARO · TODA RD", OUT(26, 400), (190, 175, 145), 5))

def rotulos(fr, t):
    # nombre
    if 6.8 <= t < 10.3:
        a = ventana(t, 7.05, 10.2, 0.5, 0.45)
        lin = ease((t - 7.0) / 0.6) * (1 - ease((t - 9.75) / 0.45))
        if lin > 0:
            cv2.line(fr, (90, 1392), (90 + int(140 * lin), 1392), ORO[::-1], 3, cv2.LINE_AA)
        pegar(fr, NOMBRE, 1402, a, barrido=entra(t, 7.05, 0.8))
        pegar(fr, ROL, 1512, ventana(t, 8.6, 10.2, 0.5, 0.45), barrido=entra(t, 8.6, 0.8))
    # 5 años
    if 11.4 <= t < 14.5:
        a = ventana(t, 11.55, 14.4, 0.4, 0.4)
        pegar(fr, CINCO, 1150, a, dy=(1 - entra(t, 11.55, 0.5)) * 20)
        pegar(fr, ANOS, 1470, ventana(t, 12.05, 14.4, 0.45, 0.4), barrido=entra(t, 12.05, 0.8))
    # trayectoria
    if 17.3 <= t < 21.0:
        sal = 1 - ease((t - 20.55) / 0.4)
        for k, (t0, cap) in enumerate(TRAY):
            pegar(fr, cap, 250 + k * 78, entra(t, t0, 0.35) * sal, barrido=entra(t, t0, 0.6))
        lin = entra(t, 18.9, 0.6) * sal
        if lin > 0:
            hw = int(110 * lin); cv2.line(fr, (W // 2 - hw, 500), (W // 2 + hw, 500), ORO[::-1], 2, cv2.LINE_AA)
    # sello de marca
    if 24.4 <= t < 26.9:
        a = ventana(t, 24.55, 26.8, 0.6, 0.5)
        pegar(fr, SELLO_M, 560, a, dy=(1 - entra(t, 24.55, 0.8)) * 10)
        pegar(fr, MAR, 935, ventana(t, 24.95, 26.8, 0.5, 0.5), barrido=entra(t, 24.95, 0.9))
        pegar(fr, MAR2, 1065, ventana(t, 25.45, 26.8, 0.5, 0.5), barrido=entra(t, 25.45, 0.8))
    # pilares
    if 29.9 <= t < PIL_FIN + 0.1:
        for k, (t0, cap) in enumerate(PIL):
            t1 = PIL[k + 1][0] if k + 1 < len(PIL) else PIL_FIN
            if t0 <= t < t1:
                a = ventana(t, t0, t1, 0.12, 0.10)
                pegar(fr, cap, 1360, a, dy=(1 - entra(t, t0, 0.2)) * 12)
    # listas
    for (cab, items), (a0, a1) in ((SERV, SERV_T), (COLAB, COLAB_T)):
        if a0 <= t < a1 + 0.05:
            sal = 1 - ease((t - (a1 - 0.4)) / 0.4)
            pegar(fr, cab, 1150, entra(t, a0, 0.35) * sal)
            act = max([k for k, it in enumerate(items) if it[0] <= t], default=-1)
            for k, (t0, crema, oro) in enumerate(items):
                e = entra(t, t0, 0.3) * sal
                pegar(fr, oro if k == act else crema, 1215 + k * 74, e, barrido=entra(t, t0, 0.45))
    # cierre
    if t >= CIERRE + 0.1:
        e = lambda t0, d=0.55: entra(t, t0, d)
        pegar(fr, SELLO_C, 250, e(65.55, 0.8), dy=(1 - e(65.55, 0.8)) * 10)
        pegar(fr, C_NOM, 600, e(65.65), barrido=e(65.65, 0.9))
        pegar(fr, C_ROL, 720, e(66.30))
        lin = e(66.9, 0.8)
        if lin > 0:
            hw = int(130 * lin); cv2.line(fr, (W // 2 - hw, 800), (W // 2 + hw, 800), ORO[::-1], 2, cv2.LINE_AA)
        pegar(fr, C_MAR, 830, e(67.15), barrido=e(67.15, 0.8))
        pegar(fr, C_MAR2, 925, e(67.70))
        pegar(fr, C_FRASE, 1120, e(69.40, 0.6), barrido=e(69.40, 1.0))
        pegar(fr, C_WA, 1300, e(68.94, 0.6))
        pegar(fr, C_TEL, 1345, e(68.98, 0.6), dy=(1 - e(68.98, 0.6)) * 10)
        pegar(fr, C_IG, 1455, 0.9 * e(70.0, 0.7))
        pegar(fr, C_ZONA, 1530, 0.9 * e(70.4, 0.7))
        m = e(65.6, 1.2)
        if m > 0:
            ov = fr.copy(); cv2.rectangle(ov, (36, 36), (W - 37, H - 37), ORO[::-1], 2, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.55 * m, fr, 1 - 0.55 * m, 0, dst=fr)

# ---------- imagen ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.60)) ** 2)
VIG = np.clip(1 - 0.55 * np.clip(r - 0.36, 0, None) ** 1.5, 0.38, 1)[..., None].astype(np.float32)
VELO = (1 - (np.clip((yy - 1150) / 560, 0, 1) ** 1.3 * 0.55)[..., None]).astype(np.float32)
TOPV = (1 - (np.clip((330 - yy) / 330, 0, 1) ** 1.6 * 0.40)[..., None]).astype(np.float32)
BANDA = (1 - 0.55 * np.exp(-((yy - 1390) / 300) ** 2))[..., None].astype(np.float32)   # bajo las listas
ARRIBA = (1 - 0.50 * np.exp(-((yy - 370) / 230) ** 2))[..., None].astype(np.float32)   # bajo la trayectoria
rng = np.random.default_rng(5)
GRANO = [rng.normal(0, 1.0, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(8)]

class Lector:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.last = np.zeros((H, W, 3), np.uint8)
    def leer(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        return self.last.copy()
    def cerrar(self):
        self.p.stdout.close(); self.p.kill()

def mover(fr, i, j):
    p = P[i]
    n = F[i + 1] - F[i]
    u = j / max(n - 1, 1); u = ease(u) * 0.35 + u * 0.65
    zb = min(p[4], p[5])
    z = (p[4] + (p[5] - p[4]) * u) / zb
    if abs(z - 1) < 1e-4:
        return fr
    M2 = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
    return cv2.warpAffine(fr, M2, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

K_TR = {"fundido": 12}

f0, f1 = (0, NT) if not rango else (round(rango[0] * FPS), round(rango[1] * FPS))
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if not rango:
    cmd += ["-i", str(MEZCLA), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-profile:v", "high", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-movflags", "+faststart", "-t", f"{(f1 - f0) / FPS:.3f}", str(SALIDA)]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

actual = previo = None; i_act = -1
for f in range(f0, f1):
    i = max(k for k in range(len(P)) if F[k] <= f)
    if i != i_act:
        if previo: previo.cerrar()
        previo = actual if (actual and i == i_act + 1) else None
        if previo is None and actual: actual.cerrar()
        actual = Lector(PL / f"p{i:02d}.mp4"); i_act = i
        salto = f - F[i]
        for _ in range(salto): actual.leer()
        if previo is None and i > 0 and P[i][8] in K_TR and salto < K_TR[P[i][8]]:
            previo = Lector(PL / f"p{i - 1:02d}.mp4")
            for _ in range(F[i] - F[i - 1] + salto): previo.leer()
    j = f - F[i]
    fr = mover(actual.leer(), i, j)
    K = K_TR.get(P[i][8], 0)
    if P[i][8] == "golpe" and j < 8:                 # corte en el golpe de la música: zoom leve que se asienta
        zg = 1 + 0.05 * (1 - j / 8) ** 2
        fr = cv2.warpAffine(fr, np.float32([[zg, 0, W / 2 - zg * W / 2], [0, zg, H / 2 - zg * H / 2]]), (W, H),
                            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if i > 0 and j < K and previo is not None:
        A = mover(previo.leer(), i - 1, F[i] - F[i - 1] + j)
        w = ease((j + 1) / (K + 1)); fr = cv2.addWeighted(A, 1 - w, fr, w, 0)
    t = f / FPS
    x = fr.astype(np.float32)
    luz = cv2.resize(np.clip(x - 175, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    x += cv2.resize(cv2.GaussianBlur(luz, (0, 0), 3.5), (W, H), interpolation=cv2.INTER_LINEAR) * 0.45   # resplandor
    x *= VIG
    if 24.38 <= t < 26.95:                           # fondo del sello: la barra en penumbra
        k = ventana(t, 24.38, 26.95, 0.5, 0.4)
        peq = cv2.GaussianBlur(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3)
        x = x * (1 - 0.6 * k) + cv2.resize(peq, (W, H), interpolation=cv2.INTER_LINEAR) * 0.6 * k
        x *= (1 - 0.62 * k)
    if t >= CIERRE:                                  # fondo del cierre: la toma desenfocada y oscurecida
        k = ease((t - CIERRE) / 1.1)
        peq = cv2.GaussianBlur(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7)
        x = x * (1 - k) + cv2.resize(peq, (W, H), interpolation=cv2.INTER_LINEAR) * k
        x *= (1 - 0.74 * k)
    x *= VELO; x *= TOPV
    bl = max(ventana(t, *SERV_T, 0.4, 0.4), ventana(t, *COLAB_T, 0.4, 0.4), ventana(t, 11.4, 14.5, 0.4, 0.4),
             ventana(t, 29.85, PIL_FIN + 0.1, 0.2, 0.2))
    if bl > 0: x *= 1 - (1 - BANDA) * bl
    ar = ventana(t, 17.3, 21.0, 0.3, 0.4)
    if ar > 0: x *= 1 - (1 - ARRIBA) * ar
    g = cv2.resize(GRANO[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x += g * 3.0
    if t < 0.6:
        x *= ease(t / 0.6)
    fr = np.clip(x, 0, 255).astype(np.uint8)
    rotulos(fr, t)
    for s, e, gsub in SUBS:
        if s <= t < e:
            a = ease((t - s) / 0.12) * (1 - ease((t - (e - 0.1)) / 0.1))
            pegar(fr, capa_sub(gsub), 1430, a, dy=(1 - ease((t - s) / 0.15)) * 10)
    if t > TOTAL - 1.0:
        fr = (fr * max(0.0, (TOTAL - t) / 1.0)).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
    if f % 300 == 0:
        print("fotograma", f, "de", f1, flush=True)
enc.stdin.close(); enc.wait()
print("LISTO", SALIDA)
