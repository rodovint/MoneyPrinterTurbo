"""Efectos, hinchada y música para los cortos (mismos sonidos que final.py)."""
import numpy as np,scipy.signal as ss,subprocess
SR=48000;rng=np.random.default_rng(1);T=lambda d:np.arange(int(SR*d))/SR
def G():
    t=T(.35);th=(np.sin(2*np.pi*(90-40*t)*t)*np.exp(-t*14)+rng.standard_normal(len(t))*np.exp(-t*60)*.3)*.9
    n=int(SR*.4);wh=np.convolve(rng.standard_normal(n),np.ones(25)/25,'same')*np.sin(np.linspace(0,np.pi,n))**2*1.6
    t=T(.25);hi=(np.sin(2*np.pi*160*t)*np.exp(-t*25)+rng.standard_normal(len(t))*np.exp(-t*90)*.4)*.8
    t=T(.12);ti=np.sin(2*np.pi*(520-900*t)*t)*np.exp(-t*45)*.7
    return dict(thud=th,whoosh=wh,hit=hi,tick=ti)
FX=dict(w=[(0,'whoosh'),(.05,'hit')],f=[(.05,'hit')],m=[(0,'whoosh'),(.24,'thud')],c=[(.05,'thud'),(.14,'thud')],n=[(j*.08,'tick') for j in range(7)]+[(.6,'hit')],q=[(.05,'thud')]+[(.4+j*.08,'tick') for j in range(9)],l=[(.05,'thud'),(.14,'hit')])
def mezcla(S,pal,fin,N,mus,v):
    g=G();fx=np.zeros(N+SR);cr=np.zeros(N+8*SR);h=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../audio/hinchada.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    def add(t,k,a=1): i=max(0,int(t*SR));q=g[k][:max(0,len(fx)-i)];fx[i:i+len(q)]+=q*a
    for a,b,(k,p) in S:
        t=a/25;d=(b-a)/25
        if k=='r': [add(t+j*min(.13,d*.55/max(1,8-p.get('de',0)))+.14,'thud',.7) for j in range(8-p.get('de',0))];add(t+.05,'hit')
        for x,q in FX.get(k,[]): add(t+x,q)
        if '¡GOL' in p.get('h','') or p.get('ya') or p.get('h') in('FUERA CORINTHIANS','LE GANÓ AL PSG','LOS PENALES'):
            L=int(SR*3);q=h[:L].copy();q[-int(1.3*SR):]*=np.linspace(1,0,int(1.3*SR));i=int(t*SR);cr[i:i+L]+=q
    ns={};exec(open('../informe-sad/musica_synth.py').read().split("for s in ['investigacion'")[0],ns);m=ss.resample_poly(ns['build'](mus,int(N/SR)+3),160,147)[:N];M=np.zeros(N);M[:len(m)]=m
    on=np.zeros(N,bool)
    for w in pal: on[int(w[2]*SR):int(w[3]*SR)]=True
    lv=np.full(N,.13);lv[int(fin*SR):]=.45;k=int(.25*SR);lv=np.convolve(lv,np.ones(k)/k,'same');fo=int(.7*SR);lv[-fo:]*=np.linspace(1,0,fo)
    V=np.zeros(N);V[:min(N,len(v))]=v[:N];return V*.95+fx[:N]*.26+M*lv*.55+cr[:N]*.14*np.where(on,.55,1)
