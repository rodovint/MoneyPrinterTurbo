#!/bin/bash
# 21/12: fotos de Commons de la noche de la final del siglo (serie "Emelec Campeon" de ANDES) para la portada del reel.
set -e
O=cinecode/out/fotos-final-siglo; mkdir -p $O
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf $O/*
uv run python - <<'PY'
import json,sys,os,urllib.parse
sys.path.insert(0,'scripts/guineo')
import generar
O='cinecode/out/fotos-final-siglo'
tit=[]
for q in ['"Emelec Campeon"','Emelec campeón 2014','Emelec Barcelona final 2014 ANDES']:
    url="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"action":"query","format":"json","list":"search","srsearch":q,"srnamespace":6,"srlimit":40})
    try:
        with generar.abrir(url,30) as r: tit+=[m["title"][5:] for m in json.load(r)["query"]["search"]]
    except Exception as e: print("busqueda",q,e)
vistos=[];fotos=[]
for t in tit:
    if t in vistos or not t.lower().endswith(('.jpg','.jpeg','.png')): continue
    vistos.append(t)
print(len(vistos),vistos[:40],flush=True)
for t in vistos[:24]:
    ruta,cred=generar.foto_commons(t,O)
    if ruta: fotos.append({"titulo":t,"archivo":os.path.basename(ruta),"credito":cred})
json.dump(fotos,open(f'{O}/fotos.json','w'),ensure_ascii=False,indent=1)
PY
rm -rf scripts/guineo/remotion/node_modules
ls $O | head -40
