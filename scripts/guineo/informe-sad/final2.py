import json, numpy as np, subprocess, wave
SR=48000; D2=json.load(open('words2.json')); END=D2['end']; words=D2['words']
rng=np.random.default_rng(1)
def thud():
    t=np.arange(int(SR*0.35))/SR; s=np.sin(2*np.pi*(90-40*t)*t)*np.exp(-t*14); n=rng.standard_normal(len(t))*np.exp(-t*60)*0.3
    return (s+n)*0.9
def whoosh():
    N=int(SR*0.4); n=rng.standard_normal(N); env=np.sin(np.linspace(0,np.pi,N))**2
    k=np.ones(25)/25; n=np.convolve(n,k,'same'); return n*env*1.6
def hit():
    t=np.arange(int(SR*0.25))/SR; return (np.sin(2*np.pi*160*t)*np.exp(-t*25)+rng.standard_normal(len(t))*np.exp(-t*90)*0.4)*0.8
G={'thud':thud(),'whoosh':whoosh(),'hit':hit()}
tr=np.zeros(int(SR*(END+1)))
for t,k in json.load(open('sfx.json')):
    a=G[k]; i=int(t*SR); tr[i:i+len(a)]+=a[:len(tr)-i]
tr=np.clip(tr*0.35,-1,1); w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((tr*32767).astype(np.int16).tobytes()); w.close()
# subtitles
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
lines=[];cur=[]
for x in words:
    cur.append(x)
    if len(cur)>=5 or x['w'][-1:] in '.,?!:;': lines.append(cur); cur=[]
if cur: lines.append(cur)
fix={'Belégue':'Emelec','capo':'Capwell','Blum':'Bloom','Fogado.':'Fogão.','Potafogo.':'Botafogo.','Texter':'Textor','Lakehub':'Lacob','Guver':'Guber','Guárate':'Guárdate','Thunders.':'Thunder.','White':'Whyte','Burry':'Bury','Invertió':'Invirtió','Modesto':'modesto','SAT':'SAD','SAT.':'SAD.','Novoa.':'Noboa.','Sambrando':'Zambrano','Emelégui,':'Emelec,','MLEC':'En Emelec','convicciones':'comisiones','preferió':'prefirió','dudas':'deudas','botafogo.':'Botafogo.','cuánto':'cuántas','basket':'básquet','abre':'abrió'}
ass=open('subs2.ass','w')
ass.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: D,Anton,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,0,2,80,80,40,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
for i,l in enumerate(lines):
    s=l[0]['s']; e=min(l[-1]['e']+0.25, lines[i+1][0]['s'] if i+1<len(lines) else END)
    txt=' '.join(fix.get(x['w'],x['w']) for x in l)
    for a,b in (('Tu años','Tuvo años'),('ni un de un','ni hunde a un'),('y se aparecen','y si aparecen'),('Entra a capital','Entra capital'),('manda a quien','manda quien'),('la manejo','la maneja'),('a tu equipo un','tu equipo a un'),('de deudas que','deudas que'),('confiaría','confiarías'),('clubs','clubes'),('Liga y','LaLiga y'),('en Emelec entre','Emelec, entre')): txt=txt.replace(a,b)
    ass.write(f"Dialogue: 0,{ts(s)},{ts(e)},D,,0,0,0,,{{\\fad(80,0)}}{txt}\n")
ass.close()
F='/home/claude/mpt4/scripts/guineo/fonts/'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg2/list.txt','-c','copy','video2.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','video2.mp4','-i','audio2.m4a','-i','sfx.wav','-filter_complex',f"[0:v]subtitles=subs2.ass:fontsdir={F}[v];[1:a][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','192k','informe-sad-v2.mp4'],check=True)
