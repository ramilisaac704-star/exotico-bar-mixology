#!/usr/bin/env python3
"""Lista de planos del reel v6. Escribe montaje.json.

Uso: python cortes.py

Lo que dijo Ramil de la v5: «algunos videos se ven como gelatinoso, y repites muchos videos habiendo tantos;
hay muchos videos de flair y no lo usas bien». Duración: completa, 2:26, con toda la narración.

- Sin gelatina: todos los planos van a velocidad real con los fotogramas originales. Nada de estabilización
  por flujo óptico ni de cámara lenta interpolada (eran la causa). Las tomas en primera persona salen solo de
  tramos en que la cabeza está quieta (medido fotograma a fotograma); los lanzamientos vistos desde las
  Ray-Ban (giros bruscos de cabeza) ya no se usan.
- Sin repeticiones: cada momento sale una sola vez, ningún clip va seguido de sí mismo, ningún clip sale más
  de 9 veces (cada vez con otra acción) y ningún invitado protagoniza más de dos planos.
- El flair, bien aprovechado: los trucos completos (preparación, lanzamiento y atrapada) vistos desde fuera,
  donde se ve a Ramil de cuerpo entero: la cámara fija frente a la barra (c12), el flair de día (c02) y la
  botella ante los invitados (c11). Cada truco dura lo que dura de verdad, sin trocearlo.
- Siguen las reglas de antes: el compañero de equipo no sale, el material antiguo (c08, c09, f2, f4, f5) solo
  en la retrospectiva, y nada de niños, etiquetas, neveras ni desorden.

Formato: [t, fuente, entrada_s, velocidad, zoom_ini, zoom_fin, centro_x, centro_y, transición, momento]
La velocidad es siempre 1 (planos.py se niega a otra cosa).
Transiciones: corte, golpe (leve zoom que asienta, solo visual), fundido, destello, negro (solo el primero).
"""
import json
import sys
from collections import Counter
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


C12F = (1.30, 1.33, 0.32, 0.42)      # cámara fija, rutina de flair: Ramil entero (fuera la nevera y la barra)
C12B = (1.22, 1.26, 0.30, 0.41)      # cámara fija, segunda posición: Ramil y los invitados (fuera las neveras)
C02F = (1.30, 1.33, 0.27, 0.44)      # flair de día: Ramil entero (fuera el niño de la derecha)

L = [
    # ---- Gancho: «Hay eventos a los que simplemente te invitan… Hoy nos toca uno de esos.» ----
    [0.00, "c12", 85.60, 1, *C12B, "negro", "el cóctel en alto ante los invitados: «Hay eventos…»"],
    [2.58, "c04", 0.50, 1, 1.35, 1.39, 0.71, 0.37, "corte", "POV: invitados frente a su barra mientras sirve: «confían en ti»"],
    [5.48, "c06", 24.00, 1, 1.08, 1.12, 0.50, 0.42, "corte", "POV: invitados sentados y otros llegando: «experiencia exclusiva»"],
    [8.38, "c11", 16.55, 1, 1.05, 1.09, 0.50, 0.45, "corte", "las mesas de invitados bajo el árbol: «uno de esos»"],
    # ---- Traslado ----
    [10.70, "c01", 5.00, 1, 1.10, 1.14, 0.50, 0.50, "fundido", "Ramil al volante: «Nos trasladamos… cada detalle cuenta»"],
    [14.19, "c12", 1.20, 1, 1.30, 1.34, 0.30, 0.38, "corte", "Ramil monta su estación: «demostrar lo que hacemos»"],
    # ---- Llegada ----
    [17.67, "c05", 8.20, 1, 1.45, 1.50, 0.58, 0.37, "corte", "4K: abre las limas en su estación, con sus Ray-Ban: «organizamos nuestra estación»"],
    [20.57, "c03", 0.50, 1, 1.30, 1.34, 0.42, 0.45, "corte", "POV: las cervezas al hielo"],
    [22.31, "c10", 17.90, 1, 1.40, 1.45, 0.52, 0.72, "corte", "POV: la barra en orden: «todo en orden»"],
    [24.06, "c06", 0.50, 1, 1.10, 1.14, 0.55, 0.45, "corte", "POV: un invitado sentado mientras sirve: «todavía no lo sepan»"],
    [26.38, "c13", 20.50, 1, 1.40, 1.44, 0.74, 0.72, "corte", "POV: mide en el jigger: «ya comenzó»"],
    # ---- Ambiente y servicio ----
    [28.70, "c02", 8.50, 1, 1.05, 1.09, 0.50, 0.50, "corte", "el bufé con los invitados: «toma vida el ambiente»"],
    [31.02, "c10", 26.00, 1, 1.05, 1.09, 0.50, 0.45, "corte", "POV: llegan los invitados bajo el árbol y los saluda: «Llegan los invitados»"],
    [33.34, "c12", 35.30, 1, 1.45, 1.49, 0.38, 0.47, "corte", "prepara y entrega la bebida a la invitada de granate: «que no falte nada… entregamos bebidas»"],
    [37.99, "c10", 110.30, 1, 1.05, 1.09, 0.50, 0.45, "corte", "POV: llega la invitada de azul, sonriendo: «bien recibida»"],
    [39.73, "c07", 149.00, 1, 1.15, 1.20, 0.60, 0.62, "corte", "POV: vaso con rodajas de limón: «los pequeños detalles»"],
    [42.05, "c10", 34.90, 1, 1.45, 1.49, 0.75, 0.70, "corte", "POV: la menta en el cóctel: «gran experiencia»"],
    [44.37, "c02", 39.20, 1, 1.25, 1.29, 0.27, 0.44, "corte", "agita junto a la cara mirando a cámara: «vamos a hablar claro»"],
    [46.70, "c07", 24.00, 1, 1.10, 1.15, 0.50, 0.55, "corte", "POV: la coctelera en la mano, las mesas detrás: «no tiene por qué ser aburrida»"],
    # ---- Flair (entra «Volatile Reaction»; drop en «Un poquito de espectáculo»): trucos completos ----
    [48.44, "c12", 12.20, 1, *C12F, "corte", "agita, voltea la coctelera y la lanza: «nos ponemos creativos»"],
    [52.40, "c02", 44.70, 1, *C02F, "golpe", "lanzamiento alto y atrapada: «espectáculo»"],
    [54.37, "c11", 145.80, 1, 1.15, 1.19, 0.36, 0.40, "corte", "saluda y los invitados se ríen: «buena energía»"],
    [56.35, "c02", 47.25, 1, *C02F, "corte", "la pasa por la espalda, gira y la voltea: «flair bartending»"],
    [59.51, "c12", 19.30, 1, *C12F, "golpe", "lanzamiento alto con giro y atrapada: «una disciplina»"],
    [62.66, "c13", 36.00, 1, 1.35, 1.39, 0.66, 0.70, "corte", "POV: trabaja la coctelera: «coordinación, técnica»"],
    [64.64, "c02", 50.96, 1, *C02F, "golpe", "volteos y lanzamiento: «entretenimiento»"],
    [66.61, "c11", 150.00, 1, 1.12, 1.16, 0.33, 0.42, "corte", "muestra la botella a los invitados: «parezcan sencillos»"],
    [69.37, "c07", 79.00, 1, 1.30, 1.34, 0.68, 0.70, "corte", "POV: sirve con el jigger: «práctica, dedicación… horas de trabajo»"],
    [72.53, "c12", 16.75, 1, *C12F, "golpe", "la pasa por la espalda y la atrapa tras la cabeza: «Un lanzamiento por aquí»"],
    [74.11, "c11", 157.50, 1, 1.00, 1.04, 0.37, 0.40, "golpe", "la botella vuela sobre su mano: «una botella en el aire por allá»"],
    [76.08, "c13", 200.40, 1, 1.12, 1.16, 0.58, 0.50, "corte", "POV: sirve el cóctel a la invitada de blanco: «con estilo»"],
    [79.24, "c11", 133.00, 1, 1.50, 1.55, 0.58, 0.45, "corte", "brindan con la cerveza servida en servilleta: «sacar una sonrisa»"],
    [81.21, "c07", 40.55, 1, 1.45, 1.49, 0.45, 0.345, "corte", "POV: el invitado de gafas sonríe: «disfrutando del evento»"],
    # ---- Quién soy (entra «Heroic Age»): Ramil, y se congela bajo su nombre ----
    [82.56, "c11", 176.20, 1, 1.30, 1.35, 0.40, 0.45, "fundido", "Ramil se gira y sonríe a cámara: «si todavía no me conocen»"],
    [84.88, "c05", 13.17, 1, 1.50, 1.55, 0.58, 0.40, "corte", "4K: termina su vaso y mira a cámara: «estoy yo»"],
    [86.74, "f9", 0, 1, 1, 1, 0, 0, "destello", "congelado: Ramil mira a cámara (rótulo con el nombre)"],
    # ---- Retrospectiva: lo único que no es de este evento, en orden cronológico ----
    [90.45, "f4", 0, 1, 1, 1, 0, 0, "destello", "foto 2023"],
    [92.77, "f5", 0, 1, 1, 1, 0, 0, "fundido", "foto 2024"],
    [94.63, "c09", 36.0, 1, 1.0, 1.06, 0.5, 0.5, "corte", "flair de noche con dos latas (2026)"],
    [96.49, "f2", 0, 1, 1, 1, 0, 0, "corte", "foto 2026"],
    [98.35, "c08", 6.2, 1, 1.25, 1.30, 0.5, 0.42, "corte", "vertido largo en otra barra (2026)"],
    # ---- De vuelta al evento: «Me gusta experimentar…» ----
    [100.67, "c13", 30.40, 1, 1.30, 1.36, 0.70, 0.75, "fundido", "POV: vierte el jugo: «Me gusta experimentar… cuidar cada presentación»"],
    [104.85, "c07", 68.30, 1, 1.38, 1.42, 0.77, 0.74, "corte", "POV: vierte en la estación ordenada: «sorprender a las personas»"],
    # ---- «Porque cada evento…»: el tema completo ----
    [108.10, "c04", 40.70, 1, 1.05, 1.09, 0.50, 0.45, "destello", "POV: las mesas llenas de invitados: «Porque cada evento»"],
    [110.89, "c02", 0.00, 1, 1.10, 1.14, 0.36, 0.45, "corte", "Ramil prepara mientras llegan invitados: «dar lo mejor de mí»"],
    [112.74, "c07", 155.00, 1, 1.52, 1.55, 0.57, 0.33, "corte", "POV: un invitado con la cerveza en servilleta mientras adorna el cóctel: «seguir creciendo»"],
    [114.14, "c10", 15.00, 1, 1.45, 1.48, 0.655, 0.45, "corte", "POV: sirve el cóctel ante las mesas llenas: «lo que tanto me apasiona»"],
    [116.46, "c02", 6.08, 1, 1.05, 1.09, 0.50, 0.45, "corte", "de su barra al bufé lleno de invitados: «no importa el tamaño del evento»"],
    [118.32, "c11", 112.00, 1, 1.10, 1.14, 0.34, 0.42, "corte", "atiende a los invitados de negro: «Cada cliente merece dedicación»"],
    [121.57, "c13", 38.60, 1, 1.35, 1.39, 0.66, 0.70, "corte", "POV: trabaja en la estación: «profesionalidad»"],
    [123.89, "c10", 137.00, 1, 1.30, 1.34, 0.45, 0.40, "corte", "POV: la invitada de azul sonríe en la barra: «una experiencia que valga la pena recordar»"],
    [125.28, "c12", 73.40, 1, *C12B, "corte", "levanta el cóctel y se lo entrega a los invitados: «no se trata solamente de servir una bebida»"],
    [129.93, "c11", 125.50, 1, 1.10, 1.14, 0.36, 0.42, "corte", "Ramil brinda con los invitados: «crear momentos»"],
    [132.25, "c10", 54.70, 1, 1.05, 1.09, 0.50, 0.45, "corte", "POV: la invitada de blanco se ríe con su cóctel: «transmitir emociones»"],
    # ---- Cierre de marca: la última toma se ve y luego se desenfoca y oscurece bajo el sello ----
    [134.11, "c11", 85.50, 1, 1.05, 1.09, 0.50, 0.45, "fundido", "las mesas bajo el árbol: «una buena impresión» (fondo del cierre)"],
]
FIN_MARCA = 136.892                         # s del video en que empieza el cierre (como en la v4 y la v5)

# ---- Tramos que no deben salir (segundos del clip) ----
EVITAR = {
    "compañero": {"c04": [(27.5, 36.0), (79.0, 93.6)], "c07": [(0.0, 1.6)], "c10": [(7.3, 8.3), (169.3, 175.0)],
                  "c13": [(1.2, 3.0), (60, 73), (74, 80.2), (86, 106), (111, 115), (121.5, 123), (137.5, 142),
                          (171.8, 173.4), (234, 248.5)]},
    "niño": {"c02": [(2.0, 4.6), (13.5, 15.5), (16.5, 36.0), (36.8, 38.7), (53.0, 93.4)],
             "c04": [(44, 48), (50, 79)], "c13": [(103, 110), (166.5, 169)]},
    "etiqueta/refresco": {"c04": [(12, 18)], "c05": [(0, 7.7)],
                          "c07": [(5.6, 15.2), (104.28, 104.7), (117.9, 118.36), (123.9, 124.2)],
                          "c10": [(99.5, 101.5)], "c13": [(48, 53), (125, 127), (174, 186)]},
    "neveras/teléfono": {"c07": [(32.95, 34.0), (92, 101), (102.15, 102.5), (103.1, 103.55), (117.75, 118.1),
                                 (125.25, 126.5)],
                         "c06": [(29, 43)], "c13": [(62, 76), (115, 117.5), (155, 160), (195.0, 196.3)], "c03": [(7, 17)],
                         "c10": [(89, 90), (120, 129)], "c11": [(6, 9.5), (27, 42), (138.0, 140.5), (181.5, 184)],
                         "c12": [(97, 99.5)]},
    "cabeza en movimiento (gelatina)": {"c07": [(102.5, 106), (118.5, 126)], "c10": [(3.5, 7.6)],
                                        "c13": [(74, 82), (95, 106)], "c01": [(0, 4.9), (9.6, 18.5)]},
}
ANTIGUO = ("c08", "c09", "f2", "f4", "f5")
RETRO = (90.4, 100.7)                       # segundos del video
# Hora de grabación (s desde las 15:00 del evento) para detectar dos ángulos del mismo momento
RELOJ = {"c02": 8, "c13": 1148, "c03": 1474, "c04": 1637, "c05": 1650, "c12": 1840, "c06": 2655, "c10": 2899,
         "c11": 4996, "c07": 7018}
CONGELADO = {"f9": ("c05", 15.0)}           # fotograma congelado: clip y segundo de fotos/f9.png
POV_CLIPS = ("c03", "c04", "c06", "c07", "c10", "c13")
FLAIR = ("c12", 12.2, 23.6), ("c02", 39.2, 53.0), ("c11", 145.6, 161.5)

planos, ultimo, errores, avisos = [], -1, [], []
for k, p in enumerate(L):
    t = 0.0 if p[0] == 0 else pulso(p[0])
    assert t > ultimo + 0.3, f"cortes demasiado juntos en {p}"
    ultimo = t
    if p[3] != 1:
        errores.append(f"plano {k}: velocidad {p[3]} (la v6 va siempre a velocidad real)")
    planos.append([round(t - OFF, 3)] + p[1:9])
planos[0][0] = -OFF
TOTAL = 146.0
dur = [(planos[k + 1][0] if k + 1 < len(planos) else TOTAL - OFF) - planos[k][0] for k in range(len(planos))]
momentos = [p[9] for p in L]
for m in set(momentos):
    if momentos.count(m) > 1:
        errores.append(f"momento repetido: {m}")
for k in range(1, len(planos)):
    if planos[k][1] == planos[k - 1][1]:
        errores.append(f"el plano {k} sigue al {k - 1} con el mismo clip ({planos[k][1]})")

# el congelado sale del último fotograma del plano anterior (mismo clip, mismo segundo que la foto)
congelados = {}
for k, p in enumerate(planos):
    if p[1] in CONGELADO:
        q = planos[k - 1]
        clip, seg = CONGELADO[p[1]]
        assert q[1] == clip, "el congelado debe ir justo después de su clip"
        n = round((planos[k][0] + OFF) * 30) - round((q[0] + OFF) * 30)
        s = round(q[2] + (n - 1) / 30, 3)
        if abs(s - seg) > 0.02:
            errores.append(f"congelado {p[1]}: el plano {k - 1} termina en {s} s y la foto es del segundo {seg}; "
                           f"entrada correcta {round(seg - (n - 1) / 30, 3)}")
        congelados[p[1]] = {"clip": clip, "s": s}

tramos = []
for k, (d, p) in enumerate(zip(dur, planos)):
    src, a = p[1], p[2]
    vt = p[0] + OFF
    if src in ANTIGUO and not (RETRO[0] <= vt < RETRO[1]):
        errores.append(f"material antiguo fuera de la retrospectiva: plano {k} ({src}) en {vt:.2f}")
    if src in ANTIGUO or src.startswith("f"):
        continue
    # la cola del plano solo se ve si el siguiente entra con fundido o destello (montar.py); si no, 1 fotograma
    sig = planos[k + 1][8] if k + 1 < len(planos) else "corte"
    b = a + d + (0.2 if sig in ("fundido", "destello") else 0.04)
    if k == len(planos) - 1:
        b = a + d
    for motivo, por_clip in EVITAR.items():
        for x, y in por_clip.get(src, []):
            if a < y and x < b:
                errores.append(f"{motivo}: plano {k} {src} {a:.2f}-{b:.2f} toca {x}-{y}")
    for k2, src2, a2, b2 in tramos:
        if src2 == src and a < b2 + MARGEN and a2 < b + MARGEN:
            errores.append(f"mismo momento: plano {k} {src} {a:.2f}-{b:.2f} y plano {k2} {a2:.2f}-{b2:.2f}")
        if src2 != src and src in RELOJ and src2 in RELOJ:
            ga, gb, ga2, gb2 = RELOJ[src] + a, RELOJ[src] + b, RELOJ[src2] + a2, RELOJ[src2] + b2
            if ga < gb2 + 3 and ga2 < gb + 3:
                errores.append(f"mismo momento desde dos ángulos: plano {k} {src} y plano {k2} {src2}")
    tramos.append((k, src, a, b))

usos = Counter(p[1] for p in planos if not p[1].startswith("f") and p[1] not in ANTIGUO)
for c, n in usos.items():
    if n > 9:
        errores.append(f"el clip {c} sale {n} veces (máximo 9)")
    elif n > 7:
        avisos.append(f"el clip {c} sale {n} veces")

DRIVE = {
    "c01": "FWA_481FDE10-67E0-4D40-9B45-A7CF1EFD39B9.mov", "c02": "FWA_C0D2355D-86D4-48C0-9335-917EBFDA790D.mov",
    "c03": "FWA_5851180F-CE3A-439E-A8CE-7B24662A3635.mov", "c04": "FWA_B76A3383-9C4D-4D06-987C-E85AF93A4A1F.mov",
    "c05": "IMG_4348.MOV", "c06": "FWA_4DCDEACD-B5A4-4222-8380-2F7D04FFB065.mov",
    "c07": "FWA_A50A070C-3E67-438F-AB35-453BD80E6D8B.mov", "c08": "20260915_192643_1.mp4",
    "c09": "Snapchat-1919426867.mp4",
    "c10": "FWA_10363250-BD4E-471B-915F-830A32A84F6A.mov", "c11": "FWA_529E1EC6-42DE-47CC-B549-E621BA8F4E00.mov",
    "c12": "FWA_823E3723-9130-4068-9286-39188DF90FFB.mov", "c13": "FWA_A246538E-46B6-4D99-8BC7-5236B129C37D.mov",
}
fuentes = dict(DRIVE, f2="20260621_230416.jpg", f4="IMG-20230718-WA0025.jpg", f5="Picsart_24-11-05_11-28-23-210.jpg",
               f9="IMG_4348.MOV (fotograma del segundo 15,0)")
cfg = {
    "fps": 30, "voz_offset": OFF, "fin_marca": round(FIN_MARCA - OFF, 3), "total": TOTAL,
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
              "f2": {"cx": 0.58, "cy": 0.45, "z": 1.1, "mov": "avance"},
              "f9": {"cx": 0.58, "cy": 0.40, "z": 1.505, "mov": "avance"}},
    "congelados": congelados,
    "nota_planos": "[t voz, fuente, entrada s, velocidad (siempre 1), zoom inicial, zoom final, centro x, centro y, transición]",
    "nota_fuentes": "c03, c04, c06, c07, c10 y c13: desde las Ray-Ban Meta de Ramil (primera persona). c01, c02, c11 "
                    "y c12: Ray-Ban Meta en otra persona (se ve a Ramil). c05: iPhone 4K, Ramil con sus Ray-Ban. "
                    "c08, c09 y las fotos f2, f4, f5: trabajos anteriores, solo en la retrospectiva. f9: fotograma "
                    "congelado de c05.",
    "momentos": momentos,
    "planos": planos,
}
(HERE / "montaje.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
ev = sum(d for d, p in zip(dur, planos) if p[1] not in ANTIGUO)
pov = sum(d for d, p in zip(dur, planos) if p[1] in POV_CLIPS)
fl = sum(d for d, p in zip(dur, planos) if any(p[1] == c and a <= p[2] < b for c, a, b in FLAIR))
print(len(planos), "planos; cierre en", FIN_MARCA, "s del video;", "duración media", round(sum(dur) / len(dur), 2), "s")
print(f"del evento: {ev:.1f} s de {TOTAL - OFF:.1f}; material antiguo: {TOTAL - OFF - ev:.1f} s, solo en la retrospectiva")
print(f"desde sus Ray-Ban: {sum(1 for p in planos if p[1] in POV_CLIPS)} planos, {pov:.1f} s; "
      f"flair visto desde fuera: {sum(1 for p in planos if any(p[1] == c and a <= p[2] < b for c, a, b in FLAIR))} planos, {fl:.1f} s")
print("usos por clip:", dict(sorted(usos.items())))
print("congelados:", congelados)
for a in avisos:
    print("AVISO", a)
for e in errores:
    print("ERROR", e)
sys.exit(1 if errores else 0)
