#!/bin/bash
# Une video + capa Remotion (webm con alfa) + audio (voz, música y efectos) y deja el master a -14 LUFS.
# Uso: bash montar.sh video.mp4 capa.webm mezcla.wav salida.mp4   (capa.webm puede ser "-" si no hay capa)
set -e
V=$1; C=$2; A=$3; OUT=$4
if [ "$C" != "-" ]; then
  ffmpeg -v error -y -i "$V" -c:v libvpx-vp9 -i "$C" -i "$A" -filter_complex "[0:v][1:v]overlay=0:${CAPA_Y:-0}:format=auto:eval=frame,format=yuv420p[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
    -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 21 -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
else
  ffmpeg -v error -y -i "$V" -i "$A" -filter_complex "[1:a]loudnorm=I=-14:TP=-1.5:LRA=9[a]" -map 0:v -map "[a]" \
    -c:v libx264 -preset slow -crf 21 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
fi
echo "listo: $OUT"
