# Ron dominicano — Reel animado (v1)

Reel vertical de 1:20 (1080 × 1920, 30 fps) montado sobre la narración del dueño, una voz generada con ElevenLabs que él entregó.
Las imágenes no son de IA. Son **dibujos de línea dorada que se trazan solos** sobre fondo negro, con tonos ámbar de ron, y todo está hecho con código.
El guion de la voz se organiza en tres capítulos, y el video los marca con portadas numeradas (01 · 02 · 03) y un indicador fijo arriba.

## Escenas (alineadas con la narración)

| Tiempo | Escena |
|---|---|
| 0:00 | Globo terráqueo: desde RD salen rutas doradas hacia el mundo. Título «Ron dominicano». |
| 0:04 | Bandera dominicana ondeando: «Orgullo, sí… pero hay más». |
| 0:07 | Un gran «3» y los tres temas: el clima, el tiempo y la madera, la tradición. |
| 0:10 | **01 · El clima**: sol, palmeras y barrica que se tiñe de ámbar con el calor. Después, trópico contra país frío: las flechas muestran a la madera «respirando» a distinto ritmo. |
| 0:23 | **02 · El tiempo y la madera**: reloj de arena. Una copa con aroma y los cuatro aromas que van apareciendo (vainilla, caramelo, especias, madera); luego «¿Magia?» tachado y la barrica de roble. |
| 0:37 | **03 · Nuestra tradición**: árbol de generaciones. Los tres nombres en placas grabadas y una línea de generaciones de ayer a hoy. |
| 0:47 | «Lo más interesante»: tres copas de tonos distintos con su propia «firma» (estilo, mezclas, personalidad). |
| 0:56 | No solo para mezclar: vaso con cola y mojito. |
| 1:01 | Una copa que se sirve y suelta su aroma (una copa · tiempo · degustación). |
| 1:05 | «No necesita presentación. Necesita que lo *pruebes*.» |
| 1:10 | Tarjeta final con «Ramil Núñez», sello, EXÓTICO, lema, WhatsApp y @exotico_mixology, sincronizada con la voz. |

## Cómo está hecho (gratis, en local)

| Parte | Herramienta | Licencia |
|---|---|---|
| Animación | `animacion.html`: SVG con trazo que se dibuja, canvas para chispas, aroma y burbujas; función determinista `render(t)` | Propia |
| Fotogramas | Playwright (Chromium), 3 páginas en paralelo | Apache-2.0 |
| Subtítulos | Marcas por palabra de faster-whisper, frases de máx. 6 palabras (`construir.py`); sin subtítulos en las portadas de capítulo ni en la frase final, que ya están en pantalla | MIT |
| Música | «Bossa Antigua», de Kevin MacLeod (incompetech.com) | CC BY 4.0 (hay que dar crédito) |
| Efectos de sonido | Soplidos de transición y brindis sintetizados con numpy | Propios |
| Mezcla y vídeo | FFmpeg: música 13 LU por debajo de la voz y atenuada al hablar, normalizada a −14 LUFS | LGPL/GPL |

## Archivos

- `animacion.html` — toda la animación y la tarjeta final.
- `construir.py` — subtítulos → fotogramas → mezcla → vídeo. Se ejecuta con un Python que tenga numpy y scipy.
- `datos.js`, `subtitulos.json` — subtítulos con tiempos.
- `exotico-ron-dominicano.mp4` — versión para subir: máxima calidad (CRF 19), 12 MB.
- `portada.jpg` — portada sugerida.
- `publicacion.md` — texto y pasos para publicar (pendiente de aprobación).

## Rehacerlo

```bash
python3 construir.py <narracion.mp3> Bossa_Antigua.mp3 <transcripcion.json> <salida>
python3 construir.py ... <salida> --pruebas 11.6,30.8,46.9   # solo fotogramas de prueba
```

## Verificación hecha

- 2400 fotogramas, 80,0 s, 1080 × 1920 a 30 fps. Ningún tramo en negro.
- Sonoridad −14,6 LUFS, pico −1,2 dBFS.
- Transcripción automática de la mezcla final: la narración se reconoce completa. Se quitó un soplido de transición que tapaba «Exótico» en la firma.
- Fotogramas de prueba revisados escena por escena. Se corrigieron:
  - el «01», que con los números de estilo antiguo se leía «OI»;
  - el asta de la bandera, que cruzaba el rótulo;
  - el tamaño del indicador de capítulos;
  - la posición de la botella respecto a las palabras clave;
  - las hojas de roble, que pisaban el título.
