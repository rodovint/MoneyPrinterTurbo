#!/bin/bash
# 16/12: voces Guineo Animación · final 1930 con 2 pelotas (clon de Mui + Andrea)
set -e
mkdir -p cinecode/out/voces3
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python scripts/guineo/voz_clon.py lotes/voces/final-1930.json 2>&1 | grep -E "^ok|ERROR|toma" | tail -20
/tmp/cb/bin/python - <<'PY'
import json,shutil,sys
sys.path.insert(0,'scripts/guineo')
import voz_clon
for i,e in enumerate(json.load(open('lotes/voces/final-1930.json'))[0]['escenas']):
    shutil.copy(voz_clon.ruta('lotes/voces/final-1930.json',e.get('dicho') or e['texto']),f'cinecode/out/voces3/mui{i+1}.wav')
PY
A=( "Montevideo, treinta de julio de mil novecientos treinta: Uruguay y Argentina llegan a la final sin balón oficial."
"Cada capitán exige el suyo, y el árbitro belga Yan Lángenus lanza una moneda."
"La salida es insólita: primer tiempo con la pelota argentina, segundo con la uruguaya."
"Con su balón, la Albiceleste se va al descanso ganando dos a uno."
"Con la pelota charrúa, Uruguay despierta y mete tres goles en el complemento."
"El último lo firma Héctor Castro, El Manco, que jugaba con una sola mano."
"La Celeste gana cuatro a dos y se corona como el primer campeón del mundo." )
for i in "${!A[@]}"; do uv run edge-tts --voice es-EC-AndreaNeural --rate=+10% --text "${A[$i]}" --write-media cinecode/out/voces3/andrea$((i+1)).mp3; done
ls -la cinecode/out/voces3
