import sys, wave
_l=open('lib.py').read().replace('W,H=1920,1080','W,H=1080,1920')
_s=open('scenes.py').read(); _s=_s[:_s.index('# ---------- tarjetas')].replace("exec(open('lib.py').read())","exec(_l)").replace("size=1000,pos=(1080,40)","size=1150,pos=(-35,330)")
exec(_s); exec(open('shots.py').read())
for k,a,b in [('bsc',(214,170,0),(60,48,6)),('eme',(0,62,160),(124,132,146)),('idv',(16,34,84),(60,112,176))]: BGS[k]=clubbg(a,b); COL[k]={'bsc':(255,212,0),'eme':(40,110,220),'idv':(90,140,220)}[k]
EC=R+'lotes/img/escudos/'
CR.update({'bsc':EC+'Barcelonasc.png','eme':EC+'emelec.png','idv':EC+'independiente-del-valle.png'})
MX=940
def flash(f,i): return cv2.addWeighted(f,1-0.25*(3-i),np.full_like(f,255),0.25*(3-i),0) if i<3 else f
def tag(f):
    if not hasattr(tag,'a'):
        im=Image.new('RGBA',(560,64),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([0,0,559,63],14,fill=GV,outline=BLK,width=4); d.text((280,32),'INFORME ESPECIAL',font=ANT(36),fill=BLK,anchor='mm'); tag.a=rgba(im)
    put(f,tag.a,W//2,150)
def head(sp,size=130): 
    ls=wrap(sp['h'],size,MX); return txt(ls,size,sp.get('hc',YEL),MX,st=9),(txt(wrap(sp['s'],50,MX),50,WH,MX,INT,5) if sp.get('s') else None)
def dh(f,hd,sb,y,t,mode='zoom'):
    if mode=='zoom': put(f,hd,W//2,y,1+0.7*(1-eo(t,0.05,0.2)),eo(t,0.03,0.1))
    else: put(f,hd,W//2,y-(1-eo(t,0.05,0.25))*900)
    if sb is not None: put(f,sb,W//2,y+hd.shape[0]//2+sb.shape[0]//2-22,1,eo(t,0.28,0.2))
def v_tv(o,d,sp):
    ww,wh=1000,800; fr0=frames(sp['c'],sp['ts'],d,(ww,wh),1,sp.get('crop','def')); b=np.array(BGS[sp['bg']]); hd,sb=head(sp,120 if len(wrap(sp['h'],120,MX))==1 else 100); cd=cred(CLI[sp['c']][1]); cs=[cre(k,230) for k in sp.get('cr',[])]
    fm=np.zeros((wh+24,ww+24,4),np.uint8); fm[...,:3]=COL[sp['col']]; fm[...,3]=255; wy=770 if not cs else 830
    for i,im in enumerate(fr0):
        t=i/FPS; f=zoom(b,1+0.06*t/d); im=zoom(im,1+0.08*t/d)
        if t>d*0.55: im=zoom(im,1.17)
        fm[12:-12,12:-12,:3]=im; s=0.75+0.25*eo(t,0,0.25); put(f,fm,W//2,wy,s if s<0.995 else 1); put(f,cd,W//2,wy+wh//2-40,1,eo(t,0.2,0.2))
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*280,305,max(0,pop(t,0.1+0.1*j)))
        dh(f,hd,sb,1258+hd.shape[0]//2,t,'drop'); tag(f); o.w(flash(f,i))
def v_full(o,d,sp):
    fr0=frames(sp['c'],sp['ts'],d,(W,H),1,None); hd,sb=head(sp,150); cd=cred(CLI[sp['c']][1]); cs=[cre(k,220) for k in sp.get('cr',[])]; g=np.ones((H,1,1),np.float32); g[1050:]=np.linspace(1,0.45,H-1050)[:,None,None]
    for i,im in enumerate(fr0):
        t=i/FPS; im=zoom(im,1+0.09*t/d)
        if t>d*0.55: im=zoom(im,1.16)
        f=(im*g).astype(np.uint8); dh(f,hd,sb,1290,t); put(f,cd,W//2,1690)
        for j,c in enumerate(cs): put(f,c,170+j*240,400,max(0,pop(t,0.1)))
        tag(f); o.w(flash(f,i))
def v_crest(o,d,sp):
    b=np.array(BGS[sp['bg']]); ks=sp['cr']; cs=[cre(k,{1:620,2:400,3:300}[len(ks)]) for k in ks]; hd,sb=head(sp,130); mid=txt([sp['mid']],150,YEL,400,st=8) if sp.get('mid') else None
    for i in range(int(round(d*FPS))):
        t=i/FPS; f=zoom(b,1+0.1*t/d)
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*(480 if len(cs)==2 else 330),720 if mid is None else 640,pop(t,0.1*j)*(1+0.05*t/d))
        if mid is not None: put(f,mid,W//2,950,1+0.8*(1-eo(t,0.25,0.2)),eo(t,0.22,0.1))
        dh(f,hd,sb,1220,t); tag(f)
        if 0.24<t<0.42: f=np.roll(f,7*(-1)**i,0)
        o.w(f)
def v_big(o,d,sp):
    fr0=frames(sp['c'],sp['ts'],d,(270,480)); col=np.array(COL[sp['col']],np.float32)*0.55; hd,sb=head(sp,200); lg=np.array(LOGO.resize((980,980))); lg[...,3]=(lg[...,3]*0.2).astype(np.uint8)
    for i,im in enumerate(fr0):
        t=i/FPS; im=(cv2.GaussianBlur(im,(0,0),2)*0.55+col*0.62).clip(0,255).astype(np.uint8); f=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC); put(f,lg,W//2,830); dh(f,hd,sb,880,t,sp.get('e','drop')); tag(f); o.w(f)
def v_wall(o,d,sp):
    b=np.array(BGS['guineo']); cs=[cre(k,190) for k in WALL]; hd,sb=head(sp,180); band=np.zeros((hd.shape[0]+(90 if sb is not None else 0),W,4),np.uint8); band[...,:3]=(14,60,16); band[...,3]=230
    for i in range(int(round(d*FPS))):
        t=i/FPS; f=zoom(b,1+0.06*t/d)
        for j,c in enumerate(cs): r,q=divmod(j,4); put(f,c,150+q*260,300+r*205-(1-eo(t,0.03*((j*7)%24),0.2))*900)
        if t>0.75: put(f,band,W//2,830+(40 if sb is not None else 0)); dh(f,hd,sb,830,t-0.75)
        tag(f); o.w(f)
def v_img(o,d,sp):
    a=np.array(Image.open(IMG[sp['i']]).convert('RGB').crop((10,14,1062,1906)).resize((1180,2122))); hd,sb=head(sp,140); cs=[cre(k,260) for k in sp.get('cr',[])]; n=int(round(d*FPS))
    for i in range(n):
        u=i/n; t=i/FPS; x=int(100*u); y=int(200*(1-u)); f=a[y:y+H,x:x+W].copy(); f[1000:]=(f[1000:]*np.linspace(1,0.5,H-1000)[:,None,None]).astype(np.uint8)
        for c in cs: put(f,c,W//2,430,max(0,pop(t,0.1)))
        dh(f,hd,sb,1260,t); tag(f); o.w(flash(f,i))
def v_sino(o,d,sp):
    b=np.array(BGS['guineo']); hd,_=head(sp,130); bt=[]
    for tx,c in (('SÍ',(40,200,90)),('NO',(225,45,45))):
        im=Image.new('RGBA',(420,300),(0,0,0,0)); q=ImageDraw.Draw(im); q.rounded_rectangle([6,6,413,293],40,fill=c,outline=WH,width=10); q.text((210,150),tx,font=ANT(190),fill=WH,anchor='mm',stroke_width=6,stroke_fill=BLK); bt.append(rgba(im))
    p=sp.get('p',0)
    for i in range(int(round(d*FPS))):
        t=i/FPS; f=zoom(b,(1.0 if not p else 1.1)+0.08*t/d); put(f,hd,W//2,560,(1+0.7*(1-eo(t,0,0.2))) if not p else 1.06)
        for j,c in enumerate(bt):
            s=pop(t,0.15+0.12*j) if not p else 1+0.12*abs(math.sin(t*6+j*1.57)); put(f,c,300+j*480,1000,max(0,s))
        tag(f); o.w(f)
def v_sig(o,d,sp):
    b=np.array(BGS['guineo']); lg=rgba(LOGO.resize((560,560))); hd=txt(['SIGUE A','GUINEO COMUNICACIONES'],110,YEL,MX,st=8); sb=txt(wrap(sp['s'],56,900),56,WH,MX,INT,5)
    for i in range(int(round(d*FPS))):
        t=i/FPS; f=zoom(b,1+0.1*t/d); put(f,lg,W//2,620,max(0,pop(t))*(1+0.05*t/d)); dh(f,hd,sb,1080,t,'drop'); tag(f); o.w(f)
def portada(sp):
    pp=sp.get('img')
    if not pp:
        pp='/tmp/t/pp.png'; subprocess.run(['ffmpeg','-v','error','-y','-ss',str(sp['ts']),'-i',CD+CLI[sp['c']][0],'-frames:v','1',pp],check=True)
    im=Image.open(pp).convert('RGB')
    x,y,w,h=sp['crop']; im=im.crop((x,y,x+w,y+h)); back=ImageOps.fit(im,(W,H)).filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*0.55)); 
    ph=im.resize((W,int(W*h/w)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,90,2)); py=sp['py']; m=Image.new('L',ph.size,255); py=sp['py']
    md=ImageDraw.Draw(m)
    if True:
        for k in range(90): md.line([(0,k),(W,k)],fill=int(255*k/90)); md.line([(0,ph.height-1-k),(W,ph.height-1-k)],fill=int(255*k/90))
    back.paste(ph,(0,py),m) ; f=np.array(back); f[1100:]=(f[1100:]*np.linspace(1,0.35,H-1100)[:,None,None]).astype(np.uint8)
    # titular en bloque del color del club
    ls=sp['tit']; s=150; F=ANT(s); q=ImageDraw.Draw(Image.new('L',(4,4)))
    while max(q.textlength(l,font=F) for l in ls)>900: s-=4; F=ANT(s)
    lh=int(s*1.22); bx=Image.new('RGBA',(1000,lh*len(ls)+50),(0,0,0,0)); d=ImageDraw.Draw(bx); d.rounded_rectangle([0,0,999,bx.height-1],24,fill=sp['cb']+(255,),outline=sp.get('ob',WH)+(255,),width=8)
    for i,l in enumerate(ls): d.text((500,25+lh*i+lh//2),l,font=F,fill=sp['cols'][i],anchor='mm',stroke_width=5 if sp['cols'][i]!=BLK else 0,stroke_fill=BLK)
    by=1290; put(f,rgba(bx),W//2,by)
    for j,k in enumerate(sp.get('cr',[])): put(f,cre(k,230),W//2+(j-(len(sp['cr'])-1)/2)*290,1665)
    tag(f); return f
def v_port(o,d,sp):
    f0=PORT[sp['k']]
    for i in range(int(round(d*FPS))): o.w(zoom(f0,1+0.05*i/(d*FPS)))
V={'tv':v_tv,'full':v_full,'crest':v_crest,'big':v_big,'wall':v_wall,'img':v_img,'sino':v_sino,'sig':v_sig,'port':v_port}
PSP={'atrapados':dict(c='nac',ts=11.2,crop=(0,0,576,1024),py=170,tit=['DE CAMPEONES','A SEGUNDA'],cols=[WH,YEL],cb=(196,18,44),cr=['akd','nac']),
 'embudo':dict(img='/home/claude/pir/clips/piramide-ia.png',crop=(760,0,1060,1080),py=190,tit=['222 CLUBES','SOLO 2 SUBEN'],cols=[YEL,WH],cb=(20,92,28),cr=['pat','agu']),
 'seriec':dict(c='egas',ts=33,crop=(380,0,540,720),py=200,tit=['LA SERIE C','“MUY PELIGROSA”'],cols=[WH,YEL],cb=(16,44,110),cr=['lp','fef'])}

def v(kk,**p): return (kk,p)
RESP=(521.8,527.0)
CORTOS={
'atrapados':([(88.16,94.0),(94.3,99.15),(99.66,104.0),(104.7,113.45),(126.92,131.8),RESP],[
 (88.16,v('port',k='atrapados')),(89.0,v('tv',c='fest',ts=0.6,h='CAMPEÓN NACIONAL',cr=['akd'],col='akd',bg='akd')),(89.8,v('crest',cr=['akd'],bg='akd',h='A SEGUNDA EN 2016',s='por deudas')),(91.8,v('tv',c='hin',ts=18,h='AL FÚTBOL AMATEUR',cr=['akd'],col='akd',bg='akd')),
 (94.3,v('tv',c='fest',ts=5.6,h='2026: LOS CHULLAS',cr=['akd'],col='akd',bg='akd')),(95.72,v('crest',cr=['akd','dun'],mid='7-0',bg='akd',h='GOLEADA EN TULCÁN')),(97.6,v('tv',c='hin',ts=5.8,h='...Y ELIMINADOS',cr=['akd'],col='akd',bg='akd')),
 (99.66,v('full',c='inv',ts=0.4,h='UN AÑO ANTES')),(101.4,v('full',c='inv',ts=9,h='INVASIÓN')),(102.8,v('crest',cr=['akd','min'],mid='1-1',bg='akd',h='CLASIFICÓ MINEROS',s='global 1-2')),
 (104.7,v('crest',cr=['nac'],bg='nacional',h='EL NACIONAL')),(105.9,v('tv',c='nac',ts=33.4,h='ÚNICO BI-TRICAMPEÓN',cr=['nac'],col='nac',bg='nacional',crop=(0,430,576,461))),(107.1,v('tv',c='nac',ts=10.2,h='1.er DESCENSO',s='a Segunda',col='nac',bg='nacional',crop=(0,0,576,461))),(109.12,v('tv',c='nac',ts=19.7,h='EN 64 AÑOS',cr=['nac'],col='nac',bg='nacional')),(111.12,v('full',c='nac',ts=4.2,h='EMPLEADOS Y JUGADORES')),(112.6,v('full',c='nac',ts=30.7,h='SIN COBRAR')),
 (126.92,v('big',c='fest',ts=8.5,h='PICHINCHA 2027',col='liga')),(128.1,v('crest',cr=['akd','nac'],mid='VS.',bg='nacional',h='¿CLÁSICO EN SEGUNDA?')),(130.0,v('tv',c='fest',ts=11.4,h='EN EL MISMO TORNEO',cr=['akd','nac'],col='akd',bg='akd')),
 (521.8,v('sino',h='¿LOS VES DE VUELTA EN PRIMERA?')),(523.6,v('sig',s='Informe completo en nuestro YouTube'))]),
'embudo':([(9.5,13.45),(47.42,59.35),(59.8,64.4),(0.0,5.2),(5.5,9.1),(13.86,14.82),RESP],[
 (9.5,v('port',k='embudo')),(10.46,v('wall',h='+200 CLUBES',s='cada año')),(12.1,v('crest',cr=['pat','agu'],bg='guineo',h='SOLO 2 SUBEN')),
 (47.42,v('big',c='ini',ts=11,h='48 CLUBES',s='fase nacional 2026',col='liga')),(49.6,v('tv',c='min',ts=24.5,h='8 HEXAGONALES',cr=['min','akd'],col='bokeh',bg='guineo')),(51.9,v('big',c='gol',ts=20,h='PASAN 16',col='guineo',e='zoom')),(53.5,v('tv',c='gol',ts=19.6,h='4 CUADRANGULARES',col='pat',bg='patria')),(55.46,v('big',c='copa',ts=15,h='SOLO LOS LÍDERES',col='liga')),(56.7,v('tv',c='cierre',ts=7.2,h='CUADRANGULAR FINAL',col='bokeh',bg='guineo')),(58.1,v('crest',cr=['pat','agu'],bg='agua',h='LOS 2 QUE SUBIERON')),
 (59.8,v('tv',c='ini',ts=57,h='LLEGAR HASTA AHÍ...',col='bokeh',bg='guineo')),(61.4,v('big',c='min',ts=20,h='22 PARTIDOS',s='solo en la fase nacional',col='guineo',e='zoom')),(63.05,v('img',i='bus',h='+ LOS PROVINCIALES')),
 (0.0,v('tv',c='gol',ts=12.2,h='PATRIA: 56 AÑOS',cr=['pat'],col='pat',bg='patria')),(1.7,v('tv',c='gol',ts=31.2,h='VOLVIÓ A LA B',cr=['pat'],col='pat',bg='patria')),(3.24,v('crest',cr=['agu'],bg='agua',h='RÍO AGUARICO')),(4.4,v('img',i='selva',h='EN SOLO 4 AÑOS',cr=['agu'])),
 (5.5,v('tv',c='copa',ts=15.2,h='UNOS FESTEJAN',col='pat',bg='patria')),(6.8,v('crest',cr=['akd','nac'],bg='akd',h='LA AKD Y EL ROJO')),(8.16,v('full',c='inv',ts=9.2,h='ATRAPADOS')),
 (13.86,v('sino',h='¿ES UN SISTEMA JUSTO?')),(521.8,v('sino',h='¿ES UN SISTEMA JUSTO?',p=1)),(523.6,v('sig',s='Informe completo en nuestro YouTube'))]),
'seriec':([(258.4,264.65),(264.86,272.35),(272.6,276.95),(277.3,281.3),(281.7,292.45),(520.0,521.5),RESP],[
 (258.4,v('port',k='seriec')),(259.4,v('big',c='ini',ts=11,h='NO ES NUEVA',col='liga')),(260.5,v('crest',cr=['lp','fef'],bg='liga',h='PROPUESTA FORMAL',s='30/12/2024')),(262.6,v('tv',c='egas',ts=9,h='LLEGÓ A LA FEF',cr=['fef'],col='egas',bg='egas')),
 (264.86,v('big',c='gol',ts=20,h='18 EQUIPOS',col='guineo')),(266.05,v('big',c='min',ts=20,h='TODOS CONTRA TODOS',col='liga',e='zoom')),(267.6,v('big',c='cierre',ts=12.4,h='USD 50.000',s='al año por club',col='red')),(269.7,v('tv',c='min',ts=17.5,h='PARA ÁRBITROS Y COMISARIOS',col='bokeh',bg='guineo')),(271.4,v('big',c='cierre',ts=13.5,h='CADA CLUB PAGABA',col='guineo',e='zoom')),
 (272.6,v('big',c='ini',ts=34,h='10 CLUBES FIRMARON',col='guineo')),(274.2,v('crest',cr=['bsc'],bg='bsc',h='BARCELONA')),(275.3,v('crest',cr=['eme'],bg='eme',h='EMELEC')),(275.82,v('crest',cr=['idv'],bg='idv',h='INDEPENDIENTE')),
 (277.3,v('crest',cr=['lp'],bg='liga',h='MIGUEL ÁNGEL LOOR',s='presidente de LigaPro')),(278.4,v('big',c='olm',ts=12,h='BAJAR A SEGUNDA',col='red')),(279.8,v('big',c='olm',ts=9,h='ES “DESAPARECER”',s='prácticamente, según Loor',col='red',e='zoom')),
 (281.7,v('tv',c='egas',ts=26,h='FRANCISCO EGAS',s='presidente de la FEF',cr=['fef'],col='egas',bg='egas')),(284.0,v('tv',c='egas',ts=12,h='“MUY PELIGROSA”',cr=['fef'],col='red',bg='red')),(286.3,v('tv',c='egas',ts=40,h='RECHAZÓ LA IDEA',cr=[],col='egas',bg='egas')),(287.9,v('big',c='ini',ts=11,h='CUPOS A DEDO, NO',col='red')),(289.6,v('big',c='cierre',ts=13,h='NI POR PAGAR',col='liga',e='zoom')),(290.5,v('crest',cr=['lp','fef'],bg='red',h='SE CAYÓ')),
 (520.0,v('sino',h='¿NECESITAMOS UNA SERIE C?')),(521.8,v('sino',h='¿NECESITAMOS UNA SERIE C?',p=1)),(523.6,v('sig',s='Informe completo en nuestro YouTube'))])}
SH={'tv':'whoosh','full':'hit','crest':'thud','big':'thud','wall':'whoosh','img':'whoosh','sino':'thud','sig':'thud'}
