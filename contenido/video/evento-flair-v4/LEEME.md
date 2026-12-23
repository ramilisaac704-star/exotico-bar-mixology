# Evento privado + flair (v4): documental del servicio

Reel vertical 1080 × 1920 a 30 fps, de 2:26. Es la cuarta versión del reel del evento. La selección y el orden de los planos se hicieron de cero, sin partir de la estructura de la v3.

Lo que Ramil pidió después de la v3:

1. Que el evento sea el protagonista absoluto: el bar, las bebidas, los invitados, las entregas, el ambiente y su flair.
2. Que no se repitan tomas: ni el mismo lanzamiento, ni la misma entrega, ni el mismo movimiento.
3. Que el compañero de equipo no tenga protagonismo.
4. Que los videos y fotos antiguos salgan solo en la presentación personal, en una retrospectiva breve.
5. Una edición más cuidada y dinámica, con la narración intacta y la estética premium de EXÓTICO.

La narración de Ramil (ElevenLabs, 2:22) sigue mandando. Las palabras no se cambian y la voz no se acelera ni se corta.

## Qué cambia frente a la v3

| | v3 | v4 |
|---|---|---|
| Material antiguo (c08, c09 y fotos) | 23 planos repartidos por todo el video (el gancho, el flair, «el flair es una disciplina», la vuelta al evento) | **5 planos, solo en la retrospectiva** (90,5–100,7 s): fotos de 2023 y 2024, flair de noche, foto de 2026 y un vertido largo. Unos 10 s |
| Tiempo del evento | Menos de dos tercios | **135,8 de 145,5 s (93 %)** |
| Repeticiones | El flair de noche (c09) en 18 planos; el cóctel en alto 3 veces; varios lanzamientos repetidos | **Ningún momento se repite.** Cada plano tiene una etiqueta de momento única y `cortes.py` lo comprueba |
| Compañero de equipo | En el gancho, en el brindis y en otros planos | **No sale.** Sus tramos están marcados en `cortes.py` y ningún plano los toca |
| «El flair es una disciplina» | Flair de noche antiguo | Flair de este evento: lanzamientos, giros, equilibrio y atrapadas de c02 y c12, y la botella al aire de c11 |
| Planos | 87, de 1,7 s de media | 73, de 2,0 s de media: tomas distintas, cada una con algo nuevo |

## Estructura (segundos del video)

| Etapa | Tiempo | Qué se ve |
|---|---|---|
| Gancho | 0–10,7 | Lanzamiento de coctelera a cámara lenta, desde negro. Invitados en las mesas, Ramil en su barra, el evento visto desde la barra y el cóctel en alto ante los invitados |
| Traslado | 10,7–17,7 | La carretera, Ramil al volante, el lugar con las mesas bajo el árbol y Ramil montando su estación |
| Llegada | 17,7–28,7 | «Organizamos nuestra estación» (iPhone 4K), las cervezas al hielo, la alfombrilla con las guarniciones, los invitados charlando y un vertido lento en «la experiencia ya comenzó» |
| Ambiente y atención | 28,7–48,4 | El bufé con invitados, la llegada de los invitados, un invitado esperando su bebida, Ramil atendiendo, una entrega y la reacción de la invitada, sonrisas, las rodajas de limón y la menta en «los pequeños detalles», Ramil sonriendo en «vamos a hablar claro» y un invitado bailando en «una barra no tiene por qué ser aburrida» |
| Flair | 48,4–59,5 | Entra «Volatile Reaction». Su drop cae en «Un poquito de espectáculo» (52,4 s) con un lanzamiento alto. Después: el saludo con los invitados riendo, el giro por detrás de la cabeza y el movimiento por la espalda |
| «El flair es una disciplina» | 59,5–72,5 | Cada palabra con su imagen: agitar concentrado, lanzar y voltear, equilibrio («habilidad»), atrapar («coordinación»), el jigger («técnica»), la botella girando con los invitados riendo («entretenimiento»), y Ramil trabajando en «práctica», «dedicación» y «horas de trabajo» |
| «Un lanzamiento por aquí…» | 72,5–82,6 | La coctelera girando sobre las mesas, la botella en el aire en «una botella en el aire por allá», una entrega con estilo, sonrisas, risas y el brindis de los invitados |
| Presentación | 82,6–90,5 | Entra «Heroic Age». Ramil de frente (iPhone 4K), se gira y sonríe en «estoy yo», y muestra su cóctel bajo el rótulo «RAMIL NÚÑEZ · Mixólogo · Creador de Exótico» |
| Retrospectiva | 90,5–100,7 | Lo único que no es de este evento, en orden cronológico y con el color de recuerdo: foto de 2023, foto de 2024, flair de noche, foto de 2026 y un vertido largo en otra barra |
| De vuelta al evento | 100,7–108,1 | «Experimentar» (verter), «aprender cosas nuevas» (el jigger), «cuidar cada presentación» (decorar los vasos, 4K) y una invitada sonriendo en «sorprender a las personas» |
| «Porque cada evento…» | 108,1–136,9 | El tema completo. Vista amplia del evento, Ramil preparando y sirviendo, las mesas llenas en «el tamaño del evento», invitados llegando en «ni quiénes sean los invitados», entregas, sonrisas, el brindis de Ramil con los invitados en «crear momentos», una invitada brindando hacia la barra y las mesas en calma al final |
| Cierre | 136,9–146 | Sobre una toma real desenfocada y oscurecida: sello, EXÓTICO BAR & MIXOLOGY, «No solo preparo cócteles. Creo experiencias», reserva por WhatsApp y @exotico_mixology |

## Comprobaciones automáticas (`cortes.py`)

`cortes.py` no escribe nada si alguna falla:

- **Momento único:** cada plano lleva una etiqueta de momento y no puede haber dos iguales.
- **Sin solapes:** dos fragmentos del mismo clip deben quedar a 0,5 s o más (cola de transición incluida).
- **Mismo momento desde dos ángulos:** con la hora de grabación de cada clip se comprueba que dos clips distintos no muestren el mismo instante. Solo c04 y c05 se solapan en el tiempo, y de c04 no se usa ese tramo.
- **Material antiguo:** c08, c09 y las fotos solo pueden estar en la retrospectiva.
- **Tramos prohibidos:** ningún plano toca los tramos en los que sale el compañero de equipo, el niño invitado, refrescos con etiqueta, neveras o el teléfono.

## Revisión de planos

- Cada plano se revisó en su encuadre 9:16 final (inicio, mitad y final), y después en el video montado.
- Se cambiaron o reencuadraron los planos que mostraban:
  - botellas con etiqueta legible;
  - neveras o bolsas;
  - la barra desordenada;
  - un barrido de cámara;
  - una persona de blanco que podía ser el compañero.
- En las tomas de las gafas se midió el movimiento de cámara y la nitidez cada 0,1 s, y se usan los tramos más quietos. Tres planos que salían movidos se cambiaron por otros más estables.

## Material

| Clave | Archivo | Uso en la v4 |
|---|---|---|
| c01 | FWA_481FDE10…mov | Traslado |
| c02 | FWA_C0D2355D…mov | Desde fuera de la barra: el flair de día (seis movimientos distintos), la estación, el bufé |
| c03 | FWA_5851180F…mov | Cervezas al hielo |
| c04 | FWA_B76A3383…mov | Gafas: vistas amplias de las mesas |
| c05 | IMG_4348.MOV | iPhone 4K: ordenar la estación, decorar, preparar de frente y mostrar el cóctel |
| c06 | FWA_4DCDEACD…mov | Gafas: la alfombrilla con guarniciones y los invitados alrededor de la barra |
| c07 | FWA_A50A070C…mov | Gafas: sonrisas y risas de invitados, un invitado bailando, la coctelera girando, las rodajas de limón |
| c10 | FWA_10363250…mov | Gafas: entregas y reacciones, la menta, vertidos, invitados llegando |
| c11 | FWA_529E1EC6…mov | Desde fuera de la barra: el lugar, invitados, Ramil atendiendo y brindando, la botella girando y en el aire |
| c12 | FWA_823E3723…mov | Trípode: lanzamientos frente al invitado, el cóctel en alto, Ramil preparando y entregando |
| c13 | FWA_A246538E…mov | Gafas: el jigger, verter el jugo, un invitado sonriendo |
| c08, c09, f2, f4, f5 | 20260915_192643_1.mp4, Snapchat-1919426867.mp4, 20260621_230416.jpg, IMG-20230718-WA0025.jpg, Picsart_24-11-05_11-28-23-210.jpg | **Solo la retrospectiva** |

No se usan:

- `FWA_8CD290E2…jpg`, la foto sentado, porque Ramil pidió no usarla;
- `1712007474082.jpg`;
- `IMG_4347.HEIC`.

## Todo es real

No hay imágenes, planos ni efectos creados con IA. Solo se aplica:

- encuadre 9:16;
- conversión de HDR a SDR;
- color, viñeta y grano;
- cámara lenta por interpolación de fotogramas.

No se altera la apariencia de nadie y no hay escenas inventadas.

## Audio

Es la misma mezcla de la v2 y la v3: misma voz, mismos temas y mismos puntos de entrada.

- **Voz:** limpieza suave (filtro de graves, de-esser, compresión ligera). Va siempre por encima de la música.
- **Música:** «Rollin at 5», «Volatile Reaction» y «Heroic Age», de Kevin MacLeod (CC BY 4.0).
- **Sin sonidos de transición:** ni barridos, ni golpes, ni whoosh. El golpe de zoom del flair es solo visual.
- **Sonoridad:** −14 LUFS.

## Archivos

| Archivo | Qué hace |
|---|---|
| `cortes.py` | Lista de planos con su momento. Ajusta cada corte al pulso de la música, hace las comprobaciones y escribe `montaje.json` |
| `montaje.json` | Guion de montaje: 73 planos, temas, pulsos, fuentes, rótulo y cierre |
| `color.py`, `planos.py`, `fotos.py`, `audio.py`, `montar.py`, `portada.py` | Los mismos de la v3 |
| `transcripcion.json` | Palabras con tiempos para los subtítulos |
| `portada.jpg` | Portada |
| `exotico-evento-flair-v4.mp4` | Video final para publicar |
| `publicacion.md` | Caption y pasos para publicar (pendiente de aprobación) |

## Rehacerlo

```bash
python cortes.py
python planos.py drive/ lut/ planos/
python fotos.py fotos/full/ lut/ planos/
python audio.py voz.mp3 ../../audio/musica mezcla.wav
python montar.py planos/ transcripcion.json fuentes/ sello.png mezcla.wav master.mp4
# versión de entrega (2 pasadas)
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -pass 1 -an -f mp4 /dev/null
ffmpeg -i master.mp4 -c:v libx264 -preset slow -b:v 4300k -maxrate 8000k -bufsize 12000k -pass 2 -c:a aac -b:a 192k -movflags +faststart exotico-evento-flair-v4.mp4
```

## Verificación del video final

| Prueba | Resultado |
|---|---|
| Formato | H.264 1080 × 1920, 30 fps, 4380 fotogramas, 146,0 s; AAC 48 kHz estéreo; 82 MB (4,5 Mb/s) |
| Sonoridad | −14,1 LUFS integrados, LRA 2,9 LU, pico real −1,3 dBFS |
| Tramos en negro | Ninguno |
| Calidad frente al master | SSIM 0,963 |
| Voz | Transcrita de nuevo sobre el video final: 398 de 398 palabras, coincidencia del 98,0 %. Las diferencias son de ortografía del reconocedor («flare», «exotico», «en friar»). Sin cortes ni cambios de velocidad |
| Repeticiones | `cortes.py`: 73 momentos distintos, sin solapes en un mismo clip ni el mismo instante desde dos clips. En la hoja de contacto del video montado no se ve ninguna toma repetida |
| Compañero de equipo | No aparece en ningún plano |
| Material antiguo | Solo entre 90,5 y 100,7 s (9,7 s) |
| Revisión visual | Hoja de contacto de los 73 planos del video montado. Después se reencuadró un plano: la invitada sonriente en «sorprender a las personas», que salía cortada. Sin etiquetas legibles, neveras ni desorden. Subtítulos, rótulo y cierre legibles y dentro de las zonas seguras |

Fuentes: Cinzel, Cormorant Garamond y Outfit (Google Fonts, OFL). Música: «Rollin at 5», «Volatile Reaction» y «Heroic Age», de Kevin MacLeod (incompetech.com), CC BY 4.0.
