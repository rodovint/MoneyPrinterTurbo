#!/bin/bash
# 25/12: voces del reel Larriera (en espera de confirmación).
set -e
L="larriera-bsc"
mkdir -p cinecode/out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
guardar() { rm -rf scripts/guineo/remotion/node_modules; for i in $L; do mkdir -p cinecode/out/voces-$i/clon; cp /tmp/v/$i/audio/clon/*.wav cinecode/out/voces-$i/clon/ 2>/dev/null || true; done; }
trap guardar EXIT
mkdir -p cinecode/out/fotos-larriera
uv run python - <<'PY' || true
import sys
sys.path.insert(0,'scripts/guineo')
import generar
for n in range(3):
    f=generar.foto_de_categoria('Mauricio Larriera',n); print('commons',n,f)
    if f: print(generar.foto_commons(f,'cinecode/out/fotos-larriera'))
PY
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
ls -R cinecode/out | grep -A3 voces- | head -60
