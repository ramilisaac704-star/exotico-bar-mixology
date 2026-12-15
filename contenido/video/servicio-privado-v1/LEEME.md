# Servicio privado — comercial (v1)

Reel vertical 1080 × 1920, 30 fps, de unos 2:12. Combina los videos reales del servicio privado en casa de una clienta (iPhone, 4K HDR) con escenas de apoyo generadas con IA, montado sobre la narración original del dueño (voz de ElevenLabs entregada por él, sin acelerar ni cortar).

## Reparto real / IA

- **Planos reales (técnica, manos, coctelera, servido, humo):** todo lo que muestra una técnica sale de los clips originales. Nada de la preparación está generado.
- **Escenas de IA (complemento):** ingredientes (naranja, limón, caña, agave, cacao), texturas (hielo, escarcha, burbujas), humo, ambiente de barra y el fondo del cierre. Sin personas, manos, marcas ni etiquetas. La botella de Don Julio solo aparece en los planos reales.
- En el cuerpo del video el reparto es 56 % real y 44 % IA; contando el fondo del cierre, 50 / 50.

## Estructura (tiempos de la narración)

| Etapa | Tiempo | Material |
|---|---|---|
| Gancho | 0–5,2 | Humo real a cámara lenta, salpicadura dorada (IA), lanzado entre cocteleras a cámara lenta |
| 01 El servicio privado | 5,2–13,7 | Barra (IA), barra montada en la casa, herramientas doradas (IA), ingredientes |
| 02 La base | 13,7–23,2 | Agave (IA), botella de Don Julio, vertido con jigger |
| 03 Los sabores | 23,2–49,3 | Jugos reales y primeros planos de naranja, limón y caña (IA) sincronizados con cada palabra |
| 04 El macerado | 49,3–57 | Trozos de naranja y macerado reales, aceites esenciales (IA) |
| 05 El hielo | 57–62,95 | Hielo real, cubos cayendo (IA), acero con escarcha (IA) |
| 06 La coctelera | 62,95–70,6 | Agitado real con la Boston, escarcha (IA) |
| 07 Escarchado en el aire | 70,6–81,4 | Lanzados reales (dos a cámara lenta), burbujas de oxígeno (IA) |
| 08 El servicio | 81,4–90,85 | Servido desde lo alto en la taza calavera, decoración |
| 09 Humo de chocolate | 90,85–100 | Pistola de humo real, chocolate y cacao con humo (IA) |
| Resultado y marca | 100–117,6 | Ingredientes (IA), presentación y entrega a la clienta, repaso |
| Cierre | 117,6–132 | Frases, sello, EXÓTICO BAR & MIXOLOGY, lema, @exotico_mixology, aviso de IA |

## Archivos

| Archivo | Qué hace |
|---|---|
| `montaje.json` | Guion de montaje: cada plano con su entrada, velocidad, zoom, encuadre, audio y transición; capítulos |
| `tomas.json` / `generar.py` | Prompts y semillas de las escenas de IA (ComfyUI + RealVisXL V5.0 Lightning, en local) |
| `parallax.py` | Movimiento de cámara 3D en las imágenes de IA (Depth Anything V2 Small) |
| `color.py` | LUT del look de lujo (negros densos, blancos domados, cálidos y dorados) |
| `planos.py` | Recorta los clips reales, aplica cámara lenta interpolada y el color |
| `audio.py` | Mezcla: voz, música que crece por etapas, sonido real de los clips y efectos; -14 LUFS |
| `montar.py` | Composición final: transiciones, zooms, viñeta, grano, capítulos, subtítulos y cierre |
| `transcripcion.json` | Palabras de la narración con sus tiempos (faster-whisper medium, revisada a mano: se añadió «todo su aroma», 55,9–56,7 s, que el modelo omitió) |
| `portada.py` / `portada.jpg` | Portada: fotograma real del lanzado con titular, texto dentro del recorte 4:5 de la cuadrícula |
| `exotico-servicio-privado.mp4` | Video final para publicar |
| `publicacion.md` | Caption y pasos para publicar (pendiente de aprobación) |

## Rehacerlo

```bash
# clips del iPhone (HLG) a SDR 1080x1920
ffmpeg -i IMG_5682.MOV.mp4 -vf "zscale=w=1080:h=1920:tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,fps=30" c5682.mp4
python color.py lujo.cube && python color.py suave.cube suave
python generar.py ia/                                   # ComfyUI en marcha
python planos.py clips/ lujo.cube planos/
~/ComfyUI/.venv/bin/python parallax.py ia/ suave.cube planos_ia/
python audio.py voz.mp3 Vibing_Over_Venus.mp3 clips/ ../../audio/efectos mezcla.wav
python montar.py planos/ planos_ia/ transcripcion.json fuentes/ sello.png mezcla.wav final.mp4
python portada.py planos/p02.mp4 1.5 fuentes/ portada.jpg
# versión de entrega (master a crf 18 → 2 pasadas a 2,6 Mb/s)
ffmpeg -i final.mp4 -c:v libx264 -preset slow -b:v 2600k -pass 1 -an -f mp4 /dev/null
ffmpeg -i final.mp4 -c:v libx264 -preset slow -b:v 2600k -maxrate 5000k -bufsize 8000k -pass 2 -c:a aac -b:a 192k -movflags +faststart exotico-servicio-privado.mp4
```

## Verificación del video final

| Prueba | Resultado |
|---|---|
| Formato | H.264 1080 × 1920, 30 fps, 3960 fotogramas, 132,0 s; AAC 48 kHz estéreo; 46 MB |
| Sonoridad | -14,2 LUFS integrados, LRA 4,0 LU, pico real -1,3 dBFS |
| Tramos en negro | Ninguno |
| Calidad frente al master (crf 18, 197 MB) | SSIM 0,977 |
| Voz | Transcrita de nuevo sobre la mezcla final: narración completa, sin cortes ni cambios de velocidad |
| Revisión visual | Hoja de contactos cada 2,2 s y cuadros clave a resolución completa: capítulos, subtítulos y cierre legibles |

## Revisión de la IA

Se revisaron las 29 imágenes a resolución completa. Cuatro se rehicieron con otro prompt: ia16 (salía una coctelera de tres piezas en lugar de una Boston; ahora es escarcha sobre acero), ia19 (el humo salía de un recipiente con crema), ia25 (botellas con etiquetas; ahora solo bokeh) e ia27 (centro de la naranja con aspecto metálico).

Fuentes: Cinzel, Cormorant Garamond y Outfit (Google Fonts, OFL). Música: «Vibing Over Venus», Kevin MacLeod, CC BY 4.0.
