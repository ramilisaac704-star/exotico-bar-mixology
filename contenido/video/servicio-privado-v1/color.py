#!/usr/bin/env python3
"""Look de lujo para el material real: negro profundo, blancos domados, tonos cálidos y dorados.

Genera una LUT 3D (.cube, 33 puntos) que ffmpeg aplica con el filtro lut3d.
Uso: python color.py salida.cube [suave]
  suave -> versión ligera para las tomas de IA (ya vienen en negro y oro).
"""
import sys
import numpy as np

def grade(rgb, suave=False):
    """rgb: array (..., 3) en 0-1 (Rec.709 con gamma). Devuelve el color graduado."""
    x = rgb.astype(np.float64)
    k = 0.45 if suave else 1.0
    # 1. Exposición algo más baja y blancos comprimidos (las paredes blancas de la cocina)
    x = x * (1 - 0.24 * k)
    hi = 0.48
    over = np.clip(x - hi, 0, None)
    x = np.where(x > hi, hi + over / (1 + over * 3.4 * k), x)
    # 2. Curva en S suave: negros densos, medios con cuerpo
    x = np.clip(x, 0, 1)
    s = x * x * (3 - 2 * x)
    x = x + (s - x) * 0.8 * k
    x = np.clip((x - 0.025 * k) / (1 - 0.025 * k), 0, 1) ** (1 + 0.10 * k)
    # 3. Saturación selectiva: menos azules y cian (luces LED frías, cojines turquesa), más naranja y ámbar
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    l = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx = x.max(-1); mn = x.min(-1); c = mx - mn
    hue = np.zeros_like(l)
    m = c > 1e-6
    rr = np.where(m, (mx - r) / np.where(m, c, 1), 0); gg = np.where(m, (mx - g) / np.where(m, c, 1), 0); bb = np.where(m, (mx - b) / np.where(m, c, 1), 0)
    hue = np.where(mx == r, bb - gg, np.where(mx == g, 2 + rr - bb, 4 + gg - rr))
    hue = (hue / 6.0) % 1.0
    fria = np.exp(-((hue - 0.55) / 0.11) ** 2)            # cian/azul
    calida = np.exp(-((hue - 0.08) / 0.07) ** 2)          # naranja/ámbar
    sat = 1.0 + (0.22 * calida - 0.62 * fria) * k
    sat = sat * (1 - 0.08 * k)                            # base un poco más sobria
    x = l[..., None] + (x - l[..., None]) * sat[..., None]
    # 4. Tinte cálido: sombras hacia marrón-negro, medios y luces hacia oro
    w_sh = np.clip(1 - l / 0.35, 0, 1)[..., None]
    w_hi = np.clip((l - 0.25) / 0.6, 0, 1)[..., None]
    sombra = np.array([0.018, 0.008, -0.010]) * k
    luz = np.array([0.075, 0.028, -0.085]) * k
    x = x + w_sh * sombra + w_hi * luz
    return np.clip(x, 0, 1)

if __name__ == "__main__":
    out = sys.argv[1]; suave = len(sys.argv) > 2 and sys.argv[2] == "suave"
    N = 33
    v = np.linspace(0, 1, N)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")         # .cube: R varía más rápido
    rgb = np.stack([r, g, b], -1).reshape(-1, 3)
    y = grade(rgb, suave)
    with open(out, "w") as f:
        f.write(f'TITLE "exotico-lujo{"-suave" if suave else ""}"\nLUT_3D_SIZE {N}\n')
        for p in y:
            f.write(f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
    print("LUT", out)
