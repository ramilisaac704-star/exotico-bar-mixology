#!/bin/bash
# Instala las herramientas de edición de audio y video de EXÓTICO.
# Uso (como root, en Linux/Debian/Ubuntu):  bash herramientas/instalar.sh
# Si ya están instaladas, no hace nada y termina en segundos.
set -e
command -v ffmpeg >/dev/null || (apt-get update && apt-get install -y ffmpeg)
if ! command -v sox >/dev/null || ! command -v rubberband >/dev/null || ! command -v mediainfo >/dev/null || ! command -v convert >/dev/null; then
  apt-get update -qq && apt-get install -y -qq sox libsox-fmt-mp3 rubberband-cli mediainfo imagemagick
fi
if [ ! -x /opt/estudio/bin/python ]; then
  python3 -m venv /opt/estudio
  /opt/estudio/bin/pip install -q numpy scipy pillow soundfile faster-whisper librosa pyloudnorm \
    pedalboard noisereduce auto-editor opencv-python-headless
fi
/opt/estudio/bin/python -c "import faster_whisper, librosa, pedalboard, noisereduce, pyloudnorm, cv2, soundfile"
echo "Herramientas listas. Python del estudio: /opt/estudio/bin/python"
