#!/usr/bin/env python3
"""Presentación comercial de Ramil Núñez / EXÓTICO: lista de planos, comprobaciones y montaje.json.

Cada plano: [inicio (s del video), fuente, entrada (s de la fuente), velocidad, z0, z1, cx, cy, transición, nota]
- Los inicios se ajustan al pulso más cercano de la música («Latin Industries», 123 BPM, desde el segundo M0).
- La voz entra en el segundo VOZ del video.
- Fuentes: rNN = ramil_isaac-20261226-00NN.mp4, nb = noemi_d_b-20240916-0001.mp4, im = IMG_3744.MOV.mp4,
  eNN = plano NN ya renderizado del reel del evento (evento-flair-v6), con su reencuadre y color.
- z0/z1: zoom de partida y de llegada (1 = encuadre completo); cx/cy: centro del encuadre (0–1).
- velocidad < 1: cámara lenta (solo en fuego, humo y vertidos; los lanzamientos de flair van a velocidad real).

Uso: python3 guion.py   (escribe montaje.json junto a este archivo)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FPS, VOZ, M0, TOTAL = 30, 0.6, 127.176, 74.0
PERIODO, FASE = 0.48761905, 127.176          # pulso del tema (librosa), un pulso cae en M0
PULSOS = [round((FASE - M0) + k * PERIODO, 3) for k in range(0, 160)]

def pulso(t):
    return min(PULSOS, key=lambda b: abs(b - t)) if t > 0 else 0.0

FUENTES = {
    **{f"r{k:02d}": f"ramil_isaac-20261226-00{k:02d}.mp4" for k in range(1, 16)},
    "nb": "noemi_d_b-20240916-0001.mp4", "im": "IMG_3744.MOV.mp4",
}
EVENTO = {"e00": 4.87, "e18": 4.5, "e20": 2.5, "e22": 5.67, "e24": 3.3, "e26": 2.1, "e27": 2.5, "e46": 12.6}
FOTOS = {"r13"}                                   # vídeo a 1 fps de una foto: se usa como imagen fija

P = [
    # ---- gancho: «¿Estás buscando algo diferente para tu negocio o tu próximo evento?»
    [0.00, "r05", 0.40, 0.55, 1.10, 1.20, 0.47, 0.42, "negro", "copas en llamas sobre la barra"],
    [1.46, "r04", 3.00, 1, 1.08, 1.12, 0.50, 0.40, "corte", "malabares con dos botellas en la barra del hotel"],
    [2.93, "e26", 0.00, 1, 1.00, 1.04, 0.50, 0.50, "corte", "evento: la coctelera por la espalda y atrapada tras la cabeza"],
    # ---- «¡Entonces déjame presentarme!»
    [4.40, "nb", 20.05, 1, 1.10, 1.14, 0.50, 0.42, "corte", "sonríe a cámara detrás de su barra en el hotel"],
    # ---- «Mi nombre es Ramil Isaac Núñez, soy bartender y mixólogo…»
    [6.35, "im", 0.00, 1, 1.00, 1.06, 0.50, 0.50, "corte", "agita y sirve frente a la contrabarra (rótulo con el nombre)"],
    [10.25, "r13", 3.00, 1, 1.04, 1.14, 0.50, 0.44, "fundido", "foto: mide con el jigger (5 años de experiencia)"],
    [12.20, "r01", 2.60, 1, 1.06, 1.10, 0.48, 0.40, "corte", "flair con la coctelera ante las copas de champán"],
    # ---- «…trabajar en hoteles, barras y eventos privados…»
    [14.65, "r06", 0.30, 1, 1.00, 1.05, 0.50, 0.45, "corte", "llega a su barra de madera junto a la piscina del resort"],
    [16.60, "nb", 8.30, 1, 1.08, 1.10, 0.50, 0.40, "corte", "agita en la barra del hotel"],
    [18.08, "r11", 3.00, 1, 1.05, 1.08, 0.50, 0.45, "corte", "su barra: contrabarra iluminada"],
    [19.05, "e00", 0.00, 1, 1.00, 1.04, 0.50, 0.50, "corte", "evento privado: el cóctel en alto ante los invitados"],
    [21.00, "r10", 0.00, 1, 1.05, 1.10, 0.48, 0.40, "corte", "agita de noche con fuegos artificiales al fondo"],
    # ---- «A través de Exótico Bar & Mixology, llevo la coctelería más allá de una simple bebida»
    [24.40, "r11", 6.00, 1, 1.08, 1.12, 0.50, 0.45, "fundido", "contrabarra en penumbra: sello de la marca"],
    [26.85, "r07", 2.60, 0.75, 1.60, 1.66, 0.50, 0.47, "fundido", "humo sobre los cócteles de la bandeja"],
    # ---- «Combino creatividad, técnica, presentación y espectáculo…»
    [29.30, "r15", 1.60, 1, 1.05, 1.09, 0.50, 0.40, "corte", "CREATIVIDAD: flair con sombrero en una barra temática"],
    [30.60, "e18", 0.30, 1, 1.00, 1.03, 0.50, 0.50, "corte", "TÉCNICA: agita y voltea la coctelera en el evento"],
    [31.69, "r01", 11.60, 1, 1.08, 1.12, 0.50, 0.42, "corte", "PRESENTACIÓN: las copas terminadas"],
    [32.04, "e22", 0.00, 1, 1.00, 1.03, 0.50, 0.50, "corte", "ESPECTÁCULO: lanzamiento alto con giro en el evento"],
    [33.50, "r15", 12.00, 1, 1.05, 1.08, 0.50, 0.45, "corte", "entrega el cóctel a cámara: «primer sorbo»"],
    [35.30, "r01", 7.40, 1, 1.10, 1.16, 0.45, 0.42, "corte", "la cereza con pinzas: «último detalle»"],
    # ---- servicios (subida de la música)
    [37.94, "r10", 14.40, 1, 1.06, 1.10, 0.50, 0.42, "corte", "COCTELERÍA CLÁSICA: sirve de la coctelera"],
    [39.01, "r12", 6.00, 0.6, 1.15, 1.19, 0.50, 0.56, "corte", "CÓCTELES DE AUTOR: levanta el cóctel ahumado"],
    [40.12, "e27", 0.00, 1, 1.00, 1.03, 0.50, 0.50, "corte", "SHOWTENDING: la botella vuela sobre su mano"],
    [40.85, "r12", 2.60, 0.6, 1.15, 1.19, 0.50, 0.56, "corte", "MIXOLOGÍA MOLECULAR: pistola de humo sobre el cóctel"],
    [42.07, "r03", 2.00, 1, 1.25, 1.28, 0.50, 0.58, "corte", "BARRAS PERSONALIZADAS: barra móvil con letrero de neón"],
    [43.30, "r06", 5.00, 1, 1.02, 1.06, 0.50, 0.45, "corte", "barra de madera frente a la piscina: «todo tipo de ocasiones»"],
    # ---- «Estoy interesado en colaborar con hoteles, restaurantes, empresas…»
    [45.00, "e20", 0.00, 1, 1.00, 1.03, 0.50, 0.50, "corte", "saluda a los invitados y se ríen"],
    [46.95, "e46", 0.00, 1, 1.00, 1.04, 0.50, 0.50, "corte", "atiende a los invitados de negro y prueban"],
    [51.20, "e24", 0.00, 1, 1.00, 1.03, 0.50, 0.50, "corte", "muestra la botella a los invitados"],
    # ---- «Me gusta lo que hago. Creo en mi trabajo…»
    [53.90, "r10", 10.90, 1, 1.06, 1.08, 0.50, 0.40, "corte", "sonríe a cámara con la coctelera"],
    [55.50, "im", 3.75, 1, 1.02, 1.06, 0.50, 0.50, "corte", "termina el cóctel en la contrabarra"],
    [58.40, "e18", 2.20, 1, 1.00, 1.03, 0.50, 0.50, "corte", "evento: agita y lanza la coctelera en su estación"],
    # ---- «Porque al final no se trata solamente de servir un cóctel, sino de dejar algo que tus invitados recuerden»
    [60.35, "r09", 19.50, 0.75, 1.05, 1.10, 0.50, 0.45, "corte", "blue blazer: el arco de fuego azul entre las tazas"],
    [63.30, "e46", 9.30, 1, 1.00, 1.04, 0.50, 0.50, "corte", "brinda con los invitados"],
    # ---- cierre: «Soy Ramil Isaac Núñez, de Exótico Bar & Mixology. Hablemos y hagamos algo extraordinario»
    [65.40, "r12", 8.30, 0.25, 1.15, 1.20, 0.50, 0.56, "fundido", "fondo del cierre (desenfocado)"],
]

def comprobar():
    err = []
    for k, p in enumerate(P):
        if k:
            p[0] = pulso(p[0])
    for k, p in enumerate(P):
        fin = P[k + 1][0] if k + 1 < len(P) else TOTAL
        d = fin - p[0]
        src = p[1]
        usa = d * p[3]
        if src in EVENTO and p[2] + usa > EVENTO[src] - 0.05:
            err.append(f"p{k:02d} {src}: pide {p[2] + usa:.2f} s y el plano dura {EVENTO[src]}")
        if k + 1 < len(P) and P[k + 1][1] == src:
            err.append(f"p{k:02d} y p{k + 1:02d} usan la misma fuente seguida")
        print(f"p{k:02d} {p[0]:6.2f} {d:5.2f}s {src:4s} {p[2]:6.2f}–{p[2] + usa:6.2f} x{p[3]:<4} {p[9]}")
    usos = {}
    for p in P:
        usos[p[1]] = usos.get(p[1], 0) + 1
    print("usos:", dict(sorted(usos.items())))
    for s, n in usos.items():
        if n > 3:
            err.append(f"{s} se usa {n} veces")
    return err

if __name__ == "__main__":
    e = comprobar()
    for x in e:
        print("ERROR", x)
    (HERE / "montaje.json").write_text(json.dumps({
        "fps": FPS, "voz_offset": VOZ, "total": TOTAL, "musica": {"archivo": "Latin_Industries.mp3", "desde": M0},
        "pulsos": PULSOS, "fuentes": FUENTES, "evento": EVENTO, "fotos": sorted(FOTOS), "planos": P,
    }, ensure_ascii=False, indent=1))
    raise SystemExit(1 if e else 0)
