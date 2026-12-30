#!/bin/bash
# 29/12 noche: voces del reel Contreras (clon + Andrea), con tiempos por palabra.
set -e
L="contreras-bsc"
mkdir -p cinecode/out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf cinecode/out/cinecode cinecode/out/scripts
guardar() { rm -rf scripts/guineo/remotion/node_modules; for i in $L; do mkdir -p cinecode/out/voces-$i/clon; cp /tmp/v/$i/audio/clon/*.wav cinecode/out/voces-$i/clon/ 2>/dev/null || true; done; }
trap guardar EXIT
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
for i in $L; do
  mkdir -p /tmp/v/$i cinecode/out/voces-$i && cp lotes/voces/$i.json /tmp/v/$i/
  uv run python - $i <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import generar
i=sys.argv[1]; d={}
for k,e in enumerate(json.load(open(f'lotes/voces/{i}.json'))[0]['escenas']):
    if e['voz']=='andrea':
        w,dur,m=generar.voz(e.get('dicho',e['texto']),f'cinecode/out/voces-{i}/andrea{k}',generar.VOCES['andrea'])
        d[e.get('dicho',e['texto'])]={'wav':f'andrea{k}.wav','dur':dur,'marcas':m}
json.dump(d,open(f'cinecode/out/voces-{i}/andrea.json','w'),ensure_ascii=False)
PY
  rm -f cinecode/out/voces-$i/*.mp3
done
for i in $L; do
  /tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/$i/$i.json 2>&1 | grep -v Sampling
  guardar
done
i="contreras-bsc"
/tmp/cb/bin/python - $i <<'PY'
import json,sys,os
sys.path.insert(0,'scripts/guineo')
import voz_clon
from faster_whisper import WhisperModel
i=sys.argv[1]; m=WhisperModel('small',compute_type='int8'); d=[]
for e in [x for x in json.load(open(f'lotes/voces/{i}.json'))[0]['escenas'] if x['voz']=='mui']:
    w=voz_clon.ruta(f'/tmp/v/{i}/{i}.json',e.get('dicho',e['texto']))
    s,inf=m.transcribe(w,language='es',word_timestamps=True)
    p=[(x.word.strip(),round(x.start,2),round(x.end,2)) for g in s for x in g.words]
    d.append({'wav':os.path.basename(w),'texto':e['texto'],'dur':round(inf.duration,2),'palabras':p}); print(d[-1],flush=True)
json.dump(d,open(f'cinecode/out/voces-{i}/clon.json','w'),ensure_ascii=False,indent=1)
PY

ls -R cinecode/out | grep -A3 voces- | head -60
