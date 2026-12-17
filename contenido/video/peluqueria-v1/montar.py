#!/usr/bin/env python3
"""Monta el comercial: planos reales + planos de IA, transiciones, zooms, viñeta, grano,
capítulos, subtítulos sincronizados por palabra y cierre de marca.

Uso: python montar.py <planos_reales> <planos_ia> <transcripcion.json> <fuentes> <sello.png> <mezcla.wav> <salida.mp4> [t_ini t_fin]
Con t_ini/t_fin (segundos del video final) renderiza solo ese tramo, sin audio (para revisar).
"""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
RE, IA, TRANS, FONTS, SELLO, MEZCLA, SALIDA = [Path(a) for a in sys.argv[1:8]]
rango = [float(sys.argv[8]), float(sys.argv[9])] if len(sys.argv) > 9 else None
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 10
P = cfg["planos"]; FIN = cfg["fin_marca"] + OFF; TOTAL = cfg["total"]
W, H = 1080, 1920
NT = round(TOTAL * FPS)
F = [0] + [round((p[0] + OFF) * FPS) for p in P[1:]] + [NT]
ORO, ORO_C, ORO_O, CREMA = (217, 173, 82), (243, 215, 140), (156, 111, 31), (244, 234, 214)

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

def texto(img, xy, txt, f, color, esp=0, ancla="la"):
    """Dibuja texto con espaciado entre letras. ancla: la (izq), ma (centro)."""
    d = ImageDraw.Draw(img)
    x, y = xy
    if ancla == "ma":
        x -= ancho(txt, f, esp) / 2
    if not esp:
        d.text((x, y), txt, font=f, fill=color); return
    for c in txt:
        d.text((x, y), c, font=f, fill=color); x += f.getlength(c) + esp

def degradado_oro(mask):
    """Rellena una máscara L con degradado metálico oro (claro arriba, oscuro abajo)."""
    h = mask.size[1]
    t = np.linspace(0, 1, h)[:, None]
    c1, c2, c3 = np.array(ORO_C), np.array(ORO), np.array(ORO_O)
    col = np.where(t < 0.5, c1 + (c2 - c1) * (t / 0.5)[..., None][:, 0], c2 + (c3 - c2) * ((t - 0.5) / 0.5)[..., None][:, 0])
    rgb = np.broadcast_to(col[:, None, :], (h, mask.size[0], 3)).astype(np.uint8)
    out = Image.fromarray(np.dstack([rgb, np.array(mask)]), "RGBA")
    return out

def capa_texto_oro(txt, f, esp=0):
    w = int(ancho(txt, f, esp)) + 20; asc, desc = f.getmetrics(); h = asc + desc + 20
    m = Image.new("L", (w, h), 0)
    texto(m, (10, 10), txt, f, 255, esp)
    return degradado_oro(m)

# ---------- subtítulos ----------
FIX = {"Exotico": "Exótico", "cocteles": "cócteles", "cocteles,": "cócteles,", "cocktail": "cóctel", "cocktail.": "cóctel.",
       "cocktail,": "cóctel,", "cocktails": "cócteles", "cocktails,": "cócteles,", "Body": "Bar &"}
ORO_PAL = {"sandía", "sandía,", "romero", "naranja", "fresca,", "degradación", "colores,", "rojo", "amarillo", "tropical",
           "piña", "piña,", "ron", "ron,", "miel", "miel.", "humo", "sonrisa", "precio.", "experiencia", "conexión",
           "mixología?", "privado,"}
pal = json.loads(TRANS.read_text())
for w in pal:
    w["w"] = FIX.get(w["w"], w["w"])

DEBIL = {"de", "la", "el", "los", "las", "y", "que", "para", "con", "en", "a", "al", "del", "un", "una", "sus", "su",
         "se", "lo", "no", "más", "por", "es", "me", "te", "mis", "tu", "e", "o", "como", "pero", "porque", "antes",
         "buen", "otra", "muy"}
MAXP, MAXC = 5, 30

def largo(g):
    return len(" ".join(w["w"] for w in g).rstrip(".,;:?!"))

def partir(g):
    """Divide una cláusula larga por el mejor punto: equilibrado y sin dejar palabras débiles al final."""
    if len(g) <= MAXP and largo(g) <= MAXC:
        return [g]
    mejor, coste_min = None, 1e9
    for k in range(1, len(g)):
        a, b = g[:k], g[k:]
        coste = abs(largo(a) - largo(b)) / 10
        ult = a[-1]["w"].lower().strip("¿?¡!.,")
        if ult in DEBIL: coste += 6
        sig = b[0]["w"].lower().strip("¿?¡!.,")
        if sig in ("de", "del") and not (len(b) > 1 and b[1]["w"][:1].isupper()): coste += 4
        if ult in ("don", "exótico", "exotico", "bar", "&") : coste += 12     # no partir nombres
        if len(b) == 1 or len(a) == 1: coste += 3
        if b[0]["s"] - a[-1]["e"] > 0.15: coste -= 2
        if coste < coste_min: mejor, coste_min = k, coste
    return partir(g[:mejor]) + partir(g[mejor:])

def grupos(pal):
    clausulas, act = [], []
    forzar = {round(t, 2) for t in cfg.get("cortes_sub", [])}   # palabras que deben abrir línea nueva
    for i, w in enumerate(pal):
        if act and round(w["s"], 2) in forzar:
            clausulas.append(act); act = []
        act.append(w)
        nxt = pal[i + 1] if i + 1 < len(pal) else None
        fin = w["w"][-1] in ".?!"
        coma = w["w"][-1] in ",;:"
        pausa = nxt is not None and nxt["s"] - w["e"] > 0.45 and len(act) >= 3
        if fin or coma or pausa or nxt is None:
            clausulas.append(act); act = []
    out = []
    for c in clausulas:
        out += partir(c)
    # unir grupos de 1-2 palabras con el siguiente si caben
    k = 0
    while k < len(out):
        g = out[k]
        h = out[k + 1] if k + 1 < len(out) else None
        prev = out[k - 1] if k > 0 else None
        if len(g) <= 2 and h and g[-1]["w"][-1] not in ".?!" and len(g) + len(h) <= 6 and largo(g + h) <= 32:
            out[k] = g + h; del out[k + 1]
        elif len(g) <= 2 and prev and prev[-1]["w"][-1] not in ".?!" and len(prev) + len(g) <= 6 and largo(prev + g) <= 32:
            out[k - 1] = prev + g; del out[k]
        else:
            k += 1
    return out

SUBS = []
for g in grupos(pal):
    s = g[0]["s"] + OFF
    e = g[-1]["e"] + OFF + 0.25
    SUBS.append([s, e, g])
for k in range(len(SUBS) - 1):
    SUBS[k][1] = min(SUBS[k][1], SUBS[k + 1][0] - 0.02)
SUBS = [s for s in SUBS if s[0] < FIN - 0.05]            # en el cierre las frases forman parte del rótulo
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
        col = ORO if p.lower().strip("¿?¡!.,") in {q.strip("¿?¡!.,") for q in ORO_PAL} else CREMA
        ImageDraw.Draw(img).text((x, 20), p, font=f_sub, fill=col + (255,))
        x += f_sub.getlength(p) + esp
    a = np.array(img)
    cache_sub[key] = a
    return a

# ---------- capítulos ----------
f_num = fuente("Cinzel.ttf", 46, 600)
f_cap = fuente("Cinzel.ttf", 34, 600)
CAPS = []
for t, num, nom in cfg["capitulos"]:
    img = Image.new("RGBA", (900, 120), (0, 0, 0, 0))
    g = capa_texto_oro(num, f_num, 4)
    img.alpha_composite(g, (0, 6))
    d = ImageDraw.Draw(img)
    d.line([(int(g.size[0]) + 6, 46), (int(g.size[0]) + 70, 46)], fill=ORO + (220,), width=3)
    texto(img, (int(g.size[0]) + 86, 23), nom.upper(), f_cap, CREMA + (255,), esp=5)
    # sombra difusa detrás del rótulo para que se lea sobre fondos claros (estantes iluminados)
    from PIL import ImageFilter
    al = img.split()[3]
    som = Image.new("RGBA", img.size, (0, 0, 0, 0))
    som.putalpha(al.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(12)).point(lambda v: int(min(255, v * 1.6))))
    som.alpha_composite(img)
    CAPS.append((t + OFF, np.array(som)))

# ---------- cierre de marca ----------
f_l1 = fuente("Cormorant.ttf", 80, 600)
f_l2 = fuente("CormorantItalic.ttf", 104, 600)
f_mar = fuente("Cinzel.ttf", 96, 500)
f_sub2 = fuente("Cinzel.ttf", 34, 500)
f_ig = fuente("Outfit.ttf", 46, 400)
f_lab = fuente("Cinzel.ttf", 22, 500)
f_ia = fuente("Outfit.ttf", 22, 300)
sello = Image.open(SELLO).convert("RGBA").resize((380, 380), Image.LANCZOS)

def centro(capa):
    a = Image.new("RGBA", (W, capa.size[1]), (0, 0, 0, 0)); a.alpha_composite(capa, ((W - capa.size[0]) // 2, 0)); return a

def capa_txt(txt, f, col, esp=0):
    w = int(ancho(txt, f, esp)) + 20; asc, desc = f.getmetrics()
    img = Image.new("RGBA", (w, asc + desc + 20), (0, 0, 0, 0)); texto(img, (10, 10), txt, f, col + (255,), esp); return img

L1 = centro(capa_txt("«No solo preparo cócteles.", fuente("Cormorant.ttf", 66, 600), CREMA))
L2 = centro(capa_texto_oro("Creo experiencias».", fuente("CormorantItalic.ttf", 92, 600)))
MAR = centro(capa_texto_oro("EXÓTICO", f_mar, 14))
MAR2 = centro(capa_txt("BAR & MIXOLOGY", f_sub2, CREMA, 12))
LAB = centro(capa_txt("INSTAGRAM", f_lab, ORO, 8))
IG = centro(capa_txt("@exotico_mixology", f_ig, CREMA))
AVISO = centro(capa_txt("Incluye escenas generadas con IA", f_ia, (200, 190, 170)))
SELLO_C = centro(sello)

def ease(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

def pegar(fr, capa, y, alfa, dy=0):
    a = np.array(capa) if not isinstance(capa, np.ndarray) else capa
    if alfa <= 0.003: return
    y = int(y + dy); h = a.shape[0]
    y0, y1 = max(0, y), min(H, y + h)
    if y1 <= y0: return
    sub = a[y0 - y:y1 - y]
    al = sub[..., 3:4].astype(np.float32) / 255 * alfa
    roi = fr[y0:y1, :sub.shape[1]]
    roi[:] = (roi * (1 - al) + sub[..., :3][..., ::-1] * al).astype(np.uint8)

def cierre(fr, t):
    """t: segundos desde el inicio del cierre. Cada elemento entra con la palabra de la voz:
    «Esto es Exótico Bar & Mixology» (t 0,3-1,9) y «No solo preparo cócteles, creo experiencias» (t 2,7-5,4)."""
    C = cfg["cierre"]
    a = ease((t - C["sello"]) / 0.8)
    if a > 0:
        s = 0.92 + 0.08 * a
        lado = int(400 * s)
        sl = np.array(centro(sello.resize((lado, lado), Image.LANCZOS)))
        pegar(fr, sl, 330 + (400 - lado) / 2, a)
    pegar(fr, MAR, 790, ease((t - C["marca"]) / 0.6), dy=(1 - ease((t - C["marca"]) / 0.6)) * 14)
    pegar(fr, MAR2, 910, ease((t - C["bar"]) / 0.6))
    lin = ease((t - C["bar"] - 0.2) / 0.9)
    if lin > 0:
        hw = int(150 * lin); cv2.line(fr, (W // 2 - hw, 980), (W // 2 + hw, 980), ORO[::-1], 2, cv2.LINE_AA)
    pegar(fr, L1, 1015, ease((t - C["frase1"]) / 0.5), dy=(1 - ease((t - C["frase1"]) / 0.5)) * 12)
    pegar(fr, L2, 1098, ease((t - C["frase2"]) / 0.5), dy=(1 - ease((t - C["frase2"]) / 0.5)) * 12)
    pegar(fr, LAB, 1330, ease((t - C["ig"]) / 0.6))
    pegar(fr, IG, 1368, ease((t - C["ig"] - 0.1) / 0.6), dy=(1 - ease((t - C["ig"] - 0.1) / 0.6)) * 10)
    pegar(fr, AVISO, 1640, 0.75 * ease((t - C["ig"] - 0.6) / 0.8))
    # marco fino dorado
    m = ease((t - C["sello"]) / 1.0)
    if m > 0:
        ov = fr.copy(); cv2.rectangle(ov, (36, 36), (W - 37, H - 37), ORO[::-1], 2, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.55 * m, fr, 1 - 0.55 * m, 0, dst=fr)

# ---------- efectos de imagen ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.60)) ** 2)
VIG_R = np.clip(1 - 0.58 * np.clip(r - 0.35, 0, None) ** 1.5, 0.34, 1)[..., None].astype(np.float32)
VIG_I = np.clip(1 - 0.30 * np.clip(r - 0.40, 0, None) ** 1.5, 0.55, 1)[..., None].astype(np.float32)
VELO = np.clip((yy - 1180) / 520, 0, 1) ** 1.3 * 0.62                     # velo negro bajo los subtítulos
VELO = (1 - VELO[..., None]).astype(np.float32)
TOPV = (1 - (np.clip((330 - yy) / 330, 0, 1) ** 1.6 * 0.45)[..., None]).astype(np.float32)
rng = np.random.default_rng(3)
GRANO = [rng.normal(0, 3.2, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(8)]
gy, gx = np.mgrid[0:H, 0:W].astype(np.float32)
GLOW = np.exp(-(((gx - W * 0.62) / (W * 0.55)) ** 2 + ((gy - H * 0.38) / (H * 0.4)) ** 2))[..., None].astype(np.float32)
GLOW_COL = np.array([95, 175, 255], np.float32)                           # BGR oro cálido

class Lector:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.n = 0; self.last = None
    def leer(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3); self.n += 1
        return self.last.copy()
    def cerrar(self):
        self.p.stdout.close(); self.p.kill()

def ruta(i):
    return (IA if P[i][1].startswith("ia") else RE) / f"p{i:02d}.mp4"

def mover(fr, i, j):
    p = P[i]
    if p[1].startswith("ia"):
        return fr
    # planos.py ya recortó el 4K con el zoom menor; aquí solo queda el movimiento relativo, hacia el centro
    n = F[i + 1] - F[i]
    u = ease(j / max(n - 1, 1)) * 0.35 + (j / max(n - 1, 1)) * 0.65
    zb = min(p[4], p[5])
    z = (p[4] + (p[5] - p[4]) * u) / zb
    cx, cy = W / 2, H / 2
    M = np.float32([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def transicion(tipo, A, B, j, K):
    w = (j + 1) / (K + 1)
    if tipo == "fundido":
        return cv2.addWeighted(A, 1 - w, B, w, 0)
    if tipo == "destello":
        mix = cv2.addWeighted(A, 1 - ease(w), B, ease(w), 0).astype(np.float32)
        g = math.sin(math.pi * w) ** 1.5
        mix = mix * (1 + 0.35 * g) + GLOW * GLOW_COL * (0.85 * g)
        return np.clip(mix, 0, 255).astype(np.uint8)
    if tipo == "barrido":
        e = ease(w); off = int(e * H)
        out = np.empty_like(A)
        out[:H - off] = A[off:]; out[H - off:] = B[:off]
        k = int(9 + 50 * math.sin(math.pi * w))
        small = cv2.resize(out, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        small = cv2.blur(small, (1, max(1, k // 4)))
        return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    if tipo == "marea":
        # el color nuevo sube desde el fondo como la segunda capa del vaso: borde ondulado, suave y con brillo dorado
        e = ease(w)
        nivel = H * (1.08 - 1.16 * e)
        borde = nivel + 26 * np.sin(gx / W * 2 * math.pi * 1.5 + w * 7) + 14 * np.sin(gx / W * 2 * math.pi * 3.2 - w * 5)
        m = np.clip((gy - borde) / 90 + 0.5, 0, 1)[..., None]
        mix = A.astype(np.float32) * (1 - m) + B.astype(np.float32) * m
        brillo = np.exp(-((gy - borde) / 40) ** 2)[..., None] * math.sin(math.pi * w)
        mix += brillo * GLOW_COL * 0.55
        return np.clip(mix, 0, 255).astype(np.uint8)
    return B

K_TR = {"fundido": 10, "destello": 9, "barrido": 8, "marea": 22}

# ---------- render ----------
f0, f1 = (0, NT) if not rango else (round(rango[0] * FPS), round(rango[1] * FPS))
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if not rango:
    cmd += ["-i", str(MEZCLA), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k"]
cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "12M", "-bufsize", "24M", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", f"{(f1 - f0) / FPS:.3f}", str(SALIDA)]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

actual = None; previo = None; i_act = -1
for f in range(f0, f1):
    i = max(k for k in range(len(P)) if F[k] <= f)
    if i != i_act:
        if previo: previo.cerrar()
        previo = actual if (actual and i == i_act + 1) else None
        if previo is None and actual: actual.cerrar()
        actual = Lector(ruta(i)); i_ant = i_act; i_act = i
        salto = f - F[i]                                   # si se empieza a mitad de un plano
        for _ in range(salto): actual.leer()
        if previo is None and i > 0 and P[i][-1] in K_TR and salto < K_TR[P[i][-1]]:
            previo = Lector(ruta(i - 1))
            for _ in range(F[i] - F[i - 1]): previo.leer()
    j = f - F[i]
    fr = mover(actual.leer(), i, j)
    tipo = P[i][-1] if P[i][1].startswith("c") else (P[i][3] if len(P[i]) > 3 else "corte")
    K = K_TR.get(tipo, 0)
    if i > 0 and j < K and previo is not None:
        A = mover(previo.leer(), i - 1, F[i] - F[i - 1] + j)
        fr = transicion(tipo, A, fr, j, K)
    t = f / FPS
    es_ia = P[i][1].startswith("ia")
    x = fr.astype(np.float32) * (VIG_I if es_ia else VIG_R)
    if t < FIN:
        x *= VELO; x *= TOPV
    else:
        k = ease((t - FIN) / 1.2)
        x *= (1 - 0.55 * k)                                # oscurece el fondo del cierre
    g = cv2.resize(GRANO[f % 8], (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    x += g
    fr = np.clip(x, 0, 255).astype(np.uint8)
    # capítulos
    for tc, capa in CAPS:
        if tc <= t < tc + 2.9:
            a = ease((t - tc - 0.15) / 0.35) * (1 - ease((t - tc - 2.4) / 0.45))
            dx = int((1 - ease((t - tc - 0.15) / 0.5)) * -16)
            sub = np.zeros((capa.shape[0], W, 4), np.uint8)
            x0 = 96 + dx; sub[:, max(0, x0):x0 + capa.shape[1]] = capa[:, max(0, -x0):W - x0][:, :W]
            pegar(fr, sub, 190, a)
    # subtítulos
    for s, e, gsub in SUBS:
        if s <= t < e:
            a = ease((t - s) / 0.12) * (1 - ease((t - (e - 0.1)) / 0.1))
            pegar(fr, capa_sub(gsub), 1405 if t < FIN else 1440, a, dy=(1 - ease((t - s) / 0.15)) * 10)
    if t >= FIN:
        cierre(fr, t - FIN)
    # fundido a negro final
    if t > TOTAL - 0.7:
        fr = (fr * max(0.0, (TOTAL - t) / 0.7)).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
    if f % 300 == 0:
        print("fotograma", f, "de", f1, flush=True)
enc.stdin.close(); enc.wait()
print("LISTO", SALIDA)
