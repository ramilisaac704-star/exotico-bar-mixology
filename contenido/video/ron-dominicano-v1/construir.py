#!/usr/bin/env python3
"""Reel animado «Ron dominicano»: subtítulos → fotogramas (Playwright) → mezcla → video.

Uso: python3 construir.py <voz.mp3> <musica.mp3> <transcripcion.json> <carpeta_salida> [--solo-datos] [--pruebas t1,t2,...]
La animación vive en animacion.html (render(t) determinista). Los subtítulos se escriben en datos.js.
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
args = sys.argv[1:]
solo_datos = "--solo-datos" in args
pruebas = None
if "--pruebas" in args:
    i = args.index("--pruebas"); pruebas = [float(x) for x in args[i + 1].split(",")]; del args[i:i + 2]
args = [a for a in args if not a.startswith("--")]
VOZ, MUSICA, TRANS, OUT = (Path(p) for p in args[:4])
OUT.mkdir(parents=True, exist_ok=True)
FPS, TOTAL, FIN_T = 30, 80.0, 69.95
NT = round(TOTAL * FPS)

def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)

# 1. Subtítulos (frases de máx. 6 palabras, cortes naturales) -------------------------------------
FIX = {"cocteles,": "cócteles,", "Bermudes": "Bermúdez", "Coca": "Coca-Cola", "-Cola": ""}
# sin subtítulos: portadas de capítulo, frase final en grande y tarjeta final
SIN = [[10.15, 12.75], [23.5, 26.15], [37.4, 41.88], [65.3, 69.95], [FIN_T, 999]]
words = []
for seg in json.loads(TRANS.read_text()):
    for w in seg["words"]:
        txt = w["w"].strip()
        txt = FIX.get(f"{txt}@{w['s']:.2f}", FIX.get(txt, txt))
        if not txt: words[-1][2] = w["e"]; continue
        words.append([txt, w["s"], w["e"]])
words = [w for w in words if not any(a <= w[1] < b for a, b in SIN)]
PAUSA = {42.68: 9}   # «no son simplemente marcas de ron» en una sola línea
clauses, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
    if nxt is None or w[0][-1] in ".?!" or nxt[1] - w[2] > PAUSA.get(round(w[1], 2), 0.28):
        clauses.append(cur); cur = []
NICE = {"de", "y", "o", "pero", "para", "con", "que", "en", "a", "sino", "cuando", "como", "del", "al", "la", "el", "su", "más", "hasta", "mientras", "por"}
WEAK = {"el", "la", "los", "las", "de", "del", "un", "una", "su", "sus", "a", "al", "en", "y", "o", "con", "para", "se", "no", "te", "le", "tan", "que", "muy", "por", "es", "&"}
GLUE = {("República", "Dominicana"), ("calor", "tropical"), ("ron", "añejo"), ("barricas", "de"), ("de", "roble"), ("arte", "de"), ("de", "magia"),
        ("países", "fríos"), ("ron", "dominicano"), ("buena", "degustación"), ("generaciones", "de"), ("de", "historia"), ("marcas", "de"),
        ("de", "ron"), ("lo", "más"), ("rones", "dominicanos"), ("hace", "que")}
def text(ws): return " ".join(w[0] for w in ws)
def split(ws):
    if len(ws) <= 6 and len(text(ws).rstrip(".,")) <= 32:
        return [ws]
    best = None
    for k in range(1, len(ws)):
        a, b = ws[:k], ws[k:]
        cost = abs(len(text(a)) - len(text(b)))
        cost += 0 if b[0][0].lower().strip("¿,") in NICE else 9
        cost += 25 if a[-1][0].lower().strip(",") in WEAK else 0
        cost += 25 if (a[-1][0].strip(","), b[0][0].strip(",")) in GLUE else 0
        cost -= 18 if a[-1][0].endswith(",") else 0
        if best is None or cost < best[0]: best = (cost, k)
    return split(ws[:best[1]]) + split(ws[best[1]:])
chunks = [c for cl in clauses for c in split(cl)]
subs = []
for i, c in enumerate(chunks):
    t = text(c).rstrip(",.")
    a = max(0.0, c[0][1] - 0.05)
    nxt = chunks[i + 1][0][1] - 0.05 if i + 1 < len(chunks) else None
    b = nxt if nxt is not None and nxt - c[-1][2] < 0.6 else c[-1][2] + 0.3
    if any(x <= c[-1][2] + 0.3 < y for x, y in SIN): b = min(b, next(x for x, y in SIN if x <= c[-1][2] + 0.3 < y))
    subs.append({"texto": t, "entra": round(a, 3), "sale": round(b, 3)})
for i, s in enumerate(subs):
    s["corte"] = i > 0 and abs(subs[i - 1]["sale"] - s["entra"]) < 0.02
(HERE / "datos.js").write_text("window.SUBS = " + json.dumps(subs, ensure_ascii=False) + ";\n")
(HERE / "subtitulos.json").write_text(json.dumps(subs, ensure_ascii=False, indent=1))
print(len(subs), "subtítulos")
if solo_datos:
    sys.exit(0)

# 2. Fotogramas: 3 navegadores en paralelo ---------------------------------------------------------
fr = OUT / "fotogramas"; fr.mkdir(exist_ok=True)
JS = """
const { chromium } = require('playwright');
const [,, url, dir, list] = process.argv; const ts = JSON.parse(list);
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
 await p.goto(url, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
 for (const [i, t] of ts) { await p.evaluate(t => render(t), t);
   await p.screenshot({ path: dir + '/f' + String(i).padStart(5, '0') + '.jpg', type: 'jpeg', quality: 93 }); }
 await b.close(); })();"""
(OUT / "fotogramas.js").write_text(JS)
url = "file://" + str(HERE / "animacion.html")
if pruebas:
    pr = OUT / "pruebas"; pr.mkdir(exist_ok=True)
    subprocess.run(["node", str(OUT / "fotogramas.js"), url, str(pr), json.dumps([[round(t * 100), t] for t in pruebas])], check=True)
    sys.exit(0)
todo = [[i, i / FPS] for i in range(NT) if not (fr / f"f{i:05d}.jpg").exists()]
partes = [todo[k::3] for k in range(3)]
procs = [subprocess.Popen(["node", str(OUT / "fotogramas.js"), url, str(fr), json.dumps(p)]) for p in partes if p]
for p in procs:
    if p.wait() != 0: sys.exit("Falló el render de fotogramas")
print("fotogramas", NT)

# 3. Mezcla: voz al frente, música CC BY por debajo, efectos de niebla y brindis sintetizados ------
import numpy as np
SR = 48000
dec = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                                              capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
N = int(TOTAL * SR)
voz = np.zeros((N, 2), np.float32); v = dec(VOZ)[:N]; voz[:len(v)] = v
mus = np.zeros((N, 2), np.float32); m = dec(MUSICA)[:N]; mus[:len(m)] = m
def lufs(x):
    (OUT / 'tmp.f32').write_bytes(x.astype(np.float32).tobytes())
    r = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', str(OUT / 'tmp.f32'), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r[r.rindex('I:'):].split()[1])
GAN = lufs(voz) - 13.0 - lufs(mus)   # música 13 LU por debajo de la voz (y más al hablar)
print('voz', lufs(voz), 'ganancia música', round(GAN, 1))
from scipy.signal import butter, sosfilt
env = np.abs(sosfilt(butter(2, 8, fs=SR, output="sos"), np.abs(voz.mean(1))))
duck = 1.0 - 0.45 * np.clip(env / (env.max() * 0.25), 0, 1)
fade = np.clip((TOTAL - np.arange(N) / SR) / 2.5, 0, 1)
mus *= (10 ** (GAN / 20) * duck * fade)[:, None]
sfx = np.zeros((N, 2), np.float32); rng = np.random.default_rng(7)
def soplo(t0, d, g, lo=300, hi=3500):
    n = int(d * SR); x = rng.standard_normal((n, 2)).astype(np.float32)
    x = sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x, axis=0)
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
    i = int(t0 * SR); sfx[i:i + n] += (x * e[:, None] * g)[: max(0, N - i)]
def ting(t0, g):
    n = int(2.2 * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * k) for f, a, k in [(2093, 1, 2.6), (3363, .6, 3.4), (5274, .35, 4.5), (6640, .2, 6)])
    i = int(t0 * SR); sfx[i:i + n] += (np.stack([x, x * 0.9], 1) * g)[: max(0, N - i)]
for t0, d, g in [(0.15, 2.0, .04), (10.0, 2.2, .05), (23.35, 2.2, .05), (37.25, 2.2, .05), (47.3, 2.0, .04), (69.8, 2.4, .04)]:
    soplo(t0, d, g)
ting(63.0, 0.035)
mix = voz + mus + sfx
(OUT / "premezcla.f32").write_bytes(mix.astype(np.float32).tobytes())
ff("-f", "f32le", "-ar", SR, "-ac", 2, "-i", OUT / "premezcla.f32", OUT / "premezcla.wav")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(OUT / "premezcla.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
mm = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ff("-i", OUT / "premezcla.wav", "-af", f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}"
   f":measured_LRA={mm['input_lra']}:measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample=48000", OUT / "mezcla.wav")

# 4. Video final ----------------------------------------------------------------------------------
final = OUT / "exotico-ron-dominicano.mp4"
ff("-framerate", FPS, "-i", fr / "f%05d.jpg", "-i", OUT / "mezcla.wav", "-vf", "noise=c0s=3:c0f=t+u,format=yuv420p", "-t", TOTAL,
   "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "8M", "-bufsize", "16M", "-profile:v", "high",
   "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", final)
print("LISTO", final)
