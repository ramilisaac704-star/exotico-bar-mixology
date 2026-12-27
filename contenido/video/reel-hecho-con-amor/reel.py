#!/usr/bin/env python3
"""Reel «Hecho con amor»: 29 s, cálido y pausado, con las tomas 4K de dos servicios privados
(la barra de la peluquería y el servicio en casa de la clienta). Cámara lenta interpolada, fundidos
encadenados en cada compás de «Dreamer» (Kevin MacLeod) y frases cortas en cursiva.
Uso: python reel.py <scratch> <fuentes> <sello.png> <dreamer.mp3> <salida.mp4>"""
import subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SCR, FONTS, SELLO, MUS, SAL = [Path(a) for a in sys.argv[1:6]]
W, H, FPS = 1080, 1920, 30
B = 0.6037; C = 4 * B; T0 = 0.07                  # pulso y compás de «Dreamer»; primer golpe del tema
SRC = {"pq": "pq/drive/20260621_220247.mp4", "d2": "dj/drive/IMG_5682.MOV.mp4",
       "d3": "dj/drive/IMG_5683.MOV.mp4", "d4": "dj/drive/IMG_5684.MOV.mp4"}
#  fuente, entrada, velocidad, zoom, cx, cy, compases, frase
P = [("pq", 3.0,   0.6, 1.70, 0.50, 0.30, 1, "Cada cóctel"),
     ("d2", 20.0,  0.6, 1.30, 0.62, 0.55, 1, "empieza mucho antes"),
     ("pq", 15.0,  0.6, 1.70, 0.50, 0.30, 1, "de llegar a tu mano."),
     ("d3", 0.0,   0.7, 1.15, 0.50, 0.40, 1, ""),
     ("d2", 108.5, 0.6, 1.20, 0.50, 0.30, 1, "Se hace con calma,"),
     ("d4", 1.0,   0.5, 1.10, 0.50, 0.35, 1, "con técnica…"),
     ("pq", 48.5,  0.7, 1.70, 0.50, 0.30, 1, "y con amor."),
     ("d3", 48.5,  0.7, 1.15, 0.50, 0.45, 1, ""),
     ("d4", 8.0,   0.6, 1.10, 0.50, 0.50, 1, "Para ti."),
     ("pq", 56.0,  0.8, 1.60, 0.50, 0.30, 3, "")]
INI = np.cumsum([0] + [p[6] * C for p in P]); TOTAL = INI[-1]; NT = round(TOTAL * FPS)
K = 12                                             # fotogramas de cada fundido
GRADO = ("eq=contrast=1.06:saturation=1.05:gamma=0.98,curves=all='0/0 0.06/0.035 0.25/0.22 0.5/0.5 0.75/0.78 0.94/0.94 1/0.97',"
         "colorbalance=rs=0.03:bs=-0.04:rm=0.04:bm=-0.04:rh=0.05:gh=0.02:bh=-0.06,unsharp=5:5:0.35:5:5:0.0")

def toma(p, n):
    s, t0, vel, z, cx, cy = p[:6]
    f = [f"trim=start={t0}:duration={n / FPS * vel + 0.5}", "setpts=PTS-STARTPTS",
         f"crop='iw/{z}':'ih/{z}':'(iw-ow)*{cx}':'(ih-oh)*{cy}'", f"scale={W}:{H}:flags=lanczos"]
    if vel < 1:
        f += [f"minterpolate=fps={FPS / vel:.3f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", f"setpts=PTS/{vel}"]
    f += [f"fps={FPS}", GRADO, "tpad=stop_mode=clone:stop_duration=3"]
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(SCR / SRC[s]), "-vf", ",".join(f), "-frames:v", str(n),
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, H, W, 3)

ORO_C, ORO, ORO_O, CREMA = (243, 215, 140), (217, 173, 82), (156, 111, 31), (247, 238, 222)
def fuente(n, t):
    return ImageFont.truetype(str(FONTS / n), t)
def capa(txt, f, oro=False, esp=0, col=CREMA):
    w = int(sum(f.getlength(c) for c in txt) + esp * max(len(txt) - 1, 0)) + 80; a, d = f.getmetrics()
    m = Image.new("L", (w, a + d + 80), 0); dr = ImageDraw.Draw(m); x = 40
    for c in txt: dr.text((x, 40), c, font=f, fill=255); x += f.getlength(c) + esp
    if oro:
        t = np.linspace(0, 1, m.size[1])[:, None]; c1, c2, c3 = map(np.array, (ORO_C, ORO, ORO_O))
        cc = np.where(t < .5, c1 + (c2 - c1) * t / .5, c2 + (c3 - c2) * (t - .5) / .5)
        rgb = np.broadcast_to(cc[:, None, :], (m.size[1], w, 3)).astype(np.uint8)
    else:
        rgb = np.full((m.size[1], w, 3), col, np.uint8)
    img = Image.fromarray(np.dstack([rgb, np.array(m)]), "RGBA")
    som = Image.new("RGBA", img.size, (0, 0, 0, 0))
    som.putalpha(m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(min(255, v * 1.3))))
    som.alpha_composite(img)
    out = np.zeros((som.size[1], W, 4), np.uint8); x0 = (W - w) // 2; out[:, x0:x0 + w] = np.array(som)
    return out
def pegar(fr, a, y, al):
    if al <= 0.003: return
    y0, y1 = max(0, y), min(H, y + a.shape[0]); s = a[y0 - y:y1 - y]
    k = s[..., 3:4].astype(np.float32) / 255 * al
    fr[y0:y1] = (fr[y0:y1] * (1 - k) + s[..., :3][..., ::-1] * k).astype(np.uint8)
ease = lambda x: (lambda x: x * x * (3 - 2 * x))(min(max(x, 0.0), 1.0))

fF, fCi, fT, fS, fP = (fuente("CormorantItalic.ttf", 104), fuente("CormorantItalic.ttf", 92), fuente("Cinzel.ttf", 70),
                       fuente("Outfit.ttf", 34), fuente("CormorantItalic.ttf", 50))
FR = [capa(p[7], fF) if p[7] else None for p in P]
sello = np.array(Image.open(SELLO).convert("RGBA").resize((280, 280), Image.LANCZOS))
SELLO_A = np.zeros((280, W, 4), np.uint8); SELLO_A[:, (W - 280) // 2:(W + 280) // 2] = sello
T_C = INI[-2] + C * 0.75                           # entra el cierre
CIERRE = [(SELLO_A, 500, 0.0), (capa("Hecho con amor", fCi, oro=True), 830, 0.35),
          (capa("EXÓTICO", fT, oro=True, esp=16), 990, 0.8), (capa("BAR & MIXOLOGY", fS, esp=10), 1095, 1.0),
          (capa("No solo preparo cócteles. Creo experiencias.", fP), 1240, 1.6),
          (capa("@exotico_mixology  ·  829-320-9581", fS, esp=2), 1380, 2.1)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = (1 - 0.5 * np.clip((((xx - W / 2) / (W * .6)) ** 2 + ((yy - H * .5) / (H * .58)) ** 2) - .3, 0, 1))[..., None]
BAJO = (1 - 0.42 * np.clip((yy - 1100) / 500, 0, 1) * np.clip((1750 - yy) / 200, 0, 1))[..., None]
rng = np.random.default_rng(3); GR = [rng.normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]

F0 = [round(t * FPS) for t in INI]
tomas = [toma(p, F0[i + 1] - F0[i] + K) for i, p in enumerate(P)]
print("tomas listas", flush=True)
aud = SAL.with_suffix(".wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{T0}", "-t", f"{TOTAL}", "-i", str(MUS), "-af",
                f"afade=t=in:d=0.8,afade=t=out:st={TOTAL - 2.2}:d=2.2,loudnorm=I=-14:TP=-1.5", "-ar", "48000", str(aud)], check=True)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", str(aud), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac",
                        "-b:a", "256k", "-movflags", "+faststart", "-shortest", str(SAL)], stdin=subprocess.PIPE)
def cuadro(i, j):
    n = F0[i + 1] - F0[i] + K; fr = tomas[i][min(j, len(tomas[i]) - 1)].astype(np.float32)
    z = 1 + 0.05 * j / n                           # acercamiento lento y continuo
    return cv2.warpAffine(fr, np.float32([[z, 0, W / 2 - z * W / 2], [0, z, H / 2 - z * H / 2]]), (W, H), borderMode=cv2.BORDER_REFLECT)
for f in range(NT):
    i = max(k for k in range(len(P)) if F0[k] <= f); j = f - F0[i]; t = f / FPS
    x = cuadro(i, j + K // 2)
    if i > 0 and j < K // 2:                       # fundido centrado en el golpe del compás
        w = ease((j + K // 2) / K); x = cuadro(i - 1, F0[i] - F0[i - 1] + K // 2 + j) * (1 - w) + x * w
    elif i < len(P) - 1 and F0[i + 1] - f <= K // 2:
        w = ease((K // 2 - (F0[i + 1] - f)) / K); x = x * (1 - w) + cuadro(i + 1, K // 2 - (F0[i + 1] - f)) * w
    luz = cv2.resize(np.clip(x - 170, 0, None), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    x += cv2.resize(cv2.GaussianBlur(luz, (0, 0), 4), (W, H)) * 0.5      # brillo suave en las luces
    x *= VIG; x *= BAJO
    if t >= T_C:
        k = ease((t - T_C) / 1.2)
        peq = cv2.GaussianBlur(cv2.resize(x, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 6)
        x = x * (1 - k) + cv2.resize(peq, (W, H)) * k; x *= 1 - 0.7 * k
    x += cv2.resize(GR[f % 6], (W, H))[..., None] * 2.5
    x *= ease(t / 0.8) * (1 - ease((t - (TOTAL - 0.8)) / 0.8))
    fr = np.clip(x, 0, 255).astype(np.uint8)
    if FR[i] is not None:                          # frase: aparece con suavidad y sube un poco
        a = ease((j / FPS - 0.25) / 0.5) * (1 - ease((j / FPS - (C - 0.45)) / 0.4))
        pegar(fr, FR[i], 1340 + int(18 * (1 - ease((j / FPS - 0.25) / 0.6))), a)
    for c, y, te in CIERRE:
        if t >= T_C + te:
            pegar(fr, c, y + int(12 * (1 - ease((t - T_C - te) / 0.6))), ease((t - T_C - te) / 0.6) * (1 - ease((t - (TOTAL - 0.8)) / 0.8)))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait(); aud.unlink(); print("LISTO", SAL)
