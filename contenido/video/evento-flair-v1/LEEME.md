# Evento privado + flair (v1)

Reel vertical 1080 × 1920 a 30 fps, de 2:26. Usa la narración de Ramil (ElevenLabs, 2:22) como guía: cada frase tiene su imagen. Las palabras no se cambian y la voz no se acelera ni se corta.

El protagonista es el evento: traslado, llegada, montaje, atención, entrega de bebidas y flair. Después vienen la presentación de Ramil Núñez y una retrospectiva con material personal. Al final se vuelve al evento y cierra la marca.

## Real / IA

- **Todo es material real** del evento y de trabajos anteriores: 7 clips de las gafas Ray-Ban Meta y del iPhone, 2 videos personales y 4 fotos.
- **No hay imágenes generadas.** La IA (Depth Anything V2 Small, en local) solo calcula la profundidad de 4 fotos reales. Con eso la cámara se mueve sobre ellas como si fueran «fotos en movimiento».
- No se altera la apariencia de nadie y no hay escenas inventadas.
- Por eso la publicación no necesita etiqueta de IA.

## Estructura (tiempos de la narración; en el video, +0,5 s)

| Etapa | Tiempo | Material |
|---|---|---|
| Gancho | 0–9,6 | Toma del evento a cámara lenta, la barra en tercera persona, la barra lista, un adelanto del flair |
| Traslado | 9,6–17,3 | Camino al evento, llegada de invitados, la barra en marcha |
| Llegada y organización | 17,3–23,4 | La estación montada (foto en movimiento), cervezas al hielo, la barra en orden |
| «La experiencia ya comenzó» | 23,4–27,9 | Hielo a la coctelera, preparación |
| Ambiente y atención | 27,9–40,3 | Invitados llegando, la barra surtida, primeras entregas |
| Detalles y entrega | 40,3–48,4 | Decoración de vasos, servicio, la bebida entregada |
| Flair | 48,4–82,1 | Cámara lenta en los lanzamientos. El «drop» de la música cae en 51,9 y los cortes van al ritmo. Botellas en el aire, entrega con estilo y sonrisas de los invitados |
| Presentación | 82,1–90,3 | Ramil trabajando (iPhone 4K). Rótulo «RAMIL NÚÑEZ · Mixólogo · Creador de Exótico» |
| Retrospectiva | 90,3–111,2 | 4 fotos en movimiento y 2 videos personales, con un tono cálido y nostálgico distinto al del evento |
| Regreso al evento | 111,2–136,8 | La barra, el evento completo, invitados, preparación con dedicación, entregas, sonrisas y el flair final |
| Cierre | 136,8–145,5 | Sello, EXÓTICO BAR & MIXOLOGY, «No solo preparo cócteles. Creo experiencias», reserva por WhatsApp 829-320-9581 y @exotico_mixology |

## Material usado y descartado

**Usado:**

| Clave | Archivo | Uso |
|---|---|---|
| c01 | FWA_481FDE10…mov | Traslado |
| c02 | FWA_C0D2355D…mov | Tercera persona: la barra y el flair (la mejor toma del material) |
| c03 | FWA_5851180F…mov | Llegada, cervezas al hielo |
| c04 | FWA_B76A3383…mov | Punto de vista de Ramil: servicio, entregas, invitados |
| c05 | IMG_4348.MOV | iPhone 4K: Ramil preparando (presentación y momentos clave) |
| c06 | FWA_4DCDEACD…mov | Hielo, ambiente |
| c07 | FWA_A50A070C…mov | Hora dorada: flair en primera persona, barra, reacciones |
| c08, c09 | 20260915_192643_1.mp4, Snapchat-1919426867.mp4 | Retrospectiva |
| f2, f4, f5 | 20260621_230416.jpg, IMG-20230718-WA0025.jpg, Picsart_24-11-05_11-28-23-210.jpg | Retrospectiva (fotos en movimiento) |
| f6 | IMG_4347.HEIC | La estación montada |

**Descartado:**

- `FWA_8CD290E2…jpg`: la foto sentado comiendo. Ramil pidió no usarla.
- `1712007474082.jpg`: dos invitados muy jóvenes como protagonistas de una pieza que vende servicio de bebidas.
- Planos con marcas visibles. Por ejemplo, el refresco de cola servido en c04 (12–18 s) y en c05 (1–5 s).
- Planos movidos, borrosos, con grava o cajas en primer plano, cielo vacío o barridos de cámara.

En la revisión se cambiaron 11 planos por otros más limpios:

- la barra ordenada en «dejamos todo en orden» y la barra surtida en «que no falte nada»;
- un acercamiento al ritmo en el flair, en lugar de un barrido borroso;
- el evento completo en «no importa el tamaño del evento»;
- la preparación en «cada cliente merece dedicación»;
- Ramil sirviendo a cámara lenta en «no se trata solamente de servir una bebida», con un encuadre en el que no aparece el niño invitado que estaba junto a la barra;
- sonrisas reales de invitados en «transmitir emociones».

En algunos planos del flair y de la barra se ve de fondo a ese niño invitado. Antes de publicar hace falta el permiso de sus padres (ver `publicacion.md`).

## Audio

- **Voz:** limpieza suave (filtro de graves, de-esser, compresión ligera). Va siempre por encima de la música: unos 13 LU más alta.
- **Música** (Kevin MacLeod, CC BY 4.0):
  - «Funkorama» acompaña el evento y sube en el flair. Su «drop» coincide con «ahí es donde nos ponemos creativos».
  - «Inspired» entra con «Y si todavía no me conocen» y crece hacia el cierre.
  - Baja sola mientras hablas.
- **Efectos:** solo 5 sonidos reales y muy bajos (hielo en el vaso y bebida sirviéndose) cuando esas acciones se ven en pantalla. **No hay sonidos de transición**: ni barridos, ni golpes, ni whoosh.
- **Sonoridad:** −14 LUFS, pico real −1,5 dBFS.

## Archivos

| Archivo | Qué hace |
|---|---|
| `montaje.json` | Guion de montaje: los 56 planos con su entrada en el clip, velocidad, zoom, encuadre y transición. También la música, el rótulo del nombre y el cierre |
| `color.py` | LUTs: `evento` (negro profundo, luces doradas, cielo menos saturado) y `recuerdo` (cálido, contraste suave, negros levantados) |
| `planos.py` | Recorta cada plano a 9:16, pasa el HLG de las gafas y del iPhone a SDR, aplica la cámara lenta (interpolación de movimiento) y el color |
| `fotos.py` | Fotos en movimiento: paralaje con mapa de profundidad (Depth Anything V2 Small) |
| `audio.py` | Voz, dos temas con fundido, automatización de nivel, efectos sutiles y normalización a −14 LUFS |
| `montar.py` | Composición: cortes al ritmo, fundidos y destellos dorados, viñeta, grano, subtítulos sincronizados por palabra, rótulo del nombre y cierre |
| `transcripcion.json` | Palabras de la narración con sus tiempos (faster-whisper). En pantalla se corrige «Ramiil» → «Ramil», «cocteles» → «cócteles» y «Bar y Mixology» → «Bar & Mixology». El audio no se toca |
| `portada.py` / `portada.jpg` | Portada: Ramil con un vaso con limón, «EVENTO PRIVADO» y «No solo preparo cócteles. Creo experiencias.» |
| `exotico-evento-flair.mp4` | Video final para publicar |
| `publicacion.md` | Caption y pasos para publicar (pendiente de aprobación) |

## Rehacerlo

```bash
python color.py lut/evento.cube evento && python color.py lut/recuerdo.cube recuerdo
python planos.py drive/ lut/ planos/
~/ComfyUI/.venv/bin/python fotos.py fotos/full/ lut/ planos/
python audio.py voz.mp3 ../../audio/musica ../../audio/efectos mezcla.wav
python montar.py planos/ transcripcion.json fuentes/ sello.png mezcla.wav master.mp4
python portada.py planos/p38.mp4 2.5 fuentes/ sello.png portada.jpg
# versión de entrega (2 pasadas)
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -pass 1 -an -f mp4 /dev/null
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -maxrate 8000k -bufsize 12000k -pass 2 -c:a aac -b:a 192k -movflags +faststart exotico-evento-flair.mp4
```

## Verificación del video final

| Prueba | Resultado |
|---|---|
| Formato | H.264 1080 × 1920, 30 fps, 4380 fotogramas, 146,0 s; AAC 48 kHz estéreo; 82 MB (4,5 Mb/s) |
| Sonoridad | -14,1 LUFS integrados, LRA 2,9 LU, pico real -1,1 dBFS |
| Tramos en negro | Ninguno (solo los fundidos de entrada y salida, de 0,8 s) |
| Calidad frente al master (14 Mb/s, 259 MB) | SSIM 0,961 |
| Voz | Transcrita de nuevo sobre el video final: 398 de 398 palabras, coincidencia del 98 % (las diferencias son de ortografía del reconocedor). Sin cortes ni cambios de velocidad |
| Revisión visual | Hojas de contacto de todo el video y de cada plano cambiado: sin planos borrosos, sin barridos, sin marcas visibles, subtítulos dentro de las zonas seguras, rótulo del nombre y cierre legibles |

Fuentes: Cinzel, Cormorant Garamond y Outfit (Google Fonts, OFL). Música: «Funkorama» e «Inspired», de Kevin MacLeod (incompetech.com), CC BY 4.0.
