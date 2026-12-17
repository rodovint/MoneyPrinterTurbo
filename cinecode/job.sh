#!/bin/bash
# 17/12: Ecuador Pecuador · El Tin Tin — voz clonada de Mui (6 frases), tiempos por palabra, línea de tiempo y capa Remotion.
# 4ª corrida: la voz ya está guardada en lotes/voces/audio/clon (no se regenera); se rehace la capa Remotion con subtítulos que no tapan al duende y SÍ/NO más arriba.
set -e
O=cinecode/out/tintin; mkdir -p $O
guardar() { rm -rf scripts/guineo/remotion/node_modules scripts/guineo/remotion/bundle; mkdir -p $O/clon; cp lotes/voces/audio/clon/*.wav $O/clon/ 2>/dev/null || true; ls -la $O $O/arma 2>/dev/null || true; }
trap guardar EXIT
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python -u scripts/guineo/voz_clon.py lotes/voces/tintin.json 2>&1 | grep --line-buffered -E "^ok|ERROR|toma|Frases|Modelo|Traceback|Error"
/tmp/cb/bin/python -u - <<'PY'
import json,shutil,sys
sys.path.insert(0,'scripts/guineo')
import voz_clon
from faster_whisper import WhisperModel
wm=WhisperModel("small",device="cpu",compute_type="int8")
res=[]
esc=json.load(open('lotes/voces/tintin.json'))[0]['escenas']
grupos=[[0],[1],[2],[3,4],[5],[6]]  # la frase 4 se grabó en 2 partes y se une con una pausa corta
import numpy as np, soundfile as sf
for i,g in enumerate(grupos):
    dst=f'cinecode/out/tintin/mui{i+1}.wav'
    partes=[]
    for j in g:
        a,sr=sf.read(voz_clon.ruta('lotes/voces/tintin.json',esc[j].get('dicho') or esc[j]['texto']))
        partes += [a, np.zeros(int(0.22*sr))]
    sf.write(dst,np.concatenate(partes[:-1]),sr)
    segs,_=wm.transcribe(dst,language="es",word_timestamps=True)
    pal=[{"w":w.word.strip(),"s":round(w.start,3),"e":round(w.end,3)} for s in segs for w in s.words]
    print("whisper",i+1,"|"," ".join(p["w"] for p in pal),flush=True)
    res.append(pal)
json.dump(res,open('cinecode/out/tintin/palabras.json','w'),ensure_ascii=False)
PY
# línea de tiempo (planos, voz con la cadena de redes y capa.json)
/tmp/cb/bin/python -I scripts/ecuador-pecuador/tintin/armar.py $PWD/$O $PWD/$O/arma
# capa Remotion (subtítulos karaoke, opciones SÍ/NO y botón); si falla, la voz igual queda guardada
set +e
( cd scripts/guineo/remotion && npm ci --no-audit --no-fund && npx remotion browser ensure \
  && node render.mjs $GITHUB_WORKSPACE/$O/arma/capa.json /tmp/capa ) \
  && ffmpeg -v error -y -framerate 30 -pattern_type glob -i '/tmp/capa/c-*.png' -c:v libvpx-vp9 -pix_fmt yuva420p \
       -b:v 0 -crf 26 -row-mt 1 -deadline good -cpu-used 4 $O/arma/capa.webm \
  && echo "capa Remotion ok" || echo "AVISO: la capa Remotion falló"
