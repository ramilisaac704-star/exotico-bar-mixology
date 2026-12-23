#!/usr/bin/env python3
"""Lista de planos del reel v5: el evento contado a través de las Ray-Ban de Ramil. Escribe montaje.json.

Uso: python cortes.py

Lo que pidió Ramil después de la v4: «tienes demasiado contenido para darme tan poco; busca las mejores tomas
cuando tengo puesta la Ray-Ban; haz algo extraordinario».

- Casi la mitad del video se ve desde sus ojos (las Ray-Ban Meta que lleva puestas: c03, c04, c06, c07, c10, c13),
  incluidos sus lanzamientos de coctelera, botella y vaso. El resto lo grabaron otros (c01, c02, c11, c12) o es
  el iPhone en 4K (c05), donde se le ve con las Ray-Ban puestas.
- Las tomas en primera persona se estabilizan tipo gimbal (estabilizar.py) y los lanzamientos llevan cámara lenta
  o rampas de velocidad (1× → 0,3× en lo alto → 1× en la atrapada).
- La presentación termina en un fotograma congelado de Ramil con su cóctel (f9, sacado de c05) bajo su nombre.
- Siguen todas las reglas de la v4: ningún momento se repite, el compañero de equipo no sale, el material antiguo
  (c08, c09, f2, f4, f5) solo está en la retrospectiva, y no hay niños, etiquetas, neveras ni desorden.

Formato: [t, fuente, entrada_s, velocidad, zoom_ini, zoom_fin, centro_x, centro_y, transición, momento, extras]
extras (opcional): {"estab": sigma} estabiliza; {"rampa": [[s, vel], ...]} velocidad variable (s = segundo del clip).
Transiciones: corte, golpe (leve zoom que asienta, solo visual), fundido, destello, negro (solo el primero).
"""
import json
import sys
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
C12F = (1.30, 1.36, 0.34, 0.42)      # flair en trípode: cerrado en Ramil (deja fuera la nevera y las botellas de la barra)
POV = (1.05, 1.10, 0.5, 0.45)        # primera persona: encuadre amplio, estabilizado
E = {"estab": 12}                    # estabilización tipo gimbal
E10 = {"estab": 10}

L = [
    # ---- Gancho: «Hay eventos a los que simplemente te invitan… Hoy nos toca uno de esos.» ----
    [0.00, "c10", 4.37, 0.18, 1.10, 1.14, 0.5, 0.5, "negro", "POV: la coctelera sube contra el cielo (muy lenta) y vuelve a su mano",
     {"estab": 12, "rampa": [[4.37, 0.18], [4.79, 0.18], [4.85, 1.0], [4.97, 1.0]]}],
    [2.58, "c02", 45.0, 0.45, *C02F, "corte", "flair de día: lanzamiento alto"],
    [5.48, "c07", 40.2, 0.8, 1.10, 1.15, 0.5, 0.45, "corte", "POV: el invitado de gafas sonríe a Ramil: «confían en ti»", E10],
    [6.64, "c12", 83.0, 0.75, 1.15, 1.22, 0.30, 0.42, "corte", "el cóctel en alto ante los invitados: «experiencia exclusiva»"],
    [8.38, "c11", 92.0, 0.8, 1.32, 1.38, 0.40, 0.40, "corte", "invitados en las mesas: «hoy nos toca uno de esos»"],
    # ---- Traslado ----
    [10.70, "c01", 0.4, 1.0, 1.10, 1.16, 0.5, 0.5, "fundido", "carretera"],
    [11.87, "c01", 5.6, 0.9, 1.15, 1.22, 0.5, 0.5, "corte", "Ramil al volante"],
    [13.03, "c13", 228.4, 0.6, 1.40, 1.45, 0.62, 0.72, "corte", "POV: pone la menta con pinza en el cóctel: «cuidando cada detalle»", E10],
    [14.19, "c11", 0.0, 1.0, 1.05, 1.10, 0.5, 0.5, "corte", "el lugar: mesas bajo el árbol"],
    [15.35, "c12", 2.2, 1.0, 1.30, 1.36, 0.30, 0.38, "corte", "Ramil monta su estación: «demostrar lo que hacemos»"],
    # ---- Llegada ----
    [17.67, "c05", 7.8, 0.7, 1.45, 1.52, 0.58, 0.37, "corte", "se incorpora en su estación con sus Ray-Ban y abre las limas (4K): «organizamos nuestra estación»"],
    [20.00, "c03", 0.3, 0.6, 1.30, 1.36, 0.42, 0.45, "corte", "POV: las cervezas al hielo"],
    [21.73, "c10", 19.40, 0.40, 1.48, 1.54, 0.52, 0.80, "corte", "POV: la barra en orden, con las limas listas: «todo en orden»", E10],
    [23.48, "c06", 2.4, 0.8, 1.10, 1.15, 0.62, 0.45, "corte", "POV: un invitado sentado, aún sin saberlo", E10],
    [25.22, "c07", 109.6, 0.8, 1.05, 1.10, 0.5, 0.45, "corte", "POV: los invitados charlan en las mesas: «todavía no lo sepan»", E10],
    [26.38, "c10", 94.2, 0.6, 1.38, 1.43, 0.60, 0.72, "corte", "POV: vierte en el jigger (lento): «la experiencia ya comenzó»"],
    # ---- Ambiente y servicio ----
    [28.70, "c02", 6.6, 1.0, 1.05, 1.10, 0.5, 0.5, "corte", "el ambiente: invitados en el bufé"],
    [31.02, "c10", 109.4, 0.8, 1.05, 1.10, 0.5, 0.48, "corte", "POV: llega una invitada a la barra", E10],
    [32.76, "c11", 109.8, 1.0, 1.45, 1.50, 0.45, 0.34, "corte", "atiende a los tres invitados: «que no falte nada»"],
    [34.50, "c13", 147.4, 0.8, 1.30, 1.35, 0.58, 0.72, "corte", "POV: sirve de la coctelera al vaso: «atendemos»", E10],
    [35.67, "c10", 44.2, 0.8, *POV, "corte", "POV: entrega el cóctel a la invitada de blanco", E10],
    [37.41, "c10", 49.0, 0.8, 1.05, 1.10, 0.5, 0.45, "corte", "POV: la invitada de blanco aprueba", E10],
    [38.57, "c10", 180.5, 0.8, 1.05, 1.10, 0.5, 0.42, "corte", "POV: brinda con la invitada de flores: «bien recibida»", E10],
    [40.31, "c07", 148.6, 0.7, 1.15, 1.20, 0.62, 0.62, "corte", "POV: vaso con rodajas de limón: «los pequeños detalles»", E10],
    [41.47, "c10", 36.0, 0.7, 1.20, 1.26, 0.66, 0.70, "corte", "POV: pone la menta en el cóctel"],
    [42.63, "c11", 100.9, 1.0, 1.05, 1.10, 0.55, 0.5, "corte", "llegan invitados a la barra: «una gran experiencia»"],
    [44.95, "c11", 25.0, 1.0, 1.12, 1.18, 0.35, 0.5, "corte", "Ramil sonríe a cámara: «vamos a hablar claro»"],
    [46.70, "c07", 111.9, 0.35, 1.0, 1.05, 0.5, 0.45, "corte", "POV: un invitado baila: «no tiene por qué ser aburrida»"],
    # ---- Flair (entra «Volatile Reaction»; drop en «Un poquito de espectáculo») ----
    [48.44, "c07", 116.4, 0.8, *POV, "corte", "POV: frente a las mesas: «cuando llega el momento»", E],
    [49.64, "c12", 12.4, 0.8, *C12F, "corte", "agita frente al invitado"],
    [50.43, "c02", 39.6, 0.7, *C02F, "corte", "agita junto a la cara, mirando a cámara: «nos ponemos creativos»"],
    [52.40, "c12", 15.5, 0.5, *C12F, "golpe", "lanzamiento alto de coctelera (drop)"],
    [53.98, "c11", 146.0, 0.8, 1.45, 1.50, 0.46, 0.34, "corte", "saluda y los invitados se ríen: «buena energía»"],
    [55.16, "c02", 42.8, 0.6, *C02F, "golpe", "giro y lanzamiento por detrás de la cabeza"],
    [56.35, "c07", 123.16, 0.4, *POV, "corte", "POV: hace girar la coctelera ante dos invitados y la atrapa a velocidad real",
     {"estab": 12, "rampa": [[123.16, 0.4], [123.39, 0.4], [123.42, 1.0], [123.70, 1.0]]}],
    [57.14, "c02", 46.9, 0.5, *C02F, "corte", "movimiento por la espalda: «ese toque diferente»"],
    [58.72, "c10", 6.84, 0.3, 1.12, 1.16, 0.5, 0.38, "golpe", "POV: atrapa la coctelera contra el cielo",
     {"estab": 12, "rampa": [[6.84, 0.3], [6.98, 0.3], [7.03, 1.0], [7.09, 1.0], [7.13, 0.5]]}],
    # ---- «El flair es una disciplina…» ----
    [59.51, "c11", 49.8, 0.8, 1.15, 1.20, 0.35, 0.48, "corte", "agita concentrado"],
    [61.09, "c02", 49.2, 0.6, *C02F, "golpe", "lanza y voltea la coctelera"],
    [62.66, "c02", 51.0, 0.6, *C02F, "corte", "equilibrio sobre la mano: «habilidad»"],
    [63.85, "c12", 18.4, 0.6, *C12F, "golpe", "atrapa frente al invitado: «coordinación»"],
    [64.64, "c13", 23.6, 0.9, 1.30, 1.35, 0.64, 0.75, "corte", "POV: mide en el jigger: «técnica»", E10],
    [65.43, "c11", 150.4, 0.8, 1.45, 1.50, 0.42, 0.34, "corte", "gira la botella, los invitados se ríen: «entretenimiento»"],
    [66.61, "c12", 20.0, 0.6, *C12F, "golpe", "lanza frente al invitado y sonríe: «parezcan sencillos»"],
    [68.59, "c11", 94.6, 1.0, 1.10, 1.16, 0.40, 0.5, "corte", "prepara concentrado: «práctica»"],
    [70.17, "c11", 184.4, 0.9, 1.10, 1.16, 0.45, 0.5, "corte", "trabaja en la barra: «dedicación»"],
    [71.35, "c12", 52.0, 1.0, 1.25, 1.30, 0.33, 0.42, "corte", "Ramil trabaja en su barra bajo el árbol, con invitados esperando (trípode): «horas de trabajo»"],
    # ---- «Un lanzamiento por aquí, una botella en el aire por allá…» ----
    [72.53, "c07", 121.56, 0.3, *POV, "golpe", "POV: la lanza, vuela frente al edificio y la atrapa: «por aquí»",
     {"estab": 12, "rampa": [[121.56, 1.0], [121.80, 1.0], [121.84, 0.28], [122.00, 0.28], [122.05, 1.0], [122.20, 1.0],
                             [122.24, 0.6]]}],
    [74.30, "c11", 158.0, 0.5, 1.40, 1.44, 0.30, 0.35, "golpe", "la botella en el aire: «por allá»"],
    [76.08, "c13", 201.8, 1.0, 1.12, 1.18, 0.58, 0.5, "corte", "POV: sirve y entrega el cóctel a la invitada: «con estilo»", E10],
    [77.66, "c10", 175.4, 0.8, 1.05, 1.10, 0.5, 0.45, "corte", "POV: la invitada de flores sonríe con su cóctel"],
    [79.24, "c07", 119.27, 0.3, *POV, "golpe", "POV: lanzamiento ante los invitados, que se ríen: «sacar una sonrisa»",
     {"estab": 12, "rampa": [[119.27, 0.6], [119.33, 0.6], [119.38, 0.3], [119.74, 0.3], [119.79, 1.0], [119.86, 1.0],
                             [119.91, 0.4]]}],
    [81.21, "c11", 135.9, 0.8, 1.55, 1.62, 0.58, 0.45, "corte", "dos invitados brindan con la cerveza servida en servilleta: «disfrutando del evento»"],
    # ---- Quién soy (entra «Heroic Age»): Ramil con sus Ray-Ban, y se congela bajo su nombre ----
    [82.56, "c05", 12.52, 0.6, 1.45, 1.55, 0.58, 0.40, "fundido", "Ramil con sus Ray-Ban termina un vaso y mira a cámara (4K)"],
    [86.74, "f9", 0, 1, 1, 1, 0, 0, "destello", "congelado: Ramil mira a cámara (rótulo con el nombre)"],
    # ---- Retrospectiva: lo único que no es de este evento, en orden cronológico ----
    [90.45, "f4", 0, 1, 1, 1, 0, 0, "destello", "foto 2023"],
    [92.77, "f5", 0, 1, 1, 1, 0, 0, "fundido", "foto 2024"],
    [94.63, "c09", 36.0, 0.7, 1.0, 1.06, 0.5, 0.5, "corte", "flair de noche con dos latas (2026)"],
    [96.49, "f2", 0, 1, 1, 1, 0, 0, "corte", "foto 2026"],
    [98.35, "c08", 6.2, 1.0, 1.25, 1.30, 0.5, 0.42, "corte", "vertido largo en otra barra (2026)"],
    # ---- De vuelta al evento: «Me gusta experimentar…» ----
    [100.67, "c13", 30.4, 0.9, 1.30, 1.36, 0.70, 0.75, "fundido", "POV: vierte el jugo: «experimentar»"],
    [102.06, "c13", 204.1, 0.6, 1.15, 1.20, 0.5, 0.55, "corte", "POV: el vaso recién servido, lleno de hielo: «aprender cosas nuevas»", E10],
    [103.46, "c05", 10.0, 1.0, 1.75, 1.80, 0.56, 0.40, "corte", "prepara la guarnición de lima, de cerca (4K): «cuidar cada presentación»"],
    [105.31, "c13", 193.85, 0.33, 1.05, 1.10, 0.5, 0.42, "corte", "POV: un invitado le habla animado en la barra: «sorprender»", E10],
    # ---- «Porque cada evento…»: el tema completo ----
    [108.10, "c07", 124.22, 0.3, *POV, "destello", "POV: la coctelera sube entre el árbol y las mesas: «cada evento»",
     {"estab": 12, "rampa": [[124.22, 1.0], [124.26, 1.0], [124.32, 0.28], [124.64, 0.28], [124.70, 0.5]]}],
    [109.96, "c12", 69.0, 1.0, 1.10, 1.16, 0.38, 0.45, "corte", "prepara con el invitado esperando: «dar lo mejor de mí»"],
    [112.28, "c11", 20.6, 0.8, 1.10, 1.16, 0.40, 0.5, "corte", "vierte el jugo en la barra: «seguir creciendo»"],
    [113.67, "c07", 103.64, 0.3, *POV, "golpe", "POV: lanza el vaso frente al árbol y lo atrapa: «lo que tanto me apasiona»",
     {"estab": 12, "rampa": [[103.64, 0.6], [103.70, 0.3], [103.99, 0.3], [104.05, 1.0]]}],
    [115.07, "c06", 23.0, 0.8, 1.20, 1.25, 0.5, 0.40, "corte", "POV: invitados alrededor de la barra: «si algo tengo claro»"],
    [116.46, "c13", 197.2, 0.8, 1.05, 1.10, 0.5, 0.40, "corte", "POV: la fila de invitados en el bufé: «el tamaño del evento»", E10],
    [118.32, "c10", 25.8, 0.8, 1.05, 1.10, 0.5, 0.5, "corte", "POV: llegan más invitados: «ni quiénes sean»"],
    [120.18, "c12", 38.0, 0.9, 1.25, 1.30, 0.30, 0.42, "corte", "entrega a la invitada de granate: «dedicación»"],
    [122.03, "c13", 85.1, 0.35, 1.10, 1.16, 0.45, 0.42, "corte", "POV: invitado con barba sonríe a cámara: «profesionalidad»"],
    [123.43, "c11", 163.6, 0.8, 1.45, 1.50, 0.38, 0.34, "corte", "entrega una bebida y los invitados la disfrutan: «una experiencia»"],
    [125.75, "c10", 167.9, 0.6, 1.05, 1.10, 0.5, 0.5, "corte", "POV: entrega el cóctel con menta: «no se trata solamente»", E10],
    [127.61, "c02", 0.0, 0.9, 1.08, 1.14, 0.38, 0.44, "corte", "la estación con invitados: «de servir una bebida»"],
    [129.46, "c11", 123.0, 0.8, 1.45, 1.50, 0.40, 0.34, "corte", "Ramil brinda con los invitados: «crear momentos»"],
    [131.32, "c13", 187.9, 0.8, 1.05, 1.10, 0.42, 0.45, "corte", "POV: brinda con la invitada de blanco: «transmitir emociones»", E10],
    [132.71, "c07", 130.9, 0.7, 1.0, 1.05, 0.5, 0.45, "corte", "POV: dos invitados sonríen: «una buena impresión»", E10],
    [134.11, "c11", 56.6, 0.8, 1.28, 1.33, 0.42, 0.40, "fundido", "las mesas: «después de que termine»"],
    # ---- Cierre de marca sobre una toma real desenfocada y oscurecida ----
    [136.89, "c11", 86.0, 0.35, 1.18, 1.22, 0.45, 0.42, "fundido", "fondo del cierre"],
]

# ---- Tramos que no deben salir (segundos del clip) ----
EVITAR = {
    "compañero": {"c04": [(27.5, 36.0), (79.0, 93.6)], "c07": [(0.0, 1.6)], "c10": [(7.3, 8.3), (169.3, 175.0)],
                  "c13": [(1.2, 3.0), (60, 73), (74, 80.2), (86, 106), (111, 115), (121.5, 123), (137.5, 142),
                          (171.8, 173.4), (234, 248.5)]},
    "niño": {"c02": [(2.0, 4.6), (13.5, 15.5), (16.5, 36.0), (36.8, 38.7), (53.0, 93.4)],
             "c04": [(44, 48), (50, 76)], "c13": [(103, 110), (166.5, 169)]},
    "etiqueta/refresco": {"c04": [(12, 18)], "c05": [(0, 7.7)],
                          "c07": [(5.6, 15.2), (104.28, 104.7), (117.9, 118.36), (123.9, 124.2)],
                          "c10": [(99.5, 101.5)], "c13": [(48, 53), (125, 127), (174, 186)]},
    "neveras/teléfono": {"c07": [(32.95, 34.0), (92, 101), (102.15, 102.5), (103.1, 103.55), (117.75, 118.1),
                                 (125.25, 126.5)],
                         "c06": [(29, 43)], "c13": [(62, 76), (115, 117.5), (155, 160), (195.0, 196.3)], "c03": [(7, 17)],
                         "c10": [(89, 90), (120, 129)], "c11": [(6, 9.5), (27, 42), (181.5, 184)]},
}
ANTIGUO = ("c08", "c09", "f2", "f4", "f5")
RETRO = (90.4, 100.7)                       # segundos del video
# Hora de grabación (s desde las 15:00 del evento) para detectar dos ángulos del mismo momento
RELOJ = {"c02": 8, "c13": 1148, "c03": 1474, "c04": 1637, "c05": 1650, "c12": 1840, "c06": 2655, "c10": 2899,
         "c11": 4996, "c07": 7018}
CONGELADO = {"f9": "c05"}                   # fotogramas congelados: de qué clip salen (se fija su segundo abajo)
POV_CLIPS = ("c03", "c04", "c06", "c07", "c10", "c13")


def dur_fuente(p, d):
    """Segundos del clip que consume el plano (con rampa, integrando la velocidad)."""
    ex = p[10] if len(p) > 10 else {}
    if "rampa" in ex:
        ts = [c[0] for c in ex["rampa"]]
        vs = [c[1] for c in ex["rampa"]]
        tau, t, dt = p[2], 0.0, 1 / 2400
        while t < d:
            v = vs[0] if tau <= ts[0] else vs[-1] if tau >= ts[-1] else next(
                vs[k] + (vs[k + 1] - vs[k]) * (tau - ts[k]) / (ts[k + 1] - ts[k]) for k in range(len(ts) - 1) if ts[k] <= tau <= ts[k + 1])
            t += dt / v
            tau += dt
        return tau - p[2]
    return d * p[3]


planos, ultimo, errores, extras = [], -1, [], {}
for k, p in enumerate(L):
    t = 0.0 if p[0] == 0 else pulso(p[0])
    assert t > ultimo + 0.3, f"cortes demasiado juntos en {p}"
    ultimo = t
    planos.append([round(t - OFF, 3)] + p[1:9])
    if len(p) > 10 and p[10]:
        extras[str(k)] = p[10]
planos[0][0] = -OFF
TOTAL = 146.0
dur = [(planos[k + 1][0] if k + 1 < len(planos) else TOTAL - OFF) - planos[k][0] for k in range(len(planos))]
momentos = [p[9] for p in L]
for m in set(momentos):
    if momentos.count(m) > 1:
        errores.append(f"momento repetido: {m}")

# el congelado sale del último fotograma del plano anterior (mismo clip)
congelados = {}
for k, p in enumerate(planos):
    if p[1] in CONGELADO:
        q = planos[k - 1]
        assert q[1] == CONGELADO[p[1]], "el congelado debe ir justo después de su clip"
        n = round((planos[k][0] + OFF) * 30) - round((q[0] + OFF) * 30)
        congelados[p[1]] = {"clip": q[1], "s": round(q[2] + (n - 1) / 30 * q[3], 3)}

tramos = []
for k, (d, p) in enumerate(zip(dur, planos)):
    src, a = p[1], p[2]
    vt = p[0] + OFF
    if src in ANTIGUO and not (RETRO[0] <= vt < RETRO[1]):
        errores.append(f"material antiguo fuera de la retrospectiva: plano {k} ({src}) en {vt:.2f}")
    if src in ANTIGUO or src.startswith("f"):
        continue
    # la cola del plano solo se ve si el siguiente entra con fundido o destello (montar.py); si no, 1 fotograma
    sig = planos[k + 1][-1] if k + 1 < len(planos) else "corte"
    b = a + dur_fuente(L[k], d) + (0.2 if sig in ("fundido", "destello") else 0.04)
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
               f9="IMG_4348.MOV (fotograma)")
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
              "f2": {"cx": 0.58, "cy": 0.45, "z": 1.1, "mov": "avance"},
              "f9": {"cx": 0.58, "cy": 0.40, "z": 1.505, "mov": "avance"}},
    "congelados": congelados,
    "nota_planos": "[t voz, fuente, entrada s, velocidad, zoom inicial, zoom final, centro x, centro y, transición]",
    "nota_fuentes": "c03, c04, c06, c07, c10 y c13: desde las Ray-Ban Meta de Ramil (primera persona). c01, c02, c11 "
                    "y c12: Ray-Ban Meta en otra persona (se ve a Ramil). c05: iPhone 4K, Ramil con sus Ray-Ban. "
                    "c08, c09 y las fotos f2, f4, f5: trabajos anteriores, solo en la retrospectiva. f9: fotograma "
                    "congelado de c05.",
    "momentos": momentos,
    "extras": extras,
    "planos": planos,
}
(HERE / "montaje.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
ev = sum(d for d, p in zip(dur, planos) if p[1] not in ANTIGUO)
pov = sum(d for d, p in zip(dur, planos) if p[1] in POV_CLIPS)
rb = sum(d for d, p in zip(dur, planos) if p[1] in POV_CLIPS + ("c05", "f9"))
print(len(planos), "planos; cierre en", round(cfg["fin_marca"] + OFF, 3), "s del video;",
      "duración media", round(sum(dur) / len(dur), 2), "s")
print(f"del evento: {ev:.1f} s de {TOTAL - OFF:.1f} ({100 * ev / (TOTAL - OFF):.0f} %); "
      f"material antiguo: {TOTAL - OFF - ev:.1f} s, solo en la retrospectiva")
print(f"desde sus Ray-Ban: {sum(1 for p in planos if p[1] in POV_CLIPS)} planos, {pov:.1f} s "
      f"({100 * pov / (TOTAL - OFF):.0f} %); con c05 y el congelado (Ramil con sus Ray-Ban): {rb:.1f} s")
print("congelados:", congelados)
for e in errores:
    print("ERROR", e)
sys.exit(1 if errores else 0)
