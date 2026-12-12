# Nitrógeno líquido — Reel animado (v1)

Reel vertical de 2:01 (1080 × 1920, 30 fps) montado sobre la narración del dueño, una voz generada con ElevenLabs que él entregó.
Las imágenes no son de IA. Son **dibujos de línea dorada que se trazan solos** sobre fondo negro, con niebla, gotas y moléculas animadas, y todo está hecho con código.

## Escenas (alineadas con la narración)

| Tiempo | Escena |
|---|---|
| 0:00 | Una copa coupé se dibuja; la niebla cae por el borde, se escarcha y el termo Dewar vierte. Título «Nitrógeno líquido». |
| 0:10 | Termómetro: el mercurio baja y el contador llega a −196 °C. |
| 0:15 | Hielo (≈ 0 °C) contra nitrógeno: la barra de frío crece. |
| 0:19 | Gotas que caen y se deslizan sobre la barra (efecto Leidenfrost). |
| 0:26 | Gastronomía molecular: congelación ultrarrápida, texturas y «nubes de película», con gran nube de niebla. |
| 0:38 | «¿Humo?»: la palabra se tacha y una lupa muestra gotas de agua, cristales de hielo y moléculas de H₂O que se frenan. |
| 0:49 | De líquido a gas: el vaso se calienta, salen 150 moléculas de N₂ y el cubo crece (≈ ×700). |
| 0:58 | Equipo profesional: guantes criogénicos, gafas y termo Dewar. |
| 1:02 | Seguridad: «Nunca sirvas sin evaporar», con el vaso tachado y el riesgo de congelación interna. |
| 1:12 | Ciencia + coctelería (matraz → martini), coctelera que se agita y las palabras EXPERIMENTAR / SORPRENDER / CREAR EXPERIENCIAS. |
| 1:34 | EXÓTICO: sello, barra móvil, CREATIVIDAD / TÉCNICA / EXPERIENCIAS, y los 4 servicios (clásica, de autor, molecular, show). |
| 1:48 | Brindis con destello dorado. |
| 1:54 | Tarjeta final: sello, EXÓTICO, lema, WhatsApp y @exotico_mixology. |

## Cómo está hecho (gratis, en local)

| Parte | Herramienta | Licencia |
|---|---|---|
| Animación | `animacion.html`: SVG con trazo que se dibuja, canvas para niebla/chispas/moléculas; función determinista `render(t)` | Propia |
| Fotogramas | Playwright (Chromium), 3 páginas en paralelo | Apache-2.0 |
| Subtítulos | Marcas por palabra de faster-whisper, frases de máx. 6 palabras (`construir.py`) | MIT |
| Música | «Age of Wonder», de Scott Buckley | CC BY 4.0 (hay que dar crédito) |
| Efectos de sonido | Soplidos y brindis sintetizados con numpy | Propios |
| Mezcla y vídeo | FFmpeg: música atenuada bajo la voz, normalizada a −14 LUFS | LGPL/GPL |

## Archivos

- `animacion.html` — toda la animación y la tarjeta final.
- `construir.py` — subtítulos → fotogramas → mezcla → vídeo.
- `datos.js`, `subtitulos.json` — subtítulos con tiempos.
- `exotico-nitrogeno-liquido.mp4` — versión para subir: máxima calidad (CRF 19), 19,6 MB. Al ser un fondo oscuro con líneas, comprime muy bien.
- `portada.jpg` — portada sugerida.
- `publicacion.md` — texto y pasos para publicar (pendiente de aprobación).

## Rehacerlo

```bash
python3 construir.py <narracion.mp3> AgeOfWonder.mp3 <transcripcion.json> <salida>
python3 construir.py ... <salida> --pruebas 9.5,36,57.6   # solo fotogramas de prueba
```

## Verificación hecha

- 3630 fotogramas, 121,0 s, 1080 × 1920 a 30 fps. Ningún tramo en negro.
- Sonoridad −14,1 LUFS, pico −1,3 dBFS. La música va ~17 dB por debajo y se atenúa cuando hablas.
- Transcripción automática de la mezcla final: la narración se reconoce completa, palabra por palabra.
- Fotogramas de prueba revisados escena por escena. Se corrigieron:
  - la niebla de la escena 6, que formaba un anillo;
  - el «≈ ×700», que estaba tapado por las moléculas;
  - la barra móvil, que parecía una valla;
  - el destello del brindis, que no se veía;
  - un rótulo que se partía en dos líneas.
