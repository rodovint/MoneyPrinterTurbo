import os; os.chdir('/home/claude/pir/build')
exec(open('cortos.py').read())
PORT={k:portada(s) for k,s in PSP.items()}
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
FIXW={'Tulkán':'Tulcán','rojo':'Rojo','amateuro.':'amateur.','vitricampeón':'bi-tricampeón','Cadet':'AKD','KD,':'AKD,','pichincha.':'Pichincha.','Ohor,':'Loor,','FEP,':'FEF,','Emeléc':'Emelec','árbitos':'árbitros','maratar':'abaratar','Respondes':'Responde','jupos':'cupos','temen':'teme','Eligentes':'Dirigentes','serie':'Serie','mineros.':'Mineros.','sólo':'solo','Uno,':'1.','Dos,':'2.','Tres,':'3.','Cuatro,':'4.','Cinco,':'5.','Seis,':'6.','Siete':'7.','Nueve,':'9.','sub':'Sub-'}
FIXP=[('uno festejan','unos festejan'),('Es un sistema','¿Es un sistema'),('rota.','rota?'),('En nacional','El Nacional,'),('team delegado','Tin Delgado'),('Es polisubcampeón','Espoli, subcampeón'),('En la América','y América'),('lo llamó','la llamó'),('sigue aquí, no comunicaciones','sigue a Guineo Comunicaciones'),('Liga Pro','LigaPro'),('Serie 7 termina','Serie C termine'),('El otro lado','Del otro lado'),('arrastra de denuncias','arrastra denuncias'),('del AKD','de la AKD'),('que el club','que al club'),('en el ascenso','el ascenso'),('La agrio','Lago Agrio'),('está seis','está a 6'),('de la vez','de la B'),('Ni en las comunicaciones','En Guineo Comunicaciones'),(' bar ',' VAR '),('a la veo a la','a la B y a la A'),('que lo organize la Federación Empuatoriana de Fútbol que llama Nege el Ascenso','que la organice la Federación Ecuatoriana de Fútbol, que ya maneja el ascenso'),('Guinea o comunicaciones','Guineo Comunicaciones'),('por más informes','para más informes'),('Ecuador, necesite','¿Ecuador necesita'),('Río Guarico','Río Aguarico'),('cuatro años','4 años'),('dos primeros','2 primeros'),('dos últimos','2 últimos'),('dos cupos','2 cupos'),('cuatro países','4 países'),('siete cuotas','7 cuotas'),('50 mil dólares','USD 50.000'),('50.000 dólares','USD 50.000'),('50 mil.','USD 50.000.'),('20 millones de dólares','USD 20 millones'),('por 20 millones','por USD 20 millones'),('500 dólares','USD 500'),('7 a 0','7-0'),('Y ocho,','Y 8.'),('Y diez,','Y 10.'),('Ocho,','8.'),('Liga 13','Liga 3'),('cree una','creó su'),('playoff ','playoffs '),('Federación Encontruida','FEF'),('seré','será'),('Fred Larrati','Fred Larreátegui'),('o a los patrocinadores','y a los patrocinadores'),('Así se juega muchas veces el ascenso','Así se juega muchas veces el ascenso')]
LF={'Hoy lo dirige el team':'Hoy lo dirige el Tin','delegado con una base de':'Delgado con una base de','los clubes de papel.':'Los clubes de papel.','las voces,':'Las voces.','rojo,':'Rojo,','cuota de 50 .000 dólares':'cuota de USD 50.000','sus jugadores unos 20 millones':'sus jugadores unos','de dólares.':'USD 20 millones.','sigue aquí,':'sigue a Guineo','no comunicaciones.':'Comunicaciones.','cupos obligatorios Sub- 23.':'cupos obligatorios Sub-23.','ocho,':'8.','Siete,':'7.','Sólo la cuota propuesta era':'Solo la cuota propuesta era','está a 6 horas de quito':'está a 6 horas de Quito','vez esperan esos pagos.':'B esperan esos pagos.','veo a la,':'B y a la A,','que lo organize la Federación':'que la organice la Federación','Empuatoriana de Fútbol que llama':'Ecuatoriana de Fútbol, que ya','Nege el Ascenso y que':'maneja el ascenso, y que','batalla entre las dos instituciones.':'batalla entre las 2 instituciones.','Y cuatro,':'Y 4.','Ecuador,':'¿Ecuador','necesite una Serie C?':'necesita una Serie C?','Responde sí o no en':'Responde SÍ o NO en','Guineo Comunicaciones por más':'Guineo Comunicaciones para más','en 2016 y hasta cayó':'en 2016 y hasta cayó','en Tulcán y aún así':'en Tulcán y aun así','Un ex jugador de la AKD':'Un exjugador de la AKD','El Nacional, el único bi-tricampeón':'El Nacional, el único bi-tricampeón,'}

VF={'y aún así quedaron':'y aun así quedaron','síguenos en Guinea o':'síguenos en Guineo','comunicaciones para más informes':'Comunicaciones para más informes','¿Es un sistema justo':'¿Es un sistema justo?','o':'','de 2024 la Liga':'de 2024 la LigaPro','Pro envió a la':'envió a la','una cuota de 50':'una cuota de','.000 dólares al año':'USD 50.000 al año','Responde sí o no':'Responde SÍ o NO','El Nacional, el único':'El Nacional, el único','bi-tricampeón vivió en 2026':'bi-tricampeón, vivió en 2026'}
import scipy.signal as ss, scipy.io.wavfile as wf
FT=lambda x:f"0:{int(x//60):02d}:{x%60:05.2f}"
src=open(R+'scripts/guineo/informe-sad/musica_synth.py').read().split("for s in ['investigacion'")[0]; g={}; exec(src,g)
rt,vz=wf.read('voz-final.wav'); vz=(vz if vz.ndim==1 else vz.mean(1)).astype(np.float64)/32768; vz=vz if rt==SR else ss.resample_poly(vz,SR,rt)
for name in (sys.argv[1:] or CORTOS):
    segsA,sh=CORTOS[name]; fr=lambda x:round(x*FPS)/FPS; PAD=0.08; L=[];t=0
    for a,b in segsA: d=fr(b-a+PAD); L.append((a,b,t)); t+=d
    TOT=fr(t+0.6); loc=lambda x:next(z+max(0,x-a) for a,b,z in L if a-0.02<=x<=b+0.02)
    N=int(SR*TOT); A=np.zeros(N)
    for a,b,z in L:
        s=vz[int(a*SR):int(b*SR)].copy(); k=int(0.02*SR); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); i=int(z*SR); A[i:i+len(s)]+=s[:N-i]
    T0=[fr(loc(x)) for x,_ in sh]+[TOT]; os.makedirs('cs',exist_ok=True); lst=[]; fx=np.zeros(N+SR)
    for i,(x,(k,sp)) in enumerate(sh):
        d=T0[i+1]-T0[i]; assert 0.3<d<2.55 or k=='sig',(name,x,k,d); p=f'cs/{name}-{i:02d}.mp4'; o=Out(p); V[k](o,d,sp); o.end(); lst.append(p)
        if k in SH: q=G[SH[k]]; j=int((T0[i]+(0.12 if SH[k]!='whoosh' else 0))*SR); fx[j:j+len(q)]+=q
    open(f'cs/{name}.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in lst))
    m=ss.resample_poly(g['build']('noticiero',int(TOT)+3),160,147)[:N]; mus=np.zeros(N); mus[:len(m)]=m; mus[-int(0.8*SR):]*=np.linspace(1,0,int(0.8*SR))
    vo=A/max(1e-6,np.sqrt(np.mean(A[np.abs(A)>0.01]**2)))*0.13; mix=vo+fx[:N]*0.10+mus*0.085; wf.write(f'cs/{name}.wav',SR,(np.clip(mix,-1,1)*32767).astype(np.int16))
    W_=[]
    for a,b,z in L: W_.append([dict(w=x['w'],s=z+x['s']-a,e=z+min(x['e'],b)-a) for x in words if a-0.05<=x['s'] and x['s']<b-0.05])
    ls=[]
    for grp in W_:
        cur=[]
        for x in grp:
            cur.append(x)
            if len(cur)>=4 or x['w'].strip()[-1:] in '.,?!:;': ls.append(cur); cur=[]
        if cur: ls.append(cur)
    out=open(f'cs/{name}.ass','w'); out.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: D,Anton,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,6,2,2,60,60,300,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    full=[]
    for i,l in enumerate(ls):
        tx=' '+' '.join(FIXW.get(x['w'].strip(),x['w'].strip()) for x in l)+' '
        for a,b in FIXP: tx=tx.replace(a,b)
        q=tx.strip(); q=LF.get(q,q); q=VF.get(q,q); s=max(l[0]['s'],T0[1]); e=min(l[-1]['e']+0.2,ls[i+1][0]['s'] if i+1<len(ls) else TOT); full.append(q)
        if e-s<0.12 or not q: continue
        out.write(f"Dialogue: 0,{FT(s)},{FT(e)},D,,0,0,0,,{{\\fad(60,0)}}{q}\n")
    out.close(); print(name,round(TOT,1),' | '.join(full))
    FF=R+'scripts/guineo/fonts/'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'cs/{name}.txt','-i',f'cs/{name}.wav','-vf',f'subtitles=cs/{name}.ass:fontsdir={FF}','-af','loudnorm=I=-14:TP=-1.5','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'corto-{name}.mp4'],check=True)
print('LISTO')
