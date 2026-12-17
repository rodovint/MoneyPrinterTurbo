#!/bin/bash
# 17/12: voces del reel "Verduga y el meme del ciclo" (clon de Mui + Andrea). El clip de terceros se arma en la sesion de Claude.
set -e
L=lotes/voces/verduga-meme.json
mkdir -p cinecode/out/voces
# conserva lo que otros chats dejaron en cinecode-out (Tin Tin)
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD tintin | tar x -C cinecode/out || true
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
rm -rf /tmp/v && mkdir -p /tmp/v && cp $L /tmp/v/
/tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/verduga-meme.json 2>&1 | grep -v Sampling
cp -r /tmp/v/audio/clon cinecode/out/voces/clon
uv run python - <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import generar
d={}
for i,e in enumerate(json.load(open('lotes/voces/verduga-meme.json'))[0]['escenas']):
    if e['voz']=='andrea':
        w,dur,m=generar.voz(e.get('dicho',e['texto']),f'cinecode/out/voces/andrea{i}',generar.VOCES['andrea'])
        d[e.get('dicho',e['texto'])]={'wav':f'andrea{i}.wav','dur':dur,'marcas':m}
json.dump(d,open('cinecode/out/voces/andrea.json','w'),ensure_ascii=False)
PY
ls -R cinecode/out/voces
