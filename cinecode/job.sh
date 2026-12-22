#!/bin/bash
# 22/12: voz clonada ec-v6 (Mui: "sigue muy robótica"). L = voces a clonar (solo frases "mui"; Andrea ya está hecha).
set -e
L="celico-atletico mexico-100 top5-mercado"
mkdir -p cinecode/out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
guardar() { rm -rf scripts/guineo/remotion/node_modules; for i in $L; do mkdir -p cinecode/out/voces6-$i/clon; cp /tmp/v/$i/audio/clon/*.wav cinecode/out/voces6-$i/clon/ 2>/dev/null || true; done; }
trap guardar EXIT
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
for i in $L; do
  mkdir -p /tmp/v/$i && cp lotes/voces/$i.json /tmp/v/$i/
  /tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/$i/$i.json 2>&1 | grep -v Sampling
  guardar
done
ls -R cinecode/out | grep -A3 voces6- | head -60
