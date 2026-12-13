#!/bin/bash
# 13/12: fondos de Pixabay para el informe SAD (videos cortos 720p, sin audio)
set -e
mkdir -p cinecode/out/fondos
uv run python - <<'PY'
import os, json, urllib.request, urllib.parse, subprocess
K=os.environ['PIXABAY_API_KEY']
Q={'estadio':'football stadium','luces':'stadium lights night','balon':'soccer ball grass','hinchas':'football fans crowd','dinero':'money dollars','firma':'signing contract','martillo':'judge gavel','ciudad':'city skyline night','verde':'abstract green background','amarillo':'abstract yellow background','vestuario':'locker room','tribuna':'empty stadium seats'}
meta={}
for k,q in Q.items():
    u='https://pixabay.com/api/videos/?'+urllib.parse.urlencode({'key':K,'q':q,'per_page':5,'safesearch':'true'})
    try: hits=json.load(urllib.request.urlopen(u,timeout=30))['hits']
    except Exception as e: print(k,e); continue
    n=0
    for h in hits:
        if n>=2: break
        v=h['videos'].get('medium') or h['videos'].get('small')
        if not v or not v.get('url'): continue
        tmp=f'/tmp/{k}{n}.mp4'; urllib.request.urlretrieve(v['url'],tmp)
        out=f'cinecode/out/fondos/{k}-{n}.mp4'
        subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-t','10','-an','-vf','scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=25','-c:v','libx264','-crf','28','-preset','veryfast',out],check=True)
        meta[f'{k}-{n}']={'autor':h.get('user'),'pagina':h.get('pageURL'),'q':q}; n+=1
    print(k,n)
json.dump(meta,open('cinecode/out/fondos/creditos.json','w'),indent=1)
PY
