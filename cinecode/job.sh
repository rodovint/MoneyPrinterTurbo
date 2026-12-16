#!/bin/bash
# 16/12: revisar fotos de Commons (licencia y cara correcta) para los reels Pacho / Deyverson / Emelec.
set -e
mkdir -p cinecode/out/fotos
uv run python - <<'PY'
import sys,json,urllib.parse,shutil,re
sys.path.insert(0,'scripts/guineo')
import generar as g
def api(**k):
    with g.abrir("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode({"format":"json",**k}),30) as r: return json.load(r)
tit=["Deyverson-Palmeiras-Mundial-2021.jpg","Deyverson-2022.png","Deyverson-palmeiras-out2018.png","Alfredo Arias 2017.jpg","EMELEC GANA SU ESTRELLA NÚMERO 14 (38237079025).jpg","FC Salzburg gegen Paris Saint-Germain UEFA Champions League 50.jpg","Paris Saint-Germain - Manchester City FC, 22 January 2025 (952) (Willian Pacho).jpg"]
for c in ["Willian Pacho","Deyverson","Alfredo Arias","Ayrton Preciado"]:
    m=[x["title"][5:] for x in api(action="query",list="categorymembers",cmtitle="Category:"+c,cmtype="file",cmlimit=40)["query"]["categorymembers"]]
    print("CATEGORIA",c,m); tit+=m[:16]
for q in ["Ayrton Preciado","Preciado Emelec 2017","Deyverson","Emelec estrella 14","Alfredo Arias Emelec"]:
    m=[x["title"][5:] for x in api(action="query",list="search",srsearch=q,srnamespace=6,srlimit=12).get("query",{}).get("search",[])]
    print("BUSCA",q,m); tit+=m[:8]
for n,t in enumerate(dict.fromkeys(t for t in tit if t.lower().endswith((".jpg",".jpeg",".png")))):
    try:
        p=next(iter(api(action="query",prop="imageinfo",titles="File:"+t,iiprop="url|extmetadata|size",iiurlwidth=500)["query"]["pages"].values()))["imageinfo"][0]
        m=p["extmetadata"]; d=re.sub("<[^>]+>","",m.get("ImageDescription",{}).get("value",""))[:140]
        print(n,"|",t,"|",m.get("LicenseShortName",{}).get("value"),"|",p["width"],p["height"],"|",d.replace("\n"," "))
        import time; time.sleep(1)
        with g.abrir(p.get("thumburl") or p["url"],60) as r, open(f"cinecode/out/fotos/{n:02d}.jpg","wb") as f: shutil.copyfileobj(r,f)
    except Exception as e: print(n,t,"ERROR",e)
PY
