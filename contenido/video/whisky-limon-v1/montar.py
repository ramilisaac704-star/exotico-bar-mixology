#!/usr/bin/env python3
"""Reel ilustrado «¿Whisky con limón?»: grabados de tinta dorada que se dibujan solos al ritmo de la voz,
rueda de sabores, receta del Whisky Sour, foto real de Isaac y cierre de marca.

Uso:
  python montar.py <prep> <fuentes> <sello.png> <mezcla.wav> <salida.mp4>            video completo
  python montar.py <prep> <fuentes> <sello.png> <mezcla.wav> <salida.mp4> t0 t1      tramo sin audio
  python montar.py <prep> <fuentes> <sello.png> - <carpeta> fotos t1 t2 ...          fotogramas sueltos (PNG)
  python montar.py <prep> <fuentes> <sello.png> - <portada.jpg> portada               portada del Reel
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
PREP, FONTS, SELLO = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
MEZCLA, SALIDA = sys.argv[4], Path(sys.argv[5])
MODO_FOTOS = len(sys.argv) > 6 and sys.argv[6] == "fotos"
MODO_PORTADA = len(sys.argv) > 6 and sys.argv[6] == "portada"
FOTOS = [float(x) for x in sys.argv[7:]] if MODO_FOTOS else []
rango = [float(sys.argv[6]), float(sys.argv[7])] if (len(sys.argv) > 7 and not MODO_FOTOS) else None

FPS, W, H = 30, 1080, 1920
TOTAL = 97.0          # la voz termina en 94,9 s; la música se despide después
FIN = 89.55           # empieza el cierre de marca («Exótico Bar & Mixology» en 89,68)
NT = round(TOTAL * FPS)
NEGRO = np.array([10, 8, 6], np.float32)
ORO, ORO_C, ORO_O, CREMA = (217, 173, 82), (243, 215, 140), (156, 111, 31), (244, 234, 214)
TINTA = np.array([255, 238, 196], np.float32)        # brillo de la punta de la pluma

def clamp(x, a=0.0, b=1.0):
    return min(max(x, a), b)

def ease(x):
    x = clamp(x); return x * x * (3 - 2 * x)

def suave(x):
    """smoothstep vectorial."""
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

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
    w = int(ancho(txt, f, esp)) + 24; asc, desc = f.getmetrics()
    m = Image.new("L", (w, asc + desc + 24), 0); texto(m, (12, 12), txt, f, 255, esp)
    return degradado_oro(m)

def capa_txt(txt, f, col, esp=0):
    w = int(ancho(txt, f, esp)) + 24; asc, desc = f.getmetrics()
    img = Image.new("RGBA", (w, asc + desc + 24), (0, 0, 0, 0)); texto(img, (12, 12), txt, f, col + (255,), esp)
    return img

def con_sombra(img, r=10, k=1.5):
    """Halo negro difuso detrás del texto: se lee aunque pase sobre el grabado."""
    al = img.split()[3]
    pad = r * 3
    base = Image.new("RGBA", (img.size[0] + 2 * pad, img.size[1] + 2 * pad), (0, 0, 0, 0))
    som = Image.new("L", base.size, 0); som.paste(al, (pad, pad))
    som = som.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(min(255, v * k)))
    base.putalpha(som)
    base.alpha_composite(img, (pad, pad))
    return base

def arr(img):
    return np.array(img).astype(np.float32)

def pegar(cv, a, x, y, alfa):
    """Pega un RGBA (float) con su esquina superior izquierda en (x, y)."""
    if alfa <= 0.003: return
    x, y = int(round(x)), int(round(y)); h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = sub[..., 3:4] / 255 * alfa
    roi = cv[y0:y1, x0:x1]
    roi *= (1 - al); roi += sub[..., :3] * al

def pegar_c(cv, a, cx, y, alfa, dy=0.0):
    pegar(cv, a, cx - a.shape[1] / 2, y + dy, alfa)

def aparece(t, t0, t1=None, ent=0.45, sal=0.4):
    """Opacidad de un texto que entra en t0 y sale en t1."""
    a = ease((t - t0) / ent)
    if t1 is not None: a *= 1 - ease((t - t1) / sal)
    return a

# ---------- ilustraciones ----------
def cargar(nombre, zoom=1.0):
    z = np.load(PREP / f"{nombre}.npz")
    col, al, orden = (z[k].astype(np.float32) for k in ("col", "alfa", "orden"))
    if zoom != 1.0:
        h, w = al.shape; ch, cw = int(h / zoom), int(w / zoom); y0, x0 = (h - ch) // 2, (w - cw) // 2
        col, al, orden = col[y0:y0 + ch, x0:x0 + cw], al[y0:y0 + ch, x0:x0 + cw], orden[y0:y0 + ch, x0:x0 + cw]
    return col, al, orden

class Ilus:
    def __new__(cls, nombre, *a, **k):
        if not (PREP / f"{nombre}.npz").exists():
            print("FALTA", nombre, file=sys.stderr); return Nada()
        return super().__new__(cls)
    """Una ilustración que se dibuja (t_in, d_in), vive, y se borra (t_out, d_out).
    claves: [(t, cx, cy, lado), ...] para moverla; brillo/desen: funciones de t; disco: recorte circular."""
    def __init__(s, nombre, caja, t_in, d_in=1.0, t_out=None, d_out=0.5, claves=None, deriva=0.035,
                 disco=False, zoom=1.0, brillo=None, desen=None, destellos=(), caida=None):
        s.col, s.al, s.orden = cargar(nombre, zoom)
        s.asp = s.al.shape[0] / s.al.shape[1]
        s.claves = [(t_in, *caja)] + (claves or [])
        s.t_in, s.d_in, s.t_out, s.d_out = t_in, d_in, t_out, d_out
        s.t_fin = (t_out + d_out) if t_out is not None else TOTAL
        s.deriva, s.disco, s.brillo, s.desen, s.destellos, s.caida = deriva, disco, brillo, desen, destellos, caida

    def caja(s, t):
        c = s.claves
        if t <= c[0][0] or len(c) == 1: return c[0][1:]
        for (ta, *A), (tb, *B) in zip(c, c[1:]):
            if t < tb:
                u = (t - ta) / (tb - ta)
                u = u * u if (s.caida and abs(ta - s.caida) < 1e-6) else ease(u)    # caída: acelera como un objeto real
                return [a + (b - a) * u for a, b in zip(A, B)]
        return c[-1][1:]

    def pintar(s, cv, t):
        if t < s.t_in or t > s.t_fin: return
        cx, cy, lado = s.caja(t)
        lado *= 1 + s.deriva * clamp((t - s.t_in) / max(s.t_fin - s.t_in, 1e-3))
        w = max(8, int(round(lado))); h = max(8, int(round(lado * s.asp)))
        interp = cv2.INTER_AREA if w < s.al.shape[1] else cv2.INTER_LINEAR
        col = cv2.resize(s.col, (w, h), interpolation=interp)
        al = cv2.resize(s.al, (w, h), interpolation=interp)
        u = clamp((t - s.t_in) / s.d_in)
        v = clamp((t - s.t_out) / s.d_out) if s.t_out is not None else 0.0
        a, brillo_tinta = al, None
        if u < 1 or v > 0:
            o = cv2.resize(s.orden, (w, h), interpolation=interp)
            if u < 1:
                p = -0.1 + 1.22 * (1 - (1 - u) ** 1.7)
                d = p - o
                a = al * suave(d / 0.07)
                brillo_tinta = al * np.exp(-((d - 0.02) / 0.035) ** 2)
            if v > 0:
                q = -0.1 + 1.22 * ease(v)
                a = a * (1 - suave((q - o) / 0.08))
        if s.disco:
            yy, xx = np.ogrid[0:h, 0:w]
            r = np.sqrt((xx - w / 2 + 0.5) ** 2 + (yy - h / 2 + 0.5) ** 2) / (w / 2)
            a = a * suave((1 - r) / 0.08)
        f = s.brillo(t) if s.brillo else 1.0
        if s.desen:
            sg = s.desen(t)
            if sg > 0.2:
                col = cv2.GaussianBlur(col, (0, 0), sg); a = cv2.GaussianBlur(a, (0, 0), sg)
        if s.destellos:
            k = 0.0
            for td in s.destellos:
                if td - 0.1 < t < td + 1.3: k = max(k, (t - td) / 1.2)
            if 0 < k < 1:     # banda de luz que cruza el grabado en diagonal
                xx = np.linspace(0, 1, w, dtype=np.float32)[None, :]; yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
                band = np.exp(-(((xx * 0.75 + yy * 0.6) / 1.35 - (k * 1.5 - 0.25)) / 0.07) ** 2)
                f = f * (1 + 0.85 * band[..., None])
        x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        if X1 <= X0 or Y1 <= Y0: return
        sl = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
        a3 = a[sl][..., None]
        roi = cv[Y0:Y1, X0:X1]
        c = col[sl]
        if isinstance(f, np.ndarray): c = c * f[sl]
        elif f != 1.0: c = c * f
        roi *= (1 - a3); roi += np.minimum(c, 255) * a3
        if brillo_tinta is not None:
            roi += TINTA * (brillo_tinta[sl][..., None] * 0.9)

class Foto:
    """Foto real que aparece por fundido encima del grabado de la misma foto."""
    def __init__(s, ruta, ilus, t0, d=1.2):
        img = cv2.imread(str(ruta), cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32)
        s.img, s.ilus, s.t0, s.d = img, ilus, t0, d
    def pintar(s, cv, t):
        a = ease((t - s.t0) / s.d)
        if s.ilus.t_out is not None: a *= 1 - ease((t - s.ilus.t_out) / s.ilus.d_out)
        if a <= 0 or t > s.ilus.t_fin: return
        cx, cy, lado = s.ilus.caja(t)
        lado *= 1 + s.ilus.deriva * clamp((t - s.ilus.t_in) / max(s.ilus.t_fin - s.ilus.t_in, 1e-3))
        w = int(round(lado)); h = int(round(lado * s.ilus.asp))
        im = cv2.resize(s.img, (w, h), interpolation=cv2.INTER_AREA)
        x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
        roi = cv[max(0, y0):y0 + h, max(0, x0):x0 + w]
        sub = im[max(0, -y0):max(0, -y0) + roi.shape[0], max(0, -x0):max(0, -x0) + roi.shape[1]]
        roi *= (1 - a); roi += sub * a

# ---------- trazos vectoriales (anillos, señal de prohibido, tachado, cruces, marcos) ----------
class Trazos:
    def __init__(s):
        s.capa = np.zeros((H, W), np.uint8)
        s.usado = False
    def limpiar(s):
        if s.usado: s.capa[:] = 0
        s.usado = False
    def arco(s, c, r, a0, prog, grosor, alfa=1.0):
        if prog <= 0 or alfa <= 0: return
        s.usado = True
        cv2.ellipse(s.capa, (int(c[0] * 4), int(c[1] * 4)), (int(r * 4), int(r * 4)), 0, a0, a0 + 360 * clamp(prog),
                    int(255 * clamp(alfa)), grosor, cv2.LINE_AA, 2)
    def linea(s, p0, p1, prog, grosor, alfa=1.0):
        if prog <= 0 or alfa <= 0: return
        s.usado = True
        q = (p0[0] + (p1[0] - p0[0]) * clamp(prog), p0[1] + (p1[1] - p0[1]) * clamp(prog))
        cv2.line(s.capa, (int(p0[0] * 4), int(p0[1] * 4)), (int(q[0] * 4), int(q[1] * 4)), int(255 * clamp(alfa)), grosor,
                 cv2.LINE_AA, 2)
    def rect(s, x0, y0, x1, y1, prog, grosor, alfa=1.0):
        """Rectángulo que se traza desde dos esquinas opuestas a la vez."""
        if prog <= 0: return
        p = clamp(prog)
        s.linea((x0, y0), (x1, y0), p, grosor, alfa); s.linea((x0, y0), (x0, y1), p, grosor, alfa)
        s.linea((x1, y1), (x0, y1), p, grosor, alfa); s.linea((x1, y1), (x1, y0), p, grosor, alfa)
    def componer(s, cv, brillo=0.55):
        if not s.usado: return
        m = s.capa.astype(np.float32)[..., None] / 255
        cv *= (1 - m); cv += np.array(ORO, np.float32) * m
        pq = cv2.resize(s.capa, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        g = cv2.GaussianBlur(pq, (0, 0), 3.0)
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        cv += np.array(ORO_C, np.float32) * g * brillo

TR = Trazos()

# ---------- polvo dorado y aromas ----------
rng = np.random.default_rng(7)
NP = 70
POLVO = dict(x=rng.uniform(0, W, NP), y=rng.uniform(0, H, NP), vy=rng.uniform(6, 22, NP), amp=rng.uniform(4, 18, NP),
             fr=rng.uniform(0.08, 0.25, NP), ph=rng.uniform(0, 6.28, NP), r=rng.uniform(1.0, 2.6, NP),
             a=rng.uniform(0.10, 0.42, NP), tw=rng.uniform(0.5, 1.6, NP))
NA = 110
AROMA = dict(t0=rng.uniform(21.7, 24.2, NA), x=rng.normal(540, 120, NA), vy=rng.uniform(70, 150, NA),
             amp=rng.uniform(8, 30, NA), fr=rng.uniform(0.3, 0.8, NA), r=rng.uniform(1.2, 3.2, NA), a=rng.uniform(0.35, 0.85, NA))

def polvo(cv, t, aromas=False):
    """Motas de polvo dorado que flotan en el fondo; con aromas=True, las chispas que suben de la barrica
    (se pintan encima de la ilustración). Se dibuja a media resolución; coordenadas con 2 bits de fracción."""
    capa = np.zeros((H // 2, W // 2), np.float32)
    if not aromas:
        P = POLVO
        ys = (P["y"] - P["vy"] * t) % H
        xs = P["x"] + P["amp"] * np.sin(2 * np.pi * P["fr"] * t + P["ph"])
        al = P["a"] * (0.6 + 0.4 * np.sin(2 * np.pi * P["tw"] * t + P["ph"]))
        for x, y, r, a in zip(xs, ys, P["r"], al):
            cv2.circle(capa, (int(x * 2), int(y * 2)), max(2, int(r * 2)), float(a), -1, cv2.LINE_AA, 2)
    else:
        if not 21.6 < t < 25.2: return
        A = AROMA
        vida = t - A["t0"]
        fade = 1 - ease((t - 24.6) / 0.6)
        for x, vy, amp, fr, r, a, vd in zip(A["x"], A["vy"], A["amp"], A["fr"], A["r"], A["a"], vida):
            if 0 < vd < 2.6:
                y = 650 - vy * vd
                xx = x + amp * math.sin(2 * math.pi * fr * vd + x)
                k = a * math.sin(math.pi * vd / 2.6) * fade
                cv2.circle(capa, (int(xx * 2), int(y * 2)), max(2, int(r * 2.4)), float(k), -1, cv2.LINE_AA, 2)
    capa = cv2.GaussianBlur(capa, (0, 0), 1.1)
    capa = cv2.resize(capa, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    cv += np.array(ORO_C, np.float32) * capa

# ---------- fondo, viñeta y grano ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r0 = np.sqrt(((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H * 0.46) / (H * 0.5)) ** 2)
FONDO = (NEGRO + np.array([22, 15, 6], np.float32) * np.exp(-r0 ** 2 * 1.6)[..., None]).astype(np.float32)
VIG = np.clip(1 - 0.45 * np.clip(r0 - 0.55, 0, None) ** 1.4, 0.5, 1)[..., None].astype(np.float32)
GRANO = [rng.normal(0, 2.4, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(8)]
r_lim = np.sqrt((xx - 540) ** 2 + (yy - 880) ** 2)

# ---------- subtítulos (agrupación por cláusulas, como en los reels anteriores) ----------
pal = json.loads((HERE / "transcripcion.json").read_text())
FIX = {"sumo": "zumo", "cocteles,": "cócteles,", "Exótico": "Exótico", "Mixology.": "Mixology."}
for w in pal:
    w["w"] = FIX.get(w["w"], w["w"])
ORO_PAL = {"limón", "prohibido", "razón", "historia", "cereales", "fermentados", "destilados", "envejecidos", "barricas",
           "madera", "aromas", "sabores", "vainilla", "caramelo", "miel", "frutos", "secos", "especias", "humo",
           "calidad", "años", "acidez", "cítricos", "solo", "agua", "hielo", "enemigos", "sour", "azúcar", "clara",
           "huevo", "enseñanza", "entender", "mixólogo", "funciona"}
DEBIL = {"de", "la", "el", "los", "las", "y", "que", "para", "con", "en", "a", "al", "del", "un", "una", "sus", "su",
         "se", "lo", "no", "más", "por", "es", "me", "te", "mis", "tu", "e", "o", "como", "pero", "porque", "antes",
         "buen", "otra", "muy", "esa", "eso", "cada", "qué", "cómo"}
MAXP, MAXC = 5, 30

def limpia(p):
    return p.lower().strip("¿?¡!.,;:")

def largo(g):
    return len(" ".join(w["w"] for w in g).rstrip(".,;:?!"))

def partir(g):
    if len(g) <= MAXP and largo(g) <= MAXC:
        return [g]
    mejor, coste_min = None, 1e9
    for k in range(1, len(g)):
        a, b = g[:k], g[k:]
        coste = abs(largo(a) - largo(b)) / 10
        if limpia(a[-1]["w"]) in DEBIL: coste += 6
        if limpia(b[0]["w"]) in ("de", "del"): coste += 4
        if limpia(a[-1]["w"]) in ("whisky", "clara", "frutos"): coste += 5       # «Whisky Sour», «clara de huevo», «frutos secos»
        if len(b) == 1 or len(a) == 1: coste += 3
        if b[0]["s"] - a[-1]["e"] > 0.15: coste -= 2
        if coste < coste_min: mejor, coste_min = k, coste
    return partir(g[:mejor]) + partir(g[mejor:])

def grupos(pal):
    clausulas, act = [], []
    for i, w in enumerate(pal):
        act.append(w)
        nxt = pal[i + 1] if i + 1 < len(pal) else None
        fin = w["w"][-1] in ".?!"; coma = w["w"][-1] in ",;:"
        pausa = nxt is not None and nxt["s"] - w["e"] > 0.45 and len(act) >= 3
        if fin or coma or pausa or nxt is None:
            clausulas.append(act); act = []
    out = []
    for c in clausulas:
        out += partir(c)
    k = 0
    while k < len(out):
        g = out[k]; h = out[k + 1] if k + 1 < len(out) else None; prev = out[k - 1] if k > 0 else None
        if len(g) <= 2 and h and g[-1]["w"][-1] not in ".?!" and len(g) + len(h) <= 6 and largo(g + h) <= 32:
            out[k] = g + h; del out[k + 1]
        elif len(g) <= 2 and prev and prev[-1]["w"][-1] not in ".?!" and len(prev) + len(g) <= 6 and largo(prev + g) <= 32:
            out[k - 1] = prev + g; del out[k]
        else:
            k += 1
    return out

SUBS = []
for g in grupos(pal):
    SUBS.append([g[0]["s"], g[-1]["e"] + 0.25, g])
for k in range(len(SUBS) - 1):
    SUBS[k][1] = min(SUBS[k][1], SUBS[k + 1][0] - 0.02)
SUBS = [s for s in SUBS if s[0] < FIN - 0.05]
for s in SUBS:
    s[1] = min(s[1], FIN)

f_sub = fuente("Outfit.ttf", 56, 500)
cache_sub = {}
def capa_sub(g):
    if id(g) in cache_sub: return cache_sub[id(g)]
    palabras = [w["w"] for w in g]
    esp = f_sub.getlength(" ")
    tot = sum(f_sub.getlength(p) for p in palabras) + esp * (len(palabras) - 1)
    img = Image.new("RGBA", (W, 110), (0, 0, 0, 0))
    x = (W - tot) / 2
    for i, p in enumerate(palabras):
        dorado = limpia(p) in ORO_PAL or (limpia(p) == "whisky" and i + 1 < len(palabras) and limpia(palabras[i + 1]) == "sour")
        ImageDraw.Draw(img).text((x, 20), p, font=f_sub, fill=(ORO if dorado else CREMA) + (255,))
        x += f_sub.getlength(p) + esp
    a = arr(con_sombra(img, 8, 1.3))
    cache_sub[id(g)] = a
    return a

# ---------- rótulos ----------
f_num = fuente("Cinzel.ttf", 44, 600)
f_cap = fuente("Cinzel.ttf", 32, 600)
def capitulo(num, nom):
    img = Image.new("RGBA", (900, 110), (0, 0, 0, 0))
    g = capa_oro(num, f_num, 4); img.alpha_composite(g, (0, 0))
    d = ImageDraw.Draw(img)
    d.line([(g.size[0] + 4, 40), (g.size[0] + 66, 40)], fill=ORO + (220,), width=3)
    texto(img, (g.size[0] + 82, 18), nom, f_cap, CREMA + (255,), esp=5)
    return arr(con_sombra(img.crop(img.getbbox()), 9, 1.4))

CAPS = [(10.80, capitulo("01", "EL WHISKY")), (34.58, capitulo("02", "EL LIMÓN")),
        (65.10, capitulo("03", "WHISKY SOUR")), (73.90, capitulo("04", "LA ENSEÑANZA"))]

def etiqueta(txt, tam=30, col=CREMA, esp=6, oro=False):
    f = fuente("Cinzel.ttf", tam, 600)
    return arr(con_sombra(capa_oro(txt, f, esp) if oro else capa_txt(txt, f, col, esp), 8, 1.4))

T_WHISKY = arr(con_sombra(capa_txt("¿Whisky con", fuente("Cormorant.ttf", 104, 600), CREMA), 12, 1.5))
T_LIMON = arr(con_sombra(capa_oro("limón?", fuente("CormorantItalic.ttf", 140, 600)), 12, 1.5))
T_RAZON = etiqueta("HAY UNA RAZÓN", 44, oro=True, esp=8)
T_ENEMIGOS = arr(con_sombra(capa_oro("¿Enemigos?", fuente("CormorantItalic.ttf", 124, 600)), 12, 1.5))
T_CLASICO = etiqueta("CÓCTEL CLÁSICO", 28, esp=8)
T_SOUR = arr(con_sombra(capa_oro("Whisky Sour", fuente("CormorantItalic.ttf", 116, 600)), 12, 1.5))
T_VERDADERA = arr(con_sombra(capa_txt("La verdadera", fuente("Cormorant.ttf", 98, 600), CREMA), 12, 1.5))
T_ENSENANZA = arr(con_sombra(capa_oro("enseñanza", fuente("CormorantItalic.ttf", 136, 600)), 12, 1.5))
T_ISAAC = etiqueta("ISAAC NÚÑEZ  ·  MIXÓLOGO", 26, esp=6)

PASOS = [("I", "CEREALES"), ("II", "FERMENTADOS"), ("III", "DESTILADOS"), ("IV", "ENVEJECIDOS")]
def paso(n, nom):
    f1 = fuente("Cinzel.ttf", 26, 600); f2 = fuente("Cinzel.ttf", 28, 600)
    a = capa_oro(n, f1, 2); b = capa_txt(nom, f2, CREMA, 5)
    img = Image.new("RGBA", (a.size[0] + b.size[0] + 4, max(a.size[1], b.size[1])), (0, 0, 0, 0))
    img.alpha_composite(a, (0, 2)); img.alpha_composite(b, (a.size[0] + 4, 0))
    return arr(con_sombra(img, 8, 1.4))
T_PASOS = [paso(*p) for p in PASOS]

NOTAS = ["VAINILLA", "CARAMELO", "MIEL", "FRUTOS SECOS", "MADERA", "ESPECIAS", "HUMO"]
T_NOTAS = [etiqueta(n, 24, esp=4) for n in NOTAS]
T_FORMAS = [etiqueta(n, 34, esp=8, oro=True) for n in ("SOLO", "CON AGUA", "CON HIELO")]
T_ING = [[etiqueta(l, 22, esp=3) for l in ls] for ls in (["WHISKY"], ["ZUMO DE", "LIMÓN"], ["AZÚCAR"], ["CLARA DE", "HUEVO"])]

# ---------- escenas (tiempos tomados de la transcripción palabra a palabra) ----------
NOTA_T = [27.92, 28.80, 29.74, 30.50, 31.58, 32.38, 33.84]
NOTA_IMG = ["vainilla", "caramelo", "miel", "nueces", "madera", "especias", "humo"]
RUEDA_C, RUEDA_R = (540, 880), 350
ANG = [-90 + k * 360 / 7 for k in range(7)]
POS_NOTA = [(RUEDA_C[0] + RUEDA_R * math.cos(math.radians(a)), RUEDA_C[1] + RUEDA_R * math.sin(math.radians(a))) for a in ANG]

def apagado(k):
    """Las notas se apagan y se desenfocan cuando entra la acidez (44,4 – 50,7 s)."""
    t0 = 45.4 + k * 0.42
    return lambda t: 1 - 0.78 * ease((t - t0) / 1.7)

def desenfoque(k):
    t0 = 45.4 + k * 0.42
    return lambda t: 5.5 * ease((t - t0) / 1.7)

def ola(k):
    """Pulso de luz que recorre la rueda en «complejidad de sabores»."""
    tc = 40.25 + k * 0.16
    base = apagado(k)
    return lambda t: base(t) * (1 + 0.55 * math.exp(-((t - tc) / 0.22) ** 2))

class Nada:
    """Sustituto mientras falta una ilustración (solo para revisar fotogramas durante la generación)."""
    t_out, d_out, t_in, t_fin, deriva, asp = None, 0.5, 0, 0, 0, 1
    def pintar(s, cv, t): pass

class Lista(list):
    def append(s, x): super().append(x)

def montar_escenas():
    E = Lista()
    # 1 · gancho
    E.append(Ilus("vaso_limon", (540, 1010, 880), 0.0, 1.0, 6.0, 0.5, destellos=(3.2,)))
    # 2 · no está prohibido
    E.append(Ilus("limon", (540, 900, 800), 6.25, 1.0, 10.4, 0.5))
    # 3 · historia
    E.append(Ilus("destileria", (540, 890, 960), 10.75, 1.9, 15.7, 0.55))
    # 4 · cómo se hace (rejilla en el sentido de las agujas del reloj)
    celdas = [(290, 640), (790, 640), (790, 1130), (290, 1130)]
    for (img, ti), (x, y) in zip([("cebada", 16.7), ("fermento", 17.3), ("alambique", 18.35), ("barrica", 19.35)], celdas):
        if img == "barrica":
            E.append(Ilus(img, (x, y, 420), ti, 0.8, 24.5, 0.55, deriva=0.0,
                          claves=[(21.45, x, y, 420), (22.35, 540, 900, 820), (24.5, 540, 900, 860)]))
        else:
            E.append(Ilus(img, (x, y, 420), ti, 0.8, 21.25, 0.5, deriva=0.0))
    # 6 · rueda de sabores
    vaso = Ilus("vaso_whisky", (540, 880, 450), 24.9, 1.0, 51.25, 0.6, deriva=0.0,
                brillo=lambda t: 1 - 0.4 * ease((t - 45.0) / 3.0))
    E.append(vaso)
    for k, (img, tn) in enumerate(zip(NOTA_IMG, NOTA_T)):
        x, y = POS_NOTA[k]
        E.append(Ilus(img, (x, y, 214), tn - 0.2, 0.6, 51.1 + k * 0.05, 0.5, deriva=0.0, disco=True, zoom=1.3,
                      brillo=ola(k), desen=desenfoque(k)))
    # el limón cae dentro del vaso («le agregas limón») y crece mientras domina
    E.append(Ilus("limon", (540, 300, 300), 41.95, 0.4, 51.2, 0.55, deriva=0.0, caida=42.45,
                  claves=[(42.45, 540, 300, 300), (43.0, 540, 830, 250), (44.6, 540, 830, 250), (47.5, 540, 840, 330)],
                  brillo=lambda t: 1 + 0.25 * ease((t - 44.6) / 2.5)))
    # 9 · solo, con agua o con hielo
    E.append(Ilus("vaso_solo", (540, 640, 480), 52.2, 1.4, 60.35, 0.5, destellos=(58.2,)))
    E.append(Ilus("agua", (290, 1120, 430), 54.85, 0.9, 60.4, 0.5, destellos=(58.4,)))
    E.append(Ilus("hielo", (790, 1120, 430), 55.85, 0.9, 60.45, 0.5, destellos=(58.6,)))
    # 10 · no son enemigos
    E.append(Ilus("botella", (300, 860, 520), 60.85, 0.9, 64.95, 0.45))
    E.append(Ilus("limon", (785, 880, 470), 61.4, 0.9, 65.0, 0.45))
    # 11 · Whisky Sour
    E.append(Ilus("sour", (540, 655, 600), 65.3, 1.4, 73.6, 0.5, destellos=(67.7,)))
    for (img, ti), x in zip([("botella", 69.2), ("limon", 70.0), ("azucar", 70.95), ("huevo", 72.75)], (165, 415, 665, 915)):
        E.append(Ilus(img, (x, 1262, 196), ti, 0.6, 73.55, 0.5, deriva=0.0, disco=True, zoom=1.15))
    # 12 · la enseñanza
    E.append(Ilus("libro", (540, 880, 760), 76.6, 1.0, 78.85, 0.5))
    E.append(Ilus("ojo", (540, 880, 840), 79.05, 1.3, 82.45, 0.5, destellos=(80.3,)))
    # 13 · Isaac (foto real en oro → a color)
    isaac = Ilus("isaac_boceto", (540, 880, 800), 82.95, 1.6, 89.2, 0.45, deriva=0.05)
    E.append(isaac)
    E.append(Foto(PREP / "isaac_foto.png", isaac, 85.0, 1.4))
    return E

ESC = montar_escenas()

def vectores(t):
    TR.limpiar()
    # marco fino dorado de toda la pieza (firma de la marca)
    TR.rect(36, 36, W - 37, H - 37, ease(t / 1.3), 2, 0.5)
    # 2 · señal de prohibido sobre el limón, que luego se retira («hay una razón»)
    if 7.7 < t < 9.6:
        sal = 1 - ease((t - 8.9) / 0.45)
        TR.arco((540, 900), 330, -135, ease((t - 7.75) / 0.5) * (1 - ease((t - 8.9) / 0.5)), 10, sal)
        d = 330 * 0.7071
        TR.linea((540 - d, 900 - d), (540 + d, 900 + d), ease((t - 8.2) / 0.3) * (1 - ease((t - 8.9) / 0.5)), 10, sal)
    # 6 · anillo de la rueda y aros de cada nota
    if 25.4 < t < 51.9:
        sal = 1 - ease((t - 51.15) / 0.55)
        TR.arco(RUEDA_C, RUEDA_R, -90, ease((t - 25.5) / 1.3), 2, 0.55 * sal * (1 - 0.5 * ease((t - 45.5) / 4)))
        for k, (x, y) in enumerate(POS_NOTA):
            TR.arco((x, y), 109, ANG[k] + 180, ease((t - NOTA_T[k] + 0.2) / 0.6), 2, 0.9 * sal * (1 - 0.6 * ease((t - 45.4 - k * 0.42) / 1.7)))
    # onda dorada cuando el limón cae en el vaso
    if 42.95 < t < 44.2:
        u = (t - 42.95) / 1.2
        TR.arco((540, 860), 40 + 320 * ease(u), 0, 1, 3, 0.9 * (1 - u))
    # 11 · cruces entre ingredientes
    for x, ti in ((290, 70.0), (540, 70.95), (790, 72.75)):
        if ti < t < 74.1:
            a = ease((t - ti) / 0.3) * (1 - ease((t - 73.55) / 0.45))
            TR.linea((x - 14, 1262), (x + 14, 1262), 1, 2, a); TR.linea((x, 1248), (x, 1276), 1, 2, a)
    for k, (x, ti) in enumerate(zip((165, 415, 665, 915), (69.2, 70.0, 70.95, 72.75))):
        if ti < t < 74.1:
            TR.arco((x, 1262), 100, -90, ease((t - ti) / 0.6), 2, 0.9 * (1 - ease((t - 73.55) / 0.5)))
    # 13 · marco de la foto
    if 82.9 < t < 89.7:
        TR.rect(540 - 412, 880 - 512, 540 + 412, 880 + 512, ease((t - 82.95) / 1.0), 2, 0.9 * (1 - ease((t - 89.2) / 0.45)))
    return TR

def textos(cv, t):
    # capítulos
    for tc, capa in CAPS:
        if tc <= t < tc + 3.2:
            a = ease((t - tc - 0.1) / 0.4) * (1 - ease((t - tc - 2.7) / 0.45))
            pegar(cv, capa, 84 + (1 - ease((t - tc) / 0.5)) * -16, 236, a)
    # 1 · gancho
    if t < 6.5:
        pegar_c(cv, T_WHISKY, 540, 268, aparece(t, 0.2, 5.85, 0.4), (1 - ease((t - 0.2) / 0.5)) * 16)
        pegar_c(cv, T_LIMON, 540, 372, aparece(t, 0.5, 5.9, 0.45), (1 - ease((t - 0.5) / 0.5)) * 16)
    if 9.0 < t < 10.9:
        pegar_c(cv, T_RAZON, 540, 1310, aparece(t, 9.15, 10.35))
    # 4 · pasos
    for k, (x, y), ti in zip(range(4), [(290, 640), (790, 640), (790, 1130), (290, 1130)], (17.1, 17.5, 18.68, 19.62)):
        if ti < t < 21.8:
            pegar_c(cv, T_PASOS[k], x, y + 200, aparece(t, ti, 21.25, 0.35), (1 - ease((t - ti) / 0.35)) * 8)
    # 6 · notas de sabor: nombre debajo de cada círculo (el de arriba, encima)
    for k, (x, y) in enumerate(POS_NOTA):
        tn = NOTA_T[k]
        if tn < t < 51.8:
            capa = T_NOTAS[k]; h = capa.shape[0]
            ly = y - 100 - h + 14 if k == 0 else y + 100 - 14
            a = aparece(t, tn, 51.1, 0.35) * (1 - 0.7 * ease((t - 45.4 - k * 0.42) / 1.7))
            pegar_c(cv, capa, x, ly, a, (1 - ease((t - tn) / 0.35)) * 6)
    # 9 · formas de tomarlo
    for k, ((x, y), ti) in enumerate(zip([(540, 885), (290, 1340), (790, 1340)], (53.95, 55.55, 56.25))):
        if ti < t < 60.9:
            pegar_c(cv, T_FORMAS[k], x, y, aparece(t, ti, 60.35, 0.35), (1 - ease((t - ti) / 0.35)) * 8)
    # 10 · ¿enemigos?
    if 63.8 < t < 65.6:
        pegar_c(cv, T_ENEMIGOS, 540, 1150, aparece(t, 63.85, 65.0, 0.35), (1 - ease((t - 63.85) / 0.4)) * 12)
        # tachado encima del texto: se traza de izquierda a derecha («no son enemigos»)
        u = ease((t - 64.35) / 0.35); sal = 1 - ease((t - 65.0) / 0.4)
        if u > 0 and sal > 0:
            p0, p1 = (282, 1292), (798, 1274)
            q = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
            capa = np.zeros((H, W), np.uint8)
            cv2.line(capa, (int(p0[0] * 4), int(p0[1] * 4)), (int(q[0] * 4), int(q[1] * 4)), 255, 6, cv2.LINE_AA, 2)
            m = capa[1200:1360].astype(np.float32)[..., None] / 255 * sal
            roi = cv[1200:1360]
            roi *= (1 - m); roi += np.array(ORO_C, np.float32) * m
            g = cv2.GaussianBlur(capa[1200:1360].astype(np.float32) / 255, (0, 0), 6)[..., None] * sal
            roi += np.array(ORO, np.float32) * g * 0.6
    # 11 · Whisky Sour
    if 66.2 < t < 74.2:
        pegar_c(cv, T_CLASICO, 540, 934, aparece(t, 66.3, 73.55))
        pegar_c(cv, T_SOUR, 540, 964, aparece(t, 67.6, 73.55, 0.5), (1 - ease((t - 67.6) / 0.5)) * 14)
    for k, (x, ti) in enumerate(zip((165, 415, 665, 915), (69.35, 70.15, 71.15, 72.95))):
        if ti < t < 74.2:
            for j, capa in enumerate(T_ING[k]):
                pegar_c(cv, capa, x, 1356 + j * 30, aparece(t, ti, 73.55, 0.35))
    # 12 · la verdadera enseñanza
    if 74.8 < t < 77.0:
        pegar_c(cv, T_VERDADERA, 540, 760, aparece(t, 74.85, 76.35), (1 - ease((t - 74.85) / 0.5)) * 14)
        pegar_c(cv, T_ENSENANZA, 540, 868, aparece(t, 75.6, 76.4), (1 - ease((t - 75.6) / 0.5)) * 14)
    # 13 · Isaac
    if 83.3 < t < 89.7:
        pegar_c(cv, T_ISAAC, 540, 1402, aparece(t, 83.4, 89.15))
    # subtítulos
    for s, e, g in (SUBS if not MODO_PORTADA else []):
        if s <= t < e:
            a = ease((t - s) / 0.12) * (1 - ease((t - (e - 0.1)) / 0.1))
            pegar(cv, capa_sub(g), 0, 1448 + (1 - ease((t - s) / 0.15)) * 10, a)

# ---------- cierre de marca ----------
sello = Image.open(SELLO).convert("RGBA")
L1 = arr(con_sombra(capa_txt("«No solo preparo cócteles.", fuente("Cormorant.ttf", 66, 600), CREMA), 10))
L2 = arr(con_sombra(capa_oro("Creo experiencias».", fuente("CormorantItalic.ttf", 92, 600)), 10))
MAR = arr(capa_oro("EXÓTICO", fuente("Cinzel.ttf", 96, 500), 14))
MAR2 = arr(capa_txt("BAR & MIXOLOGY", fuente("Cinzel.ttf", 34, 500), CREMA, 12))
CTA = arr(capa_txt("RESERVA TU FECHA POR WHATSAPP", fuente("Cinzel.ttf", 24, 600), ORO, 6))
WA = arr(capa_txt("829-320-9581", fuente("Outfit.ttf", 54, 400), CREMA))
AVISO = arr(capa_txt("Ilustraciones generadas con IA", fuente("Outfit.ttf", 22, 300), (200, 190, 170)))
C = {"sello": 0.05, "marca": 0.15, "bar": 0.6, "frase1": 2.2, "frase2": 4.2, "cta": 4.75}

def cierre(cv, t):
    a = ease((t - C["sello"]) / 0.8)
    if a > 0:
        lado = int(400 * (0.92 + 0.08 * a))
        pegar_c(cv, arr(sello.resize((lado, lado), Image.LANCZOS)), 540, 330 + (400 - lado) / 2, a)
    u = ease((t - C["marca"]) / 0.6); pegar_c(cv, MAR, 540, 778, u, (1 - u) * 14)
    pegar_c(cv, MAR2, 540, 900, ease((t - C["bar"]) / 0.6))
    lin = ease((t - C["bar"] - 0.2) / 0.9)
    if lin > 0:
        hw = int(150 * lin); cv2.line(cv, (W // 2 - hw, 980), (W // 2 + hw, 980), ORO, 2, cv2.LINE_AA)
    u = ease((t - C["frase1"]) / 0.5); pegar_c(cv, L1, 540, 1005, u, (1 - u) * 12)
    u = ease((t - C["frase2"]) / 0.5); pegar_c(cv, L2, 540, 1088, u, (1 - u) * 12)
    u = ease((t - C["cta"]) / 0.6); pegar_c(cv, CTA, 540, 1290, u)
    u = ease((t - C["cta"] - 0.12) / 0.6); pegar_c(cv, WA, 540, 1330, u, (1 - u) * 10)
    pegar_c(cv, AVISO, 540, 1505, 0.75 * ease((t - C["frase1"]) / 0.8))

# ---------- fotograma ----------
def fotograma(f):
    t = f / FPS
    cv = FONDO.copy()
    polvo(cv, t)
    for e in ESC:
        e.pintar(cv, t)
    polvo(cv, t, aromas=True)
    # 8 · la acidez se extiende desde el vaso como una luz cítrica pálida
    if 44.5 < t < 51.9:
        rad = 40 + 430 * ease((t - 44.6) / 2.6)
        k = 0.085 * ease((t - 44.6) / 1.0) * (1 - ease((t - 51.2) / 0.6))
        m = suave((rad - r_lim) / 300) * k
        cv += np.array([250, 236, 150], np.float32) * m[..., None]
    vectores(t).componer(cv)
    cv *= VIG
    if t >= FIN:
        cierre(cv, t - FIN)
    else:
        textos(cv, t)
    cv += cv2.resize(GRANO[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    if t > TOTAL - 0.7:
        cv *= max(0.0, (TOTAL - t) / 0.7)
    return np.clip(cv, 0, 255).astype(np.uint8)

if MODO_FOTOS:
    SALIDA.mkdir(parents=True, exist_ok=True)
    for t in FOTOS:
        cv2.imwrite(str(SALIDA / f"f{t:06.2f}.png"), fotograma(round(t * FPS))[..., ::-1])
    sys.exit(0)

if MODO_PORTADA:
    # portada del Reel: el gancho ya dibujado, sin subtítulos, con la marca abajo
    cv = fotograma(round(4.6 * FPS)).astype(np.float32)
    marca = arr(con_sombra(capa_oro("EXÓTICO", fuente("Cinzel.ttf", 46, 500), 10), 8))
    sub = arr(con_sombra(capa_txt("BAR & MIXOLOGY", fuente("Cinzel.ttf", 22, 500), CREMA, 9), 8))
    pegar_c(cv, marca, 540, 1452, 1.0); pegar_c(cv, sub, 540, 1520, 1.0)
    cv2.imwrite(str(SALIDA), np.clip(cv, 0, 255).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
    sys.exit(0)

f0, f1 = (0, NT) if not rango else (round(rango[0] * FPS), round(rango[1] * FPS))
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if not rango:
    cmd += ["-i", MEZCLA, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", f"{(f1 - f0) / FPS:.3f}", str(SALIDA)]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(f0, f1):
    enc.stdin.write(fotograma(f).tobytes())
    if f % 300 == 0:
        print("fotograma", f, "de", f1, flush=True)
enc.stdin.close(); enc.wait()
print("LISTO", SALIDA)
