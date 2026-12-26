#!/usr/bin/env python3
"""Presentación comercial de Ramil Núñez / EXÓTICO (v2): solo el material de la carpeta de Drive.

Cada plano: [inicio (s del video), fuente, entrada (s de la fuente), velocidad, z0, z1, cx, cy, transición, nota]
- Los inicios se ajustan al pulso más cercano de la música («Latin Industries», 123 BPM, desde el segundo M0).
- La voz entra en el segundo VOZ del video.
- Fuentes: rNN = ramil_isaac-20261226-00NN.mp4, im = IMG_3744.MOV.mp4. Sin material del evento.
- z0/z1: zoom de partida y de llegada; cx/cy: centro del encuadre (0–1).
- velocidad < 1: cámara lenta (solo fuego y humo; el flair va a velocidad real).
- transición «golpe»: corte con un leve zoom que se asienta, en los golpes de la música.
- Comprobaciones: sin la misma fuente seguida, sin tramos solapados de una misma fuente, máximo 4 usos por clip.

Uso: python3 guion.py   (escribe montaje.json junto a este archivo)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS, VOZ, M0, TOTAL = 30, 0.6, 127.176, 74.0
PERIODO, FASE = 0.48761905, 127.176
PULSOS = [round((FASE - M0) + k * PERIODO, 3) for k in range(0, 160)]

def pulso(t):
    return min(PULSOS, key=lambda b: abs(b - t)) if t > 0 else 0.0

FUENTES = {**{f"r{k:02d}": f"ramil_isaac-20261226-00{k:02d}.mp4" for k in range(1, 16)}, "im": "IMG_3744.MOV.mp4"}
DURA = {"r01": 13.46, "r03": 8.73, "r04": 10.09, "r05": 4.27, "r06": 19.04, "r07": 9.73, "r09": 33.15,
        "r10": 21.23, "r11": 11.28, "r12": 14.57, "r13": 28.1, "r15": 17.21, "im": 6.7}
FOTOS = {"r13"}

P = [
    # ---- gancho: «¿Estás buscando algo diferente para tu negocio o tu próximo evento?»
    [0.00, "r05", 0.40, 0.55, 1.10, 1.20, 0.47, 0.42, "negro", "copas en llamas sobre la barra"],
    [1.46, "r04", 3.00, 1, 1.08, 1.12, 0.50, 0.40, "golpe", "malabares con dos botellas"],
    [2.93, "r01", 0.30, 1, 1.06, 1.10, 0.48, 0.38, "golpe", "lanza la coctelera ante las copas de champán"],
    # ---- «¡Entonces déjame presentarme!»
    [4.40, "r12", 0.00, 1, 1.15, 1.19, 0.50, 0.56, "corte", "presenta su cóctel en la barra"],
    # ---- «Mi nombre es Ramil Isaac Núñez, soy bartender y mixólogo…»
    [6.35, "im", 0.00, 1, 1.00, 1.06, 0.50, 0.50, "corte", "agita y sirve frente a la contrabarra (rótulo con el nombre)"],
    [10.25, "r13", 3.00, 1, 1.04, 1.14, 0.50, 0.44, "fundido", "foto: mide con el jigger (5 años de experiencia)"],
    [12.20, "r01", 4.90, 1, 1.08, 1.12, 0.48, 0.40, "corte", "se inclina con la coctelera hacia las copas"],
    # ---- «…trabajar en hoteles, barras y eventos privados…»
    [14.65, "r11", 0.00, 1, 1.05, 1.10, 0.50, 0.45, "fundido", "su barra: contrabarra iluminada"],
    [16.60, "r06", 2.00, 1, 1.00, 1.05, 0.50, 0.45, "corte", "su barra de madera junto a la piscina del resort"],
    [18.08, "r09", 4.50, 1, 1.05, 1.08, 0.50, 0.45, "corte", "en la barra del salón, vierte entre las tazas"],
    [19.05, "r15", 0.00, 1, 1.05, 1.09, 0.50, 0.40, "corte", "evento temático: sirve desde lo alto con sombrero"],
    [21.00, "r10", 0.00, 1, 1.05, 1.10, 0.48, 0.40, "corte", "agita de noche con fuegos artificiales al fondo"],
    # ---- «A través de Exótico Bar & Mixology, llevo la coctelería más allá de una simple bebida»
    [24.40, "r11", 6.00, 1, 1.08, 1.12, 0.50, 0.45, "fundido", "contrabarra en penumbra: sello de la marca"],
    [26.85, "r07", 2.60, 0.75, 1.60, 1.66, 0.50, 0.47, "fundido", "humo sobre los cócteles de la bandeja"],
    # ---- «Combino creatividad, técnica, presentación y espectáculo…»
    [29.30, "r12", 5.60, 0.6, 1.15, 1.19, 0.50, 0.56, "corte", "CREATIVIDAD: levanta el cóctel ahumado"],
    [30.72, "r09", 16.00, 1, 1.05, 1.08, 0.50, 0.45, "golpe", "TÉCNICA: vierte entre las tazas con precisión"],
    [31.70, "r01", 11.60, 1, 1.08, 1.12, 0.50, 0.42, "corte", "PRESENTACIÓN: las copas terminadas"],
    [32.18, "r05", 2.30, 1, 1.10, 1.14, 0.47, 0.42, "golpe", "ESPECTÁCULO: el fuego sobre la barra"],
    [33.65, "r15", 12.00, 1, 1.05, 1.08, 0.50, 0.45, "corte", "entrega el cóctel a cámara: «primer sorbo»"],
    [35.30, "r01", 7.40, 1, 1.10, 1.16, 0.45, 0.42, "corte", "la cereza con pinzas: «último detalle»"],
    # ---- servicios (subida de la música)
    [37.94, "r10", 14.40, 1, 1.06, 1.10, 0.50, 0.42, "golpe", "COCTELERÍA CLÁSICA: sirve de la coctelera"],
    [39.01, "r07", 6.50, 0.75, 1.60, 1.66, 0.50, 0.47, "golpe", "CÓCTELES DE AUTOR: los cócteles ahumados"],
    [39.98, "r15", 7.60, 1, 1.05, 1.08, 0.50, 0.40, "golpe", "SHOWTENDING: giro con el vaso"],
    [40.96, "r12", 2.60, 0.6, 1.15, 1.19, 0.50, 0.56, "golpe", "MIXOLOGÍA MOLECULAR: pistola de humo sobre el cóctel"],
    [41.94, "r03", 0.00, 1, 1.35, 1.38, 0.50, 0.70, "golpe", "BARRAS PERSONALIZADAS: su barra móvil con letrero de neón"],
    [43.40, "r11", 3.00, 1, 1.05, 1.08, 0.50, 0.45, "corte", "«para todo tipo de ocasiones»"],
    # ---- «Estoy interesado en colaborar con hoteles, restaurantes, empresas…»
    [44.86, "r07", 0.20, 1, 1.60, 1.64, 0.50, 0.47, "corte", "camina con la bandeja en el hotel"],
    [46.81, "r09", 0.00, 1, 1.05, 1.10, 0.50, 0.45, "corte", "en la barra del salón, prepara el blue blazer"],
    [48.76, "r06", 5.00, 1, 1.02, 1.06, 0.50, 0.45, "corte", "su barra de madera frente a la piscina"],
    [51.20, "r12", 8.00, 1, 1.15, 1.19, 0.50, 0.56, "corte", "termina el cóctel con un gesto: «toque especial»"],
    # ---- «Me gusta lo que hago. Creo en mi trabajo…»
    [54.13, "r10", 10.90, 1, 1.06, 1.08, 0.50, 0.40, "corte", "sonríe a cámara con la coctelera"],
    [55.59, "r15", 14.25, 1, 1.05, 1.08, 0.50, 0.40, "corte", "remata el número con un gesto al público"],
    [58.51, "r04", 0.30, 1, 1.08, 1.12, 0.50, 0.40, "corte", "sirve en la barra del hotel"],
    # ---- «Porque al final no se trata solamente de servir un cóctel, sino de dejar algo que tus invitados recuerden»
    [60.47, "r09", 19.50, 0.75, 1.05, 1.10, 0.50, 0.45, "corte", "blue blazer: el arco de fuego azul entre las tazas"],
    [63.39, "r10", 17.50, 1, 1.06, 1.10, 0.50, 0.40, "corte", "sonríe con la coctelera bajo los fuegos artificiales"],
    # ---- cierre: «Soy Ramil Isaac Núñez, de Exótico Bar & Mixology. Hablemos y hagamos algo extraordinario»
    [65.34, "r03", 5.60, 0.25, 1.25, 1.28, 0.50, 0.58, "fundido", "fondo del cierre (desenfocado)"],
]

def comprobar():
    err = []
    for k, p in enumerate(P):
        if k:
            p[0] = pulso(p[0])
    tramos = {}
    for k, p in enumerate(P):
        fin = P[k + 1][0] if k + 1 < len(P) else TOTAL
        d = fin - p[0]
        src = p[1]
        a, b = p[2], p[2] + (0 if src in FOTOS else d * p[3])
        if b > DURA[src] + 0.1:
            err.append(f"p{k:02d} {src}: pide hasta {b:.2f} s y el clip dura {DURA[src]}")
        for k2, a2, b2 in tramos.get(src, []):
            if a < b2 and a2 < b:
                err.append(f"p{k:02d} solapa con p{k2:02d} en {src}")
        tramos.setdefault(src, []).append((k, a, b))
        if k + 1 < len(P) and P[k + 1][1] == src:
            err.append(f"p{k:02d} y p{k + 1:02d} usan la misma fuente seguida")
        print(f"p{k:02d} {p[0]:6.2f} {d:5.2f}s {src:4s} {a:6.2f}–{b:6.2f} x{p[3]:<4} {p[9]}")
    usos = {s: len(v) for s, v in sorted(tramos.items())}
    print("usos:", usos)
    for s, n in usos.items():
        if n > 4:
            err.append(f"{s} se usa {n} veces")
    return err

if __name__ == "__main__":
    e = comprobar()
    for x in e:
        print("ERROR", x)
    (HERE / "montaje.json").write_text(json.dumps({
        "fps": FPS, "voz_offset": VOZ, "total": TOTAL, "musica": {"archivo": "Latin_Industries.mp3", "desde": M0},
        "pulsos": PULSOS, "fuentes": FUENTES, "fotos": sorted(FOTOS), "planos": P,
    }, ensure_ascii=False, indent=1))
    raise SystemExit(1 if e else 0)
