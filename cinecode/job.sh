#!/bin/bash
# 21/12: 2 frases nuevas de Andrea para la efeméride "La final del siglo" (la magnitud: primera final entre ambos y el operativo).
set -e
O=cinecode/out/voces-final-siglo-2; mkdir -p $O
git fetch -q --depth 1 origin cinecode-out && git archive FETCH_HEAD | tar x -C cinecode/out || true
rm -rf $O/*
uv run python - <<'PY'
import json,sys
sys.path.insert(0,'scripts/guineo')
import generar
O='cinecode/out/voces-final-siglo-2'
fr=["Era la primera vez que Emelec y Barcelona se jugaban el título en una final.",
    "Las entradas se agotaron, y la Policía pidió dos mil quinientos agentes para la vuelta."]
d={}
for k,t in enumerate(fr):
    w,dur,m=generar.voz(t,f'{O}/extra{k}',generar.VOCES['andrea'])
    d[t]={'wav':f'extra{k}.wav','dur':dur,'marcas':m}
json.dump(d,open(f'{O}/andrea.json','w'),ensure_ascii=False)
PY
rm -f $O/*.mp3; rm -rf scripts/guineo/remotion/node_modules
ls $O
