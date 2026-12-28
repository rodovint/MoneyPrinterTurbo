# Motor de tomas para informes 16:9 de Guineo (versión 28/12, a partir de informe-piramide/shots.py)
import cv2,json,math,os,subprocess,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
cv2.setNumThreads(1)
R='/home/claude/moneyprinterturbo/';F=R+'scripts/guineo/fonts/';E=R+'lotes/img/escudos/';RAW='/home/claude/br/raw/'
W,H,FPS=1920,1080,25
BLK=(0,0,0);WH=(255,255,255);GV=(120,200,40);YEL=(255,212,0);RED=(235,45,45)
TIT='INFORME ESPECIAL · ¿QUIÉN FRENA A BRASIL?'
ANT=lambda s:ImageFont.truetype(F+'Anton.ttf',s);INT=lambda s:ImageFont.truetype(F+'InterDisplay-Black.otf',s)
CR=dict(uca='universidad-catolica',eme='emelec',auc='aucas',ore='orense',mac='macara',lib='libertad',mus='mushuc-runa',tec='tecnico',cue='deportivo-cuenca',del_='delfin',man='manta',leo='leones-del-norte',gct='guayaquil-city',gre='gremio',fla='flamengo',pal='palmeiras',flu='fluminense',bot='botafogo',riv='river',boc='boca-2026',est='estudiantes',ldu='liga-de-quito',idv='independiente-del-valle',bsc='Barcelonasc',cor='corinthians',cam='atletico-mineiro',cru='cruzeiro',rac='racing',lan='lanus',dyj='defensa-y-justicia',cap='athletico-paranaense',sao='sao-paulo',mir='mirassol',san='santos',int='internacional',psg='psg',rma='real-madrid',che='chelsea',lp='LigaPro ',con='conmebol',bra='brasil',ecu='ecuador',arg='argentina')
COL=dict(fla=(200,20,30),pal=(0,120,70),flu=(140,20,60),bot=(150,150,158),riv=(220,30,45),boc=(20,60,150),est=(215,30,40),ldu=(200,30,50),idv=(225,20,120),bsc=(255,212,0),cor=(150,150,158),cam=(150,150,158),cru=(20,70,190),rac=(90,175,225),lan=(130,30,55),cap=(210,20,40),sao=(215,30,45),mir=(240,215,0),san=(200,200,208),int=(215,25,35),psg=(20,50,120),rma=(235,190,60),che=(20,70,190),bra=(255,212,0),gui=(120,200,40),red=(230,45,45),ecu=(255,212,0))
PAR=dict(fla=((90,6,12),(170,16,26)),pal=((0,60,34),(0,118,66)),flu=((96,12,40),(0,92,60)),bot=((44,44,52),(108,108,118)),riv=((120,10,22),(200,40,52)),boc=((8,26,84),(180,140,0)),est=((130,12,22),(200,60,60)),ldu=((20,34,96),(170,24,44)),idv=((20,24,60),(170,14,92)),bsc=((150,116,0),(20,40,110)),cor=((44,44,52),(150,24,30)),cam=((40,40,48),(110,110,120)),cru=((8,30,110),(40,90,200)),rac=((30,90,140),(110,180,220)),lan=((74,10,28),(140,40,66)),dyj=((0,90,40),(180,170,0)),cap=((60,10,16),(190,20,36)),sao=((120,10,20),(60,60,70)),mir=((150,130,0),(0,110,50)),san=((60,60,70),(140,140,150)),int=((130,8,18),(200,40,50)),psg=((8,20,70),(150,16,40)),rma=((60,50,110),(170,140,50)),che=((8,30,110),(30,80,190)),bra=((0,92,48),(180,150,0)),gui=((14,60,16),(58,120,26)),red=((130,16,20),(86,16,54)),ecu=((150,120,0),(20,50,130)),arg=((40,110,160),(120,180,220)),liga=((24,30,90),(20,96,50)),plata=((10,70,36),(120,140,20)))
LOGO=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA');BOK=R+'lotes/img/fondos/bokeh-estadio.png'
def rgba(im): return np.array(im.convert('RGBA'))
_bg={}
def BG(k):
    if k in _bg: return _bg[k]
    if k=='rayos': a=np.array(Image.open(R+'lotes/img/fondos/rayos-amarillos.png').convert('RGB').resize((W,H)))
    else:
        c1,c2=PAR[k];m=Image.linear_gradient('L').rotate(90).resize((W,H));v=Image.linear_gradient('L').resize((W,H));g=Image.composite(Image.new('RGB',(W,H),c2),Image.new('RGB',(W,H),c1),Image.blend(m,v,.5))
        b=Image.open(BOK).convert('L').resize((W,H)).filter(ImageFilter.GaussianBlur(3)).point(lambda q:int(q*.5));im=ImageChops.screen(g,Image.merge('RGB',(b,b,b)))
        d=Image.new('RGBA',(W,H),(0,0,0,0));dd=ImageDraw.Draw(d)
        for i in range(-2,9): x=i*330;dd.polygon([(x,H),(x+110,H),(x+560,0),(x+450,0)],fill=(255,255,255,12))
        im=im.convert('RGBA');im.alpha_composite(d);lg=LOGO.resize((980,980));lg.putalpha(lg.getchannel('A').point(lambda q:int(q*.22)));im.alpha_composite(lg,(1090,60));a=np.array(im.convert('RGB'))
    _bg[k]=a;return a
_c={}
CR['del']='delfin'
def cre(k,s):
    if (k,s) in _c: return _c[k,s]
    im=Image.open(E+CR[k]+'.png').convert('RGBA');im=im.crop(im.getchannel('A').point(lambda v:255 if v>12 else 0).getbbox());f=min(s/im.width,s/im.height);im=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
    p=30;o=Image.new('RGBA',(im.width+2*p,im.height+2*p),(0,0,0,0));A=im.getchannel('A')
    gl=Image.new('RGBA',o.size,(255,255,255,0));gl.paste((255,255,255,235),(p,p),A);o=Image.alpha_composite(o,gl.filter(ImageFilter.GaussianBlur(7)))   # halo claro: escudos negros se leen sobre fondos oscuros
    o.alpha_composite(im,(p,p));_c[k,s]=rgba(o);return _c[k,s]
def txt(L,size,col=WH,maxw=1700,font=ANT,st=6,sf=BLK):
    if isinstance(L,str): L=[L]
    f=font(size);m=ImageDraw.Draw(Image.new('L',(4,4)))
    while max(m.textlength(l,font=f) for l in L)>maxw and size>24: size-=3;f=font(size)
    lh=int(size*1.18);w=int(max(m.textlength(l,font=f) for l in L))+60;im=Image.new('RGBA',(w,lh*len(L)+50),(0,0,0,0));d=ImageDraw.Draw(im)
    for i,l in enumerate(L): d.text((w//2,25+lh*i+lh//2),l,font=f,fill=col,anchor='mm',stroke_width=st,stroke_fill=sf)
    return rgba(im)
def wrap(t,size,maxw,font=ANT):
    f=font(size);m=ImageDraw.Draw(Image.new('L',(4,4)));o=[];c=''
    for w in t.split():
        q=(c+' '+w).strip()
        if m.textlength(q,font=f)>maxw and c: o.append(c);c=w
        else: c=q
    return o+[c]
def put(fr,a,cx,cy,s=1.0,al=1.0):
    if s<=.02 or al<=.01: return
    if abs(s-1)>.004: a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
    h,w=a.shape[:2];x=int(round(cx-w/2));y=int(round(cy-h/2));x0,y0=max(0,x),max(0,y);x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    p=a[y0-y:y1-y,x0-x:x1-x];m=p[...,3:].astype(np.float32)*(al/255);r=fr[y0:y1,x0:x1];fr[y0:y1,x0:x1]=(r*(1-m)+p[...,:3]*m).astype(np.uint8)
def pop(t,t0=0):
    u=(t-t0)/.32
    return 0 if u<=0 else 1 if u>=1 else 1+2.2*(u-1)**3+1.2*(u-1)**2
def eo(t,t0,D): u=min(1,max(0,(t-t0)/D));return 1-(1-u)**3
def zoom(im,z,dx=0,dy=0):
    h,w=im.shape[:2];return cv2.warpAffine(im,np.float32([[z,0,(1-z)*w/2+dx],[0,z,(1-z)*h/2+dy]]),(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
C1=(70,62,1096,616);CG=(150,12,1000,562);CL=(100,40,1010,568)
V='Video: '
CLI=dict(golesldu=(V+'CONMEBOL Libertadores',CG),penldu=(V+'CONMEBOL Libertadores',C1),mirassol=(V+'CONMEBOL Libertadores',CG),boca26=(V+'CONMEBOL Sudamericana',CG),fla19=(V+'CONMEBOL Libertadores',(60,70,1060,596)),tacapal=(V+'ge / TV Globo',CL),fla25=(V+'ge / TV Globo',CL),golsosa=(V+'transmisión Libertadores 2026',(0,360,720,405)),
 river18=(V+'Fox Sports',C1),pal21=(V+'SBT',(50,44,690,388)),flu23=(V+'transmisión Libertadores 2023',(90,86,1000,562)),bot24=(V+'ESPN',C1),maraca=(V+'hinchada de Flamengo (YouTube)',(160,20,1100,619)),estevao=(V+'transmisión Premier y Champions',C1),endrick=(V+'Real Madrid TV',(70,60,1100,619)),fla25b=(V+'ESPN',C1),minda=(V+'OTB Sports',(80,60,1100,619)),minda0=(V+'OTB Sports',(560,40,720,405)),
 idv22=(V+'ESPN',C1),ldu23=(V+'CONMEBOL Sudamericana',C1),racing24=(V+'ESPN',C1),lanus25=(V+'ESPN',C1),idv19=(V+'CONMEBOL Sudamericana',C1),idv26=(V+'Sitio Oficial BSC (YouTube)',None),lib08=(V+'Fox Sports',(50,112,540,304)),sud09=(V+'Fox Sports',(14,32,290,163)),psg=(V+'Botafogo TV / DAZN',(60,92,1000,562)),pal4ldu=(V+'ESPN',(70,62,960,540)),bsccor=(V+'ESPN',C1),ldubot=(V+'ESPN',C1),ldu3pal=(V+'ESPN',C1),santos=(V+'Brasileirão / Fanatiz',C1),textor=(V+'YouTube / Botafogo TV',(110,0,1080,608)))
def frames(key,ts,d,size,spd=1.0,crop='def'):
    cr,c=CLI[key];c=c if crop=='def' else crop;f='minda' if key=='minda0' else key;n=int(round(d*FPS));w,h=size
    vf=(f"crop={c[2]}:{c[3]}:{c[0]}:{c[1]}," if c else '')+f"setpts=PTS/{spd},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=bicubic,crop={w}:{h},eq=saturation=1.10:contrast=1.04"
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{ts:.3f}','-t',f'{d*spd+.4:.3f}','-i',RAW+f+'.mp4','-an','-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    k=len(r)//(w*h*3);assert k>0,(key,ts);a=np.frombuffer(r[:k*w*h*3],np.uint8).reshape(k,h,w,3);return [a[min(i,k-1)] for i in range(n)]
def _chrome(concl):
    im=Image.new('RGBA',(W,110),(0,0,0,0));d=ImageDraw.Draw(im);d.rectangle([0,0,W,8],fill=YEL if concl else GV);f=INT(28);w=int(d.textlength(TIT,font=f))+56
    d.rounded_rectangle([40,34,40+w,90],14,fill=BLK if concl else GV,outline=YEL if concl else BLK,width=3);d.text((40+w/2,62),TIT,font=f,fill=YEL if concl else BLK,anchor='mm');d.text((W-50,62),'GUINEO COMUNICACIONES',font=INT(26),fill=WH,anchor='rm',stroke_width=3,stroke_fill=BLK);return rgba(im)
CH=[_chrome(False),_chrome(True)]
def chr_(fr,c=0):
    a=CH[c];m=a[...,3:].astype(np.float32)/255;fr[:110]=(fr[:110]*(1-m)+a[...,:3]*m).astype(np.uint8)
def flash(f,i,n=4):
    return cv2.addWeighted(f,1-.09*(n-i),np.full_like(f,255),.09*(n-i),0) if i<n else f
class Out:
    def __init__(s,p,n): s.n=n;s.k=0;s.p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-g','25','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
    def w(s,f): s.p.stdin.write(f.tobytes());s.k+=1
    def end(s): s.p.stdin.close();assert s.p.wait()==0;assert s.k==s.n,(s.k,s.n)
def cred(t):
    f=INT(25);w=int(ImageDraw.Draw(Image.new('L',(4,4))).textlength(t,font=f))+36;im=Image.new('RGBA',(w,44),(0,0,0,175));ImageDraw.Draw(im).text((w//2,22),t,font=f,fill=WH,anchor='mm');return rgba(im)
VAR=[0]
def entra(e,t,cx,cy,D=.24):   # maneras de entrar el texto, rotan para no repetir el mismo movimiento
    u=eo(t,.05,D);return dict(golpe=(cx,cy,1+.7*(1-u),eo(t,.03,.1)),caida=(cx,cy-(1-u)*650,1,1),der=(cx+(1-u)*1500,cy,1,1),izq=(cx-(1-u)*1500,cy,1,1),sube=(cx,cy+(1-u)*420,1,1),pop=(cx,cy,max(0,pop(t,.04)),1))[e]
# ---------- tomas ----------
def sh_full(o,d,sp):
    fr=frames(sp['c'],sp['ts'],d,(W,H),sp.get('spd',1),sp.get('crop','def'));hd=txt([sp['h']],sp.get('size',150),sp.get('hc',YEL),1700,st=8);sb=txt([sp['s']],52,WH,1600,INT,5) if sp.get('s') else None
    cs=[cre(k,220) for k in sp.get('cr',[])];cd=cred(CLI[sp['c']][0]);g=np.ones((H,1,1),np.float32);g[620:]=np.linspace(1,.42,H-620)[:,None,None];hy=770 if sb is not None else 820
    for i,im in enumerate(fr):
        t=i/FPS;im=zoom(im,1+.08*t/d)
        if t>d*.55 and sp.get('punch',1): im=zoom(im,sp.get('pz',1.16),sp.get('dx',0),sp.get('dy',0))
        f=(im*g).astype(np.uint8);x,y,s,a=entra(sp['e'],t,W//2,hy);put(f,hd,x,y,s,a)
        if sb is not None: put(f,sb,W//2,hy+118,1,eo(t,.3,.2))
        for j,c in enumerate(cs): put(f,c,190+j*240,290,max(0,pop(t,.1+.1*j)))
        put(f,cd,W-50-cd.shape[1]/2,140);f=flash(f,i);chr_(f,sp.get('concl',0));o.w(f)
def sh_tv(o,d,sp):
    col=COL[sp['col']];ww,wh=1200,676;fr=frames(sp['c'],sp['ts'],d,(ww,wh),sp.get('spd',1),sp.get('crop','def'));left=sp['side']=='l'
    wx=(W-60-ww//2) if left else 60+ww//2;wy=490;tx=(60+(wx-ww//2-60)//2-10) if left else wx+ww//2+(W-60-wx-ww//2)//2+5;b=BG(sp['bg'])
    hd=txt(wrap(sp['h'],88,520),88,sp.get('hc',YEL),530);sb=txt(wrap(sp['s'],40,520,INT),40,WH,530,INT,4) if sp.get('s') else None;ks=sp.get('cr',[]);cs=[cre(k,290 if len(ks)==1 else 200) for k in ks];cd=cred(CLI[sp['c']][0])
    fm=np.zeros((wh+24,ww+24,4),np.uint8);fm[...,:3]=col;fm[...,3]=255;hy=(590 if cs else 440)
    for i in range(len(fr)):
        t=i/FPS;f=zoom(b,1+.05*t/d);s=.75+.25*eo(t,0,.28);im=zoom(fr[i],1+.10*t/d)
        if t>d*.55 and sp.get('punch',1): im=zoom(im,sp.get('pz',1.16),sp.get('dx',0),sp.get('dy',0))
        fm[12:-12,12:-12,:3]=im;put(f,fm,wx,wy,s if s<.995 else 1);put(f,cd,wx-ww//2+cd.shape[1]/2,wy+wh//2+40,1,eo(t,.2,.2))
        for j,c in enumerate(cs): put(f,c,tx+(j-(len(cs)-1)/2)*230,320,max(0,pop(t,.12+.1*j)))
        put(f,hd,tx,hy-(1-eo(t,.18,.25))*(420 if sp['e'] in('caida','golpe','pop') else -500))
        if sb is not None: put(f,sb,tx,hy+hd.shape[0]//2+sb.shape[0]//2-10,1,eo(t,.45,.2))
        f=flash(f,i,3);chr_(f,sp.get('concl',0));o.w(f)
def _flecha():
    im=Image.new('RGBA',(300,220),(0,0,0,0));ImageDraw.Draw(im).polygon([(12,75),(170,75),(170,14),(288,110),(170,206),(170,145),(12,145)],fill=YEL+(255,),outline=BLK,width=9);return rgba(im)
def sh_crest(o,d,sp):
    b=BG(sp['bg']);n=int(round(d*FPS));ks=sp['cr'];S={1:500,2:410,3:340,4:290,5:250}[len(ks)];cs=[cre(k,S) for k in ks];mid=(_flecha() if sp['mid']=='→' else txt([sp['mid']],200,YEL,520,st=8)) if sp.get('mid') else None;hd=txt([sp['h']],120,sp.get('hc',WH),1700,st=7);sb=txt([sp['s']],50,WH,1650,INT,5) if sp.get('s') else None
    gap={1:0,2:(920 if mid is not None else 620),3:540,4:430,5:350}[len(ks)]
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.10*t/d,-30*t/d);sh=0
        for j,c in enumerate(cs):
            a=.10*j;put(f,c,W//2+(j-(len(cs)-1)/2)*gap,400,pop(t,a)*(1+.05*t/d))
            if a+.24<t<a+.40: sh=6*(-1)**i
        if mid is not None: put(f,mid,W//2,400,1+.8*(1-eo(t,.25,.2)),eo(t,.22,.12))
        x,y,s,a=entra(sp['e'],max(0,t-.08),W//2,755);put(f,hd,x,y,s,a)
        if sb is not None: put(f,sb,W//2,862,1,eo(t,.4,.2))
        if sh: f=np.roll(f,sh,0)
        chr_(f,sp.get('concl',0));o.w(f)
def sh_big(o,d,sp):
    """texto grande sobre clip desenfocado y teñido"""
    fr=frames(sp['c'],sp['ts'],d,(480,270));col=np.array(COL[sp['col']],np.float32)*.55;hd=txt(wrap(sp['h'],sp.get('size',180),1650),sp.get('size',180),sp.get('hc',WH),1720,st=9);sb=txt([sp['s']],54,WH,1650,INT,5) if sp.get('s') else None;lg=np.array(LOGO.resize((760,760)));lg[...,3]=(lg[...,3]*.20).astype(np.uint8);cs=[cre(k,240) for k in sp.get('cr',[])];y=560 if cs else 470
    for i,im in enumerate(fr):
        t=i/FPS;im=(cv2.GaussianBlur(im,(0,0),2.4)*.55+col*.62).clip(0,255).astype(np.uint8);f=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC);put(f,lg,1500,520)
        x,yy,s,a=entra(sp['e'],t,W//2,y);put(f,hd,x,yy,s*(1+.04*t/d),a)
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*320,280,max(0,pop(t,.2+.1*j)))
        if sb is not None: put(f,sb,W//2,y+hd.shape[0]//2+40,1,eo(t,.3,.2))
        chr_(f,sp.get('concl',0));o.w(f)
def sh_num(o,d,sp):
    """cifra que sube contando, con escudo"""
    b=BG(sp['bg']);n=int(round(d*FPS));cs=[cre(k,260) for k in sp.get('cr',[])];sb=txt([sp['s']],58,WH,1650,INT,5);v0,v1=sp.get('de',0),sp['v'];fm=sp.get('f','{}');cu=min(.8,d*.45);y=520 if cs else 440
    memo={}
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.09*t/d,20*t/d);u=eo(t,0,cu);v=v1 if u>.985 else v0+(v1-v0)*u;s=fm.format(f'{int(round(v)):,}'.replace(',','.'))
        if s not in memo: memo={s:txt([s],250,sp.get('hc',YEL),1750,st=11)}
        put(f,memo[s],W//2,y,1+(.10*(1-eo(t,cu,.2)) if t>cu else .05)+.03*t/d)
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*330,250,max(0,pop(t,.05+.1*j)))
        put(f,sb,W//2,y+215,1,eo(t,.2,.2));chr_(f,sp.get('concl',0));o.w(f)
def sh_barras(o,d,sp):
    """barras horizontales con escudo: (escudo,nombre,valor,texto,color); 'new' = cuántas crecen en esta toma"""
    b=BG(sp['bg']);n=int(round(d*FPS));rows=sp['rows'];mx=sp['mx'];new=sp.get('new',1);hd=txt([sp['h']],92,YEL,1650,st=6);K=len(rows);st=min(210,600//max(K,1));tot=sp.get('tot',K);st=min(205,610//tot);Y=300
    L=[(cre(r[0],int(st*.72)) if r[0] else None,txt([r[1]],36,WH,700,INT,4),txt([r[3]],74,WH,640,ANT,6)) for r in rows]
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.05*t/d);put(f,hd,W//2,190,1,1)
        for j,r in enumerate(rows):
            y=Y+j*st+st//2;g=1 if j<K-new else eo(t,.05+.18*(j-(K-new)),.55);x0=360;w=int(1000*r[2]/mx*g);h=int(st*.40)
            if w>4: cv2.rectangle(f,(x0,y-h//2+18),(x0+w,y+h//2+18),r[4],-1);cv2.rectangle(f,(x0,y-h//2+18),(x0+w,y+h//2+18),(0,0,0),4)
            if L[j][0] is not None: put(f,L[j][0],230,y+6,1 if j<K-new else max(0,pop(t,.02+.15*(j-(K-new)))))
            nm,vl=L[j][1],L[j][2]
            if g>.02: put(f,nm,x0+nm.shape[1]/2-24,y-h//2-8,1,1);put(f,vl,x0+w+vl.shape[1]/2+4,y+18,1,min(1,g*1.4))
        chr_(f,sp.get('concl',0));o.w(f)
RA=[('2019','fla'),('2020','pal'),('2021','pal'),('2022','fla'),('2023','flu'),('2024','bot'),('2025','fla'),('2026','pal')]
RS=[('2019','idv'),('2020','dyj'),('2021','cap'),('2022','idv'),('2023','ldu'),('2024','rac'),('2025','lan'),('2026','boc')]
def _tar(y,k,on):
    im=Image.new('RGBA',(212,330),(0,0,0,0));d=ImageDraw.Draw(im);d.rounded_rectangle([4,4,207,325],22,fill=(YEL+(255,)) if on else (12,40,18,232),outline=BLK if on else GV,width=5);a=rgba(im);c=cre(k,150);f=a.copy()
    t=Image.fromarray(a);t.alpha_composite(Image.fromarray(c),(106-c.shape[1]//2,130-c.shape[0]//2));ImageDraw.Draw(t).text((106,268),y,font=ANT(66),fill=BLK if on else WH,anchor='mm');return rgba(t)
def sh_racha(o,d,sp):
    """8 tarjetas año + escudo; caen de a una con golpe. dat: RA|RS; de/n: cuántas ya están y cuántas entran; hi: resaltadas"""
    dat=RS if sp.get('dat')=='S' else RA;b=BG(sp['bg']);N=int(round(d*FPS));de=sp.get('de',0);n=sp.get('n',8);hi=sp.get('hi',[]);T=[_tar(y,k,i in hi) for i,(y,k) in enumerate(dat)];hd=txt([sp['h']],sp.get('size',120),YEL,1700,st=7);sb=txt([sp['s']],50,WH,1650,INT,5) if sp.get('s') else None;gap=sp.get('gap',min(.22,(d*.62)/max(1,n-de)))
    for i in range(N):
        t=i/FPS;f=zoom(b,1+.06*t/d);sh=0
        for j in range(n):
            x=148+j*232;t0=(j-de)*gap
            if j<de: put(f,T[j],x,400,1.04 if j in hi else 1)
            else:
                u=eo(t,t0,.2)
                if t>=t0: put(f,T[j],x,400-(1-u)*620,1.04 if j in hi else 1)
                if t0+.16<t<t0+.26: sh=5*(-1)**i
        x,y,s,a=entra(sp['e'],t,W//2,715);put(f,hd,x,y,s,a)
        if sb is not None: put(f,sb,W//2,840,1,eo(t,.3,.2))
        if sh: f=np.roll(f,sh,0)
        chr_(f,sp.get('concl',0));o.w(f)
def sh_marc(o,d,sp):
    """marcador con los 2 escudos y el color de cada club"""
    a,b=sp['a'],sp['b'];B1,B2=BG(a if a in PAR else 'gui'),BG(b if b in PAR else 'gui');m=np.zeros((H,W,1),np.float32);cv2.fillPoly(m,[np.array([[0,0],[1060,0],[860,H],[0,H]])],1.0);bg=(B1*m+B2*(1-m)).astype(np.uint8);cv2.line(bg,(1060,0),(860,H),WH,10);n=int(round(d*FPS));c1,c2=cre(a,400),cre(b,400)
    box=Image.new('RGBA',(520,250),(0,0,0,0));ImageDraw.Draw(box).rounded_rectangle([4,4,515,245],30,fill=(0,0,0,235),outline=YEL,width=8);box=rgba(box);sc=txt([sp['m']],170,YEL,470,st=0);hd=txt([sp['h']],104,WH,1700,st=7);sb=txt([sp['s']],48,WH,1650,INT,5) if sp.get('s') else None
    for i in range(n):
        t=i/FPS;f=zoom(bg,1+.06*t/d);u=eo(t,0,.28);put(f,c1,390-(1-u)*700,410);put(f,c2,1530+(1-u)*700,410);s=max(0,pop(t,.18));put(f,box,W//2,410,s);put(f,sc,W//2,405,s*(1+.03*t/d))
        x,y,s,q=entra(sp['e'],max(0,t-.1),W//2,750);put(f,hd,x,y,s,q)
        if sb is not None: put(f,sb,W//2,858,1,eo(t,.4,.2))
        if .30<t<.44: f=np.roll(f,6*(-1)**i,0)
        chr_(f,sp.get('concl',0));o.w(f)
def sh_dato(o,d,sp):
    """2 columnas comparadas: (escudo, cifra, texto) a cada lado"""
    a,b=sp['a'],sp['b'];B1,B2=BG(sp['ba']),BG(sp['bb']);m=np.zeros((H,W,1),np.float32);m[:,:W//2]=1;bg=(B1*m+B2*(1-m)).astype(np.uint8);bg[:,W//2-5:W//2+5]=255;n=int(round(d*FPS));S=[]
    for q in (a,b): S.append((cre(q[0],270),txt([q[1]],sp.get('size',170),YEL,860,st=9),txt([q[2]],44,WH,860,INT,5)))
    for i in range(n):
        t=i/FPS;f=zoom(bg,1+.05*t/d)
        for j,(c,x,y) in enumerate(S):
            t0=.0+sp.get('gap',.35)*j;cx=480+j*960;put(f,c,cx,300,max(0,pop(t,t0)));put(f,x,cx,570,1+.8*(1-eo(t,t0+.1,.2)),eo(t,t0+.08,.1));put(f,y,cx,720,1,eo(t,t0+.25,.2))
        chr_(f,sp.get('concl',0));o.w(f)
def sh_grid(o,d,sp):
    """n escudos que caen en fila (los 5 campeonatos, los 10 ecuatorianos, los 16 clubes...)"""
    b=BG(sp['bg']);n=int(round(d*FPS));ks=sp['ks'];per=sp.get('per',5);S=sp.get('sz',230);C=[cre(k,S) for k in ks];hd=txt([sp['h']],sp.get('size',130),YEL,1700,st=8);sb=txt([sp['s']],52,WH,1650,INT,5) if sp.get('s') else None;rows=-(-len(ks)//per);g=min(.16,d*.55/len(ks));y0=390 if rows==1 else 260;dy=(560-260)/max(1,rows-1) if rows>1 else 0
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.06*t/d)
        for j,c in enumerate(C):
            r,q=divmod(j,per);m=min(per,len(ks)-r*per);x=W//2+(q-(m-1)/2)*(1640/per);t0=j*g
            if t>=t0: put(f,c,x,y0+r*dy-(1-eo(t,t0,.2))*600)
        x,y,s,a=entra(sp['e'],max(0,t-.1),W//2,745);put(f,hd,x,y,s,a)
        if sb is not None: put(f,sb,W//2,865,1,eo(t,.35,.2))
        chr_(f,sp.get('concl',0));o.w(f)
def sh_cap(o,d,sp):
    """capítulo: parte + título en verde y negro sobre clip en movimiento"""
    fr=frames(sp['c'],sp['ts'],d,(960,540));p=txt([sp['p']],70,BLK,700,INT,0);pb=Image.new('RGBA',(p.shape[1]+40,110),(0,0,0,0));ImageDraw.Draw(pb).rounded_rectangle([2,2,pb.width-3,107],18,fill=GV+(255,),outline=BLK,width=4);pb=rgba(pb);hd=txt([sp['h']],220,GV,1700,st=12);col=np.array((20,80,24),np.float32)
    for i,im in enumerate(fr):
        t=i/FPS;im=zoom(im,1.02+.10*t/d);f=cv2.resize((cv2.GaussianBlur(im,(0,0),1.6)*.62+col*.55).clip(0,255).astype(np.uint8),(W,H));u=eo(t,0,.25);k=int(W*u);f[395:705,:k]=(f[395:705,:k]*.25).astype(np.uint8);f[395:403,:k]=GV;f[697:705,:k]=GV
        put(f,pb,W//2,320,max(0,pop(t,.05)));put(f,p,W//2,320,max(0,pop(t,.05)));put(f,hd,W//2,545,1+.9*(1-eo(t,.18,.24)),eo(t,.15,.1));f=flash(f,i);o.w(f)
def sh_ap(o,d,sp):
    """apertura: clips de las 8 finales en mosaico, caen los años y golpea el título verde y negro"""
    P=[('fla19',173),('pal21',14.5),('fla25',217),('flu23',214),('bot24',185),('tacapal',98),('golesldu',226),('ldu23',706)];w,h=470,264;FR=[frames(k,ts,d,(w,h)) for k,ts in P];n=int(round(d*FPS));b=BG('gui');lab=txt(['INFORME ESPECIAL'],80,BLK,900,INT,0);lb=Image.new('RGBA',(lab.shape[1]+40,126),(0,0,0,0));ImageDraw.Draw(lb).rounded_rectangle([2,2,lb.width-3,123],22,fill=GV+(255,),outline=BLK,width=5);lb=rgba(lb);t1=txt(['¿QUIÉN FRENA'],175,GV,1750,st=12);t2=txt(['A BRASIL?'],215,GV,1750,st=13);lg=np.array(LOGO.resize((330,330)));tc=1.55
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.04*t);q=eo(t,tc,.3)
        for j in range(8):
            r,c=divmod(j,4);x=12+c*(w+6)+w//2;y=280+r*(h+240)-r*0;y=(200,860)[r] if False else (230+r*(h+330));u=eo(t,.10*j,.22);y=(168 if r==0 else H-168);fm=np.dstack([FR[j][i],np.full((h,w),255,np.uint8)]);fm[:5]=fm[-5:]=(120,200,40,255);fm[:,:5]=fm[:,-5:]=(120,200,40,255);put(f,fm,x,y-(1-u)*(500 if r==0 else -500))
        if t>tc-.1: k=int(W*q);f[322:758,W//2-k//2:W//2+k//2]=(f[322:758,W//2-k//2:W//2+k//2]*.12).astype(np.uint8)
        if t<tc: put(f,lb,W//2,540,max(0,pop(t,.35)));put(f,lab,W//2,540,max(0,pop(t,.35)))
        else:
            z=1+.05*(t-tc)/3;put(f,t1,W//2+130,428,(1+.9*(1-eo(t,tc,.22)))*z,eo(t,tc,.1));put(f,t2,W//2+130,632,(1+.9*(1-eo(t,tc+.32,.22)))*z,eo(t,tc+.32,.1));put(f,lg,330,540,max(0,pop(t,tc+.7)));
            if tc+.2<t<tc+.32 or tc+.52<t<tc+.64: f=np.roll(f,9*(-1)**i,0)
        o.w(flash(f,i))
def sh_logo(o,d,sp):
    b=BG(sp.get('bg','gui'));n=int(round(d*FPS));lg=np.array(LOGO.resize((520,520)));hd=txt([sp['h']],110,YEL,1700,st=7);sb=txt([sp['s']],50,WH,1650,INT,5) if sp.get('s') else None
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.08*t/d);put(f,lg,W//2,400,pop(t,0)*(1+.04*t/d));x,y,s,a=entra(sp['e'],t,W//2,765);put(f,hd,x,y,s,a)
        if sb is not None: put(f,sb,W//2,870,1,eo(t,.35,.2))
        chr_(f,sp.get('concl',0));o.w(f)
def sh_y(o,d,sp):
    """conclusiones: rayos amarillos girando, banda negra, texto amarillo"""
    b=BG('rayos');n=int(round(d*FPS));hd=txt(wrap(sp['h'],150,1650),150,YEL,1700,st=0);sb=txt([sp['s']],50,WH,1650,INT,0) if sp.get('s') else None;cs=[cre(k,250) for k in sp.get('cr',[])];cy=560 if cs else 480;y0=cy-hd.shape[0]//2-10;y1=cy+hd.shape[0]//2+(90 if sb is not None else 14)
    for i in range(n):
        t=i/FPS;f=cv2.warpAffine(b,cv2.getRotationMatrix2D((W/2,H),3*t,1.25+.04*t),(W,H),borderMode=cv2.BORDER_REPLICATE);k=int(W*eo(t,0,.2));f[y0:y1,W//2-k//2:W//2+k//2]=0;put(f,hd,W//2,cy,(1+.8*(1-eo(t,.08,.2)))*(1+.04*t/d),eo(t,.05,.1))
        if sb is not None: put(f,sb,W//2,cy+hd.shape[0]//2+38,1,eo(t,.3,.2))
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*330,250,max(0,pop(t,.15+.1*j)))
        chr_(f,1);o.w(f)
def sh_com(o,d,sp):
    """pregunta final: globo de comentario que se escribe solo (sin opciones SÍ/NO)"""
    b=BG('rayos');n=int(round(d*FPS));hd=txt(wrap(sp['h'],100,1650),100,YEL,1700,st=0);gl=Image.new('RGBA',(1240,250),(0,0,0,0));g=ImageDraw.Draw(gl);g.rounded_rectangle([6,6,1233,205],44,fill=WH+(255,),outline=BLK,width=7);g.polygon([(170,196),(150,246),(270,198)],fill=WH+(255,),outline=BLK);gl=rgba(gl);T0=sp.get('txt','El próximo campeón será…')
    y0=250-hd.shape[0]//2;y1=250+hd.shape[0]//2;M={}
    for i in range(n):
        t=i/FPS;f=cv2.warpAffine(b,cv2.getRotationMatrix2D((W/2,H),3*t+6,1.27),(W,H),borderMode=cv2.BORDER_REPLICATE);f[y0:y1]=0;put(f,hd,W//2,250);put(f,gl,W//2,620,max(0,pop(t,.05)));k=min(len(T0),int(max(0,t-.3)*26));s=T0[:k]+('|' if int(t*4)%2==0 else ' ')
        if s.strip():
            if s not in M: M={s:txt([s],64,BLK,1150,INT,0)}
            put(f,M[s],W//2,600)
        chr_(f,1);o.w(f)
def sh_fin(o,d,sp):
    b=BG('gui');n=int(round(d*FPS));lg=np.array(LOGO.resize((470,470)));h1=txt(['SUSCRÍBETE'],170,YEL,1700,st=9);h2=txt(['para más informes que miran más allá del marcador'],50,WH,1700,INT,5);h3=txt(['@GUINEOCOMUNICACIONES'],44,GV,1700,INT,4)
    for i in range(n):
        t=i/FPS;f=zoom(b,1+.03*t);put(f,lg,W//2,330,pop(t,0)*(1+.012*math.sin(t*3)));put(f,h1,W//2,690,1+.7*(1-eo(t,.3,.22))+.02*math.sin(t*5),eo(t,.28,.1));put(f,h2,W//2,820,1,eo(t,.6,.25));put(f,h3,W//2,900,1,eo(t,.9,.25));o.w(f)
SHK={k[3:]:v for k,v in list(globals().items()) if k.startswith('sh_')}
SFXK=dict(full=[(.05,'hit')],tv=[(0,'whoosh')],crest=[(.2,'thud')],big=[(.15,'thud')],num=[(0,'whoosh'),(.7,'hit')],barras=[(0,'whoosh')],marc=[(0,'whoosh'),(.3,'thud')],dato=[(.05,'thud'),(.4,'thud')],cap=[(0,'whoosh'),(.2,'thud')],logo=[(.1,'thud')],y=[(.1,'hit')],com=[(.05,'thud')],fin=[(.3,'hit')])
