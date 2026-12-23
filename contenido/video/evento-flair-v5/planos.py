#!/usr/bin/env python3
"""Prepara cada plano real del evento (v5): HDR (HLG) a SDR, encuadre 9:16, estabilización, cámara lenta,
rampas de velocidad y color.

Uso: python planos.py <carpeta_originales> <carpeta_luts> <salida> [indices...]

- Plano normal: un solo paso de ffmpeg (recorte, HLG→SDR, escala, cámara lenta por interpolación, color).
- Plano con "estab" (tomas en primera persona de las Ray-Ban): estabilizar.py recorta y estabiliza primero.
- Plano con "rampa": la velocidad cambia dentro del plano (por ejemplo 1× → 0,3× en lo alto del lanzamiento
  → 1× en la atrapada). Se interpola a alta frecuencia (minterpolate) y se toma, para cada fotograma de salida,
  el instante del original que marca la rampa.
- Los extras de cada plano están en montaje.json → "extras" (índice → {"estab": sigma, "rampa": [[s, vel], …]}),
  con los segundos de la rampa en tiempo del clip original.
- Cada plano sale con COLA fotogramas extra para las transiciones. Las fotos las prepara fotos.py.
- No hay imágenes de IA: todo es material real, solo recortado, estabilizado, ralentizado y coloreado.
"""
import json
import math
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

from estabilizar import estabilizar

HERE = Path(__file__).resolve().parent
SRC, LUTS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
SOLO = {int(a) for a in sys.argv[4:]}
OUT.mkdir(parents=True, exist_ok=True)
TMP = OUT / "tmp"
TMP.mkdir(exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
FPS, OFF, COLA = cfg["fps"], cfg["voz_offset"], 16
P = cfg["planos"]
EXTRA = cfg.get("extras", {})
HLG = "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
ESCALA = "scale=1080:1920:flags=lanczos,format=yuv420p"


def frames(i):
    t0 = 0.0 if i == 0 else P[i][0] + OFF
    t1 = (P[i + 1][0] + OFF) if i + 1 < len(P) else cfg["total"]
    return round(t1 * FPS) - round(t0 * FPS)


def par(v):
    return int(round(v / 2)) * 2


_dim = {}


def dimensiones(f):
    if f not in _dim:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height:stream_side_data=rotation", "-of", "json", str(f)],
                           capture_output=True, text=True, check=True)
        s = json.loads(r.stdout)["streams"][0]
        w, h = s["width"], s["height"]
        rot = 0
        for sd in s.get("side_data_list", []):
            rot = int(sd.get("rotation", 0))
        if abs(rot) == 90:
            w, h = h, w
        _dim[f] = (w, h)
    return _dim[f]


def tiempos_rampa(ent, claves, n):
    """Instante del original (s) para cada fotograma de salida, con velocidad lineal por tramos entre claves."""
    ts = np.array([c[0] for c in claves], float)
    vs = np.array([c[1] for c in claves], float)
    dt = 1 / 2400
    tau, t_out, res = ent, 0.0, []
    for j in range(n):
        while t_out < j / FPS:
            t_out += dt / float(np.interp(tau, ts, vs))
            tau += dt
        res.append(tau)
    return np.array(res)


def codificar(entrada, vf, n, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-vf", ",".join(vf), "-frames:v", str(n), "-an",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], check=True)


for i, p in enumerate(P):
    src = p[1]
    if src.startswith("f") or (SOLO and i not in SOLO):
        continue
    f = SRC / cfg["fuentes"][src]
    SW, SH = dimensiones(f)
    n = frames(i) + COLA
    ent, vel, z0, z1, cx, cy = p[2], p[3], p[4], p[5], p[6], p[7]
    ex = EXTRA.get(str(i), {})
    zb = min(z0, z1)
    if SW / SH > 9 / 16:
        w0, h0 = SH * 9 / 16, SH
    else:
        w0, h0 = SW, SW * 16 / 9
    w, h = par(w0 / zb), par(h0 / zb)
    x = min(max(par(cx * SW - w / 2), 0), SW - w)
    y = min(max(par(cy * SH - h / 2), 0), SH - h)
    look = "recuerdo" if src in cfg["recuerdo"] else "evento"
    lut = LUTS / f"{look}.cube"
    out = OUT / f"p{i:02d}.mp4"
    meta = {"src": src, "ent": ent, "vel": vel, "n": n, "crop": [w, h, x, y], "lut": look, "extra": ex,
            "z": zb, "c": [cx, cy], "ver": 5}
    stamp = OUT / f"p{i:02d}.json"
    if out.exists() and stamp.exists() and json.loads(stamp.read_text()) == meta:
        continue
    hlg = src in cfg["hlg"]
    rampa = ex.get("rampa")
    if rampa:
        taus = tiempos_rampa(ent, rampa, n)
        span = taus[-1] - ent + 0.25
        vmin = min(v for _, v in rampa)
    else:
        span = n / FPS * vel + 0.6
        vmin = vel
    if not ex:
        # ---- plano normal: un solo paso ----
        vf = [f"crop={w}:{h}:{x}:{y}"] + ([HLG] if hlg else [])
        if w > 1080 or vel >= 0.999:
            vf.append(ESCALA)
        if vel < 0.999:
            f2 = Fraction(FPS) / Fraction(vel).limit_denominator(100)
            vf.append(f"minterpolate=fps={f2.numerator}/{f2.denominator}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:search_param=128")
            vf.append(f"setpts=PTS*{float(1 / vel):.6f}")
            if w <= 1080:
                vf.append(ESCALA)
        vf += [f"fps={FPS}", f"lut3d={lut}"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-t", f"{span:.3f}", "-i", str(f),
                        "-vf", ",".join(vf), "-frames:v", str(n), "-an",
                        "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p", str(out)], check=True)
    else:
        # ---- 1) base 1080x1920 a 30 fps, en SDR y sin color: estabilizada o solo recortada ----
        base = TMP / f"b{i:02d}.mp4"
        if "estab" in ex:
            estabilizar(str(f), ent, span, zb, cx, cy, base, float(ex["estab"]), hlg)
        else:
            vf = [f"crop={w}:{h}:{x}:{y}"] + ([HLG] if hlg else []) + [ESCALA, f"fps={FPS}"]
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-t", f"{span:.3f}", "-i", str(f),
                            "-vf", ",".join(vf), "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "10",
                            "-pix_fmt", "yuv420p", str(base)], check=True)
        # ---- 2) tiempo y color ----
        if rampa:
            fhi = FPS * max(1, math.ceil(1 / vmin - 1e-6))
            idx = np.round((taus - ent) * fhi).astype(int)
            # a velocidad normal o mayor se usan los fotogramas originales, sin interpolar
            vloc = np.interp(taus, [c[0] for c in rampa], [c[1] for c in rampa])
            paso = fhi // FPS
            idx = np.where(vloc >= 0.9, np.round((taus - ent) * FPS).astype(int) * paso, idx)
            idx = np.maximum.accumulate(idx)
            hi = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(base), "-vf",
                                   f"minterpolate=fps={fhi}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:search_param=128",
                                   "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
            enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                                    "-s", "1080x1920", "-r", str(FPS), "-i", "-", "-vf", f"lut3d={lut}",
                                    "-c:v", "libx264", "-preset", "fast", "-crf", "12", "-pix_fmt", "yuv420p",
                                    str(out)], stdin=subprocess.PIPE)
            tam = 1080 * 1920 * 3
            k, ultimo = -1, None
            for objetivo in idx:
                while k < objetivo:
                    b = hi.stdout.read(tam)
                    if len(b) < tam:
                        break
                    ultimo, k = b, k + 1
                enc.stdin.write(ultimo)
            hi.stdout.close()
            hi.kill()
            enc.stdin.close()
            enc.wait()
        elif vel < 0.999:
            f2 = Fraction(FPS) / Fraction(vel).limit_denominator(100)
            codificar(base, [f"minterpolate=fps={f2.numerator}/{f2.denominator}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:search_param=128",
                             f"setpts=PTS*{float(1 / vel):.6f}", f"fps={FPS}", f"lut3d={lut}"], n, out)
        else:
            codificar(base, [f"fps={FPS}", f"lut3d={lut}"], n, out)
        base.unlink(missing_ok=True)
    stamp.write_text(json.dumps(meta))
    print("plano", i, src, ent, vel, n, [w, h, x, y], ex if ex else "", flush=True)
print("planos reales listos")
