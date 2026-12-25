#!/usr/bin/env python3
"""Mezcla del reel del evento (v5, la misma de la v2, la v3 y la v4): la narración manda; tres temas que siguen la energía del video. Final a -14 LUFS.

Uso: python audio.py <voz.mp3> <carpeta_musica> <salida.wav>

Música (Kevin MacLeod, CC BY 4.0). Segundo del video = segundo del tema + desfase (montaje.json → musica):
- «Rollin at 5» (103 BPM): gancho, traslado, llegada y ambiente, hasta «una barra no tiene por qué ser aburrida».
- «Volatile Reaction» (152 BPM): entra con su subida en «Y cuando llega el momento» y su drop cae justo en
  «Un poquito de espectáculo». Acompaña todo el flair, la disciplina y «Un lanzamiento por aquí…».
- «Heroic Age» (129 BPM): entra suave en «Y si todavía no me conocen» (presentación y retrospectiva) y el tema
  completo arranca en «Porque cada evento representa…», hasta el cierre.
Sin whoosh, risers ni ningún sonido de transición (el dueño los encontró molestos). Sin efectos añadidos.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import pyloudnorm as pyln
import soundfile as sf

HERE = Path(__file__).resolve().parent
VOZ, MUS, OUT = [Path(a) for a in sys.argv[1:4]]
cfg = json.loads((HERE / "montaje.json").read_text())
OFF, TOTAL = cfg["voz_offset"], cfg["total"]
M = cfg["musica"]
SR = 48000; N = int(TOTAL * SR)
med = pyln.Meter(SR)
db = lambda v: 10 ** (v / 20)
tt = np.arange(N) / SR

def dec(f, ss=0.0, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + ["-i", str(f), "-vn"] + \
          (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()

def poner(dst, x, t0, g=1.0):
    i = int(round(t0 * SR))
    if i >= N: return
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    dst[i:i + n] += x[:n] * g

def curva(puntos):
    """Automatización en dB por tiempo de video: [(t, dB), ...] con interpolación lineal."""
    return np.interp(tt, [p[0] for p in puntos], [p[1] for p in puntos])

def rampa(t0, t1):
    """0 antes de t0, 1 después de t1, curva suave entre medias."""
    x = np.clip((tt - t0) / max(t1 - t0, 1e-3), 0, 1)
    return x * x * (3 - 2 * x)

# 1. Voz (sin tocar velocidad, tono ni palabras)
LIMPIA = "highpass=f=75,deesser=i=0.35,acompressor=threshold=0.125:ratio=2.2:attack=12:release=160:makeup=1.6,alimiter=limit=0.95:level=false"
voz = np.zeros((N, 2), np.float32); poner(voz, dec(VOZ, af=LIMPIA), OFF)
LV = med.integrated_loudness(voz[int(OFF * SR):int((OFF + 142) * SR)])
env = np.abs(sosfilt(butter(2, 7, fs=SR, output="sos"), np.abs(voz.mean(1))))
habla = np.clip(env / (env.max() * 0.22), 0, 1)
PASO = SR // 100
h = maximum_filter1d(habla[::PASO], size=80)
h = uniform_filter1d(uniform_filter1d(h, size=40), size=40)
habla = np.interp(np.arange(N), np.arange(len(h)) * PASO, h)
duck = 1 - 0.35 * habla

def tema(nombre, off, ini, fin, ref, base, nivel, f_in, f_out):
    """Coloca un tema: segundo del video = segundo del tema + off; ref = tramo (s del tema) para medir su volumen."""
    x = dec(MUS / nombre, ss=max(ini - off, 0.0), t=fin - ini + 0.5)
    pista = np.zeros((N, 2), np.float32); poner(pista, x, ini)
    L = med.integrated_loudness(dec(MUS / nombre, ss=ref[0], t=ref[1] - ref[0]))
    g = db(LV + base - L + curva(nivel)) * duck * rampa(ini, ini + f_in) * (1 - rampa(fin - f_out, fin))
    return pista * g[:, None].astype(np.float32), L

# 2. Rollin at 5: desde el primer fotograma (sale de negro) hasta la subida de Volatile Reaction
mus_a, LA = tema(M["a"], M["a_off"], 0.0, M["a_fin"] + 0.6, (5, 45), -13.5,
                 [(0, -0.5), (28.0, -0.5), (30.0, 0.5), (TOTAL, 0.5)], 0.25, 1.7)
# 3. Volatile Reaction: subida desde 48,9 s, drop en el primer plano de flair (52,4 s), sale con la presentación
mus_b, LB = tema(M["b"], M["b_off"], M["b_ini"], M["b_fin"], (31, 58), -13.5,
                 [(0, -2.5), (51.9, -2.5), (52.4, 1.5), (59.4, 1.5), (60.2, 0.0), (72.3, 0.0), (72.9, 1.0), (TOTAL, 1.0)],
                 0.6, 1.0)
# 4. Heroic Age: entra suave con «Y si todavía no me conocen»; tema completo en 108,1 s; sube al terminar la voz
fin_voz = 141.62 + OFF
mus_c, LC = tema(M["c"], M["c_off"], M["c_ini"], TOTAL, (54, 86), -14.0,
                 [(0, 0.5), (107.6, 0.5), (108.1, -0.5), (fin_voz - 0.3, -0.5), (fin_voz + 0.6, 4.0), (TOTAL, 4.0)],
                 1.2, 2.8)

mix = voz + mus_a + mus_b + mus_c
tmp = OUT.with_suffix(".pre.wav")
sf.write(tmp, mix, SR, subtype="FLOAT")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(tmp), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
mm = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mm['input_i']}:measured_TP={mm['input_tp']}:measured_LRA={mm['input_lra']}"
                f":measured_thresh={mm['input_thresh']}:offset={mm['target_offset']}:linear=true,aresample={SR}", str(OUT)], check=True)
print("voz LUFS", round(LV, 1), "| temas", round(LA, 1), round(LB, 1), round(LC, 1), "->", OUT)
