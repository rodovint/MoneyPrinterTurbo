#!/bin/bash
# 21/12: efeméride "La final del siglo" (Emelec 3-0 Barcelona, 2014): voces (clon + Andrea) y fotos de Commons de Quinteros, Rubén Israel, Miler Bolaños y Ángel Mena. Los clips de terceros se montan en la sesión de Claude.
set -e
I=final-siglo
O=cinecode/out/voces-$I; mkdir -p $O/fotos
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf $O/*.wav $O/clon; mkdir -p $O/fotos
guardar() { rm -rf scripts/guineo/remotion/node_modules; mkdir -p $O/clon; cp /tmp/v/audio/clon/*.wav $O/clon/ 2>/dev/null || true; }
trap guardar EXIT
uv run python - <<'PY'
import json,sys,os
sys.path.insert(0,'scripts/guineo')
import generar
O='cinecode/out/voces-final-siglo'
d={}
for k,e in enumerate(json.load(open('lotes/voces/final-siglo.json'))[0]['escenas']):
    if e['voz']=='andrea':
        w,dur,m=generar.voz(e.get('dicho',e['texto']),f'{O}/andrea{k}',generar.VOCES['andrea'])
        d[e.get('dicho',e['texto'])]={'wav':f'andrea{k}.wav','dur':dur,'marcas':m}
json.dump(d,open(f'{O}/andrea.json','w'),ensure_ascii=False)
import urllib.parse
fotos=[]
for cat in ["Gustavo Quinteros","Rubén Israel","Miller Bolaños","Ángel Mena","Estadio George Capwell"]:
    url="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"action":"query","format":"json","list":"categorymembers","cmtitle":"Category:"+cat,"cmtype":"file","cmlimit":50})
    try:
        with generar.abrir(url,30) as r: tit=[m["title"][5:] for m in json.load(r)["query"]["categorymembers"] if m["title"].lower().endswith((".jpg",".jpeg",".png"))]
    except Exception as e: print("cat",cat,e); tit=[]
    print("categoria",cat,len(tit),tit[:6],flush=True)
    for t in tit[:4]:
        ruta,cred=generar.foto_commons(t,f'{O}/fotos')
        if ruta: fotos.append({"cat":cat,"titulo":t,"archivo":os.path.basename(ruta),"credito":cred})
json.dump(fotos,open(f'{O}/fotos/fotos.json','w'),ensure_ascii=False,indent=1)
PY
rm -f $O/*.mp3
uv venv -q --python 3.11 /tmp/cb
uv pip install -q --python /tmp/cb/bin/python chatterbox-tts "setuptools<81" faster-whisper
mkdir -p /tmp/v && cp lotes/voces/$I.json /tmp/v/
/tmp/cb/bin/python scripts/guineo/voz_clon.py /tmp/v/$I.json 2>&1 | grep -v Sampling
ls -R $O | head -60
