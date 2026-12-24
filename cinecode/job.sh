#!/bin/bash
# 24/12: transcribe la grabación de Mui para la tregua de 1914 (palabras y tiempos).
set -e
mkdir -p cinecode/out
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
uv venv -q --python 3.11 /tmp/w && uv pip install -q --python /tmp/w/bin/python faster-whisper
/tmp/w/bin/python - <<'PY'
import json
from faster_whisper import WhisperModel
m=WhisperModel('medium',device='cpu',compute_type='int8')
s,_=m.transcribe('lotes/audio/tregua-1914-mui.m4a',language='es',word_timestamps=True,vad_filter=False,beam_size=5)
d=[]
for x in s:
    print(round(x.start,2),round(x.end,2),x.text,flush=True);d+=[[w.word.strip(),round(w.start,2),round(w.end,2),round(w.probability,2)] for w in x.words]
json.dump(d,open('cinecode/out/tregua-1914-mui.json','w'),ensure_ascii=False)
PY
