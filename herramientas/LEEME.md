# Herramientas de edición — EXÓTICO

Scripts para editar los reels más rápido y con sonido profesional.

**Instalación** (una vez por sesión en la nube, porque la máquina se renueva):

```bash
bash herramientas/instalar.sh
```

Instala ffmpeg, sox, rubberband, mediainfo e ImageMagick, y un Python propio en `/opt/estudio` con Whisper, librosa, pedalboard, noisereduce y auto-editor. Si ya está todo instalado, termina en segundos.

Los scripts también funcionan en cualquier computadora con Python 3.10+ y ffmpeg (`pip install numpy scipy soundfile faster-whisper librosa pyloudnorm pedalboard noisereduce auto-editor`).

En los ejemplos, `PY=/opt/estudio/bin/python`.

## Flujo típico de un reel con voz

```bash
# 1. Limpiar la voz (grabada con el celular)
$PY herramientas/voz_pro.py mi_voz.m4a voz_limpia.wav
#    Para voces de ElevenLabs:  ... --sin-ruido

# 2. Subtítulos automáticos (.srt para CapCut/Premiere + transcripción por palabra)
$PY herramientas/subtitular.py voz_limpia.wav subtitulos/

# 3. Buscar los golpes de la música para cortar al ritmo
$PY herramientas/ritmo.py contenido/audio/musica/tropical-latino/Pamgaea.mp3 --hasta 60 --cada 4

# 4. Mezcla final: voz + música (que baja sola cuando hablas) + efectos, a -14 LUFS
$PY herramientas/mezclar.py --voz voz_limpia.wav \
    --musica contenido/audio/musica/tropical-latino/Pamgaea.mp3 \
    --efecto contenido/audio/efectos/kit-exotico/transicion-whoosh-suave.mp3@0.2 \
    --efecto contenido/audio/efectos/vidrio-y-brindis/vidrio-03.mp3@12.5:-6 \
    --video mi_video.mp4 -o mi_video_final.mp4
```

## Qué hace cada una

| Herramienta | Para qué | Notas |
|---|---|---|
| `voz_pro.py` | Voz "de estudio": quita el ruido de fondo, corta los graves sucios, comprime, da presencia, suaviza las "eses" y deja la voz a -16 LUFS | `--suave` para voces ya limpias; `--sin-ruido` para ElevenLabs |
| `subtitular.py` | Transcribe con Whisper (en local y gratis) y crea `subtitulos.srt`, `transcripcion.json` (tiempo de cada palabra) y `texto.txt` | `--modelo medium` es más preciso y más lento; `--palabras 4` da subtítulos más cortos. Revisa siempre los nombres de marcas |
| `ritmo.py` | BPM y tiempos de cada golpe de una canción, para que los cortes caigan en el ritmo | Guarda `.beats.txt`, que se puede importar como etiquetas en Audacity |
| `mezclar.py` | Mezcla voz + música + efectos con "ducking" (la música baja mientras hablas) y normaliza a -14 LUFS, el volumen que usan Instagram y TikTok | `--musica-db -16` deja la música más baja; `--inicio-musica 30` salta la intro |
| `sfx_kit.py` | Regenera los 22 efectos propios de `contenido/audio/efectos/kit-exotico/` | `$PY herramientas/sfx_kit.py carpeta_salida` |
| `auto-editor` | Quita automáticamente los silencios de un video hablado (cortes tipo "jump cut") | `/opt/estudio/bin/auto-editor video.mp4 --margin 0.15sec --no-open -o video_cortado.mp4` |

## También instalados por `instalar.sh`

- **ffmpeg**: convertir, recortar, unir y comprimir video y audio.
- **sox**: efectos y conversiones rápidas de audio (`sox entrada.wav salida.wav reverb 30`).
- **rubberband**: cambiar el tempo sin cambiar el tono, o al revés (`rubberband -T 1.1 in.wav out.wav`, un 10 % más rápido).
- **mediainfo**: ver los datos técnicos de un archivo (resolución, fps, bitrate).
- **ImageMagick**: portadas, redimensionar y hojas de contacto (`magick`).
- En Python (`/opt/estudio`): librosa, pedalboard, noisereduce, pyloudnorm, faster-whisper, OpenCV y Pillow.

## Estándares de los reels de EXÓTICO

- Video 1080×1920, 30 fps, H.264 (crf 19) con audio AAC 192k.
- Volumen final -14 LUFS y picos por debajo de -1 dBTP.
- Música unos 13 LU por debajo de la voz.
- Los créditos de la música van en el caption: ver `contenido/audio/musica/CREDITOS.md`.
