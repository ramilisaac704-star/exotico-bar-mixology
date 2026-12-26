#!/usr/bin/env python3
"""Renderiza cada plano de montaje.json a 1080 × 1920, 30 fps, con reencuadre, color y cámara lenta.

- Clips de Instagram (720 × 1280): recorte al zoom menor del plano (el movimiento lo hace montar.py),
  escalado Lanczos, color común de la marca (negros profundos, sombras frías, luces cálidas) y nitidez suave.
- Cámara lenta: interpolación de movimiento solo en fuego y humo (velocidad < 1). El resto, fotogramas originales.
- Planos del evento (eNN): se recortan del render de evento-flair-v6, que ya lleva su reencuadre y color.
- Fotos (vídeo a 1 fps): se toma un fotograma y se deja fijo; montar.py le da el acercamiento.

Uso: python3 planos.py <carpeta drive> <planos del evento v6> <salida>
"""
import json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVE, EV6, OUT = [Path(a) for a in sys.argv[1:4]]
OUT.mkdir(parents=True, exist_ok=True)
cfg = json.loads((HERE / "montaje.json").read_text())
P, FPS, TOTAL = cfg["planos"], cfg["fps"], cfg["total"]
W, H = 1080, 1920
COLA = 0.6                                         # margen para los fundidos

# color por clip: brillo, contraste, saturación, gamma
AJUSTE = {"r10": (0.03, 1.04, 0.95, 1.10), "r09": (0.0, 1.05, 0.95, 1.04), "r04": (0.0, 1.10, 0.92, 0.98),
          "r11": (-0.02, 1.06, 0.85, 1.0), "r03": (-0.03, 1.08, 0.90, 1.0), "r07": (0.0, 1.05, 0.95, 1.0),
          "nb": (-0.01, 1.06, 0.90, 1.0), "r15": (-0.02, 1.07, 0.92, 1.0), "r01": (-0.01, 1.06, 0.92, 1.0)}
CURVA = "curves=all='0/0 0.06/0.04 0.25/0.22 0.5/0.5 0.75/0.78 0.94/0.95 1/0.98'"
BALANCE = "colorbalance=rs=-0.03:gs=-0.01:bs=0.04:rh=0.04:gh=0.01:bh=-0.04"

def dims(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])

def recorte(sw, sh, z, cx, cy):
    if sw / sh > 9 / 16:                           # horizontal: se recorta una franja vertical
        h = sh / z; w = h * 9 / 16
    else:
        w = sw / z; h = w * 16 / 9
        if h > sh:
            h = sh / z; w = h * 9 / 16
    x = min(max(cx * sw - w / 2, 0), sw - w); y = min(max(cy * sh - h / 2, 0), sh - h)
    return int(w) // 2 * 2, int(h) // 2 * 2, int(x), int(y)

def render(k, p):
    ini, src, ent, vel, z0, z1, cx, cy = p[:8]
    fin = P[k + 1][0] if k + 1 < len(P) else TOTAL
    d = fin - ini + COLA
    dst = OUT / f"p{k:02d}.mp4"
    meta = {"p": p[:8], "d": round(d, 3), "ver": 2}
    mj = OUT / f"p{k:02d}.json"
    if dst.exists() and mj.exists() and json.loads(mj.read_text()) == meta:
        return
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p", "-an", "-r", str(FPS),
           "-frames:v", str(round(d * FPS)), str(dst)]
    if src.startswith("e"):
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-i", str(EV6 / f"p{src[1:]}.mp4"),
               "-vf", "tpad=stop_mode=clone:stop_duration=2"] + enc
    else:
        f = DRIVE / cfg["fuentes"][src]
        sw, sh = dims(f)
        w, h, x, y = recorte(sw, sh, min(z0, z1), cx, cy)
        b, c, s, g = AJUSTE.get(src, (0.0, 1.05, 0.93, 1.0))
        cadena = []
        if src in cfg["fotos"]:
            entrada = ["-ss", f"{ent:.3f}", "-i", str(f), "-frames:v", "1"]
            cadena.append("loop=loop=-1:size=1:start=0,setpts=N/30/TB")
        else:
            entrada = ["-ss", f"{max(ent - 0.2, 0):.3f}", "-t", f"{d * vel + 1.0:.3f}", "-i", str(f)]
            cadena.append(f"trim=start={min(ent, 0.2):.3f},setpts=PTS-STARTPTS")
            if vel < 1:
                cadena.append(f"minterpolate=fps={FPS / vel:.3f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
                cadena.append(f"setpts=PTS/{vel}")
            cadena.append(f"fps={FPS}")
        cadena += [f"crop={w}:{h}:{x}:{y}", f"scale={W}:{H}:flags=lanczos",
                   f"eq=brightness={b}:contrast={c}:saturation={s}:gamma={g}", CURVA, BALANCE,
                   "unsharp=5:5:0.45:5:5:0.0", "tpad=stop_mode=clone:stop_duration=2"]
        cmd = ["ffmpeg", "-v", "error", "-y"] + entrada + ["-vf", ",".join(cadena)] + enc
        if src in cfg["fotos"]:
            cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{ent:.3f}", "-i", str(f), "-vf",
                   ",".join(cadena[0:1] + cadena[1:]), "-t", f"{d:.3f}"] + enc
    subprocess.run(cmd, check=True)
    mj.write_text(json.dumps(meta))
    print(f"p{k:02d} {src} listo", flush=True)

for k, p in enumerate(P):
    render(k, p)
print("PLANOS LISTOS")
