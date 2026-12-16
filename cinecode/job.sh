#!/bin/bash
# 16/12: voces del reel Riquelme-Enner (clon de Mui + Andrea con tiempos de palabra). La captura de terceros se arma en la sesion de Claude.
set -e
L=lotes/voces/riquelme-enner.json
mkdir -p cinecode/out/voces
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python scripts/guineo/voz_clon.py $L 2>&1 | grep -v Sampling
cp -r lotes/voces/audio/clon cinecode/out/voces/clon
uv run python - <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import generar
d={}
for i,e in enumerate(json.load(open('lotes/voces/riquelme-enner.json'))[0]['escenas']):
    if e['voz']=='andrea':
        w,dur,m=generar.voz(e.get('dicho',e['texto']),f'cinecode/out/voces/andrea{i}',generar.VOCES['andrea'])
        d[e.get('dicho',e['texto'])]={'wav':f'andrea{i}.wav','dur':dur,'marcas':m}
json.dump(d,open('cinecode/out/voces/andrea.json','w'),ensure_ascii=False)
PY
ls -R cinecode/out/voces
