#!/bin/bash
# 21/12: voces del reel "El primer pedido de Alfredo Arias en Emelec" (clon de Mui + Andrea). El clip de terceros se arma en la sesion de Claude.
set -e
L=lotes/voces/arias-emelec.json
mkdir -p cinecode/out/voces-arias
# conserva lo que otros chats dejaron en cinecode-out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out && rm -rf cinecode/out/voces-arias/* || true
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
rm -rf /tmp/v && mkdir -p /tmp/v && cp $L /tmp/v/
/tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/arias-emelec.json 2>&1 | grep -v Sampling
cp -r /tmp/v/audio/clon cinecode/out/voces-arias/clon
uv run python - <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import generar
d={}
for i,e in enumerate(json.load(open('lotes/voces/arias-emelec.json'))[0]['escenas']):
    if e['voz']=='andrea':
        w,dur,m=generar.voz(e.get('dicho',e['texto']),f'cinecode/out/voces-arias/andrea{i}',generar.VOCES['andrea'])
        d[e.get('dicho',e['texto'])]={'wav':f'andrea{i}.wav','dur':dur,'marcas':m}
json.dump(d,open('cinecode/out/voces-arias/andrea.json','w'),ensure_ascii=False)
PY
rm -f cinecode/out/voces-arias/*.mp3
ls -R cinecode/out/voces-arias
