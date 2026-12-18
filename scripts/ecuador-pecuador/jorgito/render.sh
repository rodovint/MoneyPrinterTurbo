#!/bin/bash
# Renderiza el video (sin audio) en 4 tramos en paralelo y los une.
# Uso: bash render.sh tiempos.json salida.mp4
set -e
TJ=$1; OUT=$2; D=$(dirname "$0"); TMP=$(mktemp -d)
TOT=$(python3 -c "import json;print(json.load(open('$TJ'))['total'])")
N=4
for i in $(seq 0 $((N-1))); do
  A=$(python3 -c "print(round($TOT*$i/$N*30)/30)"); B=$(python3 -c "print(round($TOT*($i+1)/$N*30)/30)")
  ( node "$D/anim.js" "$TJ" "$A" "$B" | ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s 1080x1920 -r 30 -i - \
      -c:v libx264 -preset medium -crf 15 -pix_fmt yuv420p "$TMP/p$i.mp4" ) &
done
wait
for i in $(seq 0 $((N-1))); do echo "file '$TMP/p$i.mp4'"; done > "$TMP/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/l.txt" -c copy "$OUT"
rm -rf "$TMP"
echo "video listo: $OUT"
