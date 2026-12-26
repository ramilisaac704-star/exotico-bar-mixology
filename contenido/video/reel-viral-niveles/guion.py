#!/usr/bin/env python3
"""Reel viral «Bartender nivel 1 → nivel 10»: seis niveles al pulso de «Latin Industries» (desde su subida),
cada uno más espectacular. Solo material de la carpeta de Drive. Escribe montaje.json (formato de planos.py)."""
import json
from pathlib import Path
B = 0.48761905                                   # un pulso del tema (123 BPM)
M0 = 165.117                                     # la subida del tema cae en el segundo 0
P = [  # [inicio, fuente, entrada, velocidad, z0, z1, cx, cy, transición, nivel, etiqueta]
    [0 * B,  "im",  0.30,  1,    1.00, 1.08, 0.50, 0.50, "corte", "1",  "PREPARAR"],
    [4 * B,  "r09", 19.50, 1,    1.05, 1.12, 0.50, 0.45, "golpe", "3",  "ALTURA"],
    [8 * B,  "r10", 0.00,  1,    1.06, 1.12, 0.50, 0.42, "golpe", "5",  "COCTELERA"],
    [12 * B, "r12", 2.60,  0.6,  1.15, 1.22, 0.50, 0.56, "golpe", "7",  "HUMO"],
    [17 * B, "r01", 2.60,  0.75, 1.06, 1.12, 0.48, 0.38, "golpe", "9",  "FLAIR"],
    [22 * B, "r05", 0.40,  0.55, 1.10, 1.22, 0.47, 0.42, "golpe", "10", "FUEGO"],
]
TOTAL = round(30 * B, 3)
FUENTES = {**{f"r{k:02d}": f"ramil_isaac-20261226-00{k:02d}.mp4" for k in range(1, 16)}, "im": "IMG_3744.MOV.mp4"}
Path(__file__).with_name("montaje.json").write_text(json.dumps(
    {"fps": 30, "total": TOTAL, "musica": {"archivo": "Latin_Industries.mp3", "desde": M0},
     "fuentes": FUENTES, "fotos": [], "planos": [[round(p[0], 3)] + p[1:] for p in P]}, ensure_ascii=False, indent=1))
for k, p in enumerate(P):
    fin = P[k + 1][0] if k + 1 < len(P) else TOTAL
    print(f"nivel {p[9]:>2}: {p[0]:5.2f}–{fin:5.2f} s  {p[1]} desde {p[2]}")
print("total", TOTAL)
