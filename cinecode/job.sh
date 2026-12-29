#!/bin/bash
# 29/12 noche (2, frase de inicio): voz de Mui (clon) del especial "Lo viral de Machala 2026", con tiempos por palabra.
set -e
i="machala-2026-b"
mkdir -p cinecode/out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf cinecode/out/cinecode cinecode/out/scripts
guardar() { mkdir -p cinecode/out/voces-$i/clon; cp /tmp/v/$i/audio/clon/*.wav cinecode/out/voces-$i/clon/ 2>/dev/null || true; }
trap guardar EXIT
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
mkdir -p /tmp/v/$i && cp lotes/voces/$i.json /tmp/v/$i/
/tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/$i/$i.json 2>&1 | grep -v Sampling
guardar
/tmp/cb/bin/python - $i <<'PY'
import json,sys,os
sys.path.insert(0,'scripts/guineo')
import voz_clon
from faster_whisper import WhisperModel
i=sys.argv[1]; m=WhisperModel('small',compute_type='int8'); d=[]
for e in json.load(open(f'lotes/voces/{i}.json'))[0]['escenas']:
    w=voz_clon.ruta(f'/tmp/v/{i}/{i}.json',e.get('dicho',e['texto']))
    s,inf=m.transcribe(w,language='es',word_timestamps=True)
    p=[(x.word.strip(),round(x.start,2),round(x.end,2)) for g in s for x in g.words]
    d.append({'wav':os.path.basename(w),'texto':e['texto'],'dur':round(inf.duration,2),'palabras':p}); print(d[-1],flush=True)
json.dump(d,open(f'cinecode/out/voces-{i}/clon.json','w'),ensure_ascii=False,indent=1)
PY
