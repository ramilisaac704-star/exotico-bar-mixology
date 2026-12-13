#!/usr/bin/env python3
"""Kit de efectos de sonido propio de EXÓTICO, sintetizado con código (sin licencias de terceros).

Uso:  /opt/estudio/bin/python herramientas/sfx_kit.py contenido/audio/efectos/kit-exotico
Genera ~22 efectos en MP3 192 kbps, 48 kHz estéreo, con pico a −1 dBFS.
Cambiar un efecto = editar su función y volver a ejecutar (el resultado es siempre el mismo: semillas fijas).
"""
import subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from pedalboard import Pedalboard, Reverb, Compressor, HighpassFilter

SR = 48000
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "kit-exotico")
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2026)


def t_(d): return np.arange(int(d * SR)) / SR
def ruido(d): return rng.standard_normal(int(d * SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, btype="low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype="high", fs=SR, output="sos"), x)
def env_ar(n, a, r, curva=1.6):  # ataque/relajación en fracciones
    u = np.linspace(0, 1, n); e = np.where(u < a, u / max(a, 1e-6), np.clip((1 - u) / max(1 - a, 1e-6), 0, 1))
    return e ** curva
def campana(f, d, parciales=((1, 1, 2.6), (1.6, .6, 3.4), (2.52, .35, 4.5), (3.17, .2, 6))):
    t = t_(d); return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in parciales)
def barrido_bp(x, f0, f1, ancho=0.6, pasos=48):  # filtro de banda que se mueve (whoosh)
    y = np.zeros_like(x); n = len(x); trozo = n // pasos + 1
    for i in range(pasos):
        k = i / (pasos - 1); fc = f0 * (f1 / f0) ** k
        seg = bp(x, fc * (1 - ancho / 2), min(fc * (1 + ancho / 2), SR / 2 - 100))
        w = np.zeros(n); a, b = max(0, i * trozo - trozo), min(n, i * trozo + 2 * trozo)
        w[a:b] = np.hanning(b - a); y += seg * w
    return y
def estereo(m, pan=None):
    if pan is None: return np.stack([m, m], 1)
    p = np.clip(pan, -1, 1); return np.stack([m * np.sqrt((1 - p) / 2), m * np.sqrt((1 + p) / 2)], 1)
def sala(x, size=0.6, wet=0.3):
    return Pedalboard([Reverb(room_size=size, wet_level=wet, dry_level=1 - wet * 0.5, width=1.0)])(x.T.astype(np.float32), SR).T


def guardar(nombre, x, cola=0.0):
    if x.ndim == 1: x = estereo(x)
    if cola: x = np.vstack([x, np.zeros((int(cola * SR), 2))])
    x = x / (np.abs(x).max() + 1e-9) * 10 ** (-1 / 20)
    n = int(0.004 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; x[-n:] *= np.linspace(1, 0, n)[:, None]
    raw = OUT / (nombre + ".f32"); raw.write_bytes(x.astype(np.float32).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw),
                    "-c:a", "libmp3lame", "-b:a", "192k", str(OUT / (nombre + ".mp3"))], check=True)
    raw.unlink(); print("  ", nombre)


# ---------- transiciones ----------
def whoosh(d, f0, f1, pan0=-0.8, pan1=0.8):
    x = barrido_bp(ruido(d), f0, f1) * env_ar(int(d * SR), 0.55, 0.45, 1.8)
    pan = np.linspace(pan0, pan1, len(x)); return estereo(x, pan)
guardar("transicion-whoosh-suave", whoosh(1.3, 250, 2400))
guardar("transicion-whoosh-rapido", whoosh(0.6, 400, 4200))
guardar("transicion-swoosh-brillante", whoosh(0.9, 1500, 9000, 0.6, -0.6) + estereo(0.15 * hp(ruido(0.9), 7000) * env_ar(int(0.9 * SR), 0.5, 0.5)))
def riser(d):
    t = t_(d); k = t / d
    tono = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * k ** 2)) / SR) for f in (110, 165, 220.5))
    x = 0.5 * tono + barrido_bp(ruido(d), 300, 8000, 0.8)
    return sala(estereo(x * k ** 2.2), 0.7, 0.25)
guardar("transicion-riser-tension", riser(3.0))
guardar("transicion-riser-corto", riser(1.5))
rs = barrido_bp(ruido(1.6), 600, 5000) * np.exp(-t_(1.6) * 3)
guardar("transicion-reverse-swell", sala(estereo(rs), 0.85, 0.5)[::-1])

# ---------- impactos ----------
def boom(d, f0=110, f1=38, ruido_g=0.4):
    t = t_(d); f = f1 + (f0 - f1) * np.exp(-t * 9)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + ruido_g * lp(ruido(d), 900) * np.exp(-t * 22)
    return x
guardar("impacto-grave", sala(estereo(boom(2.2)), 0.8, 0.3))
met = sum(np.sin(2 * np.pi * f * t_(2.5)) * np.exp(-t_(2.5) * k) for f, k in ((347, 3), (523, 4), (811, 5), (1290, 7)))
guardar("impacto-cinematico", sala(estereo(boom(2.5) + 0.25 * met), 0.9, 0.4))
guardar("impacto-golpe-seco", estereo(boom(0.45, 160, 60, 0.6)))
guardar("impacto-sub-drop", estereo(np.sin(2 * np.pi * np.cumsum(80 * (30 / 80) ** (t_(1.6) / 1.6)) / SR) * env_ar(int(1.6 * SR), 0.02, 0.98, 1.2)))

# ---------- brillos y textos ----------
d = 1.6; x = np.zeros(int(d * SR))
for i in range(36):
    t0 = rng.uniform(0, 1.1); f = rng.uniform(2200, 7000); g = campana(f, 0.5, ((1, 1, 9), (2.01, .3, 14))) * rng.uniform(0.3, 1)
    a = int(t0 * SR); x[a:a + len(g)] += g[:len(x) - a]
guardar("brillo-destello-magico", sala(estereo(x * env_ar(len(x), 0.15, 0.85, 1.0)), 0.6, 0.35))
guardar("brillo-ding-oro", sala(estereo(campana(1318.5, 2.2) + 0.5 * campana(1975.5, 2.2)), 0.6, 0.3))
pop = np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t_(0.12) * 30) + 250) / SR) * np.exp(-t_(0.12) * 40)
guardar("texto-pop", estereo(pop))
guardar("texto-click-suave", estereo(bp(ruido(0.05), 2500, 6000) * np.exp(-t_(0.05) * 120)))
guardar("texto-tecla", estereo(bp(ruido(0.07), 1200, 4000) * np.exp(-t_(0.07) * 80) + 0.4 * np.sin(2 * np.pi * 180 * t_(0.07)) * np.exp(-t_(0.07) * 60)))

# ---------- barra ----------
def tintineo(f, g=1.0):  # golpe de hielo/vidrio: parciales inarmónicos muy cortos
    return g * campana(f, 0.35, ((1, 1, 22), (2.32, .5, 30), (3.86, .3, 40), (5.4, .15, 55)))
d = 1.6; x = np.zeros(int(d * SR))
for t0 in (0.0, 0.11, 0.19, 0.42, 0.55, 0.8, 1.02):
    g = tintineo(rng.uniform(1800, 3600), rng.uniform(0.4, 1)); a = int(t0 * SR); x[a:a + len(g)] += g[:len(x) - a]
x += 0.08 * bp(ruido(d), 900, 4000) * env_ar(len(x), 0.05, 0.95, 2)
guardar("barra-hielo-en-vaso", sala(estereo(x), 0.3, 0.2))
v1 = campana(2093, 2.4); v2 = campana(2167, 2.4)
guardar("barra-brindis-copas", sala(np.stack([v1 + 0.6 * v2, 0.6 * v1 + v2], 1), 0.5, 0.25))
d = 3.0; x = np.zeros(int(d * SR))
for i in range(900):
    t0 = rng.uniform(0, d - 0.01); f = rng.uniform(2500, 9000); n = int(0.004 * SR)
    a = int(t0 * SR); x[a:a + n] += np.sin(2 * np.pi * f * np.arange(n) / SR) * np.exp(-np.arange(n) / n * 6) * rng.uniform(0.1, 1)
x += 0.05 * hp(ruido(d), 5000)
guardar("barra-burbujas-fizz", estereo(x * env_ar(len(x), 0.08, 0.92, 0.8)))
d = 2.6; t = t_(d); golpes = np.zeros(len(t))
for k in range(int(d * 7)):
    a = max(0, int((k / 7 + rng.uniform(-0.01, 0.01)) * SR)); n = int(0.09 * SR)
    if a + n < len(t):
        golpes[a:a + n] += bp(ruido(0.09), 1500, 7000)[:n] * np.exp(-np.arange(n) / n * 5) * (1 if k % 2 else 0.7)
        for j in range(5):  # hielo golpeando dentro
            b = a + int(rng.uniform(0, 0.05) * SR); g = tintineo(rng.uniform(2200, 4200), 0.25)[: int(0.06 * SR)]
            golpes[b:b + len(g)] += g[: len(t) - b]
guardar("barra-coctelera", estereo(golpes * env_ar(len(t), 0.04, 0.96, 0.5)))
d = 3.2; t = t_(d); x = np.zeros(len(t)); base = lp(ruido(d), 2500)
for i in range(60):  # gorgoteo que sube de tono mientras se llena
    k = i / 60; fc = 280 + 650 * k + rng.uniform(-40, 40); a = int(k * (d - 0.25) * SR); n = int(0.25 * SR)
    x[a:a + n] += bp(base[a:a + n], fc * 0.8, fc * 1.25) * np.hanning(n) * 2.2
x += 0.35 * bp(base, 300, 1800)
guardar("barra-servir-liquido", estereo(x * env_ar(len(t), 0.06, 0.94, 0.6)))
pc = np.sin(2 * np.pi * np.cumsum(420 * np.exp(-t_(0.5) * 18) + 160) / SR) * np.exp(-t_(0.5) * 25)
guardar("barra-destapar-corcho", estereo(pc + 0.3 * hp(ruido(0.5), 3000) * np.exp(-t_(0.5) * 6)))
guardar("barra-vapor-nitrogeno", estereo(hp(ruido(3.0), 2500) * env_ar(int(3.0 * SR), 0.35, 0.65, 1.4) + 0.3 * bp(ruido(3.0), 300, 900) * env_ar(int(3.0 * SR), 0.3, 0.7)))
print("Kit generado en", OUT)
