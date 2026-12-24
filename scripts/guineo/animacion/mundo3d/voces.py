#!/usr/bin/env python3
"""Junta las voces de una historia en UNA pista y calcula los tiempos de cada frase y palabra.
  python3 voces.py <historia> <carpeta>   carpeta con 0.wav, 1.wav... (una por frase; da igual si es clon, Andrea o Mui)
Escribe salida/voz.wav e historias/<historia>.tiempos.json. Para cambiar el clon por la grabación de Mui basta con
reemplazar sus N.wav y volver a correrlo: la animación se reacomoda sola. guion.json: [{"texto","dicho"?,"ritmo"?,"pausa"?,"gana"? (dB, la voz real de Mui va 2-3 por encima),
"palabras"? [[ini,fin],...] segundos dentro de su N.wav, uno por palabra del texto (de Whisper): subtitulos exactos}]"""
import json,re,subprocess,sys,numpy as np
from pathlib import Path
from scipy.io import wavfile
A=Path(__file__).resolve().parent;h,c=sys.argv[1],Path(sys.argv[2]);S=48000;G=json.load(open(c/'guion.json'))
def leer(p,ritmo,gana=0):
    f='highpass=f=70,loudnorm=I=-17:TP=-2:LRA=7'+(f',atempo={ritmo}' if ritmo!=1 else '')+(f',volume={gana}dB,alimiter=limit=.95:level=0' if gana else '')
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(p),'-af',f,'-ac','1','-ar',str(S),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,'f4').copy()
def tramos(v,n=480):
    e=np.array([np.sqrt((v[i:i+n]**2).mean()) for i in range(0,len(v)-n,n)]);return e>e.max()*.035
T=.12;pista=np.zeros(S*180,'f4');fr=[]
for i,g in enumerate(G):
    v=leer(c/f'{i}.wav',g.get('ritmo',1),g.get('gana',0));k=np.flatnonzero(tramos(v));a,b=max(0,k[0]*480-1400),min(len(v),(k[-1]+1)*480+3800);v=v[a:b]
    v[:300]*=np.linspace(0,1,300);v[-1600:]*=np.linspace(1,0,1600)
    T+=g.get('pausa',.32) if i else 0;d=len(v)/S;j=int(T*S);pista[j:j+len(v)]+=v
    # palabras: peso por letras (cifras por su lectura) y las comas y puntos se anclan a los silencios reales
    P=g['texto'].split();D=g.get('dicho',g['texto']).split();L=[]
    q=0;lim=lambda z:re.sub(r'[^\wáéíóúñü]','',z.lower())
    for m,w in enumerate(P): # cada cifra dura lo que tarda en leerse: se toman las palabras de 'dicho' hasta la siguiente palabra comun
        n=1
        if re.search(r'\d',w):
            sig=next((lim(z) for z in P[m+1:] if not re.search(r'\d',z)),None);dig=sum(bool(re.search(r'\d',z)) for z in P[m+1:m+2])
            fin=next((k for k in range(q+1,len(D)) if lim(D[k])==sig),len(D)) if sig else len(D)
            if dig: # dos cifras seguidas: corta en la coma
                fin=next((k+1 for k in range(q,fin) if D[k].endswith(',')),fin)
            n=max(1,fin-q)
        L.append(sum(len(z) for z in D[q:q+n])+1.5);q+=n
    on=tramos(v);sil=[];z=0
    for m,o in enumerate(np.append(on,True)):
        if o:
            if m-z>=11 and z>5:sil.append((z*.01,m*.01))
            z=m+1
    cor=[m for m,w in enumerate(P[:-1]) if re.search(r'[.,:;?!]$',w)];tot=sum(L);ac=np.cumsum(L)
    ini,fin=.03,d-.08;an=[(-1,ini,ini)]
    esp={m:ini+(fin-ini)*ac[m]/tot for m in cor};usa={}
    for y in sorted(sil,key=lambda y:y[0]-y[1]): # la pausa mas larga elige primero su signo mas cercano, sin cruzar el orden
        ce=(y[0]+y[1])/2;op=[m for m in cor if m not in usa and abs(esp[m]-ce)<.8 and all((m<k)==(ce<sum(z)/2) for k,z in usa.items())]
        if op:usa[min(op,key=lambda m:abs(esp[m]-ce))]=y
    an+=[(m,*usa[m]) for m in sorted(usa)]
    an.append((len(P)-1,fin,fin));W=[]
    for (m0,_,t0),(m1,t1,_) in zip(an,an[1:]):
        l=np.array(L[m0+1:m1+1]);e=t0+(t1-t0)*np.concatenate([[0],np.cumsum(l)/l.sum()]);W+=[[round(float(T+x),3),round(float(T+y),3)] for x,y in zip(e,e[1:])]
    if g.get('palabras'):
        o=a/S;u=[max(0,min(d,z/g.get('ritmo',1)-o)) for q in g['palabras'] for z in q];assert len(u)==2*len(P),(i,len(u)//2,len(P));W=[[round(T+u[2*m],3),round(T+u[2*m+1],3)] for m in range(len(P))]
    fr.append(dict(texto=g['texto'],t=round(T,3),d=round(d,3),w=W));print(i,round(T,2),round(d,2),g['texto'][:50],[(P[m],round(t,2)) for m,t,_ in an[1:-1]]);T+=d
F=T+1.7;(A/'salida').mkdir(exist_ok=True);pista=pista[:int((F+.5)*S)];wavfile.write(A/'salida/voz.wav',S,(np.clip(pista/np.abs(pista).max()*.95,-1,1)*32767).astype('int16'))
json.dump(dict(frases=fr,fin=round(F,2)),open(A/f'historias/{h}.tiempos.json','w'),ensure_ascii=False);print('fin',F)
