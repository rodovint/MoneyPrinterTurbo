#!/bin/bash
# Monta el corto 3D: video de Blender (720x1280, 24 fps) escalado a 1080x1920 con color de cine (viñeta y grano suave),
# capa de textos (node textos3d.js), capa Remotion (subtítulos, SÍ/NO, botón) y audio a -14 LUFS. Salida 30 fps.
# Uso: bash montar3d.sh video3d.mp4 tiempos.json capa.webm mezcla.wav salida.mp4
set -e
V=$1; TJ=$2; C=$3; A=$4; OUT=$5; D=$(dirname "$0"); TMP=$(mktemp -d)
node "$D/textos3d.js" "$TJ" | ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - \
  -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 24 -row-mt 1 -deadline good -cpu-used 4 "$TMP/textos.webm"
ffmpeg -v error -y -i "$V" -c:v libvpx-vp9 -i "$TMP/textos.webm" -c:v libvpx-vp9 -i "$C" -i "$A" -filter_complex \
  "[0:v]fps=30,scale=1080:1920:flags=lanczos,eq=contrast=1.05:saturation=1.08,vignette=PI/5,noise=alls=4:allf=t,format=yuv420p[b];\
[b][1:v]overlay=0:0:format=auto[t];[t][2:v]overlay=0:0:format=auto,format=yuv420p[v];[3:a]loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 20 -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
rm -rf "$TMP"; echo "listo: $OUT"
