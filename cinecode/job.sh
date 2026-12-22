#!/bin/bash
# 22/12: fotos de Commons para la portada del Top 5 del mercado (Adé o Intriago) y de respaldo Mena/Célico/Galíndez.
set -e
O=cinecode/out/fotos-2212; mkdir -p $O
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf $O/*
uv run python - <<'PY'
import json,sys,os,urllib.parse
sys.path.insert(0,'scripts/guineo')
import generar
O='cinecode/out/fotos-2212'
fotos=[]
for q in ['Ricardo Adé','Ricardo Ade LDU','Jefferson Intriago','Ángel Mena Emelec','Jorge Célico','Hernán Galíndez']:
    url="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"action":"query","format":"json","list":"search","srsearch":q,"srnamespace":6,"srlimit":12})
    try:
        with generar.abrir(url,30) as r: tit=[m["title"][5:] for m in json.load(r)["query"]["search"]]
    except Exception as e: print("busqueda",q,e); tit=[]
    print(q,tit,flush=True)
    for t in tit[:6]:
        if not t.lower().endswith(('.jpg','.jpeg','.png')): continue
        ruta,cred=generar.foto_commons(t,O)
        if ruta: fotos.append({"q":q,"titulo":t,"archivo":os.path.basename(ruta),"credito":cred})
json.dump(fotos,open(f'{O}/fotos.json','w'),ensure_ascii=False,indent=1)
PY
rm -rf scripts/guineo/remotion/node_modules
ls $O | head -60
