#!/usr/bin/env python3
"""Lista de planos del reel v2 y su ajuste al pulso de la música. Escribe montaje.json.

Uso: python cortes.py
Cada corte se escribe en segundos del video final (aprox.) y se mueve al pulso más cercano de la canción que suena
en ese tramo. En montaje.json queda en segundos de la voz (video - voz_offset), como lo leen los demás scripts.

Formato de cada plano:
  real  -> [t, fuente, entrada_s, velocidad, zoom_ini, zoom_fin, centro_x, centro_y, transición]
  foto  -> [t, "f4", 0, 1, 1, 1, 0, 0, transición]
  IA    -> [t, "ev01", movimiento, 1, 1, 1, 0, 0, transición]     (imagen fija con cámara 3D por profundidad)
Transiciones: corte, golpe (corte con un leve zoom que asienta), fundido, destello, negro (solo el primero).
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OFF = 0.5

# Pulsos en segundos del video: (desde, hasta, primer pulso de referencia, intervalo)
PULSOS = [
    (0.0, 49.4, 0.255, 0.5805),      # «Rollin at 5» (103,4 BPM)
    (49.4, 82.4, 52.400, 0.3947),    # «Volatile Reaction» (152 BPM): el drop cae en «Un poquito de espectáculo»
    (82.4, 146.0, 108.099, 0.4644),  # «Heroic Age» (129,2 BPM): el tema completo entra en «Porque cada evento»
]

def pulso(vt):
    for a, b, b0, iv in PULSOS:
        if a <= vt < b:
            return round(b0 + round((vt - b0) / iv) * iv, 3)
    return vt

E = "evento"
L = [
    # ---- Gancho: «Hay eventos a los que simplemente te invitan…» ----
    [0.00, "ev12", "avance", 1, 1, 1, 0, 0, "negro"],
    [2.58, "c09e", 15.45, 0.55, 1.05, 1.10, 0.5, 0.45, "corte"],
    [3.74, "c02", 49.4, 0.55, 1.35, 1.40, 0.26, 0.44, "corte"],
    [4.90, "c02", 44.0, 0.55, 1.35, 1.40, 0.27, 0.44, "corte"],
    [6.06, "ev01", "orbita", 1, 1, 1, 0, 0, "corte"],
    [7.80, "c09e", 38.6, 0.55, 1.05, 1.10, 0.5, 0.45, "corte"],
    [8.96, "c07", 122.1, 0.7, 1.0, 1.05, 0.5, 0.45, "corte"],
    # ---- Traslado: «Nos trasladamos hasta un evento privado…» ----
    [10.70, "ev02", "dron", 1, 1, 1, 0, 0, "fundido"],
    [12.45, "c01", 16.1, 1.0, 1.20, 1.28, 0.55, 0.52, "corte"],
    [13.61, "ev06", "lateral_d", 1, 1, 1, 0, 0, "corte"],
    [15.35, "c02", 26.0, 1.0, 1.10, 1.16, 0.36, 0.44, "corte"],
    # ---- Llegada y montaje ----
    [17.67, "c03", 18.0, 0.8, 1.0, 1.06, 0.5, 0.5, "corte"],
    [18.83, "f6", 0, 1, 1, 1, 0, 0, "corte"],
    [20.00, "c03", 1.0, 1.0, 1.20, 1.28, 0.52, 0.62, "corte"],
    [21.73, "c02", 17.0, 1.0, 1.05, 1.12, 0.40, 0.44, "corte"],
    [23.48, "c06", 24.6, 1.0, 1.10, 1.16, 0.5, 0.40, "corte"],
    [26.38, "ev09", "orbita", 1, 1, 1, 0, 0, "corte"],
    # ---- Ambiente y servicio ----
    [28.70, "c04", 42.0, 0.8, 1.0, 1.08, 0.5, 0.5, "corte"],
    [31.02, "c07", 114.35, 1.0, 1.0, 1.06, 0.5, 0.45, "corte"],
    [32.76, "c02", 23.0, 1.0, 1.15, 1.22, 0.34, 0.44, "corte"],
    [35.09, "c04", 44.2, 1.0, 1.05, 1.12, 0.5, 0.48, "corte"],
    [36.25, "c02", 14.0, 1.0, 1.10, 1.16, 0.5, 0.44, "corte"],
    [37.41, "c02", 29.6, 1.0, 1.08, 1.15, 0.38, 0.44, "corte"],
    [39.15, "c07", 40.5, 1.0, 1.05, 1.10, 0.5, 0.45, "corte"],
    [40.89, "ev04", "avance", 1, 1, 1, 0, 0, "corte"],
    [42.63, "c02", 60.0, 1.0, 1.52, 1.58, 0.28, 0.47, "corte"],
    [44.37, "c07", 16.4, 1.0, 1.05, 1.10, 0.5, 0.42, "corte"],
    [46.70, "ev07", "lateral_i", 1, 1, 1, 0, 0, "corte"],
    # ---- Flair en el evento (entra «Volatile Reaction»; drop en «Un poquito de espectáculo») ----
    [48.44, "c02", 41.2, 1.0, 1.35, 1.40, 0.27, 0.44, "corte"],
    [50.03, "c09e", 46.0, 0.7, 1.05, 1.10, 0.5, 0.45, "corte"],
    [51.61, "c02", 43.4, 0.7, 1.35, 1.40, 0.27, 0.44, "corte"],
    [52.40, "c02", 45.0, 0.5, 1.35, 1.40, 0.27, 0.42, "golpe"],
    [53.98, "c09e", 41.75, 0.7, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [55.17, "c02", 46.5, 0.6, 1.35, 1.40, 0.27, 0.44, "golpe"],
    [56.35, "c02", 47.25, 0.6, 1.35, 1.40, 0.27, 0.44, "corte"],
    [57.14, "c09e", 47.1, 0.7, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [58.33, "c02", 51.4, 0.7, 1.35, 1.40, 0.26, 0.42, "corte"],
    # ---- «El flair es una disciplina…»: práctica y otras noches de flair ----
    [59.51, "c09e", 7.6, 0.6, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [61.09, "c09e", 12.8, 0.6, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [62.66, "c09e", 40.9, 0.7, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [63.85, "c09e", 43.0, 0.7, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [64.64, "c09e", 37.0, 0.6, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [65.82, "c08e", 2.5, 1.0, 1.15, 1.22, 0.5, 0.45, "corte"],
    [67.40, "c09e", 16.15, 0.6, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [68.59, "c09e", 44.8, 0.7, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [69.77, "c08e", 6.0, 1.0, 1.15, 1.22, 0.5, 0.45, "corte"],
    [71.35, "c09e", 56.7, 0.7, 1.08, 1.12, 0.5, 0.40, "corte"],
    # ---- De vuelta al evento: «Un lanzamiento por aquí, una botella en el aire por allá…» ----
    [72.53, "c07", 110.9, 0.7, 1.0, 1.05, 0.5, 0.45, "golpe"],
    [73.72, "c09e", 13.8, 0.6, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [74.90, "c02", 50.3, 0.55, 1.35, 1.40, 0.26, 0.42, "golpe"],
    [76.09, "c07", 146.3, 0.5, 1.0, 1.05, 0.5, 0.45, "corte"],
    [77.67, "c07", 130.8, 1.0, 1.05, 1.10, 0.5, 0.45, "corte"],
    [78.85, "c04", 90.0, 0.6, 1.05, 1.12, 0.5, 0.45, "corte"],
    [80.43, "c07", 137.3, 0.45, 1.0, 1.05, 0.5, 0.45, "corte"],
    # ---- Quién soy (entra «Heroic Age») ----
    [82.56, "c05", 7.6, 1.0, 1.0, 1.08, 0.5, 0.45, "fundido"],
    [85.34, "c05", 13.2, 1.0, 1.0, 1.06, 0.5, 0.45, "corte"],
    [88.13, "c05", 16.0, 0.75, 1.02, 1.08, 0.5, 0.45, "corte"],
    # ---- Retrospectiva ----
    [90.45, "f4", 0, 1, 1, 1, 0, 0, "destello"],
    [92.77, "f5", 0, 1, 1, 1, 0, 0, "fundido"],
    [94.63, "c08", 8.0, 1.0, 1.15, 1.22, 0.5, 0.45, "corte"],
    [96.03, "c09", 9.0, 0.7, 1.0, 1.06, 0.5, 0.5, "corte"],
    [97.42, "f2", 0, 1, 1, 1, 0, 0, "corte"],
    [99.28, "ev15", "dron", 1, 1, 1, 0, 0, "corte"],
    [100.67, "ev17", "avance", 1, 1, 1, 0, 0, "corte"],
    [102.06, "c09", 34.0, 0.7, 1.0, 1.06, 0.5, 0.5, "corte"],
    [103.46, "ev16", "orbita", 1, 1, 1, 0, 0, "corte"],
    [105.31, "c09", 17.0, 0.6, 1.0, 1.06, 0.5, 0.5, "corte"],
    [106.71, "c09", 48.5, 0.7, 1.0, 1.06, 0.5, 0.5, "corte"],
    # ---- «Porque cada evento…»: el tema completo, de vuelta al evento ----
    [108.10, "ev05", "avance", 1, 1, 1, 0, 0, "destello"],
    [109.49, "c02", 32.0, 1.0, 1.08, 1.15, 0.38, 0.44, "corte"],
    [110.88, "c05", 17.8, 0.55, 1.0, 1.06, 0.5, 0.45, "corte"],
    [112.74, "ev13", "lateral_d", 1, 1, 1, 0, 0, "corte"],
    [114.60, "c07", 116.1, 0.7, 1.0, 1.06, 0.5, 0.45, "corte"],
    [116.46, "c02", 7.0, 1.0, 1.10, 1.16, 0.55, 0.5, "corte"],
    [118.32, "c07", 132.0, 0.55, 1.0, 1.05, 0.5, 0.45, "corte"],
    [120.18, "c02", 20.0, 1.0, 1.10, 1.16, 0.38, 0.44, "corte"],
    [122.04, "c05", 10.5, 1.0, 1.0, 1.06, 0.5, 0.45, "corte"],
    [123.90, "ev18", "avance", 1, 1, 1, 0, 0, "corte"],
    [125.76, "c07", 44.8, 0.7, 1.0, 1.05, 0.5, 0.45, "corte"],
    [127.62, "c02", 33.5, 1.0, 1.08, 1.15, 0.38, 0.44, "corte"],
    [129.48, "c07", 113.0, 0.7, 1.0, 1.05, 0.5, 0.45, "golpe"],
    [130.87, "c04", 91.0, 0.8, 1.05, 1.10, 0.5, 0.45, "corte"],
    [132.27, "c06", 14.0, 1.0, 1.10, 1.16, 0.5, 0.40, "corte"],
    [133.66, "c07", 106.6, 0.6, 1.0, 1.05, 0.5, 0.45, "corte"],
    [134.59, "ev19", "retroceso", 1, 1, 1, 0, 0, "fundido"],
    # ---- Cierre de marca sobre humo dorado ----
    [136.92, "ev10", "avance", 1, 1, 1, 0, 0, "fundido"],
]

planos, ultimo = [], -1
for p in L:
    t = 0.0 if p[0] == 0 else pulso(p[0])
    assert t > ultimo + 0.3, f"cortes demasiado juntos en {p}"
    ultimo = t
    planos.append([round(t - OFF, 3)] + p[1:])
planos[0][0] = -OFF

DRIVE = {
    "c01": "FWA_481FDE10-67E0-4D40-9B45-A7CF1EFD39B9.mov", "c02": "FWA_C0D2355D-86D4-48C0-9335-917EBFDA790D.mov",
    "c03": "FWA_5851180F-CE3A-439E-A8CE-7B24662A3635.mov", "c04": "FWA_B76A3383-9C4D-4D06-987C-E85AF93A4A1F.mov",
    "c05": "IMG_4348.MOV", "c06": "FWA_4DCDEACD-B5A4-4222-8380-2F7D04FFB065.mov",
    "c07": "FWA_A50A070C-3E67-438F-AB35-453BD80E6D8B.mov", "c08": "20260915_192643_1.mp4",
    "c09": "Snapchat-1919426867.mp4",
}
fuentes = dict(DRIVE, c08e=DRIVE["c08"], c09e=DRIVE["c09"],
               f2="20260621_230416.jpg", f4="IMG-20230718-WA0025.jpg", f5="Picsart_24-11-05_11-28-23-210.jpg",
               f6="IMG_4347.HEIC")
cfg = {
    "fps": 30, "voz_offset": OFF, "fin_marca": planos[-1][0], "total": 146.0,
    "musica": {
        "a": "fiesta-energia/Rollin-at-5.mp3", "a_off": 0.0, "a_fin": 49.4,
        "b": "fiesta-energia/Volatile-Reaction.mp3", "b_off": 22.516, "b_ini": 48.9, "b_fin": 82.6,
        "c": "cinematico-epico/Heroic-Age.mp3", "c_off": 55.39, "c_ini": 82.1,
        "nota": "segundo del video = segundo del tema + *_off",
    },
    "pulsos": [list(x) for x in PULSOS],
    "seleccion": {"ev06": "ev06_s316.png", "ev19": "ev19_recorte.png"},
    "nota_seleccion": "ev06: segunda semilla (la primera tenía un grabado parecido a una marca en la coctelera); "
                      "ev19: solo la parte alta de la imagen (destellos), sin el confeti del suelo.",
    "nombre_voz": [86.05, 90.15],
    "fuentes": fuentes,
    "hlg": ["c01", "c02", "c03", "c04", "c05", "c06", "c07"],
    "recuerdo": ["c08", "c09", "f2", "f4", "f5"],
    "fotos": {"f6": {"cx": 0.66, "cy": 0.4, "z": 1.45, "mov": "avance"},
              "f4": {"cx": 0.62, "cy": 0.435, "z": 1.15, "mov": "avance"},
              "f5": {"cx": 0.5, "cy": 0.5, "z": 1.05, "mov": "lateral_d"},
              "f2": {"cx": 0.58, "cy": 0.45, "z": 1.1, "mov": "avance"}},
    "nota_planos": "[t voz, fuente, entrada s | movimiento IA, velocidad, zoom inicial, zoom final, centro x, centro y, transición]",
    "nota_fuentes": "c08e/c09e: mismo archivo que c08/c09 con el color del evento (tramo de la disciplina); "
                    "c08/c09 con el color de recuerdo (retrospectiva). ev*: imágenes creadas con IA (tomas.json).",
    "planos": planos,
}
(HERE / "montaje.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
print(len(planos), "planos; cierre en", round(cfg["fin_marca"] + OFF, 3), "s del video")
dur = [(planos[k + 1][0] if k + 1 < len(planos) else cfg["total"] - OFF) - planos[k][0] for k in range(len(planos))]
ia = sum(d for d, p in zip(dur, planos) if p[1].startswith("ev"))
print("duración media", round(sum(dur) / len(dur), 2), "s; IA", round(ia, 1), "s de", cfg["total"])
usados = {}                                    # ningún fragmento de un clip se repite
for d, p in zip(dur, planos):
    if p[1][0] == "c":
        a, b = p[2], p[2] + d * p[3]
        for a2, b2, t2 in usados.get(fuentes[p[1]], []):
            if a < b2 - 0.05 and a2 < b - 0.05:
                print("REPETIDO", p[1], round(a, 2), round(b, 2), "con el plano en", t2)
        usados.setdefault(fuentes[p[1]], []).append((a, b, p[0]))
