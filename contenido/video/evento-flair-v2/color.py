#!/usr/bin/env python3
"""LUT 3D (.cube) del evento: look cálido negro y oro sin cambiar la piel ni la apariencia de nadie.

Uso: python color.py salida.cube evento|recuerdo
  evento   -> material de día y de atardecer: cielo y verdes más sobrios, negros con cuerpo, luces doradas.
  recuerdo -> fotos y videos anteriores (retrospectiva): menos saturación, negros algo levantados y tono sepia dorado,
              para que se lea como pasado y el regreso al evento recupere el color.
"""
import sys
import numpy as np

def tono(x):
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    mx = x.max(-1); mn = x.min(-1); c = mx - mn
    m = c > 1e-6
    d = np.where(m, c, 1)
    rr = (mx - r) / d; gg = (mx - g) / d; bb = (mx - b) / d
    h = np.where(mx == r, bb - gg, np.where(mx == g, 2 + rr - bb, 4 + gg - rr))
    return np.where(m, (h / 6.0) % 1.0, 0)

def campana(h, centro, ancho):
    d = np.minimum(np.abs(h - centro), 1 - np.abs(h - centro))
    return np.exp(-(d / ancho) ** 2)

def evento(rgb):
    x = rgb.astype(np.float64) * 0.97
    hi = 0.70
    over = np.clip(x - hi, 0, None)
    x = np.where(x > hi, hi + over / (1 + over * 2.2), x)          # cielos y manteles blancos sin quemar
    x = np.clip(x, 0, 1)
    s = x * x * (3 - 2 * x)
    x = x + (s - x) * 0.32                                          # contraste suave
    x = np.clip((x - 0.014) / (1 - 0.014), 0, 1)
    l = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])
    h = tono(x)
    sat = 0.97 + 0.10 * campana(h, 0.08, 0.06) - 0.36 * campana(h, 0.58, 0.09) - 0.16 * campana(h, 0.30, 0.08)
    x = l[..., None] + (x - l[..., None]) * sat[..., None]
    w_sh = np.clip(1 - l / 0.35, 0, 1)[..., None]
    w_hi = np.clip((l - 0.30) / 0.6, 0, 1)[..., None]
    x = x + w_sh * np.array([0.010, 0.004, -0.007]) + w_hi * np.array([0.038, 0.015, -0.044])
    return np.clip(x, 0, 1)

def recuerdo(rgb):
    x = rgb.astype(np.float64) * 0.96
    hi = 0.66
    over = np.clip(x - hi, 0, None)
    x = np.where(x > hi, hi + over / (1 + over * 2.4), x)
    x = np.clip(x, 0, 1)
    s = x * x * (3 - 2 * x)
    x = x + (s - x) * 0.22
    l = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])
    h = tono(x)
    sat = 0.74 + 0.08 * campana(h, 0.08, 0.07) - 0.20 * campana(h, 0.62, 0.12)
    x = l[..., None] + (x - l[..., None]) * sat[..., None]
    x = 0.028 + x * 0.955                                           # negros de película, algo levantados
    w_sh = np.clip(1 - l / 0.35, 0, 1)[..., None]
    w_hi = np.clip((l - 0.25) / 0.6, 0, 1)[..., None]
    x = x + w_sh * np.array([0.014, 0.006, -0.004]) + w_hi * np.array([0.050, 0.024, -0.050])
    return np.clip(x, 0, 1)

if __name__ == "__main__":
    out, modo = sys.argv[1], sys.argv[2]
    N = 33
    v = np.linspace(0, 1, N)
    b, g, r = np.meshgrid(v, v, v, indexing="ij")                 # .cube: R varía más rápido
    rgb = np.stack([r, g, b], -1).reshape(-1, 3)
    y = {"evento": evento, "recuerdo": recuerdo}[modo](rgb)
    with open(out, "w") as f:
        f.write(f'TITLE "exotico-{modo}"\nLUT_3D_SIZE {N}\n')
        for p in y:
            f.write(f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
    print("LUT", out)
