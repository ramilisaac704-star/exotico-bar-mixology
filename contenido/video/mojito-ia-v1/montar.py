#!/usr/bin/env python3
"""Montaje del Reel «Los secretos del mojito»: planos + etalonaje + títulos y subtítulos + tarjeta final + mezcla.

Uso: python3 montar.py <carpeta_planos> <voz> <musica> <transcripcion.json> <carpeta_salida>
Requiere ffmpeg, numpy, Pillow y Node con Playwright.
La transcripción es la de faster-whisper con marcas por palabra (lista de segmentos con "words").
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PLANOS, VOZ, MUSICA, TRANS, OUT = (Path(p) for p in sys.argv[1:6])
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
edl = json.loads((HERE / "edl.json").read_text())
FPS = cfg["fps"]; TOTAL = cfg["total_s"]; BODY = edl["cuerpo_s"]; FIN = TOTAL - BODY
NB = round(BODY * FPS); NT = round(TOTAL * FPS); W, H = 1080, 1920

def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)

# 1. Subtítulos: frases cortas (máx. 6 palabras) a partir de las marcas por palabra ---------------
fix = cfg["correcciones"]
words = [[fix.get(w["w"].strip(), w["w"].strip()), w["s"], w["e"]]
         for seg in json.loads(TRANS.read_text()) for w in seg["words"]]
muted = lambda t: any(a <= t < b for a, b in cfg["sin_subtitulos"])
words = [w for w in words if not muted(w[1])]

clauses, cur = [], []                              # cláusula = hasta fin de frase o pausa audible
for i, w in enumerate(words):
    cur.append(w)
    nxt = words[i + 1] if i + 1 < len(words) else None
    if nxt is None or w[0][-1] in ".?!" or nxt[1] - w[2] > 0.28:
        clauses.append(cur); cur = []

NICE = {"de", "y", "o", "pero", "para", "con", "que", "en", "a", "sino", "cuando", "como", "antes", "del", "al", "la", "el", "su", "más"}
WEAK_END = {"el", "la", "los", "las", "de", "del", "un", "una", "su", "sus", "a", "al", "en", "y", "o", "con", "para", "se", "no", "te", "le",
            "has", "buen"}
GLUE = {("antes", "de"), ("aceites", "aromáticos"), ("triturarla", "demasiado"), ("puede", "producir")}   # parejas que no se separan
def text(ws): return " ".join(w[0] for w in ws)
def split(ws):
    if len(ws) <= 6 and len(text(ws)) <= 32:
        return [ws]
    best = None
    for k in range(1, len(ws)):
        a, b = ws[:k], ws[k:]
        cost = abs(len(text(a)) - len(text(b)))
        cost += 0 if b[0][0].lower().strip("¿,") in NICE else 9
        cost += 25 if a[-1][0].lower() in WEAK_END else 0
        cost += 25 if (a[-1][0].lower(), b[0][0].lower()) in GLUE else 0
        cost -= 18 if a[-1][0].endswith(",") else 0      # cortar tras una coma es natural
        if best is None or cost < best[0]:
            best = (cost, k)
    k = best[1]
    return split(ws[:k]) + split(ws[k:])

chunks = [c for cl in clauses for c in split(cl)]
subs = []
for i, c in enumerate(chunks):
    t = text(c).rstrip(",.")
    a = max(0.0, c[0][1] - 0.05)
    nxt = chunks[i + 1][0][1] - 0.05 if i + 1 < len(chunks) else None
    b = nxt if nxt is not None and nxt - c[-1][2] < 0.6 else c[-1][2] + 0.3
    b = min(b, BODY - 0.1) if a < BODY else b
    subs.append({"texto": t, "entra": round(a, 3), "sale": round(b, 3)})
for i, s in enumerate(subs):                          # sin fundido si sigue a otro subtítulo sin pausa
    s["corte"] = i > 0 and abs(subs[i - 1]["sale"] - s["entra"]) < 0.02

# 2. Capas de texto renderizadas con Playwright ---------------------------------------------------
T = cfg["titulos"]; K = cfg["claves"]; Q = cfg["pregunta"]
CSS = """*{margin:0;padding:0;box-sizing:border-box}body{background:transparent}
:root{--oro:#d9ad52;--oro2:#f3d78c;--oro3:#9c6f1f;--crema:#f6ecd8}
.f{width:1080px;height:1920px;position:relative;overflow:hidden}
.s{position:absolute;left:80px;right:80px;bottom:372px;text-align:center;font-family:'Cormorant Garamond',serif;font-style:italic;
 font-weight:600;font-size:68px;line-height:1.12;color:#f8efdc;text-shadow:0 2px 5px rgba(0,0,0,.9),0 0 26px rgba(0,0,0,.8);text-wrap:balance}
.v{position:absolute;left:-60px;right:-60px;bottom:250px;height:400px;background:radial-gradient(50% 50% at 50% 50%,rgba(8,6,4,.6),rgba(8,6,4,.34) 55%,rgba(8,6,4,0) 100%)}
.tv{position:absolute;left:0;right:0;top:0;height:820px;background:linear-gradient(180deg,rgba(6,5,4,.78) 0%,rgba(6,5,4,.5) 45%,rgba(6,5,4,0) 100%)}
.tb{position:absolute;left:60px;right:60px;top:300px;text-align:center}
.lab{display:flex;align-items:center;justify-content:center;gap:26px;font-family:'Cinzel',serif;font-weight:500;font-size:30px;letter-spacing:.42em;padding-left:.42em;color:var(--oro2)}
.lab span{display:block;width:90px;height:1px;background:linear-gradient(90deg,transparent,var(--oro))}
.lab span:last-child{background:linear-gradient(90deg,var(--oro),transparent)}
.tit{margin-top:14px;padding-top:.12em;font-family:'Cormorant Garamond',serif;font-weight:600;font-size:106px;line-height:1.02;color:var(--crema);
 text-shadow:0 3px 18px rgba(0,0,0,.65);white-space:nowrap}
.big .tit{font-size:168px}
.tit em{font-style:italic;font-weight:500;color:var(--oro2)}
.cv{position:absolute;inset:0;background:radial-gradient(70% 45% at 50% 50%,rgba(6,5,4,.74),rgba(6,5,4,.45) 60%,rgba(6,5,4,.2) 100%)}
.kw{position:absolute;left:0;right:0;text-align:center;font-family:'Cinzel',serif;font-weight:500;font-size:74px;letter-spacing:.16em;padding-left:.16em;
 color:var(--oro2);text-shadow:0 3px 20px rgba(0,0,0,.7)}
.kw.c{color:var(--crema)}
.q{position:absolute;left:70px;right:70px;top:700px;text-align:center}
.q .lab{margin-bottom:26px}
.qt{font-family:'Cormorant Garamond',serif;font-weight:600;font-size:92px;line-height:1.08;color:var(--crema);text-shadow:0 3px 18px rgba(0,0,0,.7)}
.qt em{font-style:italic;font-weight:500;color:var(--oro2)}
.qp{position:absolute;left:0;right:0;top:1160px;text-align:center;font-family:'Outfit',sans-serif;font-weight:300;font-size:30px;letter-spacing:.24em;padding-left:.24em;color:var(--crema)}
.qp i{display:block;width:120px;height:1px;margin:0 auto 26px;background:linear-gradient(90deg,transparent,var(--oro),transparent)}"""
divs = []
for i, s in enumerate(subs):
    divs.append(f'<div class="f" id="s{i}"><div class="v"></div><div class="s">{s["texto"]}</div></div>')
for t in T:
    big = " big" if t["id"] == "gancho" else ""
    divs.append(f'<div class="f{big}" id="{t["id"]}"><div class="tv"></div><div class="tb"><div class="lab"><span></span>{t["etiqueta"]}<span></span></div>'
                f'<div class="tit">{t["titulo"]}</div></div></div>')
divs.append('<div class="f" id="kv"><div class="cv"></div></div>')
for n, (wd, _) in enumerate(K["palabras"]):
    top = 640 + n * 150
    divs.append(f'<div class="f" id="k{n}"><div class="kw{" c" if n % 2 else ""}" style="top:{top}px">{wd}</div></div>')
divs.append(f'<div class="f" id="q"><div class="cv"></div><div class="q"><div class="lab"><span></span>Y TÚ<span></span></div><div class="qt">{Q["texto"]}</div></div></div>')
divs.append(f'<div class="f" id="qp"><div class="qp"><i></i>{Q["pie"].upper()}</div></div>')
ids = [f"s{i}" for i in range(len(subs))] + [t["id"] for t in T] + ["kv"] + [f"k{n}" for n in range(len(K["palabras"]))] + ["q", "qp"]
(OUT / "textos.html").write_text(
    '<!doctype html><html lang="es"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@500'
    '&family=Cormorant+Garamond:ital,wght@0,600;1,500;1,600&family=Outfit:wght@300&display=swap" rel="stylesheet">'
    f"<style>{CSS}</style></head><body>{''.join(divs)}</body></html>")
capas = OUT / "capas"; capas.mkdir(exist_ok=True)
(OUT / "textos.js").write_text("""
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
 await p.goto('file://%s', { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
 for (const id of %s) await p.locator('#' + id).screenshot({ path: '%s/' + id + '.png', omitBackground: true });
 await b.close(); })();""" % (OUT / "textos.html", json.dumps(ids), capas))
subprocess.run(["node", str(OUT / "textos.js")], check=True)

# 3. Tarjeta final animada, fotograma a fotograma -------------------------------------------------
fin_dir = OUT / "fin"; fin_dir.mkdir(exist_ok=True)
n_fin = NT - NB
if len(list(fin_dir.glob("*.jpg"))) != n_fin:
    for f in fin_dir.glob("*.jpg"): f.unlink()
    (OUT / "fin.js").write_text("""
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
 await p.goto('file://%s', { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
 for (let i = 0; i < %d; i++) { await p.evaluate(t => render(t), i / %d);
   await p.screenshot({ path: '%s/f' + String(i).padStart(4, '0') + '.jpg', type: 'jpeg', quality: 95 }); }
 await b.close(); })();""" % (HERE / "marca_fin.html", n_fin, FPS, fin_dir))
    subprocess.run(["node", str(OUT / "fin.js")], check=True)

# 4. Mezcla: voz al frente, música CC0 por debajo y atenuada mientras se habla ---------------------
M = cfg["musica"]
ff("-i", VOZ, "-i", MUSICA, "-filter_complex",
   f"[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,"
   f"acompressor=threshold=-24dB:ratio=2.5:attack=10:release=150:makeup=2,apad=whole_dur={TOTAL},asplit=2[v][key];"
   f"[1:a]atrim=start={M['desde_s']},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=-15dB,"
   f"afade=t=out:st={TOTAL - 2.2}:d=2.2[m];"
   f"[m][key]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=500[md];"
   f"[v][md]amix=inputs=2:normalize=0,atrim=0:{TOTAL}[mix]", "-map", "[mix]", OUT / "premezcla.wav")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(OUT / "premezcla.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
mm = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
ff("-i", OUT / "premezcla.wav", "-af",
   f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}"
   f":measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample=48000", OUT / "mezcla.wav")

# 5. Composición final --------------------------------------------------------------------------
class Capa:
    def __init__(self, name, a, b, fin=0.22, fout=0.22):
        im = np.array(Image.open(capas / f"{name}.png").convert("RGBA"))
        ys, xs = np.nonzero(im[:, :, 3] > 0)
        self.y0, self.y1, self.x0, self.x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        c = im[self.y0:self.y1, self.x0:self.x1].astype(np.float32)
        self.rgb, self.al = c[:, :, :3], c[:, :, 3:] / 255.0
        self.a, self.b, self.fin, self.fout = a, b, fin, fout
    def alpha(self, t):
        if t < self.a or t >= self.b: return 0.0
        k = 1.0
        if self.fin: k = min(k, (t - self.a) / self.fin)
        if self.fout: k = min(k, (self.b - t) / self.fout)
        return max(0.0, min(1.0, k))
    def draw(self, fr, t):
        k = self.alpha(t)
        if k <= 0: return
        reg = fr[self.y0:self.y1, self.x0:self.x1].astype(np.float32)
        al = self.al * k
        fr[self.y0:self.y1, self.x0:self.x1] = (reg * (1 - al) + self.rgb * al + 0.5).astype(np.uint8)

capa = []
for t in T:
    capa.append(Capa(t["id"], t["entra"], t["sale"], 0.3, 0.3))
capa.append(Capa("kv", K["entra"], K["sale"], 0.3, 0.2))
for n, (_, tw) in enumerate(K["palabras"]):
    capa.append(Capa(f"k{n}", tw, K["sale"], 0.25, 0.2))
capa.append(Capa("q", Q["entra"], Q["sale"], 0.3, 0.0))
capa.append(Capa("qp", Q["pie_entra"], Q["sale"], 0.3, 0.0))
nxt_cut = [subs[i + 1]["corte"] if i + 1 < len(subs) else False for i in range(len(subs))]
for i, s in enumerate(subs):
    capa.append(Capa(f"s{i}", s["entra"], s["sale"], 0.0 if s["corte"] else 0.12, 0.0 if nxt_cut[i] else 0.15))

GRADE = ("eq=contrast=1.05:saturation=1.06:gamma=0.98,"
         "colorbalance=rs=0.03:bs=-0.035:rm=0.015:bm=-0.02:rh=0.012:bh=-0.025,vignette=PI/5.5")
(OUT / "lista.txt").write_text("".join(f"file '{PLANOS / (p['plano'] + '.mp4')}'\n" for p in edl["planos"]))
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "lista.txt"),
                        "-vf", GRADE, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
final = OUT / "exotico-secretos-del-mojito.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", str(OUT / "mezcla.wav"), "-vf", "noise=c0s=4:c0f=t+u,format=yuv420p", "-t", str(TOTAL),
                        "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-maxrate", "9M", "-bufsize", "18M", "-profile:v", "high",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)], stdin=subprocess.PIPE)
size = W * H * 3
for i in range(NB):
    buf = dec.stdout.read(size)
    if len(buf) < size:
        sys.exit(f"El cuerpo terminó antes de tiempo en el fotograma {i}")
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    t = i / FPS
    for c in capa:
        c.draw(fr, t)
    if i >= NB - 6:                                   # breve fundido a negro antes de la tarjeta
        fr = (fr.astype(np.float32) * ((NB - i) / 7.0)).astype(np.uint8)
    enc.stdin.write(fr.tobytes())
dec.stdout.close(); dec.wait()
for f in sorted(fin_dir.glob("f*.jpg")):
    enc.stdin.write(np.array(Image.open(f).convert("RGB")).tobytes())
enc.stdin.close(); enc.wait()
ff("-ss", "1.6", "-i", final, "-frames:v", "1", "-q:v", "2", OUT / "portada.jpg")
(HERE / "subtitulos.json").write_text(json.dumps(subs, ensure_ascii=False, indent=1))
print("LISTO", final, round(TOTAL, 2), "s,", len(subs), "subtítulos")
