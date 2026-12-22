import json, numpy as np, subprocess, wave, re
SR=48000; D=json.load(open('words-final.json')); END=D['end']; words=D['words']; CHAP=D['chap']; AP0,APD=D['apertura']
rng=np.random.default_rng(1)
def thud():
    t=np.arange(int(SR*0.35))/SR; return (np.sin(2*np.pi*(90-40*t)*t)*np.exp(-t*14)+rng.standard_normal(len(t))*np.exp(-t*60)*0.3)*0.9
def whoosh():
    N=int(SR*0.4); n=np.convolve(rng.standard_normal(N),np.ones(25)/25,'same'); return n*np.sin(np.linspace(0,np.pi,N))**2*1.6
def hit():
    t=np.arange(int(SR*0.25))/SR; return (np.sin(2*np.pi*160*t)*np.exp(-t*25)+rng.standard_normal(len(t))*np.exp(-t*90)*0.4)*0.8
G={'thud':thud(),'whoosh':whoosh(),'hit':hit()}
N=int(SR*(END+1)); tr=np.zeros(N)
for t,k in json.load(open('sfx.json')):
    a=G[k]; i=int(t*SR); tr[i:i+len(a)]+=a[:max(0,N-i)]
# música Noticiero con niveles: 55% sin voz al inicio/apertura, 40% en capítulos, 15% bajo la voz
src=open('/home/claude/moneyprinterturbo/scripts/guineo/informe-sad/musica_synth.py').read().split("for s in ['investigacion'")[0]
g={}; exec(src,g); import scipy.signal as ss
m=ss.resample_poly(g['build']('noticiero',int(END)+3),160,147)[:N]
mus=np.zeros(N); mus[:len(m)]=m
lvl=np.full(N,0.15)
voice=np.zeros(N,bool)
for w in words: voice[int(w['s']*SR):int(w['e']*SR)]=True
# regiones sin voz > 0.8 s suben
sil=~voice; idx=np.flatnonzero(np.diff(np.r_[0,sil.astype(int),0]))
for a,b in zip(idx[::2],idx[1::2]):
    if (b-a)/SR>0.8: lvl[a+int(0.15*SR):max(a+int(0.15*SR),b-int(0.15*SR))]=0.40
lvl[int(AP0*SR):int((AP0+APD)*SR)]=0.55
lvl[:int(0.9*SR)]=0.55; lvl[-int(5.5*SR):]=0.5
k=int(0.25*SR); lvl=np.convolve(lvl,np.ones(k)/k,'same')
music=mus*lvl*0.55
mix=np.clip(tr*0.35+music,-1,1)
w=wave.open('fondo.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
# subtítulos
FIXW={'Tulkán':'Tulcán','rojo':'Rojo','amateuro.':'amateur.','vitricampeón':'bi-tricampeón','Cadet':'AKD','KD,':'AKD,','pichincha.':'Pichincha.','Ohor,':'Loor,','FEP,':'FEF,','Emeléc':'Emelec','árbitos':'árbitros','maratar':'abaratar','Respondes':'Responde','jupos':'cupos','temen':'teme','Eligentes':'Dirigentes','serie':'Serie','mineros.':'Mineros.','sólo':'solo','Uno,':'1.','Dos,':'2.','Tres,':'3.','Cuatro,':'4.','Cinco,':'5.','Seis,':'6.','Siete':'7.','Nueve,':'9.','sub':'Sub-'}
FIXP=[('uno festejan','unos festejan'),('Es un sistema','¿Es un sistema'),('rota.','rota?'),('En nacional','El Nacional,'),('team delegado','Tin Delgado'),('Es polisubcampeón','Espoli, subcampeón'),('En la América','y América'),('lo llamó','la llamó'),('sigue aquí, no comunicaciones','sigue a Guineo Comunicaciones'),('Liga Pro','LigaPro'),('Serie 7 termina','Serie C termine'),('El otro lado','Del otro lado'),('arrastra de denuncias','arrastra denuncias'),('del AKD','de la AKD'),('que el club','que al club'),('en el ascenso','el ascenso'),('La agrio','Lago Agrio'),('está seis','está a 6'),('de la vez','de la B'),('Ni en las comunicaciones','En Guineo Comunicaciones'),(' bar ',' VAR '),('a la veo a la','a la B y a la A'),('que lo organize la Federación Empuatoriana de Fútbol que llama Nege el Ascenso','que la organice la Federación Ecuatoriana de Fútbol, que ya maneja el ascenso'),('Guinea o comunicaciones','Guineo Comunicaciones'),('por más informes','para más informes'),('Ecuador, necesite','¿Ecuador necesita'),('Río Guarico','Río Aguarico'),('cuatro años','4 años'),('dos primeros','2 primeros'),('dos últimos','2 últimos'),('dos cupos','2 cupos'),('cuatro países','4 países'),('siete cuotas','7 cuotas'),('50 mil dólares','USD 50.000'),('50.000 dólares','USD 50.000'),('50 mil.','USD 50.000.'),('20 millones de dólares','USD 20 millones'),('por 20 millones','por USD 20 millones'),('500 dólares','USD 500'),('7 a 0','7-0'),('Y ocho,','Y 8.'),('Y diez,','Y 10.'),('Ocho,','8.'),('Liga 13','Liga 3'),('cree una','creó su'),('playoff ','playoffs '),('Federación Encontruida','FEF'),('seré','será'),('Fred Larrati','Fred Larreátegui'),('o a los patrocinadores','y a los patrocinadores'),('Así se juega muchas veces el ascenso','Así se juega muchas veces el ascenso')]
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
lines=[];cur=[]
for x in words:
    cur.append(x)
    if len(cur)>=5 or x['w'][-1:] in '.,?!:;': lines.append(cur); cur=[]
if cur: lines.append(cur)
LF={'Hoy lo dirige el team':'Hoy lo dirige el Tin','delegado con una base de':'Delgado con una base de','los clubes de papel.':'Los clubes de papel.','las voces,':'Las voces.','rojo,':'Rojo,','cuota de 50 .000 dólares':'cuota de USD 50.000','sus jugadores unos 20 millones':'sus jugadores unos','de dólares.':'USD 20 millones.','sigue aquí,':'sigue a Guineo','no comunicaciones.':'Comunicaciones.','cupos obligatorios Sub- 23.':'cupos obligatorios Sub-23.','ocho,':'8.','Siete,':'7.','Sólo la cuota propuesta era':'Solo la cuota propuesta era','está a 6 horas de quito':'está a 6 horas de Quito','vez esperan esos pagos.':'B esperan esos pagos.','veo a la,':'B y a la A,','que lo organize la Federación':'que la organice la Federación','Empuatoriana de Fútbol que llama':'Ecuatoriana de Fútbol, que ya','Nege el Ascenso y que':'maneja el ascenso, y que','batalla entre las dos instituciones.':'batalla entre las 2 instituciones.','Y cuatro,':'Y 4.','Ecuador,':'¿Ecuador','necesite una Serie C?':'necesita una Serie C?','Responde sí o no en':'Responde SÍ o NO en','Guineo Comunicaciones por más':'Guineo Comunicaciones para más','en 2016 y hasta cayó':'en 2016 y hasta cayó','en Tulcán y aún así':'en Tulcán y aun así','Un ex jugador de la AKD':'Un exjugador de la AKD','El Nacional, el único bi-tricampeón':'El Nacional, el único bi-tricampeón,'}
ass=open('subs.ass','w')
ass.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: D,Anton,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,0,2,80,80,36,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
chs=[c[0] for c in CHAP]
for i,l in enumerate(lines):
    s=l[0]['s']; e=min(l[-1]['e']+0.25, lines[i+1][0]['s'] if i+1<len(lines) else END)
    if any(abs(s-c)<0.05 for c in chs): continue   # el título de capítulo ya está en pantalla
    txt=' '.join(FIXW.get(x['w'],x['w']) for x in l)
    txt=' '+txt+' '
    for a,b in FIXP: txt=txt.replace(a,b)
    q=txt.strip(); txt=LF.get(q,q)
    if q=='Ecuador,' and s<400: txt=q
    ass.write(f"Dialogue: 0,{ts(s)},{ts(e)},D,,0,0,0,,{{\\fad(80,0)}}{txt.strip()}\n")
ass.close()
F='/home/claude/moneyprinterturbo/scripts/guineo/fonts/'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','video.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','video.mp4','-i','voz-final.wav','-i','fondo.wav','-filter_complex',f"[0:v]subtitles=subs.ass:fontsdir={F}[v];[1:a][2:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','192k','informe-piramide.mp4'],check=True)
print('listo')
