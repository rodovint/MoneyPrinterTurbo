#!/bin/bash
# Voces de UN reel: Andrea (andrea.json + wav) y clon de Mui (clon/*.wav + clon.json con tiempos por palabra). Salida: /tmp/res
set -e
i="$1"; mkdir -p /tmp/res/clon /tmp/v/$i; cp lotes/voces/$i.json /tmp/v/$i/
uv run python - "$i" <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import generar
i=sys.argv[1]; d={}
for k,e in enumerate(json.load(open(f'lotes/voces/{i}.json'))[0]['escenas']):
    if e['voz']=='andrea':
        t=e.get('dicho',e['texto']); w,dur,m=generar.voz(t,f'/tmp/res/andrea{k}',generar.VOCES['andrea'])
        d[t]={'wav':f'andrea{k}.wav','dur':dur,'marcas':m}
json.dump(d,open('/tmp/res/andrea.json','w'),ensure_ascii=False)
PY
rm -f /tmp/res/*.mp3
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/$i/$i.json 2>&1 | grep -v Sampling
cp /tmp/v/$i/audio/clon/*.wav /tmp/res/clon/
/tmp/cb/bin/python - "$i" <<'PY'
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
json.dump(d,open('/tmp/res/clon.json','w'),ensure_ascii=False,indent=1)
PY
