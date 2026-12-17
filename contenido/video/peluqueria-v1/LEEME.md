# Peluquería — evento privado (v1)

Reel vertical 1080 × 1920, 30 fps, de 1:35. Monta el video real del servicio en una peluquería (Samsung, 4K a 60 fps) sobre la narración original del dueño (voz de ElevenLabs entregada por él, sin cambiar palabras, sin acelerar ni cortar), con escenas de apoyo generadas con IA.

## Reparto real / IA

- **Todo lo que pasó en el evento es real:** el jugo de sandía sobre el hielo con romero y naranja, el degradado formándose, la mezcla amarilla, las sonrisas del dueño a cámara, la entrega con humo, la reacción del cliente y de los invitados.
- **La IA solo complementa:** sandía, piña, ron, miel, panal, romero, naranja, hielo, humo y ambiente de barra. Sin personas, manos, marcas ni etiquetas; ninguna escena de IA aparenta ser el evento.
- En el cuerpo del video: 63 s reales (36 planos) y 22 s de IA (15 planos), un 74 % real. El cierre de marca usa humo dorado de IA de fondo.
- Los planos lentos usan los 60 fps del original a media velocidad: no hay fotogramas inventados.

## Estructura (tiempos de la narración)

| Etapa | Tiempo | Material |
|---|---|---|
| Gancho | 0–12,9 | Humo real a cámara lenta, el dueño entrando al salón, humo (IA), un adelanto del degradado, los vasos con hielo, romero y naranja, el primer chorro de sandía |
| 01 La sandía | 12,9–22,6 | Jugo de sandía real cayendo sobre el hielo, sandía (IA), hielo (IA), romero y naranja (IA) |
| 02 El degradado | 22,6–39,2 | Rojo y amarillo girando (IA), sandía (IA), transición en ola hacia la piña (IA) con «amarillo tropical», degradado real formándose |
| 03 La mezcla | 39,2–54,7 | Coctelera real, ron, miel, piña y panal (IA) sincronizados con cada palabra, vasos terminados |
| 04 La conexión | 54,7–61,3 | Las sonrisas y risas del dueño a cámara, intactas |
| 05 La entrega | 61,3–84,9 | Entrada al salón, entrega personalizada con humo, sonrisa del cliente, invitados sonriendo |
| Cierre | 84,9–94,2 | Sello, EXÓTICO BAR & MIXOLOGY, «No solo preparo cócteles. Creo experiencias», @exotico_mixology, aviso de IA |

## Archivos

| Archivo | Qué hace |
|---|---|
| `montaje.json` | Guion de montaje: cada plano con su entrada en el clip, velocidad, zoom, encuadre y transición; capítulos; cortes de subtítulos; tiempos del cierre; imagen elegida para cada escena de IA |
| `tomas.json` / `generar.py` | Prompts y semillas de las escenas de IA (ComfyUI + RealVisXL V5.0 Lightning, en local, gratis) |
| `parallax.py` | Movimiento de cámara 3D en las imágenes de IA (Depth Anything V2 Small) |
| `color.py` | LUTs: `clara` para los planos reales (cálida, cuida la piel y baja el morado de las luces LED), `suave` para la IA |
| `planos.py` | Recorta cada plano del 4K, aplica la cámara lenta y el color |
| `audio.py` | Limpieza de la voz (filtro de graves, de-esser, compresión suave), música que crece por etapas y solo sonidos reales de barra (vertidos, hielo, coctelera, humo, vidrio); sin whoosh, risers ni destellos en las transiciones; -14 LUFS |
| `montar.py` | Composición: transiciones, zooms, viñeta, grano, capítulos, subtítulos sincronizados por palabra y cierre |
| `transcripcion.json` | Palabras de la narración con sus tiempos (faster-whisper medium). En pantalla se corrige «cocktail» → «cóctel» y «Body» → «Bar &»; el audio no se toca |
| `portada.py` / `portada.jpg` | Portada: el dueño con los tres vasos en degradado y el titular «Degradado tropical», dentro del recorte 3:4 de la cuadrícula |
| `exotico-peluqueria.mp4` | Video final para publicar |
| `publicacion.md` | Caption y pasos para publicar (pendiente de aprobación) |

## Decisiones

- **Audio del clip descartado:** el video original tiene música del salón sonando todo el tiempo. Usarla traería problemas de derechos y competiría con la voz, así que solo suenan la narración, la música con licencia y los efectos.
- **Texto de la televisión:** entre los segundos 74,7 y 76,4 del clip, la tele del salón muestra un aviso en inglés («WARNING… illegal materials… props»). Los planos de esos segundos se encuadran por debajo para que no aparezca.
- **Color:** la primera LUT oscurecía las caras. La LUT `clara` mantiene la piel natural, calienta los blancos y reduce el morado de las luces LED.
- **Imágenes de IA rehechas:** la miel (ia07) salía con una marca de agua falsa y la piña (ia05) muy pálida; se generaron de nuevo con otra semilla y un prompt más vivo.

## Rehacerlo

```bash
python color.py clara.cube clara && python color.py suave.cube suave
python generar.py ia/                                   # ComfyUI en marcha
python planos.py 20260621_220247.mp4 clara.cube planos/
~/ComfyUI/.venv/bin/python parallax.py ia/ suave.cube planos_ia/
python audio.py voz.mp3 ../../audio/musica/chill-moderno/Cool-Vibes.mp3 20260621_220247.mp4 ../../audio/efectos mezcla.wav
python montar.py planos/ planos_ia/ transcripcion.json fuentes/ sello.png mezcla.wav master.mp4
ffmpeg -ss 51.4 -i 20260621_220247.mp4 -t 0.4 -an -vf "scale=1080:1920:flags=lanczos,lut3d=clara.cube" portada_src.mp4
python portada.py portada_src.mp4 0.1 fuentes/ portada.jpg --y0 1342 --escala 0.74
# versión de entrega (2 pasadas a 2,6 Mb/s)
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 2600k -pass 1 -an -f mp4 /dev/null
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 2600k -maxrate 5000k -bufsize 8000k -pass 2 -c:a aac -b:a 192k -movflags +faststart exotico-peluqueria.mp4
```

## Verificación del video final

| Prueba | Resultado |
|---|---|
| Formato | H.264 1080 × 1920, 30 fps, 2838 fotogramas, 94,6 s; AAC 48 kHz estéreo; 33 MB |
| Sonoridad | -14,1 LUFS integrados, LRA 2,6 LU, pico real -1,4 dBFS (voz a -20 LUFS, por encima de la música en todo momento) |
| Tramos en negro | Ninguno |
| Calidad frente al master (12 Mb/s, 143 MB) | SSIM 0,974 |
| Voz | Transcrita de nuevo sobre la mezcla final: narración completa, palabra por palabra, sin cortes ni cambios de velocidad |
| Revisión visual | Hoja de contactos cada 2,2 s y cuadros clave: sonrisas del dueño intactas, degradado visible, la tele con el aviso en inglés fuera de cuadro, capítulos, subtítulos y cierre legibles |
| Portada | Texto dentro del recorte 3:4 (y 240–1680) |

## Revisión de la IA

Se revisaron las 18 imágenes generadas a resolución completa. Se descartaron dos: la miel con semilla 207 (marca de agua falsa en una esquina) y la piña con semilla 205 (muy pálida al lado del amarillo real). Ninguna lleva texto, manos, caras ni etiquetas.

Fuentes: Cinzel, Cormorant Garamond y Outfit (Google Fonts, OFL). Música: «Cool Vibes», Kevin MacLeod, CC BY 4.0.
