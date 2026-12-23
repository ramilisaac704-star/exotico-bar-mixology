#!/usr/bin/env python3
"""Lista de planos del reel v3 (solo material real) y su ajuste al pulso de la música. Escribe montaje.json.

Uso: python cortes.py
Cada corte se escribe en segundos del video final (aprox.) y se mueve al pulso más cercano de la canción que suena
en ese tramo. En montaje.json queda en segundos de la voz (video - voz_offset), como lo leen los demás scripts.

Formato de cada plano:
  real  -> [t, fuente, entrada_s, velocidad, zoom_ini, zoom_fin, centro_x, centro_y, transición]
  foto  -> [t, "f4", 0, 1, 1, 1, 0, 0, transición]
Transiciones: corte, golpe (corte con un leve zoom que asienta), fundido, destello, negro (solo el primero).
Sin imágenes de IA: todo sale de los videos y fotos del evento y de Ramil.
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

L = [
    # ---- Gancho: lanzamientos reales de coctelera desde negro ----
    [0.00, "c12", 19.85, 0.5, 1.12, 1.18, 0.33, 0.45, "negro"],     # lanza la coctelera frente a un invitado
    [2.58, "c09e", 15.45, 0.55, 1.05, 1.10, 0.5, 0.45, "corte"],
    [3.74, "c12", 14.35, 0.5, 1.12, 1.18, 0.33, 0.45, "corte"],
    [4.90, "c02", 44.0, 0.55, 1.35, 1.40, 0.27, 0.44, "corte"],
    [6.06, "c13", 241.6, 0.75, 1.05, 1.10, 0.68, 0.45, "corte"],    # un invitado recibe su cóctel: «experiencia exclusiva»
    [7.22, "c09e", 38.6, 0.55, 1.05, 1.10, 0.5, 0.45, "corte"],
    [8.38, "c12", 86.4, 0.7, 1.15, 1.22, 0.30, 0.42, "corte"],     # cóctel en alto ante los invitados: «Hoy nos toca…»
    # ---- Traslado: «Nos trasladamos hasta un evento privado…» ----
    [10.70, "c01", 0.4, 1.0, 1.10, 1.16, 0.5, 0.5, "fundido"],
    [12.45, "c01", 14.9, 1.0, 1.15, 1.22, 0.5, 0.5, "corte"],      # Ramil al volante
    [13.61, "c11", 0.0, 1.0, 1.05, 1.10, 0.5, 0.5, "corte"],       # el lugar: mesas montadas bajo el árbol
    [15.35, "c02", 26.0, 1.0, 1.10, 1.16, 0.36, 0.44, "corte"],
    # ---- Llegada y montaje ----
    [17.67, "c03", 18.0, 0.8, 1.0, 1.06, 0.5, 0.5, "corte"],
    [18.83, "c11", 3.2, 1.0, 1.10, 1.15, 0.40, 0.50, "corte"],
    [20.00, "c03", 1.0, 1.0, 1.20, 1.28, 0.52, 0.62, "corte"],
    [21.73, "c02", 17.0, 1.0, 1.05, 1.12, 0.40, 0.44, "corte"],
    [23.48, "c11", 88.0, 1.0, 1.05, 1.10, 0.5, 0.5, "corte"],      # invitados en las mesas: «aunque todavía no lo sepan»
    [26.38, "c12", 8.4, 1.0, 1.15, 1.20, 0.35, 0.45, "corte"],     # «la experiencia ya comenzó»
    # ---- Ambiente y servicio ----
    [28.70, "c04", 42.0, 0.8, 1.0, 1.08, 0.5, 0.5, "corte"],
    [31.02, "c11", 100.9, 1.0, 1.05, 1.10, 0.55, 0.50, "corte"],   # «Llegan los invitados»
    [32.76, "c11", 108.2, 1.0, 1.12, 1.18, 0.45, 0.50, "corte"],
    [34.50, "c11", 16.8, 1.0, 1.05, 1.10, 0.5, 0.5, "corte"],     # invitados en las mesas
    [35.67, "c11", 123.0, 1.0, 1.12, 1.18, 0.45, 0.50, "corte"],   # «Atendemos, entregamos bebidas»
    [37.41, "c10", 172.9, 0.75, 1.28, 1.33, 0.34, 0.75, "corte"],  # brindis con un invitado
    [38.57, "c07", 146.4, 0.5, 1.05, 1.10, 0.5, 0.45, "corte"],
    [40.31, "c10", 49.0, 1.0, 1.10, 1.15, 0.5, 0.45, "corte"],
    [41.47, "c10", 94.2, 1.0, 1.38, 1.43, 0.60, 0.72, "corte"],    # «los pequeños detalles»: servir sobre la alfombrilla
    [42.63, "c02", 60.0, 1.0, 1.52, 1.58, 0.28, 0.47, "corte"],
    [43.79, "c07", 16.4, 1.0, 1.05, 1.10, 0.5, 0.42, "corte"],
    [44.95, "c11", 152.6, 1.0, 1.12, 1.18, 0.40, 0.50, "corte"],   # «Pero vamos a hablar claro»
    [46.70, "c11", 126.6, 1.0, 1.12, 1.18, 0.40, 0.50, "corte"],   # «una barra no tiene por qué ser aburrida»
    [48.44, "c02", 41.2, 1.0, 1.35, 1.40, 0.27, 0.44, "corte"],
    # ---- Flair en el evento (entra «Volatile Reaction»; drop en «Un poquito de espectáculo») ----
    [50.03, "c09e", 46.0, 0.7, 1.05, 1.10, 0.5, 0.45, "corte"],
    [51.61, "c02", 43.4, 0.7, 1.35, 1.40, 0.27, 0.44, "corte"],
    [52.40, "c12", 16.2, 0.5, 1.12, 1.18, 0.33, 0.45, "golpe"],     # drop: lanzamiento de coctelera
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
    # ---- «Un lanzamiento por aquí, una botella en el aire por allá…» ----
    [72.53, "c09e", 13.8, 0.6, 1.05, 1.10, 0.5, 0.45, "golpe"],
    [73.71, "c11", 158.15, 0.5, 1.0, 1.05, 0.38, 0.45, "golpe"],   # la botella en el aire, los invitados se ríen
    [76.08, "c12", 83.0, 0.6, 1.15, 1.22, 0.30, 0.42, "corte"],     # «una bebida que se entrega con estilo»
    [77.66, "c07", 130.8, 1.0, 1.05, 1.10, 0.5, 0.45, "corte"],
    [78.85, "c04", 90.0, 0.6, 1.05, 1.12, 0.5, 0.45, "corte"],
    [80.03, "c11", 146.0, 1.0, 1.12, 1.18, 0.40, 0.50, "corte"],   # «sacar una sonrisa»
    [81.61, "c07", 137.3, 0.45, 1.0, 1.05, 0.5, 0.45, "corte"],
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
    [99.28, "c13", 21.0, 1.0, 1.48, 1.53, 0.62, 0.90, "corte"],    # «mezclar ingredientes»
    [100.67, "c10", 16.3, 1.0, 1.10, 1.16, 0.55, 0.50, "corte"],   # «Me gusta experimentar»
    [102.06, "c09", 34.0, 0.7, 1.0, 1.06, 0.5, 0.5, "corte"],
    [103.46, "c05", 5.4, 0.75, 1.0, 1.06, 0.5, 0.45, "corte"],     # «cuidar cada presentación»
    [105.31, "c09", 17.0, 0.6, 1.0, 1.06, 0.5, 0.5, "corte"],
    [106.71, "c09", 48.5, 0.7, 1.0, 1.06, 0.5, 0.5, "corte"],
    # ---- «Porque cada evento…»: el tema completo, de vuelta al evento ----
    [108.10, "c11", 160.25, 0.55, 1.0, 1.05, 0.38, 0.45, "destello"],  # segunda botella al aire
    [109.49, "c02", 32.0, 1.0, 1.08, 1.15, 0.38, 0.44, "corte"],
    [110.88, "c05", 17.8, 0.55, 1.0, 1.06, 0.5, 0.45, "corte"],
    [112.74, "c11", 49.8, 1.0, 1.15, 1.20, 0.35, 0.48, "corte"],   # «seguir creciendo en lo que tanto me apasiona»
    [114.60, "c07", 116.1, 0.7, 1.0, 1.06, 0.5, 0.45, "corte"],
    [116.46, "c02", 7.0, 1.0, 1.10, 1.16, 0.55, 0.5, "corte"],
    [118.32, "c07", 132.0, 0.55, 1.0, 1.05, 0.5, 0.45, "corte"],
    [120.18, "c02", 20.0, 1.0, 1.10, 1.16, 0.38, 0.44, "corte"],
    [122.04, "c05", 10.5, 1.0, 1.0, 1.06, 0.5, 0.45, "corte"],
    [123.90, "c11", 164.6, 1.0, 1.12, 1.18, 0.45, 0.50, "corte"],  # «una experiencia que valga la pena recordar»
    [125.76, "c07", 44.8, 0.7, 1.0, 1.05, 0.5, 0.45, "corte"],
    [127.62, "c02", 33.5, 1.0, 1.08, 1.15, 0.38, 0.44, "corte"],
    [129.48, "c07", 113.0, 0.7, 1.0, 1.05, 0.5, 0.45, "golpe"],
    [130.87, "c04", 91.0, 0.8, 1.05, 1.10, 0.5, 0.45, "corte"],
    [132.27, "c11", 131.7, 1.0, 1.18, 1.22, 0.45, 0.40, "corte"],  # brindis de los invitados: «transmitir emociones»
    [134.59, "c12", 89.0, 0.6, 1.15, 1.20, 0.30, 0.42, "fundido"],  # el cóctel en alto, como al principio
    # ---- Cierre de marca sobre una toma real desenfocada y oscurecida ----
    [136.92, "c12", 76.0, 0.5, 1.10, 1.14, 0.42, 0.45, "fundido"],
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
    # material nuevo (segunda carpeta de Drive)
    "c10": "FWA_10363250-BD4E-471B-915F-830A32A84F6A.mov", "c11": "FWA_529E1EC6-42DE-47CC-B549-E621BA8F4E00.mov",
    "c12": "FWA_823E3723-9130-4068-9286-39188DF90FFB.mov", "c13": "FWA_A246538E-46B6-4D99-8BC7-5236B129C37D.mov",
}
fuentes = dict(DRIVE, c08e=DRIVE["c08"], c09e=DRIVE["c09"],
               f2="20260621_230416.jpg", f4="IMG-20230718-WA0025.jpg", f5="Picsart_24-11-05_11-28-23-210.jpg")
cfg = {
    "fps": 30, "voz_offset": OFF, "fin_marca": planos[-1][0], "total": 146.0,
    "musica": {
        "a": "fiesta-energia/Rollin-at-5.mp3", "a_off": 0.0, "a_fin": 49.4,
        "b": "fiesta-energia/Volatile-Reaction.mp3", "b_off": 22.516, "b_ini": 48.9, "b_fin": 82.6,
        "c": "cinematico-epico/Heroic-Age.mp3", "c_off": 55.39, "c_ini": 82.1,
        "nota": "segundo del video = segundo del tema + *_off",
    },
    "pulsos": [list(x) for x in PULSOS],
    "nombre_voz": [86.05, 90.15],
    "fuentes": fuentes,
    "hlg": ["c01", "c02", "c03", "c04", "c05", "c06", "c07", "c10", "c11", "c12", "c13"],
    "recuerdo": ["c08", "c09", "f2", "f4", "f5"],
    "fotos": {"f4": {"cx": 0.62, "cy": 0.435, "z": 1.15, "mov": "avance"},
              "f5": {"cx": 0.5, "cy": 0.5, "z": 1.05, "mov": "lateral_d"},
              "f2": {"cx": 0.58, "cy": 0.45, "z": 1.1, "mov": "avance"}},
    "nota_planos": "[t voz, fuente, entrada s, velocidad, zoom inicial, zoom final, centro x, centro y, transición]",
    "nota_fuentes": "c08e/c09e: mismo archivo que c08/c09 con el color del evento (tramo de la disciplina); "
                    "c08/c09 con el color de recuerdo (retrospectiva). c10-c13: material nuevo del evento "
                    "(c11 y c12 grabados desde fuera de la barra; c10 y c13 desde las gafas).",
    "planos": planos,
}
(HERE / "montaje.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
print(len(planos), "planos; cierre en", round(cfg["fin_marca"] + OFF, 3), "s del video")
dur = [(planos[k + 1][0] if k + 1 < len(planos) else cfg["total"] - OFF) - planos[k][0] for k in range(len(planos))]
print("duración media", round(sum(dur) / len(dur), 2), "s")
usados = {}                                    # ningún fragmento de un clip se repite
for d, p in zip(dur, planos):
    if p[1][0] == "c":
        a, b = p[2], p[2] + d * p[3]
        for a2, b2, t2 in usados.get(fuentes[p[1]], []):
            if a < b2 - 0.05 and a2 < b - 0.05:
                print("REPETIDO", p[1], round(a, 2), round(b, 2), "con el plano en", t2)
        usados.setdefault(fuentes[p[1]], []).append((a, b, p[0]))
