# Evento privado + flair (v6): a velocidad real, sin repeticiones

Reel vertical 1080 × 1920 a 30 fps, de 2:26. Sexta versión del reel del evento.

Después de la v5, Ramil dijo:

> «Algunos videos se ven como gelatinoso, y repites muchos videos habiendo tantos. Hay muchos videos de flair y no lo usas bien.»

Y pidió el video completo, de 2:26, con toda la narración.

La v6 se rehízo desde la lista de planos. Siguen en vigor todas las reglas de antes:

- el evento es el protagonista;
- ningún momento se repite;
- el compañero de equipo no sale;
- el material antiguo va solo en la retrospectiva;
- la narración no se toca;
- nada se crea con IA.

## Qué cambia frente a la v5

| | v5 | v6 |
|---|---|---|
| Efecto «gelatina» | Las tomas de las gafas se estabilizaban por flujo óptico y los lanzamientos iban en cámara lenta interpolada. Las dos cosas deformaban la imagen | **Todo a velocidad real, con los fotogramas originales.** Sin estabilización y sin interpolación. `planos.py` se niega a cualquier otra velocidad |
| Tomas desde las gafas | Incluían giros bruscos de cabeza | Solo tramos con la cabeza quieta. El movimiento se midió fotograma a fotograma en cada clip y se revisó cada plano elegido. Ninguno pasa de un paneo suave |
| Lanzamientos desde las gafas | Siete, en cámara lenta | **Ninguno.** Al lanzar, la cabeza gira de golpe (50–68 píxeles por fotograma) y no hay forma de mostrarlo limpio sin estabilizar |
| Flair | Troceado en fragmentos lentos | **Diez planos del flair visto desde fuera de la barra (24,8 s), con siete trucos completos**, de la preparación a la atrapada. Salen de tres cámaras: la cámara fija (c12), el flair de día (c02) y la botella ante los invitados (c11). Cada truco dura lo que duró de verdad |
| Uso de cada clip | c11 salía 17 veces, c10 12, c07 11 y c13 10 | Ningún clip pasa de 9 usos: c11 9; c02, c10 y c12 7; c07 6; c13 5. Cada uso es una acción distinta |
| Invitados repetidos | Cuatro invitados salían una y otra vez | Los invitados que salen de cerca lo hacen en dos planos como mucho. La excepción es el grupo de negro, el que más cerca estuvo de la barra: es el público del flair con la botella, brinda dos veces y Ramil lo atiende. Se cambió una segunda escena de la cámara fija que repetía a los mismos dos invitados de otra toma |
| Etiquetas y teléfonos | — | La botella de Jack Daniel's de la barra queda fuera de cuadro en todas las tomas desde las gafas. Lo mismo los teléfonos de los invitados |
| Planos | 81 | **55** (2,65 s de media): menos tomas y más largas |

## Estructura (segundos del video)

| Etapa | Tiempo | Qué se ve |
|---|---|---|
| Gancho | 0–10,7 | Desde negro, Ramil con el cóctel en alto ante los invitados. Siguen los invitados frente a su barra, los que llegan y las mesas bajo el árbol |
| Traslado | 10,7–17,7 | Ramil al volante y montando su estación |
| Llegada | 17,7–28,7 | Ramil con sus gafas abre las limas (iPhone 4K), las cervezas al hielo, la barra en orden, un invitado sentado y el jigger |
| Ambiente y servicio | 28,7–48,4 | El bufé y los invitados que llegan. Ramil prepara y entrega una bebida; después, la invitada de azul, las rodajas de limón, la menta y la coctelera junto a su cara |
| Flair | 48,4–82,6 | Entra «Volatile Reaction»: tres trucos completos de la cámara fija, tres del flair de día y la botella ante los invitados. «Un lanzamiento por aquí»: la coctelera pasa por la espalda y la atrapa tras la cabeza. «Por allá»: la botella vuela sobre su mano. Terminan una entrega, el brindis con la cerveza en servilleta y un invitado sonriente |
| Presentación | 82,6–90,5 | Entra «Heroic Age». Ramil se gira y sonríe, termina un vaso (iPhone 4K) y se congela mirando a cámara bajo el rótulo |
| Retrospectiva | 90,5–100,7 | Lo único que no es de este evento: fotos de 2023 y 2024, flair de noche, una foto de 2026 y un vertido largo en otra barra |
| De vuelta al evento | 100,7–108,1 | Dos vertidos en su estación |
| «Porque cada evento…» | 108,1–136,9 | Las mesas llenas, Ramil preparando mientras llegan invitados, la cerveza en servilleta y un cóctel servido ante las mesas llenas. En «no importa el tamaño del evento», la panorámica de su barra al bufé lleno. Después Ramil atiende, la invitada de azul sonríe, entrega el cóctel, brinda y la invitada de blanco ríe |
| Cierre | 136,9–146 | Sobre una toma real desenfocada y oscurecida: sello, EXÓTICO BAR & MIXOLOGY, «No solo preparo cócteles. Creo experiencias», reserva por WhatsApp y @exotico_mixology |

## Comprobaciones automáticas (`cortes.py`)

`cortes.py` no escribe nada si alguna falla:

- **Velocidad real:** todos los planos van a 1×.
- **Momento único:** cada plano lleva una etiqueta de momento y no puede haber dos iguales.
- **Sin seguidos:** ningún clip va justo después de sí mismo.
- **Sin solapes:** dos fragmentos del mismo clip quedan a 0,5 s o más.
- **Mismo momento desde dos ángulos:** con la hora de grabación de cada clip se comprueba que dos clips distintos no muestren el mismo instante.
- **Usos por clip:** más de 9 es un error; más de 7, un aviso.
- **Material antiguo:** c08, c09 y las fotos solo pueden estar en la retrospectiva.
- **Tramos prohibidos:** ningún plano toca los tramos en que salen el compañero de equipo, el niño invitado, etiquetas o refrescos, neveras o teléfonos. Desde la v6 tampoco los tramos con la cabeza en movimiento.
- **Congelado:** el fotograma congelado continúa exactamente el último fotograma del plano anterior.

Además, cada plano se revisó a tamaño completo, con fotogramas al principio, en medio y al final, y las tomas desde las gafas también en hojas densas: un fotograma de cada ocho. Así se encontraron y se dejaron fuera la botella de Jack Daniel's, que asomaba al girar la cabeza, y el teléfono de un invitado.

## Material

| Clave | Archivo | Uso en la v6 |
|---|---|---|
| c01 | FWA_481FDE10…mov | Traslado: Ramil al volante |
| c02 | FWA_C0D2355D…mov | Desde fuera de la barra: el flair de día, el bufé, Ramil preparando mientras llegan invitados y la panorámica de su barra al bufé |
| c03 | FWA_5851180F…mov | Gafas: las cervezas al hielo |
| c04 | FWA_B76A3383…mov | Gafas: los invitados frente a la barra y las mesas llenas |
| c05 | IMG_4348.MOV | iPhone 4K, Ramil con sus gafas: abre las limas, termina un vaso y el congelado |
| c06 | FWA_4DCDEACD…mov | Gafas: un invitado sentado y los invitados que llegan |
| c07 | FWA_A50A070C…mov | Gafas: rodajas de limón, la coctelera, el jigger, el invitado de gafas de sol, un vertido y la cerveza en servilleta |
| c10 | FWA_10363250…mov | Gafas: la barra en orden, los invitados que llegan, la invitada de azul, la menta, un cóctel servido ante las mesas llenas y la invitada de blanco |
| c11 | FWA_529E1EC6…mov | Desde fuera de la barra: las mesas, el flair con la botella, el brindis con la cerveza en servilleta, Ramil atendiendo y brindando, y el fondo del cierre |
| c12 | FWA_823E3723…mov | Cámara fija: Ramil monta la estación, tres trucos de flair completos, una entrega y el cóctel en alto |
| c13 | FWA_A246538E…mov | Gafas: el jigger, la coctelera, servir a la invitada de blanco, el vertido de jugo y la estación |
| c08, c09, f2, f4, f5 | 20260915_192643_1.mp4, Snapchat-1919426867.mp4, 20260621_230416.jpg, IMG-20230718-WA0025.jpg, Picsart_24-11-05_11-28-23-210.jpg | **Solo la retrospectiva** |
| f9 | IMG_4348.MOV, fotograma del segundo 15,0 | El congelado de la presentación |

No se usan: `FWA_8CD290E2…jpg` (la foto sentado), `1712007474082.jpg` ni `IMG_4347.HEIC`.

## Todo es real

No hay imágenes, planos ni efectos creados con IA. Solo se aplica:

- encuadre 9:16;
- conversión de HDR a SDR;
- color, viñeta y grano;
- un fotograma congelado.

No hay estabilización ni cámara lenta. No se altera la apariencia de nadie y no hay escenas inventadas.

## Audio

Es la misma mezcla de la v2 a la v5: misma voz, mismos temas y mismos puntos de entrada.

- **Voz:** limpieza suave (filtro de graves, de-esser, compresión ligera). Va siempre por encima de la música.
- **Música:** «Rollin at 5», «Volatile Reaction» y «Heroic Age», de Kevin MacLeod (CC BY 4.0).
- **Sin sonidos de transición:** ni barridos, ni golpes, ni whoosh. Los golpes de zoom y los destellos son solo visuales.
- **Sonoridad:** −14 LUFS.

## Archivos

| Archivo | Qué hace |
|---|---|
| `cortes.py` | Lista de planos con su momento. Ajusta cada corte al pulso de la música, hace las comprobaciones y escribe `montaje.json` |
| `montaje.json` | Guion de montaje: 55 planos, temas, pulsos, fuentes, congelado, rótulo y cierre |
| `planos.py` | Recorte 9:16, HDR a SDR y color en una sola pasada, siempre a velocidad real |
| `color.py`, `fotos.py`, `audio.py`, `montar.py`, `portada.py` | Los mismos de la v5 |
| `transcripcion.json` | Palabras con tiempos para los subtítulos |
| `portada.jpg` | Portada: el fotograma congelado de Ramil con sus gafas y el lema |
| `exotico-evento-flair-v6.mp4` | Video final para publicar |
| `publicacion.md` | Caption y pasos para publicar (pendiente de aprobación) |

## Rehacerlo

```bash
python cortes.py
python planos.py drive/ lut/ planos/
# fotos: f2, f4 y f5 como en la v4; f9 es el fotograma del segundo 15,0 del iPhone, en SDR
python fotos.py fotos/ lut/ planos/
python audio.py voz.mp3 ../../audio/musica mezcla.wav
python montar.py planos/ transcripcion.json fuentes/ sello.png mezcla.wav master.mp4
# versión de entrega (2 pasadas)
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -pass 1 -an -f mp4 /dev/null
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -maxrate 8000k -bufsize 12000k -pass 2 -c:a aac -b:a 192k -movflags +faststart exotico-evento-flair-v6.mp4
# portada: el fotograma congelado, encuadrado más abajo para la cuadrícula del perfil
ffmpeg -loop 1 -i fotos/f9.png -frames:v 1 -vf "crop=1436:2552:536:0,scale=1080:1920,lut3d=lut/evento.cube" f9portada.mp4
python portada.py f9portada.mp4 0 fuentes/ sello.png portada.jpg
```

## Verificación del video final

PENDIENTE

Fuentes: Cinzel, Cormorant Garamond y Outfit (Google Fonts, OFL). Música: «Rollin at 5», «Volatile Reaction» y «Heroic Age», de Kevin MacLeod (incompetech.com), CC BY 4.0.
