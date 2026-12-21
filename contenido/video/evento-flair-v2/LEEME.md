# Evento privado + flair (v2)

Reel vertical 1080 × 1920 a 30 fps, de 2:26. Es la versión rehecha después de la v1 (`../evento-flair-v1/`), que Ramil encontró aburrida, con poco flair, sin IA y demasiado centrada en la barra.

La narración de Ramil (ElevenLabs, 2:22) sigue mandando. Las palabras no se cambian y la voz no se acelera ni se corta.

## Qué cambia frente a la v1

| | v1 | v2 |
|---|---|---|
| Planos | 56, de 2,6 s de media | 86, de 1,7 s de media |
| Ritmo | Cortes al pulso solo en el flair | Todos los cortes caen en el pulso de la canción que suena. En el flair, cortes cada 2 pulsos (0,8 s) con un leve golpe de zoom, sin sonido |
| Flair | Sobre todo la toma en tercera persona | Todo el flair: tercera persona de día (c02), gafas (c07) y la actuación de noche (c09), con las botellas y coctelera en el aire a cámara lenta |
| Barra | Muchos planos de la barra desde arriba | Casi ninguno. Más invitados, sonrisas, entregas y Ramil |
| IA | Ninguna | 15 planos de apoyo (34,8 s de 146, incluido el fondo del cierre), declarados en pantalla |
| Música | 2 temas | 3 temas que siguen la energía: groove, flair y épico |

## Real / IA

- **Todo lo que muestra personas es real**: Ramil y los invitados, en 9 clips y 4 fotos.
  - No se altera la apariencia de nadie y no hay escenas inventadas.
  - En las 4 fotos, la IA (Depth Anything V2 Small, en local) solo calcula la profundidad para mover la cámara.
- **Planos creados con IA** (SDXL RealVisXL V5 Lightning en ComfyUI local):
  - Qué muestran: cócteles, hielo, limón y menta, ingredientes, coctelero, botellas sin etiqueta, humo, chispas, destellos, una carretera costera vista desde el aire y un atardecer con palmeras.
  - **Sin personas, sin manos, sin marcas ni etiquetas.**
  - Son imágenes fijas con movimiento de cámara 3D por profundidad. No es video generado.
- **Declaración:**
  - Cada plano de IA lleva la marca «IMAGEN IA» arriba a la derecha.
  - El cierre dice «Incluye imágenes de apoyo creadas con IA».
  - Al publicar hay que activar la etiqueta de IA de Instagram (ver `publicacion.md`).

## Estructura (segundos del video)

| Etapa | Tiempo | Material |
|---|---|---|
| Gancho | 0–10,7 | Salpicadura (IA), flair de noche y de día, cóctel (IA), la reacción de un invitado |
| Traslado | 10,7–17,7 | Carretera costera (IA), el coche, el coctelero (IA), Ramil sirviendo |
| Llegada | 17,7–26,4 | Llegada, la estación (foto), cervezas al hielo, Ramil con los primeros invitados, invitados en la mesa |
| «La experiencia ya comenzó» | 26,4–28,7 | Cóctel ahumado (IA) |
| Ambiente y atención | 28,7–48,4 | Mesas, invitados llegando, entregas, sonrisas, limón y menta (IA), botellas (IA) en «una barra no tiene por qué ser aburrida» |
| Flair en el evento | 48,4–59,5 | Entra «Volatile Reaction». Su drop cae en «Un poquito de espectáculo» (52,4 s) con el brazo extendido a cámara lenta |
| «El flair es una disciplina» | 59,5–72,5 | Flair de noche: botellas, coctelera, malabares y vertidos largos |
| «Un lanzamiento por aquí…» | 72,5–82,6 | Lanzamientos, botella en el aire, entregas y sonrisas de invitados |
| Presentación | 82,6–90,5 | Entra «Heroic Age». Ramil (iPhone 4K) y el rótulo «RAMIL NÚÑEZ · Mixólogo · Creador de Exótico» |
| Retrospectiva | 90,5–108,1 | Fotos y videos anteriores, en tono de recuerdo. IA en «mezclar ingredientes», «experimentar» y «cuidar cada presentación» |
| «Porque cada evento…» | 108,1–136,9 | El tema completo entra con chispas doradas (IA). Vuelta al evento: Ramil, invitados, brindis (IA) y destellos (IA) |
| Cierre | 136,9–146 | Sobre humo dorado (IA): sello, EXÓTICO BAR & MIXOLOGY, la frase final, reserva por WhatsApp, @exotico_mixology y el aviso de IA |

## Material

| Clave | Archivo | Uso |
|---|---|---|
| c01 | FWA_481FDE10…mov | Traslado |
| c02 | FWA_C0D2355D…mov | Tercera persona: Ramil sirviendo y todo el flair de día |
| c03 | FWA_5851180F…mov | Llegada, cervezas al hielo |
| c04 | FWA_B76A3383…mov | Invitados en la mesa, entrega, invitado sonriendo |
| c05 | IMG_4348.MOV | iPhone 4K: Ramil preparando (presentación) |
| c06 | FWA_4DCDEACD…mov | Invitados sentados |
| c07 | FWA_A50A070C…mov | Gafas: lanzamientos con los invitados detrás, reacciones y sonrisas |
| c08 / c08e | 20260915_192643_1.mp4 | Vertidos largos (disciplina) y Ramil en otra barra (retrospectiva) |
| c09 / c09e | Snapchat-1919426867.mp4 | Actuación de flair de noche: disciplina y retrospectiva |
| f2, f4, f5 | 20260621_230416.jpg, IMG-20230718-WA0025.jpg, Picsart_24-11-05_11-28-23-210.jpg | Retrospectiva (fotos en movimiento) |
| f6 | IMG_4347.HEIC | La estación montada |
| ev01–ev19 | `tomas.json` | Planos de apoyo con IA |

- Las claves con «e» usan el mismo archivo con el color del evento.
- No se usan:
  - `FWA_8CD290E2…jpg` (la foto sentado), porque Ramil pidió no usarla;
  - `1712007474082.jpg`;
  - las imágenes de IA ev03, ev08, ev11 y ev14.

**Revisión de planos:** cada plano se comprobó contra el original (inicio, mitad y final) y después en el video montado. Se cambiaron:

- planos movidos o con la botella fuera de cuadro;
- planos desde arriba de la barra, neveras o grava;
- una botella con la etiqueta visible;
- la coctelera generada con un grabado que parecía una marca (se generó otra);
- el confeti de ev19, que parecía monedas (se usa solo la parte de los destellos);
- en el flair de día, el encuadre se corrió para dejar fuera, en lo posible, al niño invitado que estaba junto a la barra. Aún se ve de fondo en algunos planos: ver `publicacion.md`.

## Audio

- **Voz:** limpieza suave (filtro de graves, de-esser, compresión ligera). Va siempre por encima de la música, que baja sola mientras se habla.
- **Música** (Kevin MacLeod, CC BY 4.0):
  - «Rollin at 5» va del inicio al ambiente.
  - «Volatile Reaction» entra con su subida en «Y cuando llega el momento». Su drop cae en «Un poquito de espectáculo».
  - «Heroic Age» entra suave en la presentación. El tema completo arranca en «Porque cada evento representa…» y sube al terminar la voz.
  - Entre temas hay fundidos de 1 a 1,7 s.
- **Efectos:** ninguno. **No hay sonidos de transición**: ni barridos, ni golpes, ni whoosh. El golpe de zoom del flair es solo visual.
- **Sonoridad:** −14 LUFS, pico real −1,5 dBFS.

## Archivos

| Archivo | Qué hace |
|---|---|
| `cortes.py` | Lista de planos. Ajusta cada corte al pulso de la canción de ese tramo, comprueba que ningún fragmento se repita y escribe `montaje.json` |
| `montaje.json` | Guion de montaje: 86 planos, temas, pulsos, fuentes, selección de imágenes de IA, rótulo y cierre |
| `tomas.json` / `generar.py` | Las 19 tomas de IA (prompt, semilla, negativo sin personas, manos, logos ni texto) y su generación en ComfyUI local |
| `color.py` | LUTs `evento` y `recuerdo` (iguales a la v1) |
| `planos.py` | Recorte 9:16, HLG a SDR, cámara lenta por interpolación y color |
| `fotos.py` | Fotos en movimiento (paralaje por profundidad) |
| `parallax.py` | Imágenes de IA con movimiento de cámara 3D |
| `audio.py` | Voz, tres temas, automatización de nivel y normalización a −14 LUFS |
| `montar.py` | Composición: cortes, golpe de zoom, fundidos y destellos, viñeta, grano, subtítulos por palabra, rótulo, etiqueta «IMAGEN IA» y cierre |
| `transcripcion.json` | Palabras con tiempos (faster-whisper). En pantalla: «Ramil», «cócteles» y «Bar & Mixology» |
| `portada.py` / `portada.jpg` | Portada |
| `exotico-evento-flair-v2.mp4` | Video final para publicar |
| `publicacion.md` | Caption y pasos para publicar (pendiente de aprobación) |

## Rehacerlo

```bash
python cortes.py
python color.py lut/evento.cube evento && python color.py lut/recuerdo.cube recuerdo
python3 generar.py ia/ && python3 generar.py ia/ ev06 --seed-offset 10      # ComfyUI en marcha
ffmpeg -i ia/ev19_s319.png -vf "crop=430:753:169:0,scale=768:1344:flags=lanczos" ia/ev19_recorte.png
python planos.py drive/ lut/ planos/
~/ComfyUI/.venv/bin/python fotos.py fotos/full/ lut/ planos/
~/ComfyUI/.venv/bin/python parallax.py ia/ lut/evento.cube planos/
python audio.py voz.mp3 ../../audio/musica mezcla.wav
python montar.py planos/ transcripcion.json fuentes/ sello.png mezcla.wav master.mp4
python portada.py planos/p54.mp4 0.7 fuentes/ sello.png portada.jpg
# versión de entrega (2 pasadas)
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -pass 1 -an -f mp4 /dev/null
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -maxrate 8000k -bufsize 12000k -pass 2 -c:a aac -b:a 192k -movflags +faststart exotico-evento-flair-v2.mp4
```

## Verificación del video final

| Prueba | Resultado |
|---|---|
| Formato | H.264 1080 × 1920, 30 fps, 4380 fotogramas, 146,0 s; AAC 48 kHz estéreo; 82 MB (4,5 Mb/s) |
| Sonoridad | −14,1 LUFS integrados, LRA 2,9 LU, pico −1,3 dBFS |
| Tramos en negro | Ninguno (solo los fundidos de entrada y salida) |
| Calidad frente al master | SSIM 0,969 |
| Voz | Transcrita de nuevo sobre el video final: 398 de 398 palabras, coincidencia del 97,7 %. Las diferencias son de ortografía del reconocedor («flare», «exotico»). Sin cortes ni cambios de velocidad |
| Revisión visual | Hoja de contacto de los 86 planos del video montado y de cada plano cambiado. Sin barridos ni marcas visibles; subtítulos, rótulo, etiqueta «IMAGEN IA» y cierre legibles y dentro de las zonas seguras. Algunos lanzamientos de noche (c09, 480 × 854) tienen el desenfoque de movimiento propio del original |

Fuentes: Cinzel, Cormorant Garamond y Outfit (Google Fonts, OFL). Música: «Rollin at 5», «Volatile Reaction» y «Heroic Age», de Kevin MacLeod (incompetech.com), CC BY 4.0.
