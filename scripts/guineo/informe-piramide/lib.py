import json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
R='/home/claude/moneyprinterturbo/'; F=R+'scripts/guineo/fonts/'; E=R+'lotes/img/escudos/'
L='/mnt/user-data/uploads/Downloads/claude-descargas/listos/'; U='/mnt/user-data/uploads/'
W,H=1920,1080; FPS=25
BLK=(0,0,0); WH=(255,255,255); GV=(120,200,40); YEL=(255,212,0); BLUE=(31,111,197); PLOMO=(140,146,155)
GRN=(22,200,110); RED=(230,45,45); DARK=(14,14,14)
def fo(n,s): return ImageFont.truetype(F+n,s)
ANT=lambda s:fo('Anton.ttf',s); INT=lambda s:fo('InterDisplay-Black.otf',s)
def T(d,xy,t,f,fill=WH,a='mm',st=0,sf=BLK): d.text(xy,t,font=f,fill=fill,anchor=a,stroke_width=st,stroke_fill=sf)
def crest(n,s):
    im=Image.open(E+n).convert('RGBA'); im.thumbnail((s,s)); return im
def paste_c(im,n,cx,cy,s):
    c=crest(n,s); im.paste(c,(cx-c.width//2,cy-c.height//2),c)
NOCH=[False]
def chrome(im,concl=False):
    if NOCH[0]:
        im.info['concl']=concl; return im
    d=ImageDraw.Draw(im); acc=BLK if concl else GV
    d.rectangle([0,0,W,8],fill=YEL if concl else GV)
    d.rounded_rectangle([40,36,700,92],14,fill=acc,outline=YEL if concl else BLK,width=3)
    T(d,(370,64),'INFORME ESPECIAL · LA PIRÁMIDE ROTA',INT(30),YEL if concl else BLK)
    T(d,(W-50,64),'GUINEO COMUNICACIONES',INT(28),WH,'rm',st=3)
    return im
LAST=[None]; THEME=[None]
def th(n): THEME[0]=None if n is None else '/home/claude/arte/'+n+'.png'
def bg(col=DARK,col2=None,split=False):
    im=Image.open(THEME[0]).convert('RGB') if (col==DARK and not col2 and THEME[0]) else Image.new('RGB',(W,H),col); LAST[0]=im.copy()
    if col2:
        d=ImageDraw.Draw(im); d.polygon([(1250,0),(W,0),(W,H),(1050,H)] if not split else [(0,0),(700,0),(880,H),(0,H)],fill=col2)
    LAST[0]=im.copy(); return im
def photo(p,dark=120,box=None):
    ph=Image.open(p).convert('RGB')
    if box: ph=ph.crop(box)
    ph=ImageOps.fit(ph,(W,H)); im=Image.blend(ph,Image.new('RGB',(W,H),BLK),dark/255); LAST[0]=im.copy(); return im
def gauge(im,cx,cy,r,val,nc=WH):
    d=ImageDraw.Draw(im)
    for i in range(60):
        c=tuple(int(RED[k]+(GRN[k]-RED[k])*i/59) for k in range(3)); d.arc([cx-r,cy-r,cx+r,cy+r],180+i*3,183.5+i*3,fill=c,width=44)
    a=math.radians(180+val*180); d.line([cx,cy,cx+math.cos(a)*(r-20),cy+math.sin(a)*(r-20)],fill=nc,width=14); d.ellipse([cx-22,cy-22,cx+22,cy+22],fill=nc)
    T(d,(cx-r,cy+46),'QUIEBRA',INT(28),RED); T(d,(cx+r,cy+46),'ÉXITO',INT(28),GRN)
def title(txt,sub=None,col=GV,bgc=DARK):
    im=bg(bgc); d=ImageDraw.Draw(im); T(d,(W//2,470),txt,ANT(150),col)
    if sub: T(d,(W//2,620),sub,INT(48))
    return chrome(im)
def stat(big,small,crestn=None,col=YEL,bgc=DARK,photo_p=None):
    im=photo(photo_p,170) if photo_p else bg(bgc); d=ImageDraw.Draw(im)
    if crestn: paste_c(im,crestn,W//2,300,260)
    T(d,(W//2,560 if crestn else 450),big,ANT(170),col,st=4); T(d,(W//2,700 if crestn else 610),small,INT(52),WH,st=3)
    return chrome(im)
# ---- fichas (club colors) ----
CL={'brighton':((0,87,184),WH,'brighton.png','BRIGHTON','2009 → Premier 2017 → Europa',0.9,'ÉXITO 1 DE 5'),
 'girona':((205,20,40),WH,None,'GIRONA','City Football Group · 3.º en LaLiga',0.85,'ÉXITO 2 DE 5'),
 'atletico':((203,53,36),WH,'atletico-madrid.png','ATLÉTICO DE MADRID','SAD desde 1992 · 2 Ligas con Simeone',0.88,'ÉXITO 3 DE 5'),
 'botafogo':(BLK,(40,40,40),'botafogo.png','BOTAFOGO','Libertadores + Brasileirão 2024',0.95,'ÉXITO 4 DE 5'),
 'uc':((0,85,165),WH,'u-catolica-chile.png','U. CATÓLICA (CHILE)','Cruzados SADP · tetracampeón 2018–2021',0.85,'ÉXITO 5 DE 5'),
 'warriors':((29,66,138),(255,199,44),None,'GOLDEN STATE WARRIORS','4 títulos NBA · vale +9.000 millones',0.95,'OTRO DEPORTE: ÉXITO'),
 'botafogo2':(BLK,(40,40,40),'botafogo.png','BOTAFOGO','Recuperación judicial · descenso 2026',0.05,'FRACASO 1 DE 5'),
 'parma':((255,215,0),(0,51,153),'parma.png','PARMA','Quiebra 2015 · a la 4.ª categoría',0.1,'FRACASO 2 DE 5'),
 'rangers':((0,51,160),WH,None,'RANGERS','Comprado por 1 libra · liquidado en 2012',0.08,'FRACASO 3 DE 5'),
 'bury':((0,40,110),WH,None,'BURY FC','1885–2019 · expulsado de la liga',0.03,'FRACASO 4 DE 5'),
 'malaga':((0,145,210),WH,'malaga.png','MÁLAGA','Champions 2013 → 3.ª división',0.08,'FRACASO 5 DE 5'),
 'sonics':((0,101,58),(255,194,32),None,'SEATTLE SUPERSONICS','Vendidos en 2006 · mudados en 2008',0.05,'OTRO DEPORTE: FRACASO')}
WIN=(90,230,1150,826)
def ficha(k,clip_side=True):
    c1,c2,cr,name,sub,g,lab=CL[k]; fail=g<0.5
    im=bg(c1,c2,split=fail); d=ImageDraw.Draw(im)
    d.rectangle([0,110,W,168],fill=RED if fail else GRN); T(d,(W//2,139),lab,INT(38),WH if fail else BLK)
    # info column
    x=380 if fail else 1540
    lum=sum(c2)/3 if not fail else sum(c2 if False else WH)/3
    tc = c1 if c1!=WH and sum(c1)>0 else (c2 if sum(c2)<600 else BLK)
    if k in('botafogo','botafogo2'): tc=WH
    side=c2 if fail else (c2 if True else c1)
    tx=BLK if sum(side)>420 else WH
    if fail and sum(c1)>420 and sum(c2)>420: tx=BLK
    tc = tc if abs(sum(tc)-sum(side))>200 else tx
    if cr: paste_c(im,cr,x,330,220)
    else: d.rounded_rectangle([x-150,240,x+150,420],30,outline=tc,width=6); T(d,(x,330),''.join(p[0] for p in name.replace('.','').split()[:3]),ANT(110),tc)
    nf=ANT(80 if len(name)<12 else 56); T(d,(x,500),name,nf,tc)
    T(d,(x,570),sub,INT(28 if len(sub)<34 else 24),tx)
    gauge(im,x,790,150,g,nc=tx)
    return chrome(im), (fail, c2 if k!='bury' else (0,40,110))
def window_pos(fail): return (1000,230,1840,702) if fail else (90,230,930,702)
# ---- special graphics ----
def deudas(hl):
    im=photo(R+'lotes/img/emelec-estadio.png',190); d=ImageDraw.Draw(im)
    T(d,(W//2,200),'LO QUE DEBEN LOS GRANDES',ANT(90),GV)
    rows=[('Barcelonasc.png','BARCELONA SC',53,'53 millones',YEL),('emelec.png','EMELEC',40,'36–40 millones',BLUE),('liga-de-quito.png','LIGA DE QUITO',30,'30 millones',WH)]
    for i,(c,n,v,t,col) in enumerate(rows[:hl]):
        y=320+i*175; paste_c(im,c,220,y+70,130); T(d,(320,y+30),n,INT(40),WH,'lm')
        d.rounded_rectangle([320,y+70,320+v*22,y+130],12,fill=col); T(d,(340+v*22,y+100),t,ANT(56),WH,'lm')
    return chrome(im)
def portada():
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    d.polygon([(0,0),(1060,0),(860,H),(0,H)],fill=(250,205,0)); d.polygon([(0,0),(140,0),(0,140)],fill=BLK)
    d.polygon([(1060,0),(W,0),(W,H),(860,H)],fill=BLUE); d.polygon([(W,0),(W-140,0),(W,140)],fill=PLOMO)
    paste_c(im,'Barcelonasc.png',430,380,400); paste_c(im,'emelec.png',1490,380,400)
    d.rectangle([0,640,W,860],fill=BLK); d.rectangle([0,640,W,650],fill=GV); d.rectangle([0,850,W,860],fill=GV)
    T(d,(W//2,725),'¿SALVACIÓN O CONDENA?',ANT(140),GV); T(d,(W//2,815),'Barcelona, Emelec y las Sociedades Anónimas Deportivas',INT(40))
    return chrome(im)
def versus(a,b,txt):
    im=bg(DARK); d=ImageDraw.Draw(im); d.rectangle([0,0,W//2,H],fill=(250,205,0)); d.rectangle([W//2,0,W,H],fill=BLUE)
    paste_c(im,'Barcelonasc.png',W//4,420,330); paste_c(im,'emelec.png',3*W//4,420,330)
    d.rounded_rectangle([W//2-520,700,W//2+520,820],20,fill=BLK); T(d,(W//2,760),txt,ANT(80),GV)
    return chrome(im)
def balanza(lt,lv,rt,rv,photo_p=None,lc=BLUE,rc=RED):
    im=photo(photo_p,200) if photo_p else bg(DARK); d=ImageDraw.Draw(im)
    d.line([560,300,1360,300],fill=WH,width=10); d.polygon([(960,300),(930,560),(990,560)],fill=WH)
    for x,t1,t2,col,yy in ((560,lt,lv,lc,500),(1360,rt,rv,rc,420)):
        d.line([x,300,x,yy-70],fill=WH,width=4); d.rounded_rectangle([x-260,yy-70,x+260,yy+120],20,fill=col)
        T(d,(x,yy-15),t1,INT(40)); T(d,(x,yy+60),t2,INT(100) if t2=='∞' else ANT(64))
    return chrome(im)
def medidor():
    im=photo(R+'lotes/img/emelec-estadio.png',200); d=ImageDraw.Draw(im); paste_c(im,'emelec.png',W//2,300,220)
    T(d,(W//2,520),'107 de 2.727 socios',ANT(110),WH); T(d,(W//2,620),'1.ª asamblea de Emelec · se necesitaban 1.364',INT(40),PLOMO)
    d.rounded_rectangle([360,700,1560,760],24,outline=WH,width=5); d.rounded_rectangle([366,706,366+int(1188*107/2727),754],20,fill=BLUE)
    return chrome(im)
def bars_bsc():
    im=bg(DARK); d=ImageDraw.Draw(im); paste_c(im,'Barcelonasc.png',300,500,300)
    T(d,(560,300),'PRESUPUESTO DEL ÍDOLO',ANT(70),YEL,'lm')
    for i,(lab,v) in enumerate((('2025',13),('2026',6))):
        y=430+i*170; T(d,(560,y),lab,INT(44),WH,'lm'); d.rounded_rectangle([700,y-40,700+v*60,y+40],14,fill=YEL); T(d,(730+v*60,y),f'{v} millones',ANT(64),WH,'lm')
    return chrome(im)
def escalera(hl):
    im=bg(DARK); d=ImageDraw.Draw(im); T(d,(W//2,200),'LOS 5 PASOS PARA SER SAD',ANT(80),GV)
    for i,t in enumerate(['AUDITORÍA','VOTACIÓN','CAPITAL','PERMISOS','REGISTRO']):
        x=180+i*330; y=760-i*90; on=i==hl
        d.rounded_rectangle([x,y,x+300,y+100],16,fill=GV if on else (50,50,50)); T(d,(x+150,y+50),f'{i+1}. {t}',INT(34),BLK if on else WH)
    return chrome(im)
def icon_card(lines,col=GV):
    im=bg(DARK); d=ImageDraw.Draw(im)
    for i,(a,b) in enumerate(lines):
        y=300+i*190; d.rounded_rectangle([300,y,1620,y+150],24,fill=(30,30,30),outline=col,width=4)
        T(d,(380,y+75),a,ANT(80),col,'lm'); T(d,(620,y+75),b,INT(46),WH,'lm')
    return chrome(im)
def texto(t1,t2=None,col=GV,photo_p=None,box=None):
    im=photo(photo_p,150,box) if photo_p else bg(DARK); d=ImageDraw.Draw(im)
    T(d,(W//2,440),t1,ANT(110),col,st=4)
    if t2: T(d,(W//2,580),t2,INT(48),WH,st=3)
    return chrome(im)
def foto_credito(p,cred,box=None,txt=None):
    im=photo(p,40,box); d=ImageDraw.Draw(im)
    if txt: d.rounded_rectangle([60,760,60+len(txt)*30,850],16,fill=BLK); T(d,(90,805),txt,ANT(60),GV,'lm')
    d.rectangle([W-430,120,W-40,168],fill=BLK); T(d,(W-60,144),cred,INT(24),WH,'rm')
    return chrome(im)
def candado():
    im=Image.new('RGB',(W,H)); a=photo(R+'lotes/img/bsc-urna.png',140).crop((0,0,W//2,H)); b=photo(R+'lotes/img/emelec-estadio.png',140).crop((W//2,0,W,H))
    im.paste(a,(0,0)); im.paste(b,(W//2,0)); d=ImageDraw.Draw(im)
    for cx in (W//4,3*W//4):
        d.rounded_rectangle([cx-110,430,cx+110,640],24,fill=YEL if cx<W//2 else BLUE,outline=BLK,width=6); d.arc([cx-80,300,cx+80,470],180,360,fill=WH,width=26); d.line([cx+80,385,cx+80,330],fill=BLK,width=0)
    T(d,(W//4,720),'MONUMENTAL',ANT(80),WH,st=4); T(d,(3*W//4,720),'CAPWELL',ANT(80),WH,st=4)
    T(d,(W//2,200),'SIN CANDADO EN LA LEY',ANT(90),GV,st=4)
    return chrome(im)
def dentons():
    im=bg((245,245,245)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([260,220,1660,800],20,fill=WH,outline=(200,200,200),width=3)
    T(d,(320,300),'Dentons Paz Horowitz · 1 de julio de 2026',INT(34),(90,90,90),'lm')
    T(d,(320,420),'"...la titularidad de',ANT(80),BLK,'lm'); T(d,(320,530),'activos estratégicos"',ANT(80),BLK,'lm')
    d.rectangle([320,585,1180,600],fill=GV)
    T(d,(320,700),'Fuente: dentons.com',INT(30),(90,90,90),'lm')
    return chrome(im)
def concl(i):
    im=Image.open('/home/claude/moneyprinterturbo/lotes/img/fondos/rayos-amarillos.png').convert('RGB'); d=ImageDraw.Draw(im); d.rectangle([0,230,W,600],fill=BLK)
    T(d,(W//2,310),'CONCLUSIÓN',INT(50),YEL); T(d,(W//2,450),'UNA SAD NO SALVA NI HUNDE:',ANT(100),YEL); T(d,(W//2,690),'ACELERA LO QUE YA EXISTE',ANT(110),BLK)
    if i>0:
        for k,(t,c) in enumerate((('PROYECTO SERIO → DESPEGA',GRN),('DUEÑO AVENTURERO → SE ESTRELLA',RED))):
            d.rounded_rectangle([260+k*720,790,940+k*720,870],20,fill=BLK); T(d,(600+k*720,830),t,INT(32),c)
    return chrome(im,True)
def siono():
    im=Image.open('/home/claude/moneyprinterturbo/lotes/img/fondos/rayos-amarillos.png').convert('RGB'); d=ImageDraw.Draw(im); T(d,(W//2,260),'¿LE CONFIARÍAS TU EQUIPO A UN DUEÑO?',ANT(80),BLK)
    for x,t,c in ((660,'SÍ',GRN),(1260,'NO',RED)): d.rounded_rectangle([x-220,420,x+220,720],40,fill=BLK); T(d,(x,570),t,ANT(180),c)
    return chrome(im,True)
def cierre():
    im=Image.new('RGB',(W,H),BLK); lg=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA'); lg.thumbnail((460,460)); im.paste(lg,(W//2-lg.width//2,170),lg)
    d=ImageDraw.Draw(im); T(d,(W//2,720),'SÍGUENOS PARA MÁS INFORMES COMO ESTE',ANT(70),YEL); T(d,(W//2,800),'@GUINEOCOMUNICACIONES',INT(40))
    return im
