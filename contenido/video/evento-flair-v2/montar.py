#!/usr/bin/env python3
"""Monta el reel del evento (v2): planos reales, fotos e imágenes de IA en movimiento, cortes al pulso de la música
(cortes.py ya los deja en el pulso), golpe de zoom en el flair, viñeta, grano, subtítulos sincronizados por palabra,
rótulo con el nombre, etiqueta «IMAGEN IA» en cada plano creado con IA y cierre de marca sobre humo dorado.

Uso: python montar.py <planos> <transcripcion.json> <fuentes> <sello.png> <mezcla.wav> <salida.mp4> [t_ini t_fin]
Con t_ini/t_fin (segundos del video final) renderiza solo ese tramo, sin audio (para revisar).
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
PL, TRANS, FONTS, SELLO, MEZCLA, SALIDA = [Path(a) for a in sys.argv[1:7]]
rango = [float(sys.argv[7]), float(sys.argv[8])] if len(sys.argv) > 8 else None
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF = cfg["fps"], cfg["voz_offset"]
P = cfg["planos"]; FIN = cfg["fin_marca"] + OFF; TOTAL = cfg["total"]
W, H = 1080, 1920
NT = round(TOTAL * FPS)
ORO, ORO_C, ORO_O, CREMA = (217, 173, 82), (243, 215, 140), (156, 111, 31), (244, 234, 214)
RECUERDO = set(cfg["recuerdo"])

# ---------- cortes (ya en el pulso de la música, ver cortes.py) ----------
F = [0] + [round((p[0] + OFF) * FPS) for p in P[1:]] + [NT]
IA = lambda i: P[i][1].startswith("ev")
FIJO = lambda i: P[i][1].startswith(("f", "ev"))       # fotos e IA ya traen su movimiento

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
    """Capa del ancho del video: centrada o desde x."""
    a = Image.new("RGBA", (W, capa.size[1]), (0, 0, 0, 0))
    a.alpha_composite(capa, ((W - capa.size[0]) // 2 if x is None else x, 0))
    return np.array(a)

# ---------- subtítulos ----------
pal = []
for s in json.loads(TRANS.read_text()):
    for w in s["words"]:
        pal.append({"w": w["w"].strip(), "s": w["s"], "e": w["e"]})
FIX = {"Ramiil": "Ramil", "cocteles,": "cócteles,", "cocteles": "cócteles"}
for k, w in enumerate(pal):
    w["w"] = FIX.get(w["w"], w["w"])
    if w["w"] == "y" and k > 0 and pal[k - 1]["w"] == "Bar":
        w["w"] = "&"
ORO_PAL = {"exclusiva", "detalle", "experiencia", "flair", "espectáculo", "sonrisa", "pasión", "dedicación",
           "profesionalidad", "momentos", "emociones", "creativos", "privado"}
DEBIL = {"de", "la", "el", "los", "las", "y", "que", "para", "con", "en", "a", "al", "del", "un", "una", "sus", "su",
         "se", "lo", "no", "más", "por", "es", "me", "te", "mi", "mis", "tu", "e", "o", "como", "pero", "porque",
         "aunque", "ni", "si", "nos", "muy", "ese", "esa"}
MAXP, MAXC = 5, 30
FORZAR = {76.70, 78.78, 84.30, 85.40}           # «con estilo y, por supuesto,» / «siempre buscando…» / «detrás de todo esto»
SIN_CORTE = {77.28}                             # la coma tras «y» no parte la línea

def largo(g):
    return len(" ".join(w["w"] for w in g).rstrip(".,;:?!"))

def limpio(p):
    return p.lower().strip("¿?¡!.,;:«»")

def partir(g):
    if len(g) <= MAXP and largo(g) <= MAXC:
        return [g]
    mejor, coste_min = None, 1e9
    for k in range(1, len(g)):
        a, b = g[:k], g[k:]
        coste = abs(largo(a) - largo(b)) / 10
        if limpio(a[-1]["w"]) in DEBIL: coste += 6
        if limpio(b[0]["w"]) in ("de", "del"): coste += 4
        if limpio(a[-1]["w"]) in ("exótico", "bar", "&", "ramil", "flair"): coste += 12
        if len(b) == 1 or len(a) == 1: coste += 3
        if b[0]["s"] - a[-1]["e"] > 0.15: coste -= 2
        if coste < coste_min: mejor, coste_min = k, coste
    return partir(g[:mejor]) + partir(g[mejor:])

def grupos(pal):
    clausulas, act = [], []
    for i, w in enumerate(pal):
        if act and round(w["s"], 2) in FORZAR:          # frases que deben abrir línea nueva
            clausulas.append(act); act = []
        act.append(w)
        nxt = pal[i + 1] if i + 1 < len(pal) else None
        fin = w["w"][-1] in ".?!"
        coma = w["w"][-1] in ",;:" and round(w["s"], 2) not in SIN_CORTE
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

NOM0, NOM1 = cfg["nombre_voz"][0] + OFF, cfg["nombre_voz"][1] + OFF
SUBS = []
pal_sub = [w for w in pal if not (NOM0 - 0.3 <= w["s"] + OFF < NOM1)]   # el rótulo con el nombre ya dice esa frase
for g in grupos(pal_sub):
    s = g[0]["s"] + OFF; e = g[-1]["e"] + OFF + 0.25
    SUBS.append([s, e, g])
for k in range(len(SUBS) - 1):
    SUBS[k][1] = min(SUBS[k][1], SUBS[k + 1][0] - 0.02)
for s in SUBS:
    if s[0] < NOM0 < s[1]: s[1] = NOM0 - 0.05
SUBS = [s for s in SUBS if s[0] < FIN - 0.05]
for s in SUBS:
    s[1] = min(s[1], FIN)

f_sub = fuente("Outfit.ttf", 58, 500)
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

# ---------- rótulo con el nombre ----------
NOMBRE = fila(con_sombra(capa_oro("RAMIL NÚÑEZ", fuente("Cinzel.ttf", 80, 600), 6)), 78)
ROL = fila(con_sombra(capa_txt("MIXÓLOGO · CREADOR DE EXÓTICO", fuente("Outfit.ttf", 37, 500), CREMA, 4)), 82)

# ---------- cierre de marca ----------
sello = Image.open(SELLO).convert("RGBA").resize((380, 380), Image.LANCZOS)
MAR = fila(capa_oro("EXÓTICO", fuente("Cinzel.ttf", 96, 500), 14))
MAR2 = fila(capa_txt("BAR & MIXOLOGY", fuente("Cinzel.ttf", 34, 500), CREMA, 12))
L1 = fila(capa_txt("«No solo preparo cócteles.", fuente("Cormorant.ttf", 66, 600), CREMA))
L2 = fila(capa_oro("Creo experiencias».", fuente("CormorantItalic.ttf", 92, 600)))
CTA = fila(capa_txt("RESERVA TU FECHA POR WHATSAPP", fuente("Cinzel.ttf", 27, 600), ORO, 5))
TEL = fila(capa_txt("829-320-9581", fuente("Outfit.ttf", 60, 500), CREMA, 2))
IG = fila(capa_txt("@exotico_mixology", fuente("Outfit.ttf", 32, 300), (205, 195, 175)))
AVISO = fila(con_sombra(capa_txt("Incluye imágenes de apoyo creadas con IA", fuente("Outfit.ttf", 26, 400), (214, 204, 184)), r=6, k=1.4))
_et = con_sombra(capa_txt("IMAGEN IA", fuente("Outfit.ttf", 22, 500), CREMA, 4), r=5, k=1.0)
ETIQUETA = fila(_et, W - _et.size[0] - 52)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def pegar(fr, a, y, alfa, dy=0):
    if alfa <= 0.003: return
    y = int(y + dy); h = a.shape[0]
    y0, y1 = max(0, y), min(H, y + h)
    if y1 <= y0: return
    sub = a[y0 - y:y1 - y]
    al = sub[..., 3:4].astype(np.float32) / 255 * alfa
    roi = fr[y0:y1, :sub.shape[1]]
    roi[:] = (roi * (1 - al) + sub[..., :3][..., ::-1] * al).astype(np.uint8)

def rotulo_nombre(fr, t):
    a_in = lambda d: ease((t - NOM0 - d) / 0.5)
    sal = 1 - ease((t - (NOM1 - 0.45)) / 0.45)
    lin = ease((t - NOM0) / 0.6) * sal
    if lin > 0:
        cv2.line(fr, (90, 1372), (90 + int(130 * lin), 1372), ORO[::-1], 3, cv2.LINE_AA)
    pegar(fr, NOMBRE, 1382, a_in(0.15) * sal, dy=(1 - a_in(0.15)) * 14)
    pegar(fr, ROL, 1490, a_in(0.45) * sal, dy=(1 - a_in(0.45)) * 10)

def cierre(fr, t):
    """t: segundos desde FIN. Cada elemento entra con la voz: «Exótico Bar & Mixology» y la frase final."""
    tv = t + FIN - OFF                               # tiempo de la voz
    a = ease(t / 0.9)
    if a > 0:
        lado = int(380 * (0.93 + 0.07 * a))
        sl = fila(sello.resize((lado, lado), Image.LANCZOS))
        pegar(fr, sl, 300 + (380 - lado) / 2, a)
    e = lambda tv0, d=0.55: ease((tv - tv0) / d)
    pegar(fr, MAR, 745, e(136.84), dy=(1 - e(136.84)) * 14)
    pegar(fr, MAR2, 865, e(137.30))
    lin = e(137.50, 0.9)
    if lin > 0:
        hw = int(150 * lin); cv2.line(fr, (W // 2 - hw, 945), (W // 2 + hw, 945), ORO[::-1], 2, cv2.LINE_AA)
    pegar(fr, L1, 980, e(138.62, 0.45), dy=(1 - e(138.62, 0.45)) * 12)
    pegar(fr, L2, 1062, e(140.42, 0.45), dy=(1 - e(140.42, 0.45)) * 12)
    pegar(fr, CTA, 1290, e(141.85, 0.6))
    pegar(fr, TEL, 1336, e(141.95, 0.6), dy=(1 - e(141.95, 0.6)) * 10)
    pegar(fr, IG, 1440, 0.85 * e(142.4, 0.7))
    pegar(fr, AVISO, 1506, e(142.8, 0.8))
    m = ease(t / 1.2)
    if m > 0:
        ov = fr.copy(); cv2.rectangle(ov, (36, 36), (W - 37, H - 37), ORO[::-1], 2, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.55 * m, fr, 1 - 0.55 * m, 0, dst=fr)

# ---------- efectos de imagen ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.60)) ** 2)
VIG_E = np.clip(1 - 0.50 * np.clip(r - 0.38, 0, None) ** 1.5, 0.40, 1)[..., None].astype(np.float32)
VIG_R = np.clip(1 - 0.75 * np.clip(r - 0.30, 0, None) ** 1.4, 0.28, 1)[..., None].astype(np.float32)
VELO = (1 - (np.clip((yy - 1150) / 560, 0, 1) ** 1.3 * 0.60)[..., None]).astype(np.float32)
TOPV = (1 - (np.clip((330 - yy) / 330, 0, 1) ** 1.6 * 0.42)[..., None]).astype(np.float32)
rng = np.random.default_rng(5)
GRANO = [rng.normal(0, 1.0, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(8)]
GLOW = np.exp(-(((xx - W * 0.58) / (W * 0.55)) ** 2 + ((yy - H * 0.40) / (H * 0.42)) ** 2))[..., None].astype(np.float32)
GLOW_COL = np.array([95, 175, 255], np.float32)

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
    if FIJO(i):
        return fr
    n = F[i + 1] - F[i]
    u = j / max(n - 1, 1); u = ease(u) * 0.35 + u * 0.65
    zb = min(p[4], p[5])
    z = (p[4] + (p[5] - p[4]) * u) / zb
    if abs(z - 1) < 1e-4:
        return fr
    M2 = np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]])
    return cv2.warpAffine(fr, M2, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def transicion(tipo, A, B, j, K):
    w = (j + 1) / (K + 1)
    if tipo == "fundido":
        return cv2.addWeighted(A, 1 - ease(w), B, ease(w), 0)
    if tipo == "destello":
        mix = cv2.addWeighted(A, 1 - ease(w), B, ease(w), 0).astype(np.float32)
        g = math.sin(math.pi * w) ** 1.5
        mix = mix * (1 + 0.30 * g) + GLOW * GLOW_COL * (0.80 * g)
        return np.clip(mix, 0, 255).astype(np.uint8)
    return B

K_TR = {"fundido": 12, "destello": 14}

# ---------- render ----------
f0, f1 = (0, NT) if not rango else (round(rango[0] * FPS), round(rango[1] * FPS))
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if not rango:
    cmd += ["-i", str(MEZCLA), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "14M", "-bufsize", "28M", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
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
        if previo is None and i > 0 and P[i][-1] in K_TR and salto < K_TR[P[i][-1]]:
            previo = Lector(PL / f"p{i - 1:02d}.mp4")
            for _ in range(F[i] - F[i - 1] + salto): previo.leer()
    j = f - F[i]
    fr = mover(actual.leer(), i, j)
    tipo = P[i][-1]; K = K_TR.get(tipo, 0)
    if tipo == "golpe" and j < 7:                    # corte con un leve zoom que se asienta (sin sonido)
        zg = 1 + 0.06 * (1 - j / 7) ** 2
        fr = cv2.warpAffine(fr, np.float32([[zg, 0, W / 2 - zg * W / 2], [0, zg, H / 2 - zg * H / 2]]), (W, H),
                            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if i > 0 and j < K and previo is not None:
        A = mover(previo.leer(), i - 1, F[i] - F[i - 1] + j)
        fr = transicion(tipo, A, fr, j, K)
    t = f / FPS
    rec = P[i][1] in RECUERDO
    if not FIJO(i):                                  # nitidez suave para compensar el reencuadre
        bl = cv2.GaussianBlur(fr, (0, 0), 1.1)
        fr = cv2.addWeighted(fr, 1.28, bl, -0.28, 0)
    x = fr.astype(np.float32) * (VIG_R if rec else VIG_E)
    if t >= FIN:                                     # fondo del cierre: humo dorado (IA) un poco más oscuro
        k = ease((t - FIN) / 1.1)
        if not IA(i):
            peq = cv2.GaussianBlur(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6)
            x = x * (1 - k) + cv2.resize(peq, (W, H), interpolation=cv2.INTER_LINEAR) * k
        x *= (1 - (0.45 if IA(i) else 0.70) * k)
    x *= VELO; x *= TOPV
    g = cv2.resize(GRANO[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x += g * (4.6 if rec else 2.6)
    if t < 0.8 and P[0][-1] == "negro":
        x *= ease(t / 0.8)
    fr = np.clip(x, 0, 255).astype(np.uint8)
    if NOM0 - 0.1 <= t < NOM1 + 0.1:
        rotulo_nombre(fr, t)
    if IA(i) and t < FIN:                            # declaración de IA en cada plano creado con IA
        a_et = 0.8 * min(ease(j / 6), ease((F[i + 1] - 1 - f) / 6))
        pegar(fr, ETIQUETA, 262, a_et)
    for s, e, gsub in SUBS:
        if s <= t < e:
            a = ease((t - s) / 0.12) * (1 - ease((t - (e - 0.1)) / 0.1))
            pegar(fr, capa_sub(gsub), 1395, a, dy=(1 - ease((t - s) / 0.15)) * 10)
    if t >= FIN:
        cierre(fr, t - FIN)
    if t > TOTAL - 0.8:
        fr = (fr * max(0.0, (TOTAL - t) / 0.8)).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
    if f % 300 == 0:
        print("fotograma", f, "de", f1, flush=True)
enc.stdin.close(); enc.wait()
print("LISTO", SALIDA)
