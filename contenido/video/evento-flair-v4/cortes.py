#!/usr/bin/env python3
"""Lista de planos del reel v4: documental corto de ESTE evento, hecha de cero. Escribe montaje.json.

Uso: python cortes.py

Criterios (pedidos por Ramil después de la v3):
- El evento manda. El material antiguo (c08, c09 y las fotos) solo sale en la retrospectiva de la presentación,
  entre «Un proyecto que nace de mi pasión…» y «…mezclar ingredientes» (90,45-100,67 s del video).
- Ningún momento se repite: cada plano tiene una etiqueta de momento única, y además se comprueba que ningún
  fragmento de un clip quede a menos de MARGEN segundos de otro plano del mismo clip.
- El compañero de equipo (barba, polo blanco con franja negra) no sale: sus tramos están en EVITAR y se comprueban.
- Tampoco el niño invitado, refrescos con etiqueta, neveras ni el teléfono.

Cada corte se escribe en segundos del video final (aprox.) y se mueve al pulso más cercano de la canción que suena
en ese tramo. En montaje.json queda en segundos de la voz (video - voz_offset), como lo leen los demás scripts.

Formato: [t, fuente, entrada_s, velocidad, zoom_ini, zoom_fin, centro_x, centro_y, transición, momento]
Transiciones: corte, golpe (corte con un leve zoom que asienta, solo visual), fundido, destello, negro (solo el primero).
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OFF = 0.5
MARGEN = 0.5        # s mínimos entre dos fragmentos del mismo clip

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

C02F = (1.30, 1.36, 0.27, 0.44)      # flair de día: encuadre cerrado en Ramil (deja fuera al niño)
C12F = (1.12, 1.18, 0.33, 0.45)      # flair en trípode, con el invitado mirando
L = [
    # ---- Gancho: «Hay eventos a los que simplemente te invitan… Hoy nos toca uno de esos.» ----
    [0.00, "c02", 45.0, 0.45, *C02F, "negro", "flair de día: lanzamiento alto"],
    [2.58, "c11", 92.0, 1.0, 1.05, 1.10, 0.5, 0.5, "corte", "invitados en las mesas"],
    [3.74, "c11", 10.6, 1.0, 1.08, 1.14, 0.40, 0.5, "corte", "Ramil en su barra"],
    [5.48, "c10", 0.0, 0.4, 1.05, 1.10, 0.5, 0.45, "corte", "el evento visto desde la barra"],
    [7.80, "c12", 83.0, 0.75, 1.15, 1.22, 0.30, 0.42, "corte", "el cóctel en alto ante los invitados"],
    # ---- Traslado: «Nos trasladamos hasta un evento privado…» ----
    [10.70, "c01", 0.4, 1.0, 1.10, 1.16, 0.5, 0.5, "fundido", "carretera"],
    [12.45, "c01", 14.9, 1.0, 1.15, 1.22, 0.5, 0.5, "corte", "Ramil al volante"],
    [13.61, "c11", 0.0, 1.0, 1.05, 1.10, 0.5, 0.5, "corte", "el lugar: mesas bajo el árbol"],
    # ---- Llegada: «Llegamos, organizamos nuestra estación, ponemos las cervezas a enfriar…» ----
    [15.35, "c12", 2.2, 1.0, 1.30, 1.36, 0.30, 0.38, "corte", "Ramil monta su estación (trípode)"],
    [17.67, "c05", 4.8, 1.0, 1.0, 1.06, 0.5, 0.45, "corte", "ordena la estación (4K): «Llegamos, organizamos»"],
    [20.00, "c03", 1.0, 1.0, 1.20, 1.28, 0.52, 0.62, "corte", "cervezas al hielo"],
    [21.73, "c06", 1.0, 1.0, 1.15, 1.20, 0.5, 0.72, "corte", "alfombrilla con guarniciones en orden"],
    [23.48, "c11", 16.4, 0.7, 1.05, 1.10, 0.5, 0.5, "corte", "invitados charlando: «aunque todavía no lo sepan»"],
    [26.38, "c10", 94.2, 0.6, 1.38, 1.43, 0.60, 0.72, "corte", "vierte en el jigger (lento): «la experiencia ya comenzó»"],
    # ---- Ambiente y servicio ----
    [28.70, "c02", 6.6, 1.0, 1.05, 1.10, 0.5, 0.5, "corte", "el ambiente: invitados en el bufé"],
    [31.02, "c11", 100.9, 1.0, 1.05, 1.10, 0.55, 0.5, "corte", "llegan los invitados"],
    [32.76, "c07", 143.4, 0.8, 1.10, 1.16, 0.5, 0.5, "corte", "un invitado espera su bebida (gafas)"],
    [34.50, "c11", 109.8, 1.0, 1.12, 1.18, 0.45, 0.5, "corte", "atiende a los tres invitados"],
    [35.67, "c10", 44.2, 0.8, 1.05, 1.10, 0.5, 0.5, "corte", "entrega el cóctel a la invitada de blanco"],
    [37.41, "c10", 49.0, 0.8, 1.05, 1.10, 0.5, 0.45, "corte", "la invitada de blanco aprueba"],
    [38.57, "c07", 18.3, 0.8, 1.05, 1.10, 0.5, 0.42, "corte", "invitado con gafas sonríe"],
    [40.31, "c07", 148.6, 0.6, 1.15, 1.20, 0.5, 0.65, "corte", "rodajas de limón con pinza: «los pequeños detalles»"],
    [42.63, "c10", 36.0, 0.7, 1.20, 1.26, 0.66, 0.70, "corte", "pone la menta en el cóctel"],
    [44.95, "c11", 25.0, 1.0, 1.12, 1.18, 0.35, 0.5, "corte", "Ramil sonríe a cámara: «vamos a hablar claro»"],
    [46.70, "c07", 111.9, 0.35, 1.0, 1.05, 0.5, 0.45, "corte", "invitado baila: «no tiene por qué ser aburrida»"],
    # ---- Flair (entra «Volatile Reaction»; drop en «Un poquito de espectáculo») ----
    [48.44, "c12", 12.4, 0.8, *C12F, "corte", "agita frente al invitado: «cuando llega el momento»"],
    [50.03, "c02", 39.6, 0.7, *C02F, "corte", "agita junto a la cara, mirando a cámara"],
    [52.40, "c12", 15.5, 0.5, *C12F, "golpe", "lanzamiento alto de coctelera (drop)"],
    [53.98, "c11", 146.0, 0.8, 1.12, 1.18, 0.40, 0.5, "corte", "saluda y los invitados se ríen: «buena energía»"],
    [55.17, "c02", 42.8, 0.6, *C02F, "golpe", "giro y lanzamiento por detrás de la cabeza"],
    [56.35, "c02", 46.9, 0.5, *C02F, "corte", "movimiento por la espalda: «ese toque diferente»"],
    # ---- «El flair es una disciplina…» ----
    [59.51, "c11", 49.8, 0.8, 1.15, 1.20, 0.35, 0.48, "corte", "agita concentrado"],
    [61.09, "c02", 49.2, 0.6, *C02F, "golpe", "lanza y voltea la coctelera"],
    [62.66, "c02", 51.0, 0.6, *C02F, "corte", "equilibrio sobre la mano: «habilidad»"],
    [63.85, "c12", 18.4, 0.6, *C12F, "golpe", "atrapa frente al invitado: «coordinación»"],
    [64.64, "c13", 20.4, 0.8, 1.45, 1.50, 0.62, 0.88, "corte", "mide en el jigger: «técnica»"],
    [65.43, "c11", 150.4, 0.8, 1.12, 1.18, 0.40, 0.5, "corte", "gira la botella, los invitados se ríen: «entretenimiento»"],
    [66.61, "c12", 20.0, 0.6, *C12F, "golpe", "lanza frente al invitado y sonríe: «parezcan sencillos»"],
    [68.59, "c11", 94.6, 1.0, 1.10, 1.16, 0.40, 0.5, "corte", "prepara concentrado: «práctica»"],
    [70.17, "c11", 184.4, 0.9, 1.10, 1.16, 0.45, 0.5, "corte", "trabaja en la barra: «dedicación»"],
    [71.35, "c02", 0.0, 1.0, 1.08, 1.14, 0.38, 0.44, "corte", "la estación con invitados: «horas de trabajo»"],
    # ---- «Un lanzamiento por aquí, una botella en el aire por allá…» ----
    [72.53, "c07", 124.3, 0.5, 1.0, 1.05, 0.5, 0.45, "golpe", "la coctelera gira sobre las mesas (gafas)"],
    [74.30, "c11", 158.0, 0.5, 1.0, 1.05, 0.38, 0.45, "golpe", "la botella en el aire"],
    [76.08, "c10", 167.9, 0.7, 1.05, 1.10, 0.5, 0.5, "corte", "entrega con estilo el cóctel con menta"],
    [77.66, "c10", 175.4, 0.8, 1.05, 1.10, 0.5, 0.45, "corte", "la invitada sonríe con su cóctel"],
    [79.24, "c07", 131.1, 0.7, 1.0, 1.05, 0.5, 0.45, "corte", "un invitado se ríe: «sacar una sonrisa»"],
    [80.82, "c11", 131.2, 0.8, 1.12, 1.18, 0.45, 0.45, "corte", "los invitados brindan"],
    # ---- Quién soy (entra «Heroic Age») ----
    [82.56, "c05", 12.8, 1.0, 1.0, 1.06, 0.5, 0.45, "fundido", "Ramil prepara de frente (4K)"],
    [84.88, "c11", 176.2, 0.8, 1.10, 1.16, 0.30, 0.45, "corte", "Ramil se gira y sonríe: «estoy yo»"],
    [86.74, "c05", 16.0, 0.75, 1.02, 1.08, 0.5, 0.45, "corte", "muestra el cóctel (rótulo con el nombre)"],
    # ---- Retrospectiva: lo único que no es de este evento, en orden cronológico ----
    [90.45, "f4", 0, 1, 1, 1, 0, 0, "destello", "foto 2023"],
    [92.77, "f5", 0, 1, 1, 1, 0, 0, "fundido", "foto 2024"],
    [94.63, "c09", 36.0, 0.7, 1.0, 1.06, 0.5, 0.5, "corte", "flair de noche con dos latas (2026)"],
    [96.49, "f2", 0, 1, 1, 1, 0, 0, "corte", "foto 2026"],
    [98.35, "c08", 6.2, 1.0, 1.25, 1.30, 0.5, 0.42, "corte", "vertido largo en otra barra (2026)"],
    # ---- De vuelta al evento: «Me gusta experimentar…» ----
    [100.67, "c13", 30.4, 0.9, 1.30, 1.36, 0.70, 0.75, "fundido", "vierte el jugo: «experimentar»"],
    [102.06, "c10", 86.0, 0.8, 1.20, 1.26, 0.55, 0.75, "corte", "trabaja con el jigger: «aprender cosas nuevas»"],
    [103.46, "c05", 8.8, 1.0, 1.0, 1.06, 0.5, 0.45, "corte", "decora los vasos (4K): «cuidar cada presentación»"],
    [105.31, "c10", 182.8, 0.25, 1.15, 1.20, 0.42, 0.58, "corte", "otra invitada sonríe: «sorprender a las personas»"],
    # ---- «Porque cada evento…»: el tema completo ----
    [108.10, "c04", 40.6, 0.8, 1.0, 1.05, 0.5, 0.5, "destello", "vista amplia del evento"],
    [109.96, "c12", 69.0, 1.0, 1.10, 1.16, 0.38, 0.45, "corte", "prepara con el invitado esperando: «dar lo mejor de mí»"],
    [112.28, "c11", 20.6, 0.8, 1.10, 1.16, 0.40, 0.5, "corte", "vierte el jugo en la barra: «lo que tanto me apasiona»"],
    [114.60, "c06", 23.0, 0.8, 1.20, 1.25, 0.5, 0.40, "corte", "invitados alrededor de la barra"],
    [115.99, "c04", 50.6, 0.8, 1.0, 1.05, 0.5, 0.5, "corte", "mesas llenas: «el tamaño del evento»"],
    [117.85, "c10", 25.8, 0.8, 1.05, 1.10, 0.5, 0.5, "corte", "llegan más invitados: «ni quiénes sean»"],
    [119.71, "c12", 38.0, 0.9, 1.25, 1.30, 0.30, 0.42, "corte", "entrega a la invitada de granate: «dedicación»"],
    [122.50, "c13", 85.1, 0.35, 1.10, 1.16, 0.45, 0.42, "corte", "invitado con barba sonríe a cámara"],
    [124.36, "c11", 163.6, 0.8, 1.08, 1.14, 0.30, 0.5, "corte", "entrega una bebida y los invitados la disfrutan: «servir una bebida»"],
    [128.08, "c10", 132.6, 0.8, 1.05, 1.10, 0.5, 0.45, "corte", "las mesas llenas desde la barra"],
    [129.94, "c11", 123.0, 0.8, 1.10, 1.16, 0.40, 0.45, "corte", "Ramil brinda con los invitados: «crear momentos»"],
    [132.27, "c10", 180.4, 0.6, 1.05, 1.10, 0.5, 0.45, "corte", "la invitada brinda hacia la barra: «buena impresión»"],
    [134.59, "c11", 56.6, 0.8, 1.05, 1.10, 0.5, 0.5, "fundido", "las mesas: «después de que termine»"],
    # ---- Cierre de marca sobre una toma real desenfocada y oscurecida ----
    [136.92, "c11", 86.0, 0.35, 1.05, 1.08, 0.5, 0.5, "fundido", "fondo del cierre"],
]

# ---- Tramos que no deben salir (segundos del clip) ----
EVITAR = {
    "compañero": {"c04": [(27.5, 36.0), (79.0, 93.6)], "c07": [(0.0, 1.6)], "c10": [(169.3, 175.0)],
                  "c13": [(60, 73), (86, 93), (99, 103), (111, 114), (234, 246)]},
    "niño": {"c02": [(2.0, 4.6), (13.5, 15.5), (16.5, 36.0), (36.8, 38.7), (53.0, 93.4)],
             "c04": [(44, 48), (55, 76)], "c13": [(104, 110)]},
    "etiqueta/refresco": {"c04": [(12, 18)], "c05": [(0, 2.2)], "c13": [(125, 127), (174, 186)]},
    "neveras/teléfono": {"c07": [(92, 101)], "c06": [(29, 43)], "c13": [(62, 76), (155, 160)],
                         "c10": [(120, 129)], "c11": [(6, 9.5), (27, 42), (181.5, 184)]},
}
ANTIGUO = ("c08", "c09", "f2", "f4", "f5")
RETRO = (90.4, 100.7)                       # segundos del video
# Hora de grabación (s desde las 15:00 del evento) para detectar dos ángulos del mismo momento
RELOJ = {"c02": 8, "c13": 1148, "c03": 1474, "c04": 1637, "c05": 1650, "c12": 1840, "c06": 2655, "c10": 2899,
         "c11": 4996, "c07": 7018}

planos, ultimo, errores = [], -1, []
for p in L:
    t = 0.0 if p[0] == 0 else pulso(p[0])
    assert t > ultimo + 0.3, f"cortes demasiado juntos en {p}"
    ultimo = t
    planos.append([round(t - OFF, 3)] + p[1:9])
planos[0][0] = -OFF
TOTAL = 146.0
dur = [(planos[k + 1][0] if k + 1 < len(planos) else TOTAL - OFF) - planos[k][0] for k in range(len(planos))]
momentos = [p[9] for p in L]
for m in set(momentos):
    if momentos.count(m) > 1:
        errores.append(f"momento repetido: {m}")
tramos = []
for k, (d, p) in enumerate(zip(dur, planos)):
    src, a = p[1], p[2]
    vt = p[0] + OFF
    if src in ANTIGUO and not (RETRO[0] <= vt < RETRO[1]):
        errores.append(f"material antiguo fuera de la retrospectiva: plano {k} ({src}) en {vt:.2f}")
    if src in ANTIGUO or src.startswith("f"):
        continue
    b = a + d * p[3] + 0.2                     # 0,2 s de cola para las transiciones
    for motivo, por_clip in EVITAR.items():
        for x, y in por_clip.get(src, []):
            if a < y and x < b:
                errores.append(f"{motivo}: plano {k} {src} {a:.1f}-{b:.1f} toca {x}-{y}")
    for k2, src2, a2, b2 in tramos:
        if src2 == src and a < b2 + MARGEN and a2 < b + MARGEN:
            errores.append(f"mismo momento: plano {k} {src} {a:.1f}-{b:.1f} y plano {k2} {a2:.1f}-{b2:.1f}")
        if src2 != src and src in RELOJ and src2 in RELOJ:
            ga, gb, ga2, gb2 = RELOJ[src] + a, RELOJ[src] + b, RELOJ[src2] + a2, RELOJ[src2] + b2
            if ga < gb2 + 3 and ga2 < gb + 3:
                errores.append(f"mismo momento desde dos ángulos: plano {k} {src} y plano {k2} {src2}")
    tramos.append((k, src, a, b))

DRIVE = {
    "c01": "FWA_481FDE10-67E0-4D40-9B45-A7CF1EFD39B9.mov", "c02": "FWA_C0D2355D-86D4-48C0-9335-917EBFDA790D.mov",
    "c03": "FWA_5851180F-CE3A-439E-A8CE-7B24662A3635.mov", "c04": "FWA_B76A3383-9C4D-4D06-987C-E85AF93A4A1F.mov",
    "c05": "IMG_4348.MOV", "c06": "FWA_4DCDEACD-B5A4-4222-8380-2F7D04FFB065.mov",
    "c07": "FWA_A50A070C-3E67-438F-AB35-453BD80E6D8B.mov", "c08": "20260915_192643_1.mp4",
    "c09": "Snapchat-1919426867.mp4",
    "c10": "FWA_10363250-BD4E-471B-915F-830A32A84F6A.mov", "c11": "FWA_529E1EC6-42DE-47CC-B549-E621BA8F4E00.mov",
    "c12": "FWA_823E3723-9130-4068-9286-39188DF90FFB.mov", "c13": "FWA_A246538E-46B6-4D99-8BC7-5236B129C37D.mov",
}
fuentes = dict(DRIVE, f2="20260621_230416.jpg", f4="IMG-20230718-WA0025.jpg", f5="Picsart_24-11-05_11-28-23-210.jpg")
cfg = {
    "fps": 30, "voz_offset": OFF, "fin_marca": planos[-1][0], "total": TOTAL,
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
    "nota_fuentes": "c01-c07 y c10-c13: el evento (c02, c05, c11 y c12 desde fuera de la barra; c03, c04, c06, c07, "
                    "c10 y c13 desde las gafas). c08, c09 y las fotos: trabajos anteriores, solo en la retrospectiva.",
    "momentos": momentos,
    "planos": planos,
}
(HERE / "montaje.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
ev = sum(d for d, p in zip(dur, planos) if p[1] not in ANTIGUO)
print(len(planos), "planos; cierre en", round(cfg["fin_marca"] + OFF, 3), "s del video;",
      "duración media", round(sum(dur) / len(dur), 2), "s")
print(f"del evento: {ev:.1f} s de {TOTAL - OFF:.1f} ({100 * ev / (TOTAL - OFF):.0f} %); "
      f"material antiguo: {TOTAL - OFF - ev:.1f} s, solo en la retrospectiva")
for e in errores:
    print("ERROR", e)
sys.exit(1 if errores else 0)
