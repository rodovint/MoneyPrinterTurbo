import json, math, os, subprocess, random
import numpy as np
exec(open('lib.py').read())
NOCH[0]=True
OVR={}

D2=json.load(open('words2.json')); words=D2['words']; END=D2['end']; CHAP=D2['chap']
def find(ph,after=0):
    t=ph.lower().split()
    for i in range(len(words)-len(t)):
        if words[i]['s']<after: continue
        if all(words[i+k]['w'].lower().strip('¿?¡!.,:;"').startswith(t[k]) for k in range(len(t))): return words[i]['s']
    raise Exception('no '+ph)
IMG=R+'lotes/img/'
C=[c[0] for c in CHAP]
OVR['r']=[(0,C[1],'bsc'),(C[1],find('ese mismo',C[1]),'bsc'),(find('ese mismo',C[1]),C[2],'emelec'),(C[2],find('y no es',C[2]),'bsc'),(find('y no es',C[2]),C[3],'bokeh'),
 (C[3],C[4],'pizarra'),(C[4],C[5],'bokeh'),(C[6],C[7],'red'),(C[7],find('la sat no',C[7]),'pizarra'),(find('la sat no',C[7]),C[8],'bota'),(C[8],C[9],'flujo'),(C[9],C[10],'guineo'),(C[10],9999,'rayos')]
CRED={'brighton':'Video: Seagulls Player','girona':'Video: The Guardian','atletico':'Video: beIN Sports','botafogo':'Video: ESPN','uc':'Video: TNT Sports','warriors':'Video: ESPN / NBA','parma':'Video: Il Fatto Quotidiano','rangers':'Video: Goal.com','bury':'Video: Sky News','malaga':'Video: Fox Sports','sonics':'Video: ESPN'}
def src(p): return L+[f for f in os.listdir(L) if p in f and '360p' in f][0]
UCV=U+'547b7d44-ScreenRecording_12-13-2026_11-25-08_1.mov'
CLIPS={'brighton':[(src('BRIGHTON'),200),(src('BRIGHTON'),245)],'girona':[(src('Girona'),11.5),(src('Girona'),17)],'atletico':[(src('Atl'),104),(src('Atl'),207)],'botafogo':[(src('FOGAO'),419),(src('FOGAO'),561)],'uc':[(UCV,2.0),(UCV,5.4)],'warriors':[(src('FINAL CALL'),1.5),(src('FINAL CALL'),91)],'parma':[(src('Parma'),89),(src('Parma'),69)],'rangers':[(src('Rangers'),72),(src('Rangers'),113)],'bury':[(src('Bury'),0.5),(src('Bury'),117)],'malaga':[(src('Malaga'),163.5),(src('Malaga'),136)],'sonics':[(src('City Left'),159),(src('City Left'),184)]}
BOTA=[U+'4b235b32-image.png',U+'928f1832-image.png',U+'3d9728c7-image.png']

F2='/home/claude/fondos2/'
def soft(p,col,dark=0.70,blur=6,box=None):
    ph=Image.open(p).convert('RGB')
    if box: ph=ph.crop(box)
    ph=ImageOps.fit(ph,(W,H)).filter(ImageFilter.GaussianBlur(blur)); ph=Image.blend(ph,Image.new('RGB',(W,H),col),0.3)
    return Image.blend(ph,Image.new('RGB',(W,H),BLK),dark)
def guineo_bg():
    im=Image.new('RGB',(W,H),(12,16,10)); lg=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA').resize((1100,1100))
    lg.putalpha(lg.split()[3].point(lambda v:int(v*0.10))); im.paste(lg,(1150,-60),lg)
    m=Image.linear_gradient('L').rotate(90).resize((W,H)).point(lambda v:int(v*0.18)); return Image.composite(Image.new('RGB',(W,H),GV),im,m)
def dim(p,a=0.0): im=Image.open(p).convert('RGB'); return Image.blend(im,Image.new('RGB',(W,H),BLK),a) if a else im
fr=lambda: subprocess.run(['ffmpeg','-v','error','-y','-ss','200','-i',src('BRIGHTON'),'-frames:v','1','/tmp/fr_b.png'])
fr()
BGS={'bsc':soft(R+'lotes/img/bsc-urna.png',YEL),'emelec':soft(R+'lotes/img/emelec-estadio.png',BLUE),'bokeh':dim(F2+'bokeh-estadio.png'),
 'pizarra':dim(F2+'pizarra.png'),'red':dim(F2+'red-arco.png'),'flujo':dim(F2+'flujo-verde.png',0.15),'guineo':guineo_bg(),
 'rayos':dim(F2+'rayos-amarillos.png'),'bota':soft(U+'4b235b32-image.png',(40,40,40),0.7,6,(0,0,1334,590)),'clipb':soft('/tmp/fr_b.png',(0,87,184),0.65,4)}
CUR=['bsc']
_bg=bg
def bg(col=DARK,col2=None,split=False):
    if col==DARK and col2 is None:
        im=BGS[CUR[0]].copy(); LAST[0]=im.copy(); return im
    return _bg(col,col2,split)

def bg_for(t):
    for a,b,k in OVR.get('r',[]):
        if a<=t<b: return k
    return 'bsc'
# ---------- layers ----------
def mk(fn):
    LAST[0]=None; full=fn(); base=LAST[0]
    return (full,base)
def content_of(full,base):
    if base is None: base=Image.new('RGB',(W,H),BLK); a=np.full((H,W),255,np.uint8)
    else:
        a=np.abs(np.asarray(full,np.int16)-np.asarray(base,np.int16)).max(axis=2); a=np.clip(a*6,0,255).astype(np.uint8)
    c=full.convert('RGBA'); c.putalpha(Image.fromarray(a)); return base,c
def ov(fn_draw):  # transparent overlay card
    im=Image.new('RGBA',(W,H),(0,0,0,0)); fn_draw(ImageDraw.Draw(im),im); return im
def chapter(title,n,concl=False):
    def f():
        im=bg(YEL if concl else BLK); d=ImageDraw.Draw(im)
        d.rectangle([0,430,W,650],fill=BLK if concl else GV)
        T(d,(W//2,390),f'CAPÍTULO {n}',INT(44),BLK if concl else GV); T(d,(W//2,540),title.upper(),ANT(120),YEL if concl else BLK)
        return im
    return f
def cita(q1,q2,who,photo_p=None):
    def f():
        im=photo(photo_p,185) if photo_p else bg(DARK); d=ImageDraw.Draw(im)
        T(d,(200,250),'“',ANT(260),GV,'lm'); T(d,(W//2,430),q1,ANT(84),WH,st=3); T(d,(W//2,540),q2,ANT(84),WH,st=3); T(d,(W//2,680),'— '+who,INT(40),GV,st=3)
        return im
    return f
def enum_list(title,items,k,col=GV,x0=300,w=1320,top=280,gap=150,size=44):
    def f():
        im=bg(DARK); d=ImageDraw.Draw(im); T(d,(W//2,190),title,ANT(80),col)
        for i,(a,b) in enumerate(items[:k]):
            y=top+i*gap; d.rounded_rectangle([x0,y,x0+w,y+gap-25],22,fill=(30,30,30),outline=col,width=4)
            T(d,(x0+70,y+(gap-25)//2),a,ANT(70),col,'mm'); T(d,(x0+150,y+(gap-25)//2),b,INT(size),WH,'lm')
        return im
    return f
def two_cols(kl,kr):
    L1=['Datos','Ojeadores','Ciudad deportiva','Estadio','Paciencia']; R1=['Compraban por 1 libra','Deudas sin auditar','Todo en 1 sola persona','Prefirieron mudarse']
    def f():
        im=bg(DARK); d=ImageDraw.Draw(im); T(d,(500,200),'DESPEGARON',ANT(80),GRN); T(d,(1420,200),'SE HUNDIERON',ANT(80),RED)
        for i,t in enumerate(L1[:kl]): y=290+i*118; d.rounded_rectangle([150,y,850,y+95],18,fill=(20,60,40)); T(d,(500,y+47),t,INT(42))
        for i,t in enumerate(R1[:kr]): y=290+i*118; d.rounded_rectangle([1070,y,1770,y+95],18,fill=(80,20,20)); T(d,(1420,y+47),t,INT(42))
        return im
    return f
def timeline_law(k):
    it=[('19 DIC 2025','Aprobada: 84 a favor, 60 en contra'),('FEB 2026','Publicada la ley'),('JUN 2026','Reglamento de la Superintendencia')]
    return enum_list('¿CÓMO LLEGAMOS AQUÍ?',[('',f'{a}  ·  {b}') for a,b in it],k,x0=260,w=1400,top=330,gap=170,size=46)
def paises(k):
    def f():
        im=bg(DARK); d=ImageDraw.Draw(im); T(d,(W//2,190),'¿CUÁNDO LLEGÓ LA SAD?',ANT(80),GV)
        data=[('ECUADOR','2026',YEL),('CHILE','hace unos 20 años',(0,85,165)),('COLOMBIA','hace unos 50 años',(252,209,22))]
        for i,(p,t,c) in enumerate(data[:k]):
            x=380+i*580; d.rounded_rectangle([x-250,330,x+250,760],30,fill=(30,30,30),outline=c,width=6); T(d,(x,470),p,ANT(80),c); T(d,(x,600),t,INT(40))
        return im
    return f
def tag_over(t1,t2=None,col=GV):
    def g(d,im):
        T(d,(W//2,470),t1,ANT(130),col,st=7)
        if t2: T(d,(W//2,600),t2,INT(50),WH,st=4)
    return ov(g)
def credit_ov(cred,extra=None):
    def g(d,im):
        d.rectangle([W-470,120,W-40,166],fill=BLK); T(d,(W-60,143),cred,INT(24),WH,'rm')
        if extra: extra(d,im)
    return ov(g)
# ---------- scenes ----------
S=[]
def add(t,*v):
    CUR[0]=bg_for(t); out=[]
    for x in v:
        if x[0]=='card_lazy': out.append(('card',)+mk(x[1]))
        elif x[0]=='enum_lazy': out.append(('enum',[mk(f) for f in x[1]],x[2]))
        else: out.append(x)
    S.append((t,out))
def card(fn): return ('card_lazy',fn)
def enum(fns,times):  # fns[k] -> card with k items; times[k-1] item k appears
    return ('enum_lazy',fns,times)
def fclip(s,t,cred,txt=None): return ('fclip',s,t,cred,txt)
# INTRO 0-7
th('f2-flujo-verde')
add(0,fclip(src('BRIGHTON'),200,'Video: Seagulls Player',tag_over('ÉXITO',None,GRN)))
add(1.2,fclip(src('Parma'),89,'Video: Il Fatto Quotidiano',tag_over('QUIEBRA',None,RED)))
add(2.4,fclip(src('FOGAO'),419,'Video: ESPN',tag_over('GLORIA',None,GRN)))
add(3.6,('img_photo',BOTA[0],(0,0,1334,590),'Imagen: AS TV',tag_over('RUINA',None,RED)))
add(4.8,card(portada))
add(7.0+0.0,card(lambda: deudas(1)))
add(10.2,card(lambda: deudas(2)))
add(find('y la ley'),('img_photo',IMG+'bsc-urna.png',None,None,tag_over('LA LEY ABRIÓ','UNA PUERTA')))
add(find('salvación'),card(lambda: title('¿SALVACIÓN O CONDENA?')))
add(find('hoy te'),fclip(src('Girona'),11.5,'Video: The Guardian',tag_over('5 SE SALVARON',None,GRN)))
add(find('que se hundieron'),fclip(src('City Left'),159,'Video: ESPN',tag_over('5 SE HUNDIERON',None,RED)))
add(find('y lo que'),card(lambda: texto('LO QUE LA LEY','NO TE CUENTA',YEL)))
_sv=THEME[0]; THEME[0]=None
for t,(ti,n) in [(c[0],(c[1],i)) for i,c in enumerate(CHAP) if i>0]:
    add(t,card(chapter(ti,n,ti=='Conclusión')))
THEME[0]=_sv
c1=CHAP[1][0]+1.5
add(find('empecemos',c1),card(lambda: versus(1,1,'SÁBADO 26 DE DICIEMBRE')))
add(find('ese día',c1),('img_photo',IMG+'bsc-urna.png',None,None,tag_over('4.068 SOCIOS','eligen directiva en el Ídolo',YEL)))
th('t-bsc')
add(find('su presupuesto',c1),card(bars_bsc))
add(find('ese mismo',c1),('img_photo',IMG+'emelec-estadio.png',None,None,tag_over('ASAMBLEA','en el Capwell',BLUE)))
add(find('en la primera',c1),card(medidor))
th('t-emelec')
add(find('esta vez',c1),card(lambda: texto('2.ª CONVOCATORIA','Se instala con los que asistan')))
add(find('su presidente',c1),card(lambda: stat('50–60','millones: la operación según José David Jiménez','emelec.png',BLUE)))
th('f6-libro-mayor')
add(find('quién pondría',c1),card(lambda: texto('¿QUIÉN PONE EL DINERO?')))
c2=CHAP[2][0]+1.5
add(find('en la campaña',c2),('img_photo',IMG+'bsc-urna.png',None,None,tag_over('LA SAD DIVIDE AGUAS',None,YEL)))
th('t-bsc')
add(find('montalvo',c2),card(lambda: texto('MONTALVO','La ve con buenos ojos',GRN)))
add(find('verduga',c2),('img_photo',IMG+'verduga/verduga.jpg',None,None,tag_over('VERDUGA','La SAD es su bandera',YEL)))
th('f4-tribuna-amarilla')
add(find('si el socio',c2),card(cita('“Si el socio considera que la SAD','no es la vía, nosotros no somos la alternativa”','Verduga')))
th('t-bsc')
add(find('además',c2),card(lambda: texto('MESES… O 1 AÑO','lo que podría tardar el proceso')))
th('f6-libro-mayor')
add(find('y hay deudas',c2),card(lambda: stat('8 millones','¿deuda con Luis Noboa? 2 expresidentes lo niegan','Barcelonasc.png',YEL)))
th('f4-tribuna-amarilla')
add(find('por eso',c2),card(lambda: texto('LA AUDITORÍA','puede destapar sorpresas',YEL)))
th('f1-contornos-verde')
add(find('el abogado',c2),card(cita('“La SAD no es una','salida automática”','Santiago Zambrano, abogado deportivo')))
add(find('y no es',c2),card(lambda: deudas(3)))
th('f6-libro-mayor')
add(find('los tres',c2),card(lambda: stat('120 millones','deben los 3 grandes',None,GV)))
c3=CHAP[3][0]+1.5
th('f1-contornos-verde')
add(find('qué cambia',c3),card(lambda: balanza('CLUB','1 socio = 1 voto','SAD','1 acción = 1 voto',lc=GV,rc=(60,60,60))))
IT=[('01','Entra capital privado'),('02','Las cuentas se auditan'),('03','Las ganancias se reparten')]
add(find('entra',c3),enum([enum_list('LO QUE TRAE LA SAD',IT,k) for k in range(0,4)],[find('entra',c3),find('las cuentas',c3),find('las ganancias',c3)]))
add(find('pero el hincha',c3),card(lambda: texto('EL HINCHA DEJA DE DECIDIR')))
add(find('y una empresa',c3),card(lambda: texto('¿LEVANTARLA O HUNDIRLA?')))
c4=CHAP[4][0]+1.5
add(find('el 19',c4),enum([timeline_law(k) for k in range(0,4)],[find('el 19',c4),find('se publicó',c4),find('en junio',c4)]))
add(find('ecuador llega',c4),enum([paises(k) for k in range(0,4)],[find('ecuador llega',c4),find('chile',c4),find('colombia',c4)]))
th('f2-flujo-verde')
add(find('por eso',c4),card(lambda: texto('VEAMOS LOS ÉXITOS',None,GRN)))
c5=CHAP[5][0]+1.5
for k,ph in (('brighton','éxito número'),('girona','número 2'),('atletico','número 3'),('botafogo','número 4'),('uc','número 5'),('warriors','y fuera')):
    add(find(ph,c5),('clip',k,0),('clip',k,1))
c6=CHAP[6][0]+1.5
th('f8-contornos-rojo')
add(find('ahora',c6),card(lambda: texto('LA OTRA CARA',None,RED)))
add(find('en abril',c6),('img_photo',BOTA[1],(0,0,1334,590),'Imagen: AS TV',tag_over('DESCENSO 2026','Botafogo',RED)),('img_photo',BOTA[2],(150,60,1334,600),'Imagen: TV Globo',None))
for k,ph in (('parma','número 2'),('rangers','número 3'),('bury','número 4'),('malaga','número 5'),('sonics','y fuera')):
    add(find(ph,c6),('clip',k,0),('clip',k,1))
c7=CHAP[7][0]+1.5
th('t-patron')
add(find('si pones',c7),card(lambda: texto('12 CASOS, 1 PATRÓN')))
th('f1-contornos-verde')
add(find('los que despegaron',c7),enum([two_cols(k,0) for k in range(0,6)],[find('datos',c7),find('ojeadores',c7),find('ciudad',c7),find('estadio',c7),find('paciencia',c7)]))
add(find('los que se',c7+8),enum([two_cols(5,k) for k in range(0,5)],[find('dueños',c7),find('de dudas',c7),find('todo el',c7),find('o una empresa',c7)]))
add(find('fíjate',c7),('img_photo',BOTA[0],(0,0,1334,590),'Imagen: AS TV',tag_over('2 AÑOS','de la cima al abismo',RED)))
th('t-patron')
add(find('la sat no',c7),card(lambda: texto('LA SAD NO CAMBIÓ','Cambió quién la maneja',YEL)))
c8=CHAP[8][0]+1.5
th('f7-articulos-ley')
add(find('entonces',c8),card(lambda: texto('LA LETRA PEQUEÑA DE LA LEY')))
add(find('en junio',c8),card(lambda: texto('JUNIO 2026','Reglamento de la Superintendencia de Compañías')))
add(find('primero',c8),enum([lambda k=k: escalera(k) for k in (-1,0,2)] and [ (lambda kk: (lambda: escalera(kk)))(k) for k in (-1,0,2)],[find('primero',c8),find('con esas',c8)]))
add(find('y se',c8),card(lambda: texto('¿HAY PÉRDIDAS?','Las cubren quienes sigan en el proceso',RED)))
IT2=[('1','dueño por disciplina, ni directo ni indirecto'),('$','capital abierto a la bolsa')]
add(find('hay avances',c8),enum([enum_list('AVANCES',IT2,k) for k in range(0,3)],[find('nadie puede',c8),find('y el capital',c8)]))
add(find('pero hay',c8),card(lambda: texto('PERO HAY LETRA PEQUEÑA',None,YEL)))
add(find('uno',c8+20),card(lambda: texto('1. "CONFORME A SU ESTATUTO"','¿2 tercios del padrón o de los presentes?')))
add(find('nadie lo',c8),card(medidor))
add(find('dos',c8+33),card(lambda: balanza('CLUB','1 reelección','SAD','∞')))
add(find('tres',c8+40),card(candado))
add(find('hasta el',c8),card(dentons))
c9=CHAP[9][0]+1.5
th('t-guineo')
add(find('entonces antes',c9),card(lambda: texto('5 PREGUNTAS','antes de levantar la mano',GV)))
Q=[('1','¿Quién es el inversionista y de dónde sale su dinero?'),('2','¿A qué precio se venden las acciones y cuántas compra el socio?'),('3','¿Qué pasa con el estadio? ¿Lo protege el estatuto?'),('4','¿Quién cuida las formativas?'),('5','Si el dueño se va o quiebra, ¿quién rescata al club?')]
add(find('una',c9+4),enum([enum_list('LO QUE EL SOCIO DEBERÍA PREGUNTAR',Q,k,top=260,gap=140,size=36) for k in range(0,6)],[find('una',c9+4),find('dos',c9),find('tres',c9),find('cuatro',c9),find('y cinco',c9)]))
add(find('si nadie',c9),card(lambda: texto('SI NADIE RESPONDE…','la decisión se toma a ciegas',RED)))
c10=CHAP[10][0]+1.5
th('f3-flujo-amarillo')
add(find('qué nos',c10),enum([concl,lambda: concl(0),lambda: concl(1)][1:] and [ (lambda: concl(0)), (lambda: concl(1))] and [mk(lambda: concl(0)),mk(lambda: concl(1))] if False else [lambda: concl(0),lambda: concl(1)],[find('con un',c10)]) if False else card(lambda: concl(0)))
add(find('con un',c10),card(lambda: concl(1)))
add(find('el 26',c10),card(lambda: versus(1,1,'26 DE DICIEMBRE: SU CAPÍTULO')))
add(find('le confiaría',c10),card(siono))
add(find('y síguenos',c10),card(cierre))
S.sort(key=lambda x:x[0])
json.dump([(t,[v[0] for v in vis]) for t,vis in S],open('scenes.json','w'))
print(len(S),'escenas')
