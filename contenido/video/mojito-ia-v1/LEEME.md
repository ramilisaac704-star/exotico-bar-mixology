# Los secretos del mojito — Reel con imágenes de IA (v1)

Reel vertical de 2:19.6 (1080 × 1920, 30 fps) montado sobre la narración del dueño (voz generada con ElevenLabs y entregada por él).
**Todas las imágenes son generadas con inteligencia artificial.** La tarjeta final lo indica y al publicar hay que activar la etiqueta de IA de Instagram.

## Cómo está hecho (gratis, en local)

| Parte | Herramienta | Licencia |
|---|---|---|
| 44 imágenes (768 × 1344), 4 repetidas por defectos | ComfyUI + RealVisXL V5.0 Lightning, 6 pasos, en CPU (~85 s por imagen) | GPL-3.0 / OpenRAIL++ |
| Movimiento de cámara 3D | Paralaje por profundidad, Depth Anything V2 Small (`parallax.py`) | Apache-2.0 |
| Subtítulos | Marcas por palabra de faster-whisper sobre la narración, frases de máx. 6 palabras (`montar.py`) | MIT |
| Música | «Latinish», colección FreePD | Dominio público (CC0) |
| Textos y tarjeta final | HTML renderizado con Playwright | Propios |
| Montaje, color y mezcla | FFmpeg + numpy (`montar.py`) | LGPL/GPL |

## Archivos

- `tomas.json` — prompt y semilla de cada imagen. `generar.py` las produce.
- `montaje.json` — cortes en segundos de la narración, movimientos, títulos, palabras clave, pregunta final y selección de imágenes.
- `edl.json`, `subtitulos.json` — tiempos resultantes.
- `marca_fin.html` — tarjeta final animada (sello, lema, WhatsApp, aviso de IA).
- `exotico-secretos-del-mojito.mp4` — versión para subir (2 Mbps, 37 MB). La de máxima calidad (71 MB) se generó en la sesión.
- `portada.jpg` — portada sugerida.
- `publicacion.md` — texto y pasos para publicar (pendiente de aprobación).

## Rehacerlo

```bash
python3 generar.py <imagenes>                                        # ComfyUI en marcha
~/ComfyUI/.venv/bin/python parallax.py <imagenes> <planos>
python3 montar.py <planos> <narracion.mp3> Latinish.mp3 <transcripcion.json> <salida>
```

## Verificación hecha

- Las 44 imágenes revisadas; repetidas: caña de azúcar (parecía maíz), dos tomas del machacador (deformes) y el paso de machacar de la receta.
- 4188 fotogramas, 139,6 s; solo 0,13 s de negro en el paso a la tarjeta final.
- Sonoridad −14,1 LUFS, pico −1,3 dBFS; música ~10 dB bajo la voz en pausas y atenuada al hablar.
- Transcripción automática de la mezcla final: la narración se reconoce completa.
