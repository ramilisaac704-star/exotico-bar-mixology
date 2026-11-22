#!/usr/bin/env python3
"""Montaje «Noir & Oro»: etalonaje selectivo (solo las bebidas en color), tríptico, tipografía
animada fotograma a fotograma, tarjeta final y banda sonora con el groove anclado al bombo.

Uso: python montar.py <carpeta_planos> <musica.mp3> <carpeta_fuentes> <carpeta_salida>
Ejecutar con el Python de ComfyUI (numpy, opencv) y con librosa/soundfile/scipy disponibles.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, cv2

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from noir import grade, curve_at  # noqa: E402

PLANOS, MUSIC, SRCDIR, OUT = (Path(p).resolve() for p in sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "planos.json").read_text())
edl = json.loads((HERE / "edl.json").read_text())
FPS, W, H, BEAT = edl["fps"], 1080, 1920, edl["beat"]
BODY, END = edl["cuerpo_s"], edl["fin_s"]
TOTAL = BODY + END
NB, NT = round(BODY * FPS), round(TOTAL * FPS)
P = {p["id"]: p for p in cfg["planos"]}
E = {e["plano"]: e for e in edl["planos"]}
HIT = E["cabeza"]["entra"]
MANO = "/root/ComfyUI/.venv/bin/python"

def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)

# 1. Cuerpo: decodifica cada plano, etalona y compone el tríptico ------------------------------
GAP = 10
PW = (W - 2 * GAP) // 3
def reader(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                            stdout=subprocess.PIPE)
def read(proc):
    raw = proc.stdout.read(W * H * 3)
    return None if len(raw) < W * H * 3 else np.frombuffer(raw, np.uint8).reshape(H, W, 3)

body = OUT / "cuerpo.mp4"
if not body.exists():
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p", str(body)],
                           stdin=subprocess.PIPE)
    order = [e["plano"] for e in edl["planos"]]
    files = {pid: PLANOS / f"{i:02d}_{pid}.mp4" for i, pid in enumerate(order)}
    trip = ["t_chorro", "t_prepara", "t_jugo"]
    for pid in order:
        if pid in trip[1:]:
            continue
        e = E[pid]; n = round(e["sale"] * FPS) - round(e["entra"] * FPS)
        if pid == "t_chorro":
            procs = [reader(files[t]) for t in trip]
            for k in range(n):
                frame = np.zeros((H, W, 3), np.uint8)
                for j, (t, pr) in enumerate(zip(trip, procs)):
                    fr = read(pr)
                    if fr is None:
                        continue
                    cy = P[t].get("panel_y", H // 2)
                    y0 = int(np.clip(cy - H * 0.78 / 2, 0, H - int(H * 0.78)))
                    crop = fr[:, (W - PW) // 2:(W - PW) // 2 + PW]                # tira central del plano
                    a = min(1.0, max(0.0, (k - j * 4) / 8))                       # entran escalonados
                    x = j * (PW + GAP)
                    frame[:, x:x + PW] = (grade(crop, 0.0) * a).astype(np.uint8)
                frame[:, PW:PW + GAP] = frame[:, 2 * PW + GAP:2 * PW + 2 * GAP] = (8, 30, 52)   # filos oscuros dorados
                enc.stdin.write(frame.tobytes())
            for pr in procs:
                pr.stdout.close(); pr.wait()
            print("tríptico", n, "fotogramas", flush=True)
            continue
        pr = reader(files[pid]); curve = P[pid].get("color", [[0, 0], [1, 0]])
        for k in range(n):
            fr = read(pr)
            if fr is None:
                break
            enc.stdin.write(grade(fr, float(curve_at(curve, k / max(n - 1, 1)))).tobytes())
        pr.stdout.close(); pr.wait()
        print("etalonado", pid, n, flush=True)
    enc.stdin.close(); enc.wait()

# 2. Capa de tipografía animada (PNG con transparencia por fotograma) --------------------------
T = {"marca": [HIT], "p1": [E["botellas"]["entra"] + 0.02, E["pecho"]["sale"] - 0.05],
     "p2": [E["t_chorro"]["entra"] + 0.1, E["t_chorro"]["sale"] - 0.05],
     "p3": [E["lanza"]["entra"] + 0.05, E["brazo"]["sale"] - 0.05],
     "p4": [E["entrega"]["entra"] + 0.3, E["risa"]["sale"] - 0.05], "fin": [BODY]}
tl = OUT / "tl"; tl.mkdir(exist_ok=True)
if len(list(tl.glob("*.png"))) != NT:
    (OUT / "tl.js").write_text("""
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
 await p.goto('file://%s', { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
 await p.evaluate(t => { T = t; }, %s);
 for (let i = 0; i < %d; i++) { await p.evaluate(t => render(t), i / %d);
   await p.screenshot({ path: '%s/' + String(i).padStart(4, '0') + '.png', omitBackground: true }); }
 await b.close(); })();""" % (HERE / "timeline.html", json.dumps(T), NT, FPS, tl))
    subprocess.run(["node", str(OUT / "tl.js")], check=True)

# 3. Sonido ---------------------------------------------------------------------------------------
import soundfile as sf, librosa
from scipy.signal import butter, sosfilt
SR = 48000; N = int(TOTAL * SR); mix = np.zeros((N, 2)); rng = np.random.default_rng(8)
def tt(d): return np.arange(int(d * SR)) / SR
def band(x, lo=None, hi=None):
    sos = (butter(4, [lo, hi], btype="band", fs=SR, output="sos") if lo and hi else
           butter(4, lo, btype="high", fs=SR, output="sos") if lo else butter(4, hi, btype="low", fs=SR, output="sos"))
    return sosfilt(sos, x, axis=0)
def place(sig, at, g, pan=0.0):
    i = int(at * SR)
    if i < 0: sig = sig[-i:]; i = 0
    s = sig[: max(0, N - i)]; l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(s), 0] += s * g * l; mix[i:i + len(s), 1] += s * g * r

# Música: la entrada del bajo (medida en la pista) cae en el corte a la coctelera
y, sr0 = librosa.load(MUSIC, sr=22050, mono=True, duration=30)
Sg = np.abs(librosa.stft(y, hop_length=128)); fq = librosa.fft_frequencies(sr=sr0)
kick = np.maximum(0, np.diff(Sg[fq < 150].sum(0), prepend=0)); tk = librosa.frames_to_time(np.arange(len(kick)), sr=sr0, hop_length=128)
ref = cfg["musica_entrada_s"]
ph = max(np.linspace(ref - BEAT / 2, ref + BEAT / 2, 60), key=lambda p: np.mean([kick[np.argmin(abs(tk - (p + k * BEAT)))] for k in range(24)]))
offset = ph - HIT
mus, _ = librosa.load(MUSIC, sr=SR, mono=False, offset=max(0, offset), duration=TOTAL + 0.5)
mus = mus.T[:N]
if offset < 0: mus = np.vstack([np.zeros((int(-offset * SR), 2)), mus])[:N]
if len(mus) < N: mus = np.vstack([mus, np.zeros((N - len(mus), 2))])
ih = int(HIT * SR); xf = int(0.08 * SR)
intro = band(mus[:ih + xf], hi=700) * 1.3                           # antes del golpe: música filtrada, lejana
w = np.ones(ih + xf); w[ih:] = np.linspace(1, 0, xf)
mus[:ih + xf] = intro * w[:, None] + mus[:ih + xf] * (1 - w)[:, None]
# Tríptico: medio compás de música filtrada (respiración) antes de volver con todo
a, z = int(E["t_chorro"]["entra"] * SR), int((E["t_chorro"]["sale"] - 0.25) * SR)
k = np.ones(N); r = int(0.15 * SR)
k[a:z] = 0; k[a - r:a] = np.linspace(1, 0, r); k[z:z + r] = np.linspace(0, 1, r)
mus = mus * k[:, None] + band(mus, hi=900) * 1.2 * (1 - k)[:, None]
# Final: filtro hacia graves y desvanecido sobre la tarjeta
kf = np.clip((np.arange(N) / SR - BODY) / 1.2, 0, 1)[:, None]
mus = mus * (1 - kf) + band(mus, hi=420) * 1.4 * kf
fo = np.clip(1 - (np.arange(N) / SR - BODY - 0.8) / (END - 0.8), 0, 1) ** 1.2
mix += mus * (0.85 * fo)[:, None]

# Sonido real de hielo y metal en los planos a velocidad normal
for pid in ("cabeza", "jugo", "doble", "pecho", "agitado", "entrega"):
    e, p = E[pid], P[pid]; d = e["sale"] - e["entra"]
    wav = OUT / f"_amb_{pid}.wav"
    ff("-ss", p["src"], "-t", d, "-i", SRCDIR / cfg["fuentes"][p["fuente"]], "-vn", "-ac", "1", "-ar", SR,
       "-af", "highpass=f=2500,highpass=f=2500,lowpass=f=11000", wav)
    x, _ = sf.read(wav); x = x[: int(d * SR)]
    rr = int(0.02 * SR); x[:rr] *= np.linspace(0, 1, rr); x[-rr:] *= np.linspace(1, 0, rr)
    place(x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.03, e["entra"], 1.0)

# Efectos
x = tt(HIT); u = x / HIT                                                    # subida bajo el gancho
place(band(rng.standard_normal(len(x)), 800, 9000) * u ** 2.8 * np.minimum(1, (1 - u) * 60), 0, 0.2)
for at, g in ((HIT, 0.55), (E["lanza"]["entra"], 0.35), (BODY, 0.45)):    # golpes graves
    x = tt(2.0); f = 42 + 40 * np.exp(-x / 0.08)
    place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.5), at, g)
    place(band(rng.standard_normal(len(x)), None, 200) * np.exp(-x / 0.05), at, g * 0.7)
for t_ in [T[k_][0] for k_ in ("p1", "p2", "p3", "p4")]:                     # golpe metálico de cada palabra
    x = tt(0.9); s_ = np.zeros(len(x))
    for fq_, tau in ((180, 0.3), (412, 0.22), (1210, 0.12), (2870, 0.06)):
        s_ += np.sin(2 * np.pi * fq_ * x) * np.exp(-x / tau)
    place(s_ / 3 + band(rng.standard_normal(len(x)), 3000, 9000) * np.exp(-x / 0.01) * 0.4, t_, 0.11)
for pid in ("lanza", "arriba", "alto"):                                     # aire al entrar en cámara lenta
    e, v = E[pid], P[pid]["vel"]; u0 = next(uu for uu, s in v if s < 0.9)
    at = e["entra"] + u0 * (e["sale"] - e["entra"]); d = 0.6; x = tt(d); w_ = x / d
    place(band(rng.standard_normal(len(x)), 400, 7000) * np.sin(np.pi * w_) ** 2 * (0.4 + 0.6 * w_), at - 0.45, 0.1, pan=0.25)
x = tt(1.2); u = x / 1.2                                                    # swell hacia la vuelta del color
place(band(rng.standard_normal(len(x)), 300, 6000) * u ** 3 * np.minimum(1, (1 - u) * 30), E["entrega"]["entra"] + 0.2, 0.12)
x = tt(2.6); sh = np.zeros(len(x))
for fq_ in (2093, 2637, 3136, 3951, 5274):
    on = rng.uniform(0, 0.25); sh += np.sin(2 * np.pi * fq_ * x) * np.where(x > on, np.exp(-(x - on) / 1.0), 0)
place(sh / 5, BODY + 0.1, 0.07)
mix = np.tanh(mix * 1.08) / np.tanh(1.08)
sf.write(OUT / "audio.wav", mix, SR)

# 4. Exportación ----------------------------------------------------------------------------------
def export(with_text, name):
    vf_body = (f"[0:v]trim=duration={BODY},setpts=PTS-STARTPTS,"
               f"eq=brightness=0.2:enable='between(t,{HIT:.3f},{HIT + 0.034:.3f})',"
               f"eq=brightness=0.1:enable='between(t,{HIT + 0.034:.3f},{HIT + 0.067:.3f})',"
               f"noise=c0s=6:c0f=t+u,vignette=PI/5.4,"
               f"tpad=stop_mode=add:stop_duration={END}:color=0x050403[base]")
    inputs = ["-i", OUT / "cuerpo.mp4", "-framerate", FPS, "-i", tl / "%04d.png", "-i", OUT / "audio.wav"]
    fc = vf_body + ";[1:v]format=rgba[txt];[base][txt]overlay=format=auto,format=yuv420p[v]" if with_text else vf_body
    if not with_text:
        # versión limpia: solo la tarjeta final (fotogramas de la tarjeta sin las palabras)
        fc += f";[1:v]format=rgba,trim=start={BODY},setpts=PTS-STARTPTS,tpad=start_duration={BODY}:color=0x00000000[fin];[base][fin]overlay=format=auto,format=yuv420p[v]"
    fc += f";[2:a]loudnorm=I=-14:TP=-1.5:LRA=9,aresample={SR}[a]"
    ff(*inputs, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", TOTAL, "-r", FPS,
       "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-maxrate", "14M", "-bufsize", "28M", "-profile:v", "high",
       "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", OUT / name)

export(True, "exotico-noir.mp4")
export(False, "exotico-noir-sin-textos.mp4")
(HERE / "mezcla.json").write_text(json.dumps({"musica": MUSIC.name, "musica_desde_s": round(offset, 3), "entrada_bajo_s": HIT,
    "total_s": round(TOTAL, 3), "textos": T}, ensure_ascii=False, indent=2))
print("LISTO", round(TOTAL, 2), "s · música desde", round(offset, 2), "s")
