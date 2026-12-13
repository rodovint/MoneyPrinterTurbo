import numpy as np, wave, sys
SR=44100; rng=np.random.default_rng(7)
def note(m): return 440*2**((m-69)/12)
def env(n,a=0.01,r=0.3):
    t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.exp(-t/r); return e
def osc(f,n,kind='sine'):
    t=np.arange(n)/SR; ph=2*np.pi*f*t
    if kind=='sine': return np.sin(ph)
    if kind=='saw': return 2*((f*t)%1)-1
    if kind=='tri': return 2*np.abs(2*((f*t)%1)-1)-1
    if kind=='sq': return np.sign(np.sin(ph))
def lp(x,a): # one-pole lowpass, a in (0,1)
    y=np.empty_like(x); s=0.0
    # vectorized approx via cumulative filter using scipy-free IIR
    from numpy import frompyfunc
    import math
    b=a; out=np.zeros_like(x); acc=0.0
    for i in range(0,len(x),4096):
        seg=x[i:i+4096]; o=np.empty_like(seg)
        for j,v in enumerate(seg): acc+=b*(v-acc); o[j]=acc
        out[i:i+4096]=o
    return out
def add(buf,x,t):
    i=int(t*SR); n=min(len(x),len(buf)-i)
    if n>0: buf[i:i+n]+=x[:n]
def kick(n=int(SR*0.4)):
    t=np.arange(n)/SR; f=50+90*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def tom(fq,n=int(SR*0.6)):
    t=np.arange(n)/SR; f=fq*(1+0.5*np.exp(-t*20)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*6)+rng.standard_normal(n)*np.exp(-t*40)*0.2
def hat(n=int(SR*0.06)):
    x=rng.standard_normal(n); x=x-np.convolve(x,np.ones(4)/4,'same'); return x*np.exp(-np.arange(n)/SR*70)*0.25
def pad(midis,dur,kind='saw',bright=0.08):
    n=int(dur*SR); x=sum(osc(note(m)*(1+d),n,kind) for m in midis for d in (-0.003,0.003))
    x=np.convolve(x,np.ones(int(1/bright))/int(1/bright),'same'); t=np.arange(n)/SR
    e=np.minimum(1,t/0.8)*np.minimum(1,(dur-t)/0.8); return x*e/len(midis)
def pluck(m,dur=0.5,bright=6):
    n=int(dur*SR); return (osc(note(m),n,'tri')*0.7+osc(note(m)*2,n,'sine')*0.3)*env(n,0.005,dur/bright*2)
def piano(m,dur=2.0):
    n=int(dur*SR); x=sum(osc(note(m)*k,n,'sine')/k**1.3 for k in (1,2,3,4)); return x*env(n,0.004,0.7)
def build(style,L=32):
    b=np.zeros(int(SR*(L+2)))
    if style=='investigacion':   # 88 bpm, A menor, tenso documental
        bpm=88; beat=60/bpm; prog=[(57,60,64),(53,57,60),(50,53,57),(52,56,59)]
        for i in range(int(L/(4*beat))+1):
            ch=prog[i%4]; t0=i*4*beat
            add(b,pad([m-12 for m in ch],4*beat+0.8,'saw',0.05)*0.35,t0)
            for k in range(8): add(b,pluck(ch[0]-24,0.3)*0.5,t0+k*beat/2)
            for k in range(16): add(b,hat()*(0.6 if k%2 else 0.3),t0+k*beat/4)
            if i%2==1: add(b,piano(ch[2]+12,2.5)*0.25,t0+2*beat)
            add(b,kick()*0.5,t0); add(b,kick()*0.3,t0+2.5*beat)
    elif style=='epico':   # 96 bpm, D menor, tambores
        bpm=96; beat=60/bpm; prog=[(50,53,57),(46,50,53),(48,52,55),(45,49,52)]
        for i in range(int(L/(4*beat))+1):
            ch=prog[i%4]; t0=i*4*beat; lv=min(1,0.4+i*0.08)
            add(b,pad([m for m in ch]+[ch[0]-12],4*beat+0.8,'saw',0.12)*0.4*lv,t0)
            for k,(o,a) in enumerate([(0,1),(1.5,0.6),(2,0.8),(3,0.5),(3.5,0.7)]): add(b,tom(70 if k%2==0 else 95)*a*0.7*lv,t0+o*beat)
            add(b,kick()*0.8*lv,t0); add(b,kick()*0.6*lv,t0+2*beat)
            for k in range(8): add(b,pluck(ch[(k%3)]+12,0.25)*0.15*lv,t0+k*beat/2)
    else:   # noticiero moderno 108 bpm, E menor
        bpm=108; beat=60/bpm; prog=[(52,55,59),(48,52,55),(55,59,62),(50,54,57)]
        for i in range(int(L/(4*beat))+1):
            ch=prog[i%4]; t0=i*4*beat
            add(b,pad(ch,4*beat+0.5,'tri',0.2)*0.2,t0)
            for k in range(4): add(b,kick()*0.6,t0+k*beat)
            for k in range(8): add(b,hat()*0.8,t0+k*beat/2+beat/4)
            for k in range(16):
                m=ch[k%3]+12+(12 if k%8>5 else 0); add(b,pluck(m,0.22)*0.22,t0+k*beat/4)
            for k in range(4): add(b,osc(note(ch[0]-24),int(SR*beat*0.9),'sine')*env(int(SR*beat*0.9),0.01,0.4)*0.5,t0+k*beat)
    b=b[:int(SR*L)]; fade=int(SR*2); b[-fade:]*=np.linspace(1,0,fade); b[:int(SR*0.5)]*=np.linspace(0,1,int(SR*0.5))
    b=b/np.max(np.abs(b))*0.8
    return b
for s in ['investigacion','epico','noticiero']:
    x=build(s,32); w=wave.open(f'{s}.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close(); print(s)
