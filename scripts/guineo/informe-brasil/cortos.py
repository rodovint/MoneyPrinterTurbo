"""Cortos verticales 9:16 sacados de un informe 16:9, con la MISMA voz de Mui (se corta voz-final.wav por palabra).
uso: cortos.py <id> ver|todo   ids: series, botafogo, sudamericana"""
import sys,os,subprocess,wave,io,contextlib
import motor as M
from motor import *
W,H=1080,1920;M.W,M.H=W,H
import subs, scipy.signal as ss
B='/home/claude/br/';SR=48000
# ---------- tomas ----------
_b={}
def bg(k):
    if k not in _b:
        if k=='rayos':
            yy,xx=np.mgrid[0:H,0:W];a=np.arctan2(yy-960,xx-540);m=(np.floor(a/(np.pi/16))%2)[...,None];_b[k]=np.where(m>0,np.uint8([255,212,0]),np.uint8([255,224,60])).astype(np.uint8)
        else:
            c1,c2=PAR[k];g=np.linspace(0,1,H)[:,None,None]*.75+np.linspace(0,1,W)[None,:,None]*.25;f=(np.array(c1)*(1-g)+np.array(c2)*g).astype(np.uint8);im=Image.fromarray(f).convert('RGBA');d=Image.new('RGBA',(W,H),(0,0,0,0));dd=ImageDraw.Draw(d)
            for i in range(-3,6): x=i*300;dd.polygon([(x,H),(x+110,H),(x+900,0),(x+790,0)],fill=(255,255,255,13))
            im.alpha_composite(d);lg=LOGO.resize((900,900));lg.putalpha(lg.getchannel('A').point(lambda q:int(q*.16)));im.alpha_composite(lg,(90,510));_b[k]=np.array(im.convert('RGB'))
    return _b[k]
# 30/12: nada de fondo liso; detrás de escudos, marcadores y números va el clip del club, desenfocado y teñido
FX=dict(ecu=('ldubot',134.4,.8),bsc=('bsccor',456.6,.4),ldu=('ldubot',134.6,.8),idv=('idv22',387,.5),bot=('bot24',203.2,.6),bra=('fla25',216.6,.7),lan=('lanus25',28.75,.5),fla=('fla25',216.6,.7),boc=('boca26',60,.5))
FM={('bsc','cor'):('bsccor',443.2,.8),('ldu','bot'):('ldubot',114.9,.45),('ldu','sao'):('ldu3pal',517.6,.5),('bsc','bot'):('bsccor',456.6,.4),('bot','psg'):('psg',8.0,.65),('san','bot'):('santos',642.4,.6),('ecu','bra'):('ldu23',731.6,.4),('idv','sao'):('idv22',124.4,.75)}
class Fv:      # fondo vivo: se pide con [i]
    def __init__(s,base,fx,n):
        s.b=base;s.f=None
        if fx:
            k,ts,cx=fx;s.f=[cv2.GaussianBlur(x,(0,0),2.6) for x in frames(k,ts,min(n,75)/FPS,(270,480),.5,cclip(k,cx,9/16))]
    def __getitem__(s,i):
        if s.f is None: return s.b
        return cv2.addWeighted(cv2.resize(s.f[min(i,len(s.f)-1)],(W,H),interpolation=cv2.INTER_CUBIC),.62,s.b,.38,-22)
def fit(t,size,col=YEL,maxw=1000,**k): return txt(wrap(t,size,maxw),size,col,maxw+20,st=9,**k)
def chrome(c=0):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);f=INT(34);t='INFORME ESPECIAL';w=int(d.textlength(t,font=f))+60
    d.rounded_rectangle([W//2-w//2,118,W//2+w//2,184],16,fill=BLK if c else GV,outline=YEL if c else BLK,width=3);d.text((W//2,151),t,font=f,fill=YEL if c else BLK,anchor='mm')
    d.text((W//2,210),'GUINEO COMUNICACIONES',font=INT(25),fill=WH,anchor='mm',stroke_width=3,stroke_fill=BLK);return rgba(im)[100:232]
CHV=[chrome(0),chrome(1)]
def cclip(c,cx,asp):
    r=CLI[c][1] or (0,0,1280,720);x,y,w,h=r;nw=min(w,int(h*asp)//2*2);return (int(x+(w-nw)*cx),y,nw,h)
WY=790;WH_=900
def s_w(fr,o,d,p):      # clip en ventana + titular debajo
    c=p['c'];cr=cclip(c,p.get('cx',.5),W/WH_);fs=frames(c,p['ts'],d,(W,WH_),p.get('spd',1),cr);col=COL[p['col']];b=bg(p.get('bg',p['col']));hd=txt([p['h']],p.get('size',128),p.get('hc',YEL),1010,st=9);cs=[cre(k,190) for k in p.get('cr','').split()];cd=cred(CLI[c][0]);BV=Fv(b,(c,p['ts'],p.get('cx',.5)),int(round(d*FPS)))
    for i,im in enumerate(fs):
        t=i/FPS;f=zoom(BV[i],1+.05*t/d);z=1+.10*t/d
        if t>d*.55 and p.get('punch',1): z*=1.15
        y0=WY-WH_//2;f[y0-14:y0+WH_+14]=col;f[y0:y0+WH_]=zoom(im,z)
        for j,a in enumerate(cs): put(f,a,130+j*205,y0+130,max(0,pop(t,.1+.1*j)))
        put(f,cd,W-24-cd.shape[1]/2,y0+WH_-40);x,y,s,al=entra(p['e'],t,W//2,1352);put(f,hd,x,y,s,al);yield flash(f,i)
def s_f(fr,o,d,p):      # pantalla completa vertical (gancho y caras)
    c=p['c'];fs=frames(c,p['ts'],d,(W,H),p.get('spd',1),cclip(c,p.get('cx',.5),9/16));hd=fit(p['h'],p.get('size',150),p.get('hc',YEL));cs=[cre(k,200) for k in p.get('cr','').split()];cd=cred(CLI[c][0]);g=np.ones((H,1,1),np.float32);g[1050:]=np.linspace(1,.4,H-1050)[:,None,None];g[:300]=np.linspace(.55,1,300)[:,None,None]
    for i,im in enumerate(fs):
        t=i/FPS;im=zoom(im,(1+.08*t/d)*(1.13 if t>d*.55 and p.get('punch',1) else 1));f=(im*g).astype(np.uint8)
        for j,a in enumerate(cs): put(f,a,140+j*215,400,max(0,pop(t,.1+.1*j)))
        put(f,cd,W-24-cd.shape[1]/2,290);x,y,s,al=entra(p['e'],t,W//2,1290) if not p.get('ya') else (W//2,1290,1+.10*(1-eo(t,0,.25)),1);put(f,hd,x,y,s,al);yield flash(f,i)
def s_d(fr,o,d,p):      # gancho partido: 2 clips lado a lado (arriba/abajo) con el texto al medio, desde el cuadro 0
    A,Bb=p['A'],p['B'];h1,h2=660,560;fa=frames(A[0],A[1],d,(W,h1),1,cclip(A[0],A[2],W/h1));fb=frames(Bb[0],Bb[1],d,(W,h2),1,cclip(Bb[0],Bb[2],W/h2));hd=fit(p['h'],p.get('size',122),YEL,960);b=bg(p['bg']);ca,cb=cred(CLI[A[0]][0]),cred(CLI[Bb[0]][0]);y1=250+h1;y2=y1+hd.shape[0]+10
    for i in range(o):
        t=i/FPS;f=b.copy();f[250:y1]=zoom(fa[i],1+.12*t/d);f[y2:y2+h2]=zoom(fb[i],1.12-.10*t/d);f[y1:y2]=BLK;f[y1:y1+8]=GV;f[y2-8:y2]=GV;put(f,hd,540,(y1+y2)/2,1+.05*(1-eo(t,0,.3)))
        put(f,ca,W-24-ca.shape[1]/2,290);put(f,cb,W-24-cb.shape[1]/2,y2+40);yield f
def s_m(fr,o,d,p):      # marcador: siempre los 2 escudos
    a,b=bg(p['a']),bg(p['b']);f0=np.where((np.arange(H)[:,None]*.25+np.arange(W)[None,:]<540+240)[...,None],a,b).astype(np.uint8);A,Bc=cre(p['a'],380),cre(p['b'],380);n=txt([p['m']],250,YEL,560,st=0);hd=fit(p['h'],110,WH);sb=fit(p['s'],50,WH,font=INT) if p.get('s') else None
    pl=Image.new('RGBA',(520,320),(0,0,0,0));ImageDraw.Draw(pl).rounded_rectangle([4,4,515,315],36,fill=BLK,outline=YEL,width=8);pl=rgba(pl);BV=Fv(f0,p.get('fx') or FM.get((p['a'],p['b'])),o)
    for i in range(o):
        t=i/FPS;f=zoom(BV[i],1+.06*t/d);u=eo(t,0,.28);put(f,A,265-(1-u)*600,560);put(f,Bc,815+(1-u)*600,560);s=max(0,pop(t,.22))*(1+.05*t/d);put(f,pl,540,960,s);put(f,n,540,960,s);put(f,hd,540,1240,1,eo(t,.3,.15))
        if sb is not None: put(f,sb,540,1390,1,eo(t,.42,.15))
        yield np.roll(f,7*(-1)**i,0) if .38<t<.52 else f
def s_c(fr,o,d,p):      # 1-3 escudos + titular
    b=bg(p['bg']);ks=p['cr'].split();S={1:560,2:430,3:320}[len(ks)];cs=[cre(k,S) for k in ks];hd=fit(p['h'],130,p.get('hc',WH));sb=fit(p['s'],50,WH,font=INT) if p.get('s') else None;gap={1:0,2:500,3:345}[len(ks)];BV=Fv(b,p.get('fx') or FX.get(p['bg']),o)
    for i in range(o):
        t=i/FPS;f=zoom(BV[i],1+.08*t/d)
        for j,c in enumerate(cs): put(f,c,540+(j-(len(cs)-1)/2)*gap,720,max(0,pop(t,.09*j))*(1+.06*t/d))
        x,y,s,al=entra(p['e'],max(0,t-.08),540,1100+hd.shape[0]/2);put(f,hd,x,y,s,al)
        if sb is not None: put(f,sb,540,1090+hd.shape[0]+sb.shape[0]/2,1,eo(t,.35,.2))
        yield f
def s_n(fr,o,d,p):      # número que cuenta
    b=bg(p['bg']);cs=[cre(k,330) for k in p.get('cr','').split()];hd=fit(p['h'],110,WH);v=p['v'];BV=Fv(b,p.get('fx') or FX.get(p['bg']),o)
    for i in range(o):
        t=i/FPS;f=zoom(BV[i],1+.06*t/d);u=eo(t,0,min(.7,d*.45));q=int(round(v*u));a=txt([p.get('f','{}').format(q)],420,YEL,1000,st=12)
        for c in cs: put(f,c,540,480,max(0,pop(t,.05)))
        put(f,a,540,900,1+.12*max(0,1-abs(t-min(.7,d*.45))/.12));put(f,hd,540,1240,1,eo(t,.15,.2));yield f
def s_r(fr,o,d,p):      # 8 temporadas en 2 filas de 4
    b=bg(p['bg']);dat=RA if p.get('dat')=='A' else RS;hd=fit(p['h'],p.get('size',140),p.get('hc',YEL));C=[];hi=p.get('hi',[])
    for j,(a,k) in enumerate(dat):
        im=Image.new('RGBA',(240,330),(0,0,0,0));dr=ImageDraw.Draw(im);on=j in hi;dr.rounded_rectangle([4,4,235,325],26,fill=(YEL if on else (12,46,26))+(255,),outline=BLK if on else GV,width=6);c=Image.fromarray(cre(k,165));im.alpha_composite(c,(120-c.width//2,120-c.height//2));dr.text((120,280),a,font=ANT(64),fill=BLK if on else WH,anchor='mm');C.append(rgba(im))
    de=p.get('de',0);g=min(.13,d*.55/max(1,8-de));BV=Fv(b,p.get('fx') or FX.get(p['bg']),o)
    for i in range(o):
        t=i/FPS;f=zoom(BV[i],1+.05*t/d)
        for j,c in enumerate(C):
            u=1 if j<de else eo(t,(j-de)*g,.2);x=165+(j%4)*250;y=560+(j//4)*350
            if u>0: put(f,c,x,y-(1-u)*700,(1+.05*np.sin(t*7)) if j in hi and t>.2 else 1)
        put(f,hd,540,1115+hd.shape[0]/2,*( (1+.5*(1-eo(t,.05,.2)),eo(t,.03,.12)) ));yield f
def s_q(fr,o,d,p):      # pregunta (sin opciones SÍ/NO): globo de comentario escribiéndose
    b=bg('rayos');hd=fit(p['h'],120,YEL,960);hh=hd.shape[0]+50;bub=Image.new('RGBA',(900,230),(0,0,0,0));dd=ImageDraw.Draw(bub);dd.polygon([(110,170),(90,226),(210,172)],fill=WH,outline=BLK);dd.rounded_rectangle([4,4,895,178],44,fill=WH,outline=BLK,width=7);bub=rgba(bub);T=p['t'];cy=620
    for i in range(o):
        t=i/FPS;f=zoom(b,1+.05*t/d);f[cy-hh//2:cy+hh//2]=BLK;put(f,hd,540,cy,1+.3*(1-eo(t,0,.2)));put(f,bub,540,1100,max(0,pop(t,.15)))
        k=int(max(0,min(1,(t-.35)/min(.9,d*.4)))*len(T));tx=T[:k]+('|' if int(t*4)%2==0 else ' ');im=Image.new('RGBA',(860,120),(0,0,0,0));ImageDraw.Draw(im).text((30,60),tx,font=INT(54),fill=BLK,anchor='lm')
        if t>.35: put(f,rgba(im),540,1076)
        yield f
def s_l(fr,o,d,p):      # cierre: seguir a Guineo Comunicaciones
    b=bg('gui');lg=np.array(LOGO.resize((560,560)));h1=fit('SÍGUENOS',190,YEL);h2=fit(p['h'],62,WH,font=INT);h3=txt(['@GUINEOCOMUNICACIONES'],40,(150,235,70),1000,INT,5)
    for i in range(o):
        t=i/FPS;f=zoom(b,1+.05*t/d);put(f,lg,540,640,max(0,pop(t,0))*(1+.04*t/d));put(f,h1,540,1060,1+.6*(1-eo(t,.12,.2)),eo(t,.12,.1));put(f,h2,540,1270,1,eo(t,.3,.2));put(f,h3,540,1440,1,eo(t,.45,.2));yield f
K=dict(d=s_d,w=s_w,f=s_f,m=s_m,c=s_c,n=s_n,r=s_r,q=s_q,l=s_l)
def w(c,ts,h,col,**k): return ('w',dict(c=c,ts=ts,h=h,col=col,**k))
def dd(A,B,h,bg): return ('d',dict(A=A,B=B,h=h,bg=bg,ya=1))
def f(c,ts,h,**k): return ('f',dict(c=c,ts=ts,h=h,**k))
def m(a,mm,b,h,s=None): return ('m',dict(a=a,m=mm,b=b,h=h,s=s))
def c(cr,h,bg,**k): return ('c',dict(cr=cr,h=h,bg=bg,**k))
def n(v,h,bg,cr='',**k): return ('n',dict(v=v,h=h,bg=bg,cr=cr,**k))
def r(h,bg,**k): return ('r',dict(h=h,bg=bg,**k))
q=lambda h,t:('q',dict(h=h,t=t));l=lambda h:('l',dict(h=h))
WHT=(255,255,255)
CORTOS=dict(
 series=dict(voz=[(1502,1509),(909,997),(1075,1085)],mus='noticiero',cola=4.4,fila=['cor','bot','sao','bot','mir'],gana={919:1,943:2,956:3,972:4,981:5},T=[
  (1502,dd(('bsccor',456.6,.4),('ldubot',134.4,.8),'5 RESULTADOS LO DESMIENTEN','ecu')),
  (909,c('bsc ldu','ESCUCHA ESTA LISTA','ecu')),
  (912,m('bsc','3-0','cor','MARZO DE 2025','Copa Libertadores'),w('bsccor',443.2,'FUERA CORINTHIANS','bsc',cx=.8,cr='bsc',punch=0)),
  (928,w('bsccor',456.6,'2 DE JANNER COROZO','bsc',cr='bsc',cx=.4)),
  (934,w('ldubot',114.9,'¡GOL DE LIGA!','ldu',cr='ldu',cx=.45,punch=0)),
  (943,m('ldu','2-0','bot','FUERA EL CAMPEÓN','octavos 2025 · global 2-1')),
  (948,m('ldu','2-0','sao','EN QUITO','cuartos de final 2025')),
  (956,w('ldubot',134.6,'Y TAMBIÉN EN BRASIL','ldu',cr='ldu',cx=.8)),
  (963,c('bsc','EL ÍDOLO REPITE','bsc',s='Libertadores 2026')),
  (967,c('bsc bot','LA MISMA DOSIS','bsc')),
  (970,m('bsc','1-0','bot','EN RÍO','gol de Milton Céliz · global 2-1')),
  (975,w('mirassol',66.1,'¡GOL DE ESTRADA!','ldu',cr='ldu',cx=.3,punch=0)),
  (981,c('ldu mir','FUERA MIRASSOL','ldu',s='octavos de final 2026')),
  (986.5,n(5,'SERIES GANADAS A BRASILEÑOS','ecu')),
  (992,w('ldu3pal',517.6,'EN 2 EDICIONES','ldu',cx=.5)),
  (1075,c('ldu bsc idv','NO ES CASUALIDAD','ecu',hc=YEL)),
  (1078,w('ldu3pal',74.4,'APRENDIÓ A COMPETIR','ldu',cx=.5),w('idv22',387,'CON MUCHO MENOS','idv',cx=.5)),
  ('cola',q('¿CUÁL DE LAS 5 GRITASTE MÁS?','Yo grité la de…'),l('para revivir más batacazos ecuatorianos'))]),
 botafogo=dict(voz=[(1138,1226),(1236,1251)],mus='investigacion',cola=4.4,T=[
  (1138,dd(('bot24',203.2,.6),('santos',639.6,.5),'DE CAMPEÓN DE AMÉRICA A LA B','bot')),
  (1144,c('bot','BOTAFOGO','bot')),
  (1145,w('bot24',188.4,'30/11/2024','bot',cr='bot',cx=.8),w('bot24',195.4,'CAMPEÓN DE AMÉRICA','bot',cr='bot',cx=.5)),
  (1154,w('bot24',203.8,'Y DE BRASIL','bot',cr='bot',cx=.6)),
  (1159,w('textor',34.6,'SU DUEÑO: JOHN TEXTOR','bot',cr='bot',cx=.55)),
  (1165,w('psg',8.0,'LE GANÓ AL PSG','bot',cr='bot',cx=.65,punch=0)),
  (1170,m('bot','1-0','psg','AL REY DE EUROPA','Mundial de Clubes 2025')),
  (1177,w('santos',97.2,'2/12/2026','bot',cx=.85,hc=WHT,punch=0),m('san','4-0','bot','ÚLTIMA FECHA')),
  (1188,w('santos',639.6,'A SEGUNDA DIVISIÓN','bot',cr='bot',cx=.5,hc=WHT)),
  (1195,n(732,'DÍAS','bot','bot')),
  (1201,w('bot24',183.6,'DE LA CIMA...','bot',cx=.5),w('santos',642.4,'...AL DESCENSO','bot',cx=.6,hc=WHT)),
  (1209,w('textor',300,'LAS DEUDAS','red',cx=.5) if 0 else c('bot','LAS DEUDAS','red',fx=('textor',300,.5))),
  (1215,w('textor',501,'PLANTEL DESARMADO','bot',cr='bot',cx=.75,hc=WHT)),
  (1219,w('textor',67.4,'PERDIÓ EL CONTROL','bot',cr='bot',cx=.6)),
  (1236,c('bot','LA LECCIÓN','red',hc=YEL,fx=('santos',642.4,.6))),
  (1240,w('bot24',196.8,'EL DINERO TE SUBE','bot',cx=.6)),
  (1244,w('santos',579.0,'NO TE SOSTIENE','bot',cx=.3,hc=WHT)),
  ('cola',q('¿ES LA PEOR CAÍDA DE UN CAMPEÓN?','Peor fue la de…'),l('para más historias que parecen inventadas'))]),
 sudamericana=dict(voz=[(659,735),(1461,1478)],mus='epico',cola=2.4,T=[
  (659,dd(('fla25',216.6,.7),('ldu23',731.6,.4),'LA COPA QUE BRASIL NO DOMINA','ecu')),
  (664,r('8 LIBERTADORES SEGUIDAS','bra',dat='A',hi=[],size=120)),
  (671,w('lanus25',28.75,'¿Y LA SUDAMERICANA?','lan',cx=.5,spd=.4)),
  (674,r('SOLO 1','liga',fx=('lanus25',28.75,.5),de=8,hi=[2],size=190),c('cap','ATHLETICO PARANAENSE','cap',e='golpe')),
  (681,r('¡ECUADOR, 3!','ecu',de=8,hi=[0,3,4],size=180)),
  (684,w('idv19',467.8,'IDV, 2019','idv',cr='idv',cx=.6),w('idv22',386,'IDV, 2022','idv',cr='idv',cx=.5)),
  (691,w('ldu23',701.4,'LIGA, 2023','ldu',cr='ldu',cx=.5),w('ldu23',731.6,'CAMPEONES','ldu',cr='ldu',cx=.3)),
  (699,m('ecu','3-1','bra','SUDAMERICANAS','desde 2019')),
  (704,w('idv22',124.4,'NO LOS ESQUIVÓ','idv',cx=.75)),
  (708,m('idv','2-0','sao','FINAL DE 2022','Copa Sudamericana'),w('idv22',105.0,'¡GOL DEL VALLE!','idv',cr='idv',cx=.2,punch=0)),
  (723,w('ldu23',643.6,'LOS PENALES','ldu',cx=.95,punch=0),c('ldu','LIGA, CAMPEÓN','ldu',s='ante Fortaleza, final de 2023')),
  (1461,w('golesldu',228.6,'¿Y LA LIBERTADORES?','ldu',cx=.5),c('ldu bsc idv','¿QUIÉN LA LEVANTA?','ecu',hc=YEL,e='golpe')),
  (1471,w('lib08',457.8,'LA ÚNICA: LIGA 2008','ldu',cx=.5,cr='ldu',size=115)),
  (1474,q('¿CUÁL Y POR QUÉ?','El próximo campeón será…')),
  ('cola',l('para más informes como este'))]))
def arma(id):
    C=CORTOS[id];wf=wave.open(B+'voz-final.wav');sr=wf.getframerate();a=np.frombuffer(wf.readframes(wf.getnframes()),np.int16).astype(np.float32)/32768;a=a.reshape(-1,wf.getnchannels()).mean(1);out=[];pal=[];t0=0.;ALL=subs.W
    for (x,y) in C['voz']:
        ws=[z for z in ALL if x<=z[0]<=y];i0=ALL.index(ws[0]);i1=ALL.index(ws[-1]);pr=ALL[i0-1][3] if i0 else 0;nx=ALL[i1+1][2] if i1+1<len(ALL) else 1e9
        s=max(ws[0][2]-.10,(pr+ws[0][2])/2);e=min(ws[-1][3]+.22,(ws[-1][3]+nx)/2) if nx-ws[-1][3]>.05 else ws[-1][3];g=a[int(s*sr):int(e*sr)].copy();k=int(.012*sr);g[:k]*=np.linspace(0,1,k);g[-k*2:]*=np.linspace(1,0,k*2)
        for j,z in enumerate(ws): pal.append([z[0],(z[1][:1].upper()+z[1][1:] if z[1][0]!='¿' else '¿'+z[1][1:].capitalize()) if j==0 else z[1],z[2]-s+t0,z[3]-s+t0])
        out+=[g,np.zeros(int(.16*sr),np.float32)];t0+=(len(g)+int(.16*sr))/sr
    v=ss.resample_poly(np.concatenate(out),SR,sr) if sr!=SR else np.concatenate(out);fin=len(v)/SR;tot=round((fin+C['cola'])*FPS)
    P2=[]
    for (i,*s) in C['T']:
        t=fin if i=='cola' else next(z[2] for z in pal if z[0]==i)-.06
        P2.append((max(0,round(t*FPS)) if P2 else 0,s))
    P2.append((tot,None));SHT=[]
    for (x,s),(y,_) in zip(P2,P2[1:]):
        assert y>x,(x,y,s)
        for j,z in enumerate(s): SHT.append((x+(y-x)*j//len(s),x+(y-x)*(j+1)//len(s),z))
    return C,v,pal,fin,tot,SHT
E_=['golpe','der','caida','pop','izq','der']
def fila(C,pal):
    if 'fila' not in C: return None
    ts=[next(z[2] for z in pal if z[0]==k) for k in C['gana']];on=[cre(k,92) for k in C['fila']];t0=next(z[2] for z in pal if z[0]==909);t1=next(z[2] for z in pal if z[0]==1075)
    base=Image.new('RGBA',(118,118),(0,0,0,0));ImageDraw.Draw(base).ellipse([4,4,113,113],fill=(0,0,0,150),outline=(255,255,255,200),width=4);base=rgba(base);ok=Image.new('RGBA',(118,118),(0,0,0,0));ImageDraw.Draw(ok).ellipse([4,4,113,113],fill=(255,212,0,255),outline=(0,0,0,255),width=5);ok=rgba(ok)
    NU=[txt([str(j+1)],44,WH) for j in range(5)]
    def pinta(f,t):
        if not t0<=t<t1: return
        for j in range(5):
            x=540+(j-2)*126;y=276
            if t<ts[j]: put(f,base,x,y,.75);put(f,NU[j],x,y)
            else: z=max(.01,pop(t,ts[j]));put(f,ok,x,y,z*.75);put(f,on[j],x,y,z*.66)
    return pinta
def render(id,ver=False):
    C,v,pal,fin,tot,S=arma(id);print(id,'voz',round(fin,1),'total',tot/FPS,'tomas',len(S),'largas',[(round(a/FPS,1),round((b-a)/FPS,2),p.get('h')) for a,b,(k,p) in S if b-a>63],'cortas',[(round(a/FPS,1),round((b-a)/FPS,2),p.get('h')) for a,b,(k,p) in S if b-a<17])
    pin=fila(C,pal);O=None if ver else Out(f'{B}{id}-v.mp4',tot);pv=[]
    for q_,(a,b,(k,p)) in enumerate(S):
        p.setdefault('e',E_[q_%6]);nn=b-a;cnt=0
        for i,fr in enumerate(K[k](None,nn,nn/FPS,p)):
            if i>=nn: break
            fr=fr.copy() if not fr.flags.writeable else fr
            y=100;ch=CHV[1 if k=='q' else 0];mm=ch[...,3:].astype(np.float32)/255;fr[y:y+132]=(fr[y:y+132]*(1-mm)+ch[...,:3]*mm).astype(np.uint8)
            if pin: pin(fr,(a+i)/FPS)
            if ver:
                if i==int(nn*.7): pv.append(cv2.resize(fr,(270,480),interpolation=cv2.INTER_AREA));
            else: O.w(fr)
            cnt+=1
        assert cnt==nn,(k,p,cnt,nn)
    # subtítulos: 1-2 líneas cortas en y≈1560
    L=[]
    for z in pal:
        if z[1]: L.append(z[:])
        elif L: L[-1][3]=max(L[-1][3],z[3])
    G=[];c_=[]
    for i,z in enumerate(L):
        c_.append(z);t=' '.join(x[1] for x in c_);nx=L[i+1] if i+1<len(L) else None
        if z[1][-1] in '.?!:' or (z[1][-1]==',' and len(t)>=12) or nx is None or len(t)+1+len(nx[1])>24 or nx[2]-z[3]>.6: G.append(c_);c_=[]
    X=[]
    for g in G:
        if X and len(g)==1 and g[0][2]-X[-1][-1][3]<.25 and X[-1][-1][1][-1] not in '.?!:' and len(' '.join(x[1] for x in X[-1]+g))<=30: X[-1]+=g
        else: X.append(g)
    ass=subs.H.replace('PlayResX: 1920','PlayResX: 1080').replace('PlayResY: 1080','PlayResY: 1920').replace('Anton,72,','Anton,128,').replace(',80,80,24,1',',50,50,300,1').replace('1,6,0,2,','1,9,0,2,')
    tab=[]
    for i,g in enumerate(X):
        a_=max(0,g[0][2]);b_=min(g[-1][3]+.25,X[i+1][0][2]) if i+1<len(X) else fin;t=' '.join(x[1] for x in g);tab.append((a_,t));ass+=f"Dialogue: 0,{subs.ts(a_)},{subs.ts(b_)},D,,0,0,0,,{{\\fad(50,0)}}{t}\n"
    open(f'{B}{id}.ass','w').write(ass)
    if ver:
        c0=8;rr=-(-len(pv)//c0);o=np.zeros((rr*480,c0*270,3),np.uint8)
        for i,z in enumerate(pv): o[i//c0*480:i//c0*480+480,i%c0*270:i%c0*270+270]=z
        Image.fromarray(o).save(f'{B}ver-{id}.jpg',quality=84);print(' | '.join(t for _,t in tab));return
    O.end();N=int(tot/FPS*SR);from final_sfx import mezcla
    mix=mezcla(S,pal,fin,N,C['mus'],v);wv=wave.open(f'{B}{id}-a.wav','wb');wv.setnchannels(1);wv.setsampwidth(2);wv.setframerate(SR);wv.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes());wv.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{B}{id}-v.mp4','-i',f'{B}{id}-a.wav','-filter_complex',f"[0:v]subtitles={B}{id}.ass:fontsdir={F}[v];[1:a]loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]",'-map','[v]','-map','[a]','-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{B}corto-{id}.mp4'],check=True);print('listo',id)
if __name__=='__main__': render(sys.argv[1],sys.argv[2]=='ver')
