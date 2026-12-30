"""Busca y baja fotos y videos libres de Wikimedia Commons (el chat no llega a esa web; la Action sí).
uso: commons.py lotes/commons/<id>.json   formato: [{"id":"cr7","q":"Cristiano Ronaldo Al-Nassr","n":6,"tipo":"foto|video"}]
o {"id":"x","archivo":"Nombre exacto.jpg"}. Sale en la rama commons-out: <id>-NN.ext + creditos.json"""
import json,sys,os,re,time,requests
S=requests.Session();S.headers['User-Agent']='GuineoComunicaciones/1.0 (https://github.com/rodovint/MoneyPrinterTurbo)'
API='https://commons.wikimedia.org/w/api.php';OK=re.compile(r'^(cc[ -]by|cc0|public domain|pd|cc-zero|attribution)',re.I);NO=re.compile(r'\bN[CD]\b')
os.makedirs('commons-out',exist_ok=True);C=[]
def pide(u,**k):  # Commons limita: con 429/503 espera y reintenta
    for t in range(6):
        r=S.get(u,**k)
        if r.status_code not in(429,503): return r
        time.sleep(min(60,int(r.headers.get('Retry-After') or 0) or 8*(t+1)))
    return r
def api(**k): r=pide(API,params=dict(format='json',action='query',prop='imageinfo',iiprop='url|extmetadata|mime|size|mediatype',iiurlwidth=1920,**k),timeout=40);r.raise_for_status();return sorted((r.json().get('query',{}).get('pages') or {}).values(),key=lambda p:p.get('index',0))
for q in json.load(open(sys.argv[1])):
    v=q.get('tipo')=='video'
    try: P=api(titles='File:'+q['archivo']) if q.get('archivo') else api(generator='search',gsrsearch=('filetype:video ' if v else 'filetype:bitmap ')+q['q'],gsrnamespace=6,gsrlimit=30)
    except Exception as e: print('ERROR',q,e);continue
    n=0
    for p in P:
        if n>=q.get('n',5): break
        i=(p.get('imageinfo') or [None])[0]
        if not i: continue
        m={k:re.sub('<[^>]+>','',str(x.get('value',''))).strip() for k,x in i.get('extmetadata',{}).items()};lic=m.get('LicenseShortName','')
        if not OK.match(lic) or NO.search(lic) or (not v and i['width']<500) or (v and i.get('size',0)>60e6): continue
        u=i['url'] if v else i.get('thumburl') or i['url'];ext=u.split('?')[0].rsplit('.',1)[-1].lower();f=f"{q['id']}-{n:02d}.{ext}"
        try: r=pide(u,timeout=120);r.raise_for_status()
        except Exception as e: print('no bajó',p['title'],e);continue
        open('commons-out/'+f,'wb').write(r.content);n+=1;C.append(dict(f=f,titulo=p['title'],autor=m.get('Artist','')[:90],licencia=lic,fecha=m.get('DateTimeOriginal','')[:30],desc=m.get('ImageDescription','')[:220],pagina=i['descriptionurl']));print(f,p['title'],lic);time.sleep(1.5)
    print(q['id'],n)
json.dump(C,open('commons-out/creditos.json','w'),ensure_ascii=False,indent=1)
