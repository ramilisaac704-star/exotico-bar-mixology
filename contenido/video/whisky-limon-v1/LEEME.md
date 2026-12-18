# «¿Whisky con limón?» — Reel ilustrado

Reel educativo de 97 s, en 9:16. Lo narra Isaac con su voz de ElevenLabs. Grabados de tinta dorada se dibujan solos al ritmo de cada frase. Al final aparece la foto real de Isaac y el cierre de marca.

- **Objetivo:** atraer y generar confianza. Muestra el criterio del mixólogo, no solo el producto.
- **Archivo final:** `exotico-whisky-limon.mp4`.
- **Portada:** `portada.jpg`.
- **Texto para publicar:** `publicacion.md`. Pendiente de aprobación.

## Estructura

| Tiempo | Voz | Imagen |
|---|---|---|
| 0 – 6 s | «¿Alguna vez te has preguntado…?» | Vaso con limón que se dibuja en el primer segundo, y el título «¿Whisky con *limón?*» |
| 6 – 10 s | «No es porque esté prohibido…» | Limón con la señal de prohibido, que se retira: «Hay una razón» |
| 11 – 16 s | 01 · El whisky | Destilería antigua |
| 16 – 21 s | Cereales, fermentados, destilados, envejecidos | Rejilla de 4 pasos, numerados del I al IV |
| 21 – 25 s | «…aromas y sabores» | La barrica pasa al centro y suben chispas doradas |
| 25 – 34 s | Vainilla, caramelo, miel, frutos secos, madera, especias, humo | Rueda de sabores: cada nota aparece con su palabra |
| 35 – 43 s | 02 · El limón: «…y le agregas limón» | La rueda brilla. El limón cae dentro del vaso con una onda dorada |
| 44 – 51 s | «La acidez… menos perceptibles» | Luz cítrica. Las notas se apagan y se desenfocan |
| 52 – 60 s | Solo, con agua o con hielo | Tres grabados con su rótulo |
| 61 – 65 s | «…no son enemigos» | Botella y limón, y «¿Enemigos?», que se tacha |
| 65 – 74 s | 03 · Whisky Sour | Coctel y fila de ingredientes: whisky + zumo de limón + azúcar + clara de huevo |
| 74 – 83 s | 04 · La enseñanza | «La verdadera *enseñanza*». Libro de reglas, que da paso al ojo que entiende |
| 83 – 89 s | «Un buen mixólogo…» | Foto real de Isaac: se dibuja en oro y pasa a color |
| 89,5 – 97 s | Cierre | Sello, EXÓTICO, la frase de marca y «Reserva tu fecha por WhatsApp» con el 829-320-9581 |

Subtítulos sincronizados por palabra en todo el video, con las palabras clave en oro.

## Archivos

| Archivo | Qué hace |
|---|---|
| `ilustraciones.json` | Lo que pide cada ilustración, con su semilla, más el estilo y el modelo comunes |
| `preparar.py` | Pasa cada ilustración a tinta dorada sobre negro y calcula el orden de trazo del dibujo. Las que tienen papel claro se invierten, en estilo esgrafiado. También pasa la foto real de Isaac a dos tonos de oro, sin IA |
| `montar.py` | Compone el video: dibujo progresivo con brillo en la punta de la pluma, trazos vectoriales, polvo dorado, capítulos, subtítulos y cierre |
| `audio.py` | Voz al frente, música lounge estable que baja suave mientras habla. Sin efectos de sonido. Final a −14 LUFS |
| `transcripcion.json` | Tiempos palabra por palabra (faster-whisper medium) |

## Decisiones

- **Estilo:** grabado antiguo del siglo XIX en tinta dorada, como las etiquetas clásicas de whisky. Es claramente un dibujo, así que no se confunde con fotos de eventos reales.
- **Ilustraciones descartadas y regeneradas:**
  - El alambique parecía una tetera.
  - La primera destilería parecía una iglesia.
  - El humo salió como una explosión.
  - La copa del «solo» parecía de vino.
  - La botella traía letras inventadas.
  - El huevo salió fusionado con una copa.
- **Retoque a mano:** a la copa del «solo» el modelo le dibujó una rodaja de limón al pie y se borró. En la escena del whisky solo no puede haber limón.
- **Foto real:** `contenido/fotos/exp-molecular.webp`, sin alterar más que el color. Primero aparece en oro y luego a color.
- **Audio:** sin efectos de sonido, porque al dueño le molestaron en el Reel anterior.
  - Música: «Airport Lounge», de Kevin MacLeod, con licencia CC BY 4.0. Hay que dar el crédito en el caption.
- **Aviso:** «Ilustraciones generadas con IA» va en el cierre. Al publicar hay que activar la etiqueta de IA.

## Cómo rehacerlo

```bash
S=/ruta/temporal
# 1. ilustraciones (ComfyUI local, ver la Skill comfyui-studio); se guardan en $S/ia/<nombre>.png
# 2. preparar
python preparar.py $S/ia $S/prep ../../fotos/exp-molecular.webp
# 3. audio
python audio.py voz.mp3 ../../audio/musica/elegante-lounge/Airport-Lounge.mp3 $S/mezcla.wav
# 4. video y portada
python montar.py $S/prep <fuentes> ../../fotos/sello.webp $S/mezcla.wav exotico-whisky-limon.mp4
python montar.py $S/prep <fuentes> ../../fotos/sello.webp - portada.jpg portada
```

`<fuentes>` es la carpeta con Cinzel, Cormorant (normal y cursiva) y Outfit.

## Verificación

| Prueba | Resultado |
|---|---|
| Video | H.264, 1080 × 1920, 30 fps, 2910 fotogramas, 97,0 s, 50 MB (dos pasadas a 3,9 Mbps) |
| Fidelidad frente al máster sin comprimir | SSIM 0,987 |
| Sonoridad | −14,0 LUFS integrados, LRA 2,7 LU, pico −1,2 dBFS |
| Negros | Ningún tramo en negro, salvo el fundido final |
| Revisión visual | Hoja de 30 fotogramas: todas las escenas, rótulos dentro de la zona segura y cierre completo |
| Subtítulos | Salen de la transcripción palabra por palabra; «sumo» se corrige a «zumo» |
