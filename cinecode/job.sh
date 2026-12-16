#!/bin/bash
# 16/12: voces de Guineo Animación "Al toque" · elección del Ídolo (clon de Mui + Andrea)
set -e
mkdir -p cinecode/out/voces2
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
/tmp/cb/bin/python scripts/guineo/voz_clon.py lotes/voces/eleccion-idolo.json 2>&1 | grep -E "^ok|ERROR|toma" | tail -20
/tmp/cb/bin/python - <<'PY'
import json,shutil,sys
sys.path.insert(0,'scripts/guineo')
import voz_clon
for i,e in enumerate(json.load(open('lotes/voces/eleccion-idolo.json'))[0]['escenas']):
    shutil.copy(voz_clon.ruta('lotes/voces/eleccion-idolo.json',e.get('dicho') or e['texto']),f'cinecode/out/voces2/mui{i+1}.wav')
PY
A=( "Es el sábado veintiséis de diciembre, desde las ocho y treinta, en la explanada del Monumental."
"Para instalar la asamblea, tienen que llegar dos mil diecinueve: la mitad más uno."
"Si no se completa, esperan treinta minutos y pasan a la segunda convocatoria."
"El que gane manda hasta el dos mil treinta, y hereda un pasivo de más de cincuenta y tres millones."
"Rafael Verduga ya inscribió su lista, y su bandera es la sociedad anónima."
"Luis Noboa también anunció que quería postularse." )
for i in "${!A[@]}"; do uv run edge-tts --voice es-EC-AndreaNeural --rate=+10% --text "${A[$i]}" --write-media cinecode/out/voces2/andrea$((i+1)).mp3; done
ls -la cinecode/out/voces2
