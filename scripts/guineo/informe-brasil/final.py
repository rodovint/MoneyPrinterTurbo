import json,wave,subprocess,numpy as np,scipy.signal as ss,random
import subs; from render import SH,FPS,V; from motor import SFXK,F
SR=48000;END=SH[-1][1]/FPS;N=int(SR*END);B='/home/claude/br/';rng=np.random.default_rng(1)
def thud():
    t=np.arange(int(SR*.35))/SR;return (np.sin(2*np.pi*(90-40*t)*t)*np.exp(-t*14)+rng.standard_normal(len(t))*np.exp(-t*60)*.3)*.9
def whoosh():
    n=int(SR*.4);q=np.convolve(rng.standard_normal(n),np.ones(25)/25,'same');return q*np.sin(np.linspace(0,np.pi,n))**2*1.6
def hit():
    t=np.arange(int(SR*.25))/SR;return (np.sin(2*np.pi*160*t)*np.exp(-t*25)+rng.standard_normal(len(t))*np.exp(-t*90)*.4)*.8
def tick():
    t=np.arange(int(SR*.12))/SR;return np.sin(2*np.pi*(520-900*t)*t)*np.exp(-t*45)*.7
G=dict(thud=thud(),whoosh=whoosh(),hit=hit(),tick=tick());fx=np.zeros(N+SR)
def add(t,k,g=1):
    a=G[k];i=max(0,int(t*SR));fx[i:i+len(a)]+=a*g
for a,b,(k,p) in SH:
    t=a/FPS;d=(b-a)/FPS
    for x,q in SFXK.get(k,[]): add(t+x,q)
    if k=='racha' and p.get('n',8)>p.get('de',0):
        n=p.get('n',8)-p.get('de',0);g=p.get('gap',min(.22,(d*.62)/max(1,n)))
        for j in range(n): add(t+j*g+.17,'thud',.8)
    if k=='grid':
        n=len(p['ks']);g=min(.16,d*.55/n)
        for j in range(n): add(t+j*g+.17,'thud',.55 if n>6 else .8)
    if k=='barras':
        for j in range(p.get('new',1)): add(t+.05+.18*j,'tick',1.2)
    if k=='num':
        for j in range(7): add(t+j*min(.8,d*.45)/7,'tick',.6)
    if k=='ap':
        for j in range(8): add(t+.1*j+.1,'tick',1.3)
        for x in (.35,1.55,1.87): add(t+x,'thud',1.5)
# hinchada en los goles
r=subprocess.run(['ffmpeg','-v','error','-i','../audio/hinchada.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout;h=np.frombuffer(r,np.float32)
cr=np.zeros(N+SR*8)
for a,b,(k,p) in SH:
    if p and any(q in (p.get('h') or '') for q in ('¡ESTRADA!','¡GOOOL!','¡GOLAZO!','¡GOL','¡GOLEADA!','CEVALLOS, ETERNO','LIGA CAMPEÓN','BRASIL TEMBLÓ','LIGA VS. BOTAFOGO','GOL AL REY')) or k=='ap':
        L=int(SR*(5.4 if k=='ap' else 3.2));q=h[:L].copy();e=np.ones(len(q));f=int(SR*.25);e[:f]=np.linspace(0,1,f);f2=int(SR*1.4);e[-f2:]*=np.linspace(1,0,f2);i=int(a/FPS*SR);cr[i:i+len(q)]=np.maximum(np.abs(cr[i:i+len(q)]),0)*0+q*e
g={};exec(open('../informe-sad/musica_synth.py').read().split("for s in ['investigacion'")[0],g)
m=ss.resample_poly(g['build']('noticiero',int(END)+3),160,147)[:N];mus=np.zeros(N);mus[:len(m)]=m
W=subs.W;v=np.zeros(N,bool)
for w in W: v[int(w[2]*SR):int(w[3]*SR)]=True
lv=np.full(N,.14);ix=np.flatnonzero(np.diff(np.r_[0,(~v).astype(int),0]))
for a,b in zip(ix[::2],ix[1::2]):
    if (b-a)/SR>.8: lv[a+int(.12*SR):max(a+int(.12*SR),b-int(.12*SR))]=.40
ap=V['marks']['ap'];lv[int(ap[0]*SR):int(ap[1]*SR)]=.60;lv[-int(5.0*SR):]=.50;k=int(.25*SR);lv=np.convolve(lv,np.ones(k)/k,'same')
fo=int(1.2*SR);lv[-fo:]*=np.linspace(1,0,fo)
mix=np.clip(fx[:N]*.30+mus*lv*.55+cr[:N]*.16*np.where(v,.55,1),-1,1)
w=wave.open(B+'fondo.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
open(B+'seg/list.txt','w').write(''.join(f"file '{i:03d}.mp4'\n" for i in range(len(SH))))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',B+'seg/list.txt','-c','copy',B+'video.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',B+'video.mp4','-i',B+'voz-final.wav','-i',B+'fondo.wav','-filter_complex',f"[0:v]subtitles={B}subs.ass:fontsdir={F}[v];[1:a][2:a]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]",'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','192k','-movflags','+faststart','-t',f'{END:.2f}',B+'informe-brasil.mp4'],check=True)
print('listo',END)
