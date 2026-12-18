#!/bin/bash
# 18/12: corto animado de personajes virales · Jorgito el Guayaco — voz clonada de Mui ec-v5 (9 tomas, 8 frases), tiempos por palabra,
# línea de tiempo (scripts/ecuador-pecuador/jorgito/armar.py) y capa Remotion. Deja todo en cinecode-out/jorgito.
set -e
O=cinecode/out/jorgito; mkdir -p $O
# conserva todo lo que otros chats dejaron en cinecode-out (Tin Tin, voces de reels)
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out && rm -rf cinecode/out/jorgito/* || true
guardar() { rm -rf scripts/guineo/remotion/node_modules scripts/guineo/remotion/bundle; mkdir -p $O/clon; cp lotes/voces/audio/clon/*.wav $O/clon/ 2>/dev/null || true; rm -f cinecode/out/cinecode-log.txt; ls -la $O $O/arma 2>/dev/null || true; }
trap guardar EXIT
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python -u scripts/guineo/voz_clon.py lotes/voces/jorgito.json 2>&1 | grep --line-buffered -E "^ok|ERROR|toma|Frases|Modelo|Traceback|Error"
/tmp/cb/bin/python -u - <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import voz_clon
from faster_whisper import WhisperModel
import numpy as np, soundfile as sf
wm=WhisperModel("small",device="cpu",compute_type="int8")
L='lotes/voces/jorgito.json'
esc=json.load(open(L))[0]['escenas']
grupos=[[0],[1],[2],[3],[4],[5],[6],[7,8]]  # la frase 8 se genera en 2 partes (afirmación + pregunta) y se une con una pausa corta
res=[]
for i,g in enumerate(grupos):
    dst=f'cinecode/out/jorgito/mui{i+1}.wav'
    partes=[]
    for j in g:
        a,sr=sf.read(voz_clon.ruta(L,esc[j].get('dicho') or esc[j]['texto']))
        partes += [a, np.zeros(int(0.25*sr))]
    sf.write(dst,np.concatenate(partes[:-1]),sr)
    segs,_=wm.transcribe(dst,language="es",word_timestamps=True)
    pal=[{"w":w.word.strip(),"s":round(w.start,3),"e":round(w.end,3)} for s in segs for w in s.words]
    print("whisper",i+1,"|"," ".join(p["w"] for p in pal),flush=True)
    res.append(pal)
json.dump(res,open('cinecode/out/jorgito/palabras.json','w'),ensure_ascii=False)
PY
/tmp/cb/bin/python -I scripts/ecuador-pecuador/jorgito/armar.py $PWD/$O $PWD/$O/arma
set +e
( cd scripts/guineo/remotion && npm ci --no-audit --no-fund && npx remotion browser ensure \
  && node render.mjs $GITHUB_WORKSPACE/$O/arma/capa.json /tmp/capa ) \
  && ffmpeg -v error -y -framerate 30 -pattern_type glob -i '/tmp/capa/c-*.png' -c:v libvpx-vp9 -pix_fmt yuva420p \
       -b:v 0 -crf 26 -row-mt 1 -deadline good -cpu-used 4 $O/arma/capa.webm \
  && echo "capa Remotion ok" || echo "AVISO: la capa Remotion falló"
