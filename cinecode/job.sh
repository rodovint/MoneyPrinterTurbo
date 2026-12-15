#!/bin/bash
# 15/12: voces del reel Benedetto en Clank! (clon de Mui + Andrea). El clip de terceros se arma en la sesion de Claude.
set -e
mkdir -p cinecode/out/voces
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python scripts/guineo/voz_clon.py lotes/voces/bene-clank.json 2>&1 | grep -v Sampling
/tmp/cb/bin/python - <<'PY'
import json,shutil,sys
sys.path.insert(0,'scripts/guineo')
import voz_clon
for i,e in enumerate(json.load(open('lotes/voces/bene-clank.json'))[0]['escenas']):
    shutil.copy(voz_clon.ruta('lotes/voces/bene-clank.json',e['texto']),f'cinecode/out/voces/mui{i+1}.wav')
PY
uv run edge-tts --voice es-EC-AndreaNeural --rate=+10% --text "Benedetto llegó a Barcelona en enero de 2026 y se fue con 10 goles en 39 partidos." --write-media cinecode/out/voces/andrea1.mp3
uv run edge-tts --voice es-EC-AndreaNeural --rate=+10% --text "En noviembre denunció que gente de afuera armaba el equipo, y Trobbiani respondió que el único que lo arma es él." --write-media cinecode/out/voces/andrea2.mp3
ls -la cinecode/out/voces
