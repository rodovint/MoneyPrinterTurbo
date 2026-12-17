#!/bin/bash
# 17/12: voces Ecuador Pecuador · El Tin Tin (clon de Mui; Andrea de respaldo) + tiempos por palabra
set -e
mkdir -p cinecode/out/tintin
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python scripts/guineo/voz_clon.py lotes/voces/tintin.json 2>&1 | grep -E "^ok|ERROR|toma|whisper" | tail -40
/tmp/cb/bin/python - <<'PY'
import json,shutil,sys
sys.path.insert(0,'scripts/guineo')
import voz_clon
from faster_whisper import WhisperModel
wm=WhisperModel("small",device="cpu",compute_type="int8")
res=[]
for i,e in enumerate(json.load(open('lotes/voces/tintin.json'))[0]['escenas']):
    dst=f'cinecode/out/tintin/mui{i+1}.wav'
    shutil.copy(voz_clon.ruta('lotes/voces/tintin.json',e.get('dicho') or e['texto']),dst)
    segs,_=wm.transcribe(dst,language="es",word_timestamps=True)
    pal=[{"w":w.word.strip(),"s":round(w.start,3),"e":round(w.end,3)} for s in segs for w in s.words]
    print("whisper",i+1,"|"," ".join(p["w"] for p in pal))
    res.append(pal)
json.dump(res,open('cinecode/out/tintin/palabras.json','w'),ensure_ascii=False)
PY
A=( "Archivo de Pecuador, leyendas peculiares que en Ecuador todos juran que pasaron."
"Dicen que si vas caminando distraído, y te topas con un sombrerito en el suelo, ojo con seguir de largo."
"Es el Tin Tin, un duende juguetón al que le encanta hacerte dar vueltas en el mismo lugar, solo para ver tu cara de confusión."
"La tradición dice que, para despistarlo, hay que voltearse algo o cambiar el paso, y reírse antes de que te gane el susto."
"¿Te han contado esta historia en tu familia?"
"Esto fue Ecuador Pecuador." )
for i in "${!A[@]}"; do uv run edge-tts --voice es-EC-AndreaNeural --text "${A[$i]}" --write-media cinecode/out/tintin/andrea$((i+1)).mp3; done
ls -la cinecode/out/tintin
