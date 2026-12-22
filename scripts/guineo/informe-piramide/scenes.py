import json, math, os, subprocess
import numpy as np
exec(open('lib.py').read())
NOCH[0]=True
D=json.load(open('words-final.json')); words=D['words']; END=D['end']; CHAP=D['chap']; AP0,APD=D['apertura']
def find(ph,after=0):
    import unicodedata,re
    n=lambda s:re.sub(r'[^a-z0-9]','',''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c)))
    t=[n(x) for x in ph.split()]
    for i in range(len(words)-len(t)+1):
        if words[i]['s']<after: continue
        if all(n(words[i+k]['w']).startswith(t[k]) for k in range(len(t))): return words[i]['s']
    raise Exception('no '+ph)
CH={c[1]:c[0] for c in CHAP}
FD=R+'lotes/img/fondos/'
LIST='/mnt/user-data/uploads/Downloads/claude-descargas/listos/'
# ---------- fondos ----------
def tint(p,col,a=0.45,dark=0.35,blur=0):
    im=Image.open(p).convert('RGB').resize((W,H))
    if blur: im=im.filter(ImageFilter.GaussianBlur(blur))
    im=Image.blend(im,Image.new('RGB',(W,H),col),a); return Image.blend(im,Image.new('RGB',(W,H),BLK),dark)
LOGO=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA')
def wm(im,op=0.30,size=1000,pos=(1080,40)):
    lg=LOGO.resize((size,size)); lg.putalpha(lg.split()[3].point(lambda v:int(v*op))); im=im.copy(); im.paste(lg,pos,lg); return im
def grad(c1,c2):
    m=Image.linear_gradient('L').rotate(90).resize((W,H)); v=Image.linear_gradient('L').resize((W,H)); m=Image.blend(m,v,0.5)
    return Image.composite(Image.new('RGB',(W,H),c2),Image.new('RGB',(W,H),c1),m)
def clubbg(c1,c2,op=0.26):
    from PIL import ImageChops
    b=Image.open(FD+'bokeh-estadio.png').convert('L').resize((W,H)).filter(ImageFilter.GaussianBlur(3)).point(lambda v:int(v*0.55))
    im=ImageChops.screen(grad(c1,c2),Image.merge('RGB',(b,b,b))); return wm(im,op)
def lift(p,g=1.35,op=0.26):
    im=Image.open(p).convert('RGB').resize((W,H)).point(lambda v:min(255,int(255*(v/255)**(1/g)))); return wm(im,op)
AKD=(0,51,153); GRANA=(140,20,40); ROJO=(200,16,46); AZUL=(0,56,140); PATRIA=(120,126,138); AGUA=(0,120,70)
BGS={'bokeh':clubbg((18,40,96),(38,112,40)),'pizarra':lift(FD+'pizarra.png',1.25),'red':clubbg((150,24,24),(96,20,60)),'flujo':lift(FD+'flujo-verde.png',1.3),
 'rayos':tint(FD+'rayos-amarillos.png',BLK,0,0),'guineo':clubbg((14,60,16),(58,120,26),0.34),
 'akd':clubbg((6,34,110),(120,16,40)),'nacional':clubbg((150,10,34),(10,40,120)),'olmedo':clubbg((170,16,36),(20,50,140)),
 'patria':clubbg((66,72,86),(130,136,150)),'agua':clubbg((0,84,60),(16,110,170)),'liga':clubbg((24,30,90),(20,96,50)),'egas':clubbg((20,40,90),(110,90,10))}
CUR=['bokeh']
_bg=bg
def bg(col=DARK,col2=None,split=False):
    if col==DARK and col2 is None:
        im=BGS[CUR[0]].copy(); LAST[0]=im.copy(); return im
    return _bg(col,col2,split)
# ---------- tarjetas ----------
def mk(fn):
    LAST[0]=None; full=fn(); base=LAST[0]; return (full,base)
def ov(fn_draw):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); fn_draw(ImageDraw.Draw(im),im); return im
def chapter(title,concl=False):
    def f():
        im=Image.new('RGB',(W,H),YEL) if concl else BGS['guineo'].copy(); LAST[0]=im.copy(); d=ImageDraw.Draw(im)
        d.rectangle([0,430,W,650],fill=BLK if concl else GV)
        T(d,(W//2,380),'CONCLUSIONES' if concl and title!='Conclusiones' else 'INFORME ESPECIAL',INT(40),BLK if concl else GV)
        T(d,(W//2,540),title.upper(),ANT(120),YEL if concl else BLK)
        return im
    return f
def big(t1,t2=None,col=GV,c2=WH,y=450):
    def f():
        im=bg(); d=ImageDraw.Draw(im)
        if CUR[0]=='rayos':
            d.rectangle([0,y-120,W,y+(220 if t2 else 110)],fill=BLK); T(d,(W//2,y),t1,ANT(150),YEL)
            if t2: T(d,(W//2,y+150),t2,INT(52),WH)
            return im
        T(d,(W//2,y),t1,ANT(150),col,st=5)
        if t2: T(d,(W//2,y+150),t2,INT(52),c2,st=3)
        return im
    return f
def cita(q1,q2,who,col=GV):
    def f():
        im=bg(); d=ImageDraw.Draw(im)
        d.rounded_rectangle([160,230,1760,820],30,fill=(10,10,10),outline=col,width=5)
        T(d,(250,300),'“',ANT(220),col,'lm'); T(d,(W//2,450),q1,ANT(76),WH); T(d,(W//2,560),q2,ANT(76),WH); T(d,(W//2,720),'— '+who,INT(38),(255,170,170) if col==RED else col)
        return im
    return f
def enum_list(title,items,k,col=GV,x0=260,w=1400,top=260,gap=130,size=42,tcol=None):
    def f():
        im=bg(); d=ImageDraw.Draw(im)
        if CUR[0]=='rayos': d.rectangle([0,125,W,235],fill=BLK)
        T(d,(W//2,180),title,ANT(78),tcol or YEL,st=5)
        for i,(a,b) in enumerate(items[:k]):
            y=top+i*gap; d.rounded_rectangle([x0,y,x0+w,y+gap-22],22,fill=(16,16,16),outline=col,width=4)
            T(d,(x0+70,y+(gap-22)//2),a,ANT(64),col); T(d,(x0+150,y+(gap-22)//2),b,INT(size),WH,'lm')
        return im
    return f
def enum2(title,items,k,col=RED,tcol=None):
    def f():
        im=bg(); d=ImageDraw.Draw(im); T(d,(W//2,170),title,ANT(78),tcol or YEL,st=5)
        for i,(a,b) in enumerate(items[:k]):
            cx=60+(i//5)*920; y=250+(i%5)*150
            d.rounded_rectangle([cx,y,cx+880,y+128],20,fill=(16,16,16),outline=col,width=4)
            T(d,(cx+60,y+64),a,ANT(60),col); T(d,(cx+120,y+64),b,INT(36),WH,'lm')
        return im
    return f
def club(name,line1,line2,c1,c2=WH,initials=None,crest=None):
    def f():
        im=bg(); d=ImageDraw.Draw(im)
        d.rounded_rectangle([200,250,620,830],40,fill=c1,outline=c2,width=8)
        if crest: paste_c(im,crest,410,540,300)
        else: T(d,(410,540),initials or ''.join(p[0] for p in name.split()[:3]),ANT(170),WH,st=4)
        T(d,(700,400),name,ANT(110),WH,'lm',st=4); T(d,(700,560),line1,ANT(70),YEL if c1!=YEL else WH,'lm',st=3)
        if line2: T(d,(700,670),line2,INT(44),WH,'lm',st=3)
        return im
    return f
def embudo(k):
    st=[('222','CLUBES · 22 PROVINCIAS'),('48','FASE NACIONAL · 8 HEXAGONALES'),('16','4 CUADRANGULARES'),('4','CUADRANGULAR FINAL'),('2','SUBEN A LA SERIE B')]
    def f():
        im=bg(); d=ImageDraw.Draw(im); T(d,(W//2,170),'EL EMBUDO DEL ASCENSO 2026',ANT(76),GV,st=4)
        for i,(n,t) in enumerate(st[:k]):
            y=240+i*140; w=1500-i*270; x=W//2-w//2
            d.polygon([(x,y),(x+w,y),(x+w-135,y+120),(x+135,y+120)],fill=GV if i<4 else YEL)
            if i<3: T(d,(W//2-120,y+60),n,ANT(90),BLK); T(d,(W//2-40,y+60),t,INT(30),BLK,'lm')
            else: T(d,(W//2,y+60),n,ANT(90),BLK); T(d,(W//2+w//2+30,y+60),t,INT(34),WH,'lm',st=3)
        return im
    return f
def formatos(k):
    rows=[('2024','64 clubes · playoffs'),('2025','64 clubes · playoffs'),('2026','48 clubes · grupos')]
    return enum_list('EL FORMATO CAMBIA CASI CADA AÑO',[(a,b) for a,b in rows],k,x0=360,w=1200,top=320,gap=170,size=48)
def cupos(k):
    rows=[('1','cupo: provincias con 1 a 5 clubes'),('2','cupos: de 6 a 10'),('3','cupos: de 11 a 13'),('4','cupos: 14 o más')]
    return enum_list('CUPOS POR PROVINCIA',rows,k,top=290,gap=150,size=46)
def paises(k):
    data=[('CHILE','14 clubes · sube 1',(213,43,30)),('PERÚ','Liga 3 · 37 clubes',(217,16,35)),('ARGENTINA','B Metro + Federal A',(117,170,219)),('BRASIL','Serie C y Serie D',(0,151,57)),('ECUADOR','B de 12 · 222 abajo',YEL)]
    def f():
        im=bg(); d=ImageDraw.Draw(im); T(d,(W//2,180),'¿Y LOS DEMÁS?',ANT(84),GV,st=4)
        for i,(p,t,c) in enumerate(data[:k]):
            x=230+i*365; d.rounded_rectangle([x-165,320,x+165,800],26,fill=(14,14,14),outline=c,width=7)
            T(d,(x,470),p,ANT(64 if len(p)<8 else 50),c); T(d,(x,600),t.split(' · ')[0],INT(30)); T(d,(x,660),t.split(' · ')[1] if ' · ' in t else '',INT(30))
        return im
    return f
def piramide(k):
    lv=[('SERIE A','16',(20,20,20)),('SERIE B','12',(200,200,200)),('SERIE C','16',GV),('PROVINCIAS','222',(110,110,110))]
    def f():
        im=bg(); d=ImageDraw.Draw(im); d.rectangle([0,95,W,205],fill=BLK); T(d,(W//2,150),'CÓMO FUNCIONARÍA',ANT(80),YEL)
        for i,(n,c,col) in enumerate(lv[:k]):
            y=230+i*170; w=520+i*300; x=W//2-w//2
            d.rounded_rectangle([x,y,x+w,y+140],18,fill=col,outline=BLK,width=4); T(d,(W//2,y+70),f'{n} · {c}',ANT(70),YEL if i==0 else BLK)
        if k>=4:
            d.rounded_rectangle([1560,420,1880,520],18,fill=BLK); T(d,(1720,470),'SUBEN 2',ANT(60),GRN); d.rounded_rectangle([1560,640,1880,740],18,fill=BLK); T(d,(1720,690),'BAJAN 2',ANT(60),RED); d.rounded_rectangle([40,840,520,1000],18,fill=BLK); T(d,(280,890),'CAMPEONES',ANT(54),YEL); T(d,(280,955),'PROVINCIALES: 2 CUPOS',INT(30),WH)
        return im
    return f
def concl(k):
    it=[('1','LA SERIE C COMO LABORATORIO'),('2','LA FEF ORGANIZA LA C · LIGAPRO, LA A'),('3','REQUISITOS QUE SÍ SE PUEDEN CUMPLIR'),('4','CUPOS GANADOS EN LA CANCHA')]
    return enum_list('LA PROPUESTA DE GUINEO',it,k,col=YEL,top=300,gap=150,size=44)
def requisitos(k):
    it=[('0','deudas con jugadores'),('E','estadio municipal por convenio'),('L','licencia simplificada'),('$','cuota baja o subsidiada'),('R','fase regional: Costa · Sierra-Oriente')]
    return enum_list('REQUISITOS BARATOS',it,k,col=YEL,top=270,gap=135,size=42)
def siono():
    def f():
        im=bg(); d=ImageDraw.Draw(im); T(d,(W//2,250),'¿ECUADOR NECESITA UNA SERIE C?',ANT(90),YEL,st=5)
        for x,t,c in ((660,'SÍ',GRN),(1260,'NO',RED)): d.rounded_rectangle([x-220,420,x+220,720],40,fill=BLK,outline=c,width=8); T(d,(x,570),t,ANT(180),c)
        return im
    return f
def cierre_c():
    def f():
        im=bg(); lg=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA'); lg.thumbnail((440,440)); im.paste(lg,(W//2-lg.width//2,170),lg)
        d=ImageDraw.Draw(im); T(d,(W//2,720),'SÍGUENOS PARA MÁS INFORMES ESPECIALES',ANT(70),YEL,st=4); T(d,(W//2,800),'@GUINEOCOMUNICACIONES',INT(40))
        return im
    return f
def signers():
    def f():
        im=bg(); d=ImageDraw.Draw(im); T(d,(W//2,220),'10 CLUBES FIRMARON',ANT(110),GV,st=5)
        for x,c in ((560,'Barcelonasc.png'),(960,'emelec.png'),(1360,'independiente-del-valle.png')): paste_c(im,c,x,520,260)
        T(d,(W//2,780),'entre ellos Barcelona, Emelec e Independiente del Valle',INT(42),WH,st=3)
        return im
    return f
def siguenos_mid():
    def f():
        im=bg(); lg=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA'); lg.thumbnail((300,300)); im.paste(lg,(W//2-lg.width//2,260),lg)
        d=ImageDraw.Draw(im); T(d,(W//2,680),'SIGUE A GUINEO COMUNICACIONES',ANT(80),GV,st=4)
        return im
    return f
# ---------- escenas ----------
S=[]
def add(t,kind,*a):
    out=(kind,)+a
    if kind=='card': out=('card',)+mk(a[0])
    elif kind=='enum': out=('enum',[mk(f) for f in a[0]],a[1])
    S.append((t,out,CUR[0]))
def setbg(k): CUR[0]=k
def clipf(name,ts,cred,txt=None,col=None): return (name,ts,cred,txt)
# GANCHO
setbg('patria'); add(0,'card',big('56 AÑOS','esperó Patria para volver a la Serie B',WH))
setbg('agua'); add(find('río aguarico'),'card',big('4 AÑOS','le bastaron a Río Aguarico',WH))
setbg('akd'); add(find('mientras'),'card',big('ATRAPADOS','la AKD y el Rojo siguen abajo',YEL))
setbg('bokeh'); add(find('más de 200'),'card',big('+222 CLUBES','solo 2 suben',GV))
setbg('red'); add(find('es un sistema'),'card',big('¿PIRÁMIDE ROTA?',None,YEL))
add(AP0,'apertura')
# CAPÍTULOS
for t,ti in CHAP: S.append((t,('card',)+mk(chapter(ti, ti in('Conclusiones','Cómo funcionaría'))),None))
c=CH['El embudo']+1.4
setbg('bokeh'); add(find('primer semestre',c),'card',big('22 PROVINCIAS','cada una con su propio torneo'))
setbg('pizarra'); add(find('de ahí salen',c),'enum',[cupos(k) for k in range(0,5)],[find('un cupo',c),find('hasta 4',c)+0.0,find('hasta 4',c)+0.6,find('hasta 4',c)+1.2])
setbg('bokeh'); add(find('en el segundo',c),'enum',[embudo(k) for k in range(0,6)],[find('fueron 48',c)-0.4,find('48 clubes',c),find('pasaron 16',c),find('4 cuadrangulares',c),find('los dos primeros',c)])
setbg('flujo'); add(find('quien llega',c),'card',big('22 PARTIDOS','solo en la fase nacional'))
setbg('pizarra'); add(find('el formato',c),'enum',[formatos(k) for k in range(0,4)],[find('el formato',c)+0.2,find('en 2024',c),find('2025',c+20),find('para 2026',c)])
setbg('liga'); add(find('arriba',c),'card',big('SERIE B: 12','y en 2027, 3 filiales que no pueden subir',WH))
c=CH['Los atrapados']+1.4
setbg('akd'); add(find('deportivo quito',c),'card',club('DEPORTIVO QUITO','BAJÓ EN 2016','por deudas · llegó al fútbol amateur',AKD,GRANA,'AKD'))
add(find('en 2026',c),'card',club('DEPORTIVO QUITO','7-0 Y ELIMINADO','golearon al Dunamis en Tulcán',AKD,GRANA,'AKD'))
add(find('un año antes',c),'card',big('INVASIÓN','hinchas en la cancha tras caer con Mineros',YEL))
setbg('nacional'); add(find('nacional el',c),'card',club('EL NACIONAL','1.er DESCENSO','a Segunda en 64 años',ROJO,AZUL,'EN'))
add(find('con empleados',c),'card',big('SIN COBRAR','empleados y jugadores',WH))
setbg('olmedo'); add(find('olmedo',c),'card',club('OLMEDO','CAYÓ EN 2023','DT: Agustín "Tin" Delgado',ROJO,WH,'CDO'))
setbg('bokeh'); add(find('y la lista',c),'enum',[enum_list('LA LISTA SIGUE',[('1','Espoli · subcampeón 1995'),('2','América de Quito · subcampeón 1969 y 1971')],k,top=380,gap=180,size=48) for k in range(0,3)],[find('y la lista',c)+0.3,find('es poli',c) if False else find('1995',c)-1.2,find('américa',c)])
setbg('akd'); add(find('en 2027',c),'card',big('PICHINCHA 2027','¿la AKD y el Rojo en el mismo torneo?',YEL))
c=CH['La sombra de los amaños']+1.4
setbg('red'); add(find('la segunda arrastra',c),'card',big('UN PENAL = USD 500','así lo tituló un medio',YEL))
add(find('eligentes',c) if False else find('santiago delgado',c)-0.6,'card',cita('“Casi un menú de jugadores','dispuestos a vender partidos”','Santiago Delgado, Ciudad de Tulcán (paráfrasis)',RED))
add(find('luz valdivia',c),'card',big('LUZ VALDIVIA','pidió que interviniera la Federación',WH))
setbg('egas'); add(find('y el propio',c),'card',cita('“Las apuestas ilegales tienen','contaminado todo el fútbol”','Francisco Egas, presidente de la FEF',RED))
c=CH['Los clubes de papel']+1.4
setbg('pizarra'); add(find('cada año',c),'card',big('CLUBES DE PAPEL','sin estadio, sin estructura, sin dinero',YEL))
setbg('flujo'); add(find('la asociación',c),'card',big('USD 20 MILLONES','deben los clubes a sus jugadores (AFE)',YEL))
setbg('akd'); add(find('un ex',c),'card',big('1 MES EN 7 CUOTAS','y roles firmados sin pago',WH))
c=CH['Los que sí pudieron']+1.4
setbg('agua'); add(find('pero el mismo',c),'card',big('LA OTRA CARA','el sistema también premia a los chicos'))
add(find('río aguarico',c),'card',club('RÍO AGUARICO','NACIÓ EN 2022','Lago Agrio, Sucumbíos',AGUA,WH,'RA'))
add(find('en apenas',c),'card',big('SERIE B EN 4 AÑOS','1.er club amazónico en la categoría',WH))
setbg('patria'); add(find('y patria',c),'card',club('PATRIA','56 AÑOS DESPUÉS','el club más antiguo del país vuelve a la B',PATRIA,WH,'P'))
setbg('bokeh'); add(find('para muchos',c),'card',big('LA PUERTA ABIERTA','lo que vale la pena cuidar'))
c=CH['Las voces']+1.4
setbg('pizarra'); add(find('antonio',c),'card',cita('“Es un infierno, esto','tiene que cambiar”','Antonio Valencia, dueño de AV25'))
setbg('akd'); add(find('josé pardo',c),'card',cita('“Se cae todo cuando se','tiene una mala semana”','José Pardo, presidente de Deportivo Quito'))
setbg('nacional'); add(find('y tras',c),'card',cita('“Mi querido club está sufriendo','el destino del Deportivo Quito”','Hincha de El Nacional'))
setbg('pizarra'); add(find('el otro lado',c),'card',big('AFNA','teme que una Serie C excluya a muchos clubes',WH))
c=CH['La Serie C que ya se propuso']+1.4
setbg('liga'); add(find('la idea',c),'card',big('NO ES NUEVA','30/12/2024 · propuesta de LigaPro a la FEF'))
add(find('18 equipos',c),'enum',[enum_list('LA SERIE C DE LIGAPRO',[('18','equipos'),('2','ruedas: todos contra todos, ida y vuelta'),('$','USD 50.000 al año por club')],k,top=340,gap=170,size=48) for k in range(0,4)],[find('18 equipos',c)+0.05,find('18 equipos',c)+0.1,find('ida y vuelta',c),find('una cuota',c)])
add(find('la firmaron',c),'card',signers())
add(find('para miguel',c),'card',cita('“Bajar de la B a la Segunda es','prácticamente desaparecer”','Miguel Ángel Loor, presidente de LigaPro'))
setbg('egas'); add(find('del otro lado',c),'card',cita('“Muy peligrosa”: no a los cupos','a dedo ni por pagar','Francisco Egas, presidente de la FEF (paráfrasis)',RED))
add(find('la propuesta se',c),'card',big('SE CAYÓ',None,WH))
setbg('guineo'); add(find('si te gustan',c),'card',siguenos_mid())
c=CH['Cómo lo hacen otros países']+1.4
setbg('bokeh'); add(find('en sudamérica',c),'enum',[paises(k) for k in range(0,6)],[find('en sudamérica',c)+0.3,find('chile',c),find('perú',c),find('argentina',c),find('brasil',c),find('ecuador',c)])
c=CH['Las razones a favor']+1.4
FAV=[('1','Temporada completa de 30 fechas'),('2','Una pirámide con lógica'),('3','Los descendidos no desaparecen'),('4','Control económico: tope y licencias'),('5','Más integridad'),('6','Vitrina para juveniles Sub-23'),('7','Proyectos que no arrancan de cero'),('8','240 partidos para TV y patrocinio')]
setbg('flujo'); tf=[];_c=c
for x in ('uno','dos','tres','cuatro','cinco','seis','siete','ocho'): _c=find(x,_c); tf.append(_c); _c+=0.1
add(find('estas son',c),'enum',[enum2('8 RAZONES A FAVOR',FAV,k,col=GRN) for k in range(0,9)],tf)
c=CH['Las razones en contra']+1.4
CON=[('1','Cuesta dinero que no hay'),('2','Viajes largos: Lago Agrio–Quito, 6 h'),('3','Un escalón más para el chico'),('4','Riesgo de cupos a dedo'),('5','Salvavidas para glorias en crisis'),('6','Provinciales pierden valor'),('7','Más exposición a amaños'),('8','No hay mercado de TV probado'),('9','Árbitros y logística al límite'),('10','Primero arreglar la Serie B')]
setbg('red'); tc=[];_c=c
for x in ('uno','dos','tres','cuatro','cinco','seis','siete','ocho','nueve','diez'): _c=find(x,_c); tc.append(_c); _c+=0.1
add(find('ahora las',c),'enum',[enum2('10 RAZONES EN CONTRA',CON,k,col=RED) for k in range(0,11)],tc)
c=CH['Cómo funcionaría']+1.0
setbg('rayos'); add(find('imaginemos',c),'enum',[piramide(k) for k in range(0,5)],[find('imaginemos',c)+0.2,find('16 equipos',c),find('los dos primeros',c),find('los dos últimos',c),find('desde abajo',c)])
add(find('así un club',c),'card',big('MÉRITO Y TIEMPO','Río Aguarico sigue subiendo · El Nacional se levanta',YEL,BLK))
c=find('primero la',CH['Cómo funcionaría']+10)
add(c-0.6,'enum',[concl(k) for k in range(0,5)],[c,find('segundo',c),find('tercero',c),find('y cuatro',c)])
add(find('cero deuda',c),'enum',[requisitos(k) for k in range(0,6)],[find('cero deuda',c)+0.1,find('un estadio',c),find('una licencia',c),find('una cuota',c),find('incluso',c)])
add(find('y cuatro',c),'card',big('CUPOS EN LA CANCHA','en los torneos provinciales, nunca a dedo',BLK,BLK))
add(find('ordenar',c),'card',big('ORDENAR SIN','CERRAR LA PUERTA',BLK,BLK))
setbg('guineo'); add(find('ahora te toca'),'card',siono())
add(find('comentarios')+1.2,'card',cierre_c())
S.sort(key=lambda x:x[0])
print(len(S),'escenas', 'fin',END)
def content_of(full,base):
    if base is None: base=Image.new('RGB',(W,H),BLK); a=np.full((H,W),255,np.uint8)
    else:
        a=np.abs(np.asarray(full,np.int16)-np.asarray(base,np.int16)).max(axis=2); a=np.clip(a*6,0,255).astype(np.uint8)
    c=full.convert('RGBA'); c.putalpha(Image.fromarray(a)); return base,c
def credit_ov(cred,extra=None):
    def g(d,im):
        d.rectangle([W-470,120,W-40,166],fill=BLK); T(d,(W-60,143),cred,INT(24),WH,'rm')
    return ov(g)
