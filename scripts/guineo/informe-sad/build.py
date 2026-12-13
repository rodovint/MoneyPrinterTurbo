import json, math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
R='/home/claude/mpt4/'; F=R+'scripts/guineo/fonts/'; E=R+'lotes/img/escudos/'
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
    d.rounded_rectangle([40,36,560,92],14,fill=acc,outline=YEL if concl else BLK,width=3)
    T(d,(300,64),'INFORME ESPECIAL · SAD',INT(30),YEL if concl else BLK)
    T(d,(W-50,64),'GUINEO COMUNICACIONES',INT(28),WH,'rm',st=3)
    return im
def bg(col=DARK,col2=None,split=False):
    im=Image.new('RGB',(W,H),col)
    if col2:
        d=ImageDraw.Draw(im); d.polygon([(1250,0),(W,0),(W,H),(1050,H)] if not split else [(0,0),(700,0),(880,H),(0,H)],fill=col2)
    return im
def photo(p,dark=120,box=None):
    ph=Image.open(p).convert('RGB')
    if box: ph=ph.crop(box)
    ph=ImageOps.fit(ph,(W,H)); return Image.blend(ph,Image.new('RGB',(W,H),BLK),dark/255)
def gauge(im,cx,cy,r,val,nc=WH):
    d=ImageDraw.Draw(im)
    for i in range(60):
        c=tuple(int(RED[k]+(GRN[k]-RED[k])*i/59) for k in range(3)); d.arc([cx-r,cy-r,cx+r,cy+r],180+i*3,183.5+i*3,fill=c,width=44)
    a=math.radians(180+val*180); d.line([cx,cy,cx+math.cos(a)*(r-20),cy+math.sin(a)*(r-20)],fill=nc,width=14); d.ellipse([cx-22,cy-22,cx+22,cy+22],fill=nc)
    T(d,(cx-r,cy+46),'QUIEBRA',INT(28),RED); T(d,(cx+r,cy+46),'ÉXITO',INT(28),GRN)
def title(txt,sub=None,col=GV,bgc=BLK):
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
    im=Image.new('RGB',(W,H),YEL); d=ImageDraw.Draw(im); d.rectangle([0,230,W,600],fill=BLK)
    T(d,(W//2,310),'CONCLUSIÓN',INT(50),YEL); T(d,(W//2,450),'UNA SAD NO SALVA NI HUNDE:',ANT(100),YEL); T(d,(W//2,690),'ACELERA LO QUE YA EXISTE',ANT(110),BLK)
    if i>0:
        for k,(t,c) in enumerate((('PROYECTO SERIO → DESPEGA',GRN),('DUEÑO AVENTURERO → SE ESTRELLA',RED))):
            d.rounded_rectangle([260+k*720,790,940+k*720,870],20,fill=BLK); T(d,(600+k*720,830),t,INT(32),c)
    return chrome(im,True)
def siono():
    im=Image.new('RGB',(W,H),YEL); d=ImageDraw.Draw(im); T(d,(W//2,260),'¿LE CONFIARÍAS TU EQUIPO A UN DUEÑO?',ANT(80),BLK)
    for x,t,c in ((660,'SÍ',GRN),(1260,'NO',RED)): d.rounded_rectangle([x-220,420,x+220,720],40,fill=BLK); T(d,(x,570),t,ANT(180),c)
    return chrome(im,True)
def cierre():
    im=Image.new('RGB',(W,H),BLK); lg=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA'); lg.thumbnail((460,460)); im.paste(lg,(W//2-lg.width//2,170),lg)
    d=ImageDraw.Draw(im); T(d,(W//2,720),'SÍGUENOS PARA MÁS INFORMES COMO ESTE',ANT(70),YEL); T(d,(W//2,800),'@GUINEOCOMUNICACIONES',INT(40))
    return im
# ================= TIMELINE =================
words=json.load(open('/home/claude/final_words.json')); END=332.95
def find(ph,after=0):
    t=ph.lower().split()
    for i in range(len(words)-len(t)):
        if words[i]['s']<after: continue
        if all(words[i+k]['w'].lower().strip('¿?¡!.,:;"') .startswith(t[k]) for k in range(len(t))): return words[i]['s']
    raise Exception('no '+ph)
CRED={'brighton':'Video: Seagulls Player','girona':'Video: The Guardian','atletico':'Video: beIN Sports','botafogo':'Video: ESPN',
 'uc':'Video: TNT Sports','warriors':'Video: ESPN / NBA','parma':'Video: Il Fatto Quotidiano','rangers':'Video: Goal.com','bury':'Video: Sky News',
 'malaga':'Video: Fox Sports','sonics':'Video: ESPN'}
def src(p): return L+[f for f in os.listdir(L) if p in f and '360p' in f][0]
UCV=U+'547b7d44-ScreenRecording_12-13-2026_11-25-08_1.mov'
CLIPS={'brighton':[(src('BRIGHTON'),200),(src('BRIGHTON'),245)],'girona':[(src('Girona'),11.5),(src('Girona'),17)],
 'atletico':[(src('Atl'),104),(src('Atl'),207)],'botafogo':[(src('FOGAO'),419),(src('FOGAO'),561)],'uc':[(UCV,2.0),(UCV,5.4)],
 'warriors':[(src('FINAL CALL'),1.5),(src('FINAL CALL'),91)],'parma':[(src('Parma'),89),(src('Parma'),69)],'rangers':[(src('Rangers'),72),(src('Rangers'),113)],
 'bury':[(src('Bury'),0.5),(src('Bury'),117)],'malaga':[(src('Malaga'),222),(src('Malaga'),48)],'sonics':[(src('City Left'),159),(src('City Left'),184)]}
BOTA=[U+'4b235b32-image.png',U+'928f1832-image.png',U+'3d9728c7-image.png']
def ficha_vis(k):
    im,(fail,c2)=ficha(k); x0,y0,x1,y1=window_pos(fail); d=ImageDraw.Draw(im)
    d.rectangle([x0-10,y0-10,x1+10,y1+10],fill=c2); d.rectangle([x0,y1+10,x1+10,y1+60],fill=BLK)
    T(d,(x0+14,y1+35),CRED.get(k,'Imágenes: AS TV'),INT(26),WH,'lm'); return im,(x0,y0,x1,y1)
def bota_ficha():
    im,box=ficha_vis('botafogo2'); x0,y0,x1,y1=box
    ph=ImageOps.fit(Image.open(BOTA[0]).convert('RGB').crop((0,0,1334,590)),(x1-x0,y1-y0)); im.paste(ph,(x0,y0)); return im
NOCH[0]=True
S=[]  # (start, [visual,...]) visual = ('img',PIL) | ('clip',key,idx)
def add(t,*v): S.append((t,list(v)))
add(0,('img',portada()))
add(2.4,('img',deudas(2)))
add(find('y la ley'),('img',texto('LEY ORGÁNICA DEL DEPORTE','Vigente desde febrero de 2026')))
add(find('salvación'),('img',title('¿SALVACIÓN O CONDENA?')))
add(find('hoy te'),('img',icon_card([('5','equipos que se salvaron'),('5','equipos que se hundieron'),('1','ley con letra pequeña')])))
add(find('empecemos'),('img',versus(1,1,'SÁBADO 26 DE DICIEMBRE')))
add(find('ese día'),('img',stat('4.068','socios habilitados eligen directiva','Barcelonasc.png',YEL,photo_p=R+'lotes/img/bsc-urna.png')))
add(find('su presupuesto'),('img',bars_bsc()))
add(find('ese mismo'),('img',texto('ASAMBLEA EN EL CAPWELL','El Bombillo vota la transformación',GV,R+'lotes/img/emelec-estadio.png')))
add(find('en la primera'),('img',medidor()))
add(find('esta vez'),('img',texto('2.ª CONVOCATORIA','Se instala con los que asistan')))
add(find('su presidente'),('img',stat('50–60','millones: la operación según José David Jiménez','emelec.png',BLUE)))
add(find('quién pondría'),('img',texto('¿QUIÉN PONE EL DINERO?')))
add(find('qué cambia'),('img',balanza('CLUB','1 socio = 1 voto','SAD','1 acción = 1 voto',lc=GV,rc=(60,60,60))))
add(find('entra'),('img',icon_card([('01','Entra capital privado'),('02','Las cuentas se auditan'),('03','Las ganancias se reparten')])))
add(find('pero el hincha'),('img',texto('EL HINCHA DEJA DE DECIDIR')))
add(find('y una empresa'),('img',texto('¿LEVANTARLA O HUNDIRLA?')))
for k,ph,af in (('brighton','éxito número',70),('girona','número 2',85),('atletico','número 3',95),('botafogo','número 4',110),('uc','número 5',125),('warriors','y fuera',140)):
    add(find(ph,af),('clip',k,0),('clip',k,1))
add(find('ahora la otra'),('img',texto('5 FRACASOS','y 1 de otro deporte',RED)))
t=find('en abril'); im=bota_ficha(); add(t,('img',im),('img',foto_credito(BOTA[1],'Imagen: AS TV',(0,0,1334,590),'DESCENSO 2026')),('img',foto_credito(BOTA[2],'Imagen: TV Globo',(150,60,1334,600))))
for k,ph,af in (('parma','número 2',170),('rangers','número 3',185),('bury','número 4',200),('malaga','número 5',215),('sonics','y fuera',230)):
    add(find(ph,af),('clip',k,0),('clip',k,1))
add(find('entonces'),('img',texto('LA LETRA PEQUEÑA DE LA LEY')))
add(find('en junio',249),('img',texto('JUNIO 2026','Reglamento de la Superintendencia de Compañías')))
add(find('primero',249),('img',escalera(0)))
add(find('con esas',255),('img',escalera(2)))
add(find('y se',255),('img',texto('¿HAY PÉRDIDAS?','Las cubren quienes sigan en el proceso',RED)))
add(find('hay avances'),('img',icon_card([('1','dueño por disciplina, ni directo ni indirecto'),('$','capital abierto a la bolsa')])))
add(find('pero hay'),('img',texto('PERO HAY LETRA PEQUEÑA',None,YEL)))
add(find('la decisión',275),('img',texto('"CONFORME A SU ESTATUTO"','¿2 tercios del padrón o de los presentes?')))
add(find('nadie lo',275),('img',medidor()))
add(find('la prohibición',280),('img',balanza('CLUB','1 reelección','SAD','∞')))
add(find('ninguna',290),('img',candado()))
add(find('hasta el',295),('img',dentons()))
add(find('qué nos'),('img',concl(0)))
add(find('con un proyecto'),('img',concl(1)))
add(find('el 26',318),('img',versus(1,1,'26 DE DICIEMBRE: SU CAPÍTULO')))
add(find('le confiaría'),('img',siono()))
add(find('y síguenos'),('img',cierre()))
# ---- chunks ----
os.makedirs('png',exist_ok=True)
ov=Image.new('RGBA',(W,H),(0,0,0,0)); NOCH[0]=False; chrome(ov).save('png/chrome.png'); oc=Image.new('RGBA',(W,H),(0,0,0,0)); chrome(oc,True).save('png/chrome-c.png')
chunks=[]
for i,(t0,vis) in enumerate(S):
    t1=S[i+1][0] if i+1<len(S) else END; D=t1-t0; n=max(len(vis),math.ceil(D/2.4)); d=D/n
    for j in range(n): chunks.append((t0+j*d,d,vis[j%len(vis)],j))
print(len(S),'escenas',len(chunks),'tomas')
os.makedirs('seg',exist_ok=True); os.makedirs('png',exist_ok=True)
lst=open('seg/list.txt','w'); cache={}
for n,(t0,d,v,j) in enumerate(chunks):
    out=f'seg/{n:04d}.mp4'; lst.write(f"file '{n:04d}.mp4'\n")
    if os.path.exists(out): continue
    enc=['-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-an','-t',f'{d:.3f}',out]
    if v[0]=='img':
        p=f'png/{id(v[1])}.png'
        if not os.path.exists(p): v[1].save(p)
        z=1.05 if j%2==0 else 1.14; sw,sh=int(W*z)//2*2,int(H*z)//2*2
        dx='(iw-1920)*t/%.3f'%d if (j//2)%2==0 else '(iw-1920)*(1-t/%.3f)'%d
        vf=f"scale={sw}:{sh},crop=1920:1080:x='{dx}':y='(ih-1080)/2'"
        co='png/chrome-c.png' if v[1].info.get('concl') else 'png/chrome.png'
        cmd=['ffmpeg','-v','error','-y','-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',p,'-i',co,'-filter_complex',f'[0:v]{vf}[b];[b][1:v]overlay=0:0'] + enc
    else:
        k=v[1]; im,(x0,y0,x1,y1)=ficha_vis(k); p=f'png/f-{k}.png'; im=im.convert('RGBA'); im.alpha_composite(Image.open('png/chrome.png')); im.convert('RGB').save(p); s,ts=CLIPS[k][v[2]]
        ww,wh=x1-x0,y1-y0
        pre="crop=iw:ih*0.8:0:0," if k=="malaga" else ""
        fc=f"[1:v]{pre}scale={int(ww*1.15)}:{int(wh*1.15)}:force_original_aspect_ratio=increase,crop={int(ww*1.15)}:{int(wh*1.15)},crop={ww}:{wh}:x='(iw-{ww})*t/{d:.3f}':y='(ih-{wh})/2',fps={FPS}[c];[0:v][c]overlay={x0}:{y0}"
        cmd=['ffmpeg','-v','error','-y','-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',p,'-ss',str(ts),'-t',f'{d+0.2:.3f}','-i',s,'-filter_complex',fc]+enc
    subprocess.run(cmd,check=True)
lst.close()
# ---- subtitles ASS ----
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
lines=[];cur=[]
for x in words:
    cur.append(x)
    if len(cur)>=5 or x['w'][-1:] in '.,?!:;': lines.append(cur); cur=[]
if cur: lines.append(cur)
fix={'Belégue':'Emelec','capo':'Capwell','Blum':'Bloom','Fogado.':'Fogão.','Potafogo.':'Botafogo.','Texter':'Textor','Lakehub':'Lacob','Guver':'Guber','Guárate':'Guárdate','Thunders.':'Thunder.','White':'Whyte','Burry':'Bury','Invertió':'Invirtió','capoe.':'Capwell.','Amarillo':'amarillos','Azules':'azules','confiaría':'confiarías','Modesto':'modesto','Equipo':'equipo','un':'un'}
ass=open('subs.ass','w')
ass.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: D,Anton,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,0,2,80,80,50,1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
for i,l in enumerate(lines):
    s=l[0]['s']; e=min(l[-1]['e']+0.25, lines[i+1][0]['s'] if i+1<len(lines) else END)
    txt=' '.join(fix.get(x['w'],x['w']) for x in l).replace('Liga y','LaLiga y')
    for a,b in (('Tu años','Tuvo años'),('ni un de un','ni hunde a un'),('y se aparecen','y si aparecen'),('Entra a capital','Entra capital'),('manda a quien','manda quien'),('la manejo','la maneja'),('a tu equipo un','tu equipo a un'),('en Belégue','Emelec,'),('basket','básquet')): txt=txt.replace(a,b)
    ass.write(f"Dialogue: 0,{ts(s)},{ts(e)},D,,0,0,0,,{txt}\n")
ass.close()
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','seg/list.txt','-c','copy','video.mp4'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i','video.mp4','-i',R+'lotes/audio/informe-especial-final.m4a','-vf',f"subtitles=subs.ass:fontsdir={F}",'-c:v','libx264','-preset','veryfast','-crf','21','-c:a','aac','-b:a','192k','-shortest','informe-sad-v1.mp4'],check=True)
print('listo')
