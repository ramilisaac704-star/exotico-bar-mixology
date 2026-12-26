#!/usr/bin/env bash
# Mezcla: voz de Ramil (entra en el segundo 0,6) sobre «Latin Industries» (Kevin MacLeod, CC BY 4.0) desde el
# segundo 127,176 del tema, que baja sola bajo la voz (compresión por cadena lateral). Normaliza a −14 LUFS.
# Uso: bash mezcla.sh <voz.mp3> <Latin_Industries.mp3> <salida.wav>
set -euo pipefail
VOZ="$1"; MUS="$2"; OUT="$3"
FILTRO="[0:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=180:makeup=2,adelay=600|600,apad=whole_dur=74,asplit=2[v][key];
[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:74,asetpts=PTS-STARTPTS,volume=0.50,afade=t=in:d=0.4,afade=t=out:st=72.4:d=1.6[m];
[m][key]sidechaincompress=threshold=0.035:ratio=5:attack=25:release=450:makeup=1[md];
[v][md]amix=inputs=2:normalize=0:duration=first,atrim=0:74"
ffmpeg -v error -y -i "$VOZ" -ss 127.176 -i "$MUS" -filter_complex "$FILTRO" -ar 48000 "${OUT%.wav}_pre.wav"
J=$(ffmpeg -hide_banner -i "${OUT%.wav}_pre.wav" -af loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i "${OUT%.wav}_pre.wav" -af "loudnorm=I=-14:TP=-1.5:LRA=9:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true" -ar 48000 "$OUT"
rm -f "${OUT%.wav}_pre.wav"
echo "MEZCLA LISTA $OUT"
