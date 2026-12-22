import cv2, subprocess, numpy as np
CD='/home/claude/pir/clips/'; ES='/home/claude/pir/esc/'
CLI={ # archivo, credito, recorte px (x,y,w,h) o None
 'gol':('pat-gol.mp4','Video: FEF · Ascenso Nacional',(147,0,985,554)),'copa':('pat-copa.mp4','Video: FEF · Ascenso Nacional',(147,0,985,554)),
 'cam':('pat-camerino.mp4','Video: FEF · Ascenso Nacional',(147,0,985,554)),'cierre':('pat-cierre.mp4','Video: FEF · Ascenso Nacional',(147,0,985,554)),
 'ini':('pat-inicio.mp4','Video: FEF · Ascenso Nacional',(295,0,985,554)),'hin':('akd-hinchada.mp4','Video: transmisión Ascenso Nacional 2025',None),
 'min':('akd-escudo.mp4','Video: transmisión Ascenso Nacional 2025',None),'inv':('inv.mp4','Video: @PaulLopezEc / Machdeportes',(0,430,720,405)),
 'fest':('akd-fest.mp4','Video: Direct Fútbol (TikTok)',(0,420,576,324)),'olm':('olm-seg.mp4','Video: Radio Tricolor FM (TikTok)',(0,390,576,324)),
 'nac':('nac-b.mp4','Fotos vía xDoTeS (TikTok)',(0,90,576,324)),'egas':('egas.mp4','Video: Estadio / Ecuavisa',(200,60,960,540))}
CR={'pat':'Patria.png','agu':'RioAguarico.png','akd':'svg_Deportivo_Quito.png','nac':'svg_El_Nacional.png','olm':'DeportivoOlmedo.png','min':'Mineros.png','ame':'DeportivoAmerica.png','dun':'Dunamis04.png',
 'fef':R+'lotes/img/escudos/fef.png','lp':R+'lotes/img/escudos/LigaPro .png'}
COL={'pat':(150,156,168),'agu':(0,150,96),'akd':(20,70,190),'nac':(210,24,50),'olm':(215,30,46),'bokeh':(120,200,40),'guineo':(120,200,40),'egas':(255,212,0),'red':(230,45,45),'liga':(80,120,230)}
WALL=['7DeFebrero','BonitaBanana','CASamborondon','CDAmpetra','CDEstudiantes','CDLaUnion','CDSantaElena','CDUnibolivar','CDUniversitario','DanubioSC','Dunamis04','FCInsutec','IndependienteAzogues','Orellanense','PeñarolClub','PortoviejoFC','PrimeroDeMayo','QuitoFC','RioAguarico','Patria','Mineros','DeportivoOlmedo','DeportivoAmerica','svg_Deportivo_Quito']
def rgba(im): a=np.array(im.convert('RGBA')); return a
def trim(im):
    b=im.getchannel('A').point(lambda v:255 if v>12 else 0).getbbox(); return im.crop(b)
_cc={}
def cre(k,s):
    if (k,s) in _cc: return _cc[(k,s)]
    p=CR.get(k,k+'.png'); p=p if p.startswith('/') else ES+p
    im=trim(Image.open(p).convert('RGBA')); f=min(s/im.width,s/im.height); im=im.resize((max(1,int(im.width*f)),max(1,int(im.height*f))),Image.LANCZOS)
    # sombra suave
    pad=30; o=Image.new('RGBA',(im.width+2*pad,im.height+2*pad),(0,0,0,0)); sh=Image.new('RGBA',o.size,(0,0,0,0)); sh.paste((0,0,0,170),(pad+6,pad+10),im.getchannel('A')); o=Image.alpha_composite(o,sh.filter(ImageFilter.GaussianBlur(10))); o.alpha_composite(im,(pad,pad))
    _cc[(k,s)]=rgba(o); return _cc[(k,s)]
def txt(lines,size,col=WH,maxw=1700,font=ANT,st=6,al='c'):
    if isinstance(lines,str): lines=[lines]
    f=font(size); m=ImageDraw.Draw(Image.new('L',(4,4)))
    while max(m.textlength(l,font=f) for l in lines)>maxw and size>24: size-=3; f=font(size)
    lh=int(size*1.18); w=int(max(m.textlength(l,font=f) for l in lines))+60; h=lh*len(lines)+50
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        d.text((w//2,25+lh*i+lh//2),l,font=f,fill=col,anchor='mm',stroke_width=st,stroke_fill=BLK)
    return rgba(im)
def wrap(t,size,maxw):
    f=ANT(size); m=ImageDraw.Draw(Image.new('L',(4,4))); out=[]; cur=''
    for w in t.split():
        c=(cur+' '+w).strip()
        if m.textlength(c,font=f)>maxw and cur: out.append(cur); cur=w
        else: cur=c
    return out+[cur]
def put(fr,a,cx,cy,s=1.0,al=1.0):
    if s<=0.02 or al<=0.01: return
    if abs(s-1)>0.004: a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_LINEAR)
    h,w=a.shape[:2]; x=int(round(cx-w/2)); y=int(round(cy-h/2)); x0,y0=max(0,x),max(0,y); x1,y1=min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    p=a[y0-y:y1-y,x0-x:x1-x]; m=(p[...,3:].astype(np.float32)*(al/255)); r=fr[y0:y1,x0:x1]
    fr[y0:y1,x0:x1]=(r*(1-m)+p[...,:3]*m).astype(np.uint8)
def pop(t,t0=0): 
    u=(t-t0)/0.32
    return 0 if u<=0 else (1 if u>=1 else 1+2.2*(u-1)**3+1.2*(u-1)**2*1.0 if u>0 else 0)
def eo(t,t0,D): u=min(1,max(0,(t-t0)/D)); return 1-(1-u)**3
def frames(key,ts,d,size,spd=1.0,crop='def'):
    f,cr,c=CLI[key]; c=c if crop=='def' else crop; n=int(round(d*FPS)); w,h=size
    vf=(f"crop={c[2]}:{c[3]}:{c[0]}:{c[1]}," if c else '')+f"setpts=PTS/{spd},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=bicubic,crop={w}:{h},eq=saturation=1.12:contrast=1.04"
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(ts),'-t',f'{d*spd+0.3:.3f}','-i',CD+f,'-vf',vf,'-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    k=len(r)//(w*h*3); assert k>0,(key,ts); a=np.frombuffer(r[:k*w*h*3],np.uint8).reshape(k,h,w,3); return [a[min(i,k-1)] for i in range(n)]
_ch=[None]
def chr_(fr):
    if _ch[0] is None: _ch[0]=rgba(Image.open('png/chrome.png'))[:110]
    a=_ch[0]; m=a[...,3:].astype(np.float32)/255; fr[:110]=(fr[:110]*(1-m)+a[...,:3]*m).astype(np.uint8)
def zoom(im,z,dx=0,dy=0):
    h,w=im.shape[:2]; M=np.float32([[z,0,(1-z)*w/2+dx],[0,z,(1-z)*h/2+dy]]); return cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
class Out:
    def __init__(s,p): s.p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
    def w(s,f): s.p.stdin.write(f.tobytes())
    def end(s): s.p.stdin.close(); assert s.p.wait()==0
def cred(t):
    f=INT(26); m=ImageDraw.Draw(Image.new('L',(4,4))); w=int(m.textlength(t,font=f))+36; im=Image.new('RGBA',(w,46),(0,0,0,170)); ImageDraw.Draw(im).text((w//2,23),t,font=f,fill=WH,anchor='mm'); return rgba(im)
def sh_tv(o,d,sp):
    """ventana tipo TV: columna de escudo+texto a un lado, clip al otro, borde del color del club"""
    col=COL[sp['col']]; ww,wh=1200,676; fr0=frames(sp['c'],sp['ts'],d,(ww,wh),sp.get('spd',1),sp.get('crop','def')); left=sp.get('side','l')=='l'
    wx=(W-60-ww//2) if left else (60+ww//2); wy=490; tx=(60+(wx-ww//2-60)//2-10) if left else (wx+ww//2+(W-60-wx-ww//2)//2+5); bgim=np.array(BGS[sp['bg']]) 
    lines=wrap(sp['h'],92,520); hd=txt(lines,92,sp.get('hc',YEL),530); sb=txt(wrap(sp['s'],44,520),44,WH,530,INT,4) if sp.get('s') else None
    cs=[cre(k,300 if len(sp.get('cr',[]))==1 else 210) for k in sp.get('cr',[])]; cd=cred(CLI[sp['c']][1]); n=len(fr0)
    frame=np.zeros((wh+24,ww+24,4),np.uint8); frame[...,:3]=col; frame[...,3]=255
    hy=(600 if cs else 440); 
    for i in range(n):
        t=i/FPS; f=zoom(bgim,1.0+0.05*t/d); s=0.75+0.25*eo(t,0,0.28); im=fr0[i]; z=1.0+(0.10*t/d if i%2==0 or True else 0); im=zoom(im,z)
        if t>d*0.55 and sp.get('punch',1): im=zoom(im,1.16)      # segundo encuadre: acercamiento a mitad de toma
        frame[12:-12,12:-12,:3]=im; put(f,frame,wx,wy,s if s<0.995 else 1)
        put(f,cd,wx-ww//2+cd.shape[1]/2,wy+wh//2+42,1,eo(t,0.2,0.2))
        for j,c in enumerate(cs): put(f,c,tx+(j-(len(cs)-1)/2)*240,330,max(0,pop(t,0.12+0.1*j)))
        y=hy-(1-eo(t,0.18,0.25))*420; put(f,hd,tx,y); 
        if sb is not None: put(f,sb,tx,hy+hd.shape[0]//2+sb.shape[0]//2-10,1,eo(t,0.45,0.2))
        if i<3: f=cv2.addWeighted(f,1-0.28*(3-i),np.full_like(f,255),0.28*(3-i),0)
        chr_(f); o.w(f)
def sh_full(o,d,sp):
    """clip a pantalla completa con flash, zoom y texto grande"""
    fr0=frames(sp['c'],sp['ts'],d,(W,H),sp.get('spd',1),sp.get('crop','def')); hd=txt([sp['h']],sp.get('size',150),sp.get('hc',YEL),1700,st=8); sb=txt([sp['s']],54,WH,1600,INT,5) if sp.get('s') else None
    cs=[cre(k,230) for k in sp.get('cr',[])]; cd=cred(CLI[sp['c']][1]); g=np.ones((H,1,1),np.float32); g[620:]=np.linspace(1,0.45,H-620)[:,None,None]
    for i,im in enumerate(fr0):
        t=i/FPS; z=1.0+0.09*t/d if sp.get('zi',1) else 1.10-0.09*t/d; im=zoom(im,z)
        if t>d*0.55 and sp.get('punch',1): im=zoom(im,1.18,0,sp.get('dy',0))
        f=(im*g).astype(np.uint8); hy=800; s=1+0.7*(1-eo(t,0.08,0.22)); put(f,hd,W//2,hy,s,eo(t,0.05,0.12))
        if sb is not None: put(f,sb,W//2,hy+115,1,eo(t,0.3,0.2))
        for j,c in enumerate(cs): put(f,c,190+j*240,300,max(0,pop(t,0.1+0.1*j)))
        put(f,cd,W-50-cd.shape[1]/2,140)
        if i<4: f=cv2.addWeighted(f,1-0.23*(4-i),np.full_like(f,255),0.23*(4-i),0)
        chr_(f); o.w(f)
def sh_crest(o,d,sp):
    """escudos grandes entrando con golpe sobre fondo del club con el logo del canal"""
    bgim=np.array(BGS[sp['bg']]); n=int(round(d*FPS)); ks=sp['cr']; S={1:520,2:430,3:360}[len(ks)]; cs=[cre(k,S) for k in ks]; mid=txt([sp['mid']],200,YEL,520,st=8) if sp.get('mid') else None
    hd=txt([sp['h']],120,sp.get('hc',WH),1700,st=7); sb=txt([sp['s']],52,WH,1650,INT,5) if sp.get('s') else None
    gap={1:0,2:(900 if mid is not None else 620),3:560}[len(ks)]
    for i in range(n):
        t=i/FPS; f=zoom(bgim,1.0+0.10*t/d,-30*t/d); sh=0
        for j,c in enumerate(cs):
            a=0.10*j; s=pop(t,a)*(1+0.05*t/d); 
            if a+0.24<t<a+0.40: sh=6*(-1)**i
            put(f,c,W//2+(j-(len(cs)-1)/2)*gap,400,s)
        if mid is not None: put(f,mid,W//2,400,1+0.8*(1-eo(t,0.25,0.2)),eo(t,0.22,0.12))
        put(f,hd,W//2+(1-eo(t,0.15,0.28))*1500*(1 if sp.get('dir',1)>0 else -1),755)
        if sb is not None: put(f,sb,W//2,860,1,eo(t,0.4,0.2))
        if sh: f=np.roll(f,sh,0)
        chr_(f); o.w(f)
def sh_wall(o,d,sp):
    bgim=np.array(BGS['guineo']); n=int(round(d*FPS)); cs=[cre(k,190) for k in WALL]; hd=txt([sp['h']],170,YEL,1700,st=9); sb=txt([sp['s']],58,WH,1600,INT,5) if sp.get('s') else None
    band=np.zeros((330,W,4),np.uint8); band[...,:3]=(14,60,16); band[...,3]=225
    for i in range(n):
        t=i/FPS; f=zoom(bgim,1.0+0.06*t/d)
        for j,c in enumerate(cs):
            r,q=divmod(j,8); y=235+r*240; x=150+q*231; a=0.035*((j*7)%24); u=eo(t,a,0.22); put(f,c,x,y-(1-u)*700)
        if t>sp.get('tt',0.9):
            t2=t-sp.get('tt',0.9); put(f,band,W//2,490,1,min(1,t2/0.1)); put(f,hd,W//2,460,1+0.8*(1-eo(t2,0,0.2)),min(1,t2/0.08)); 
            if sb is not None: put(f,sb,W//2,590,1,eo(t2,0.15,0.2))
        chr_(f); o.w(f)
def sh_big(o,d,sp):
    """texto grande sobre clip desenfocado y teñido (nunca fondo negro)"""
    fr0=frames(sp['c'],sp['ts'],d,(480,270)); col=np.array(COL[sp['col']],np.float32)*0.55; hd=txt([sp['h']],sp.get('size',190),sp.get('hc',WH),1720,st=9); sb=txt([sp['s']],56,WH,1650,INT,5) if sp.get('s') else None
    lg=np.array(LOGO.resize((760,760))); lg[...,3]=(lg[...,3]*0.20).astype(np.uint8); cs=[cre(k,250) for k in sp.get('cr',[])]; e=sp.get('e','drop')
    for i,im in enumerate(fr0):
        t=i/FPS; im=cv2.GaussianBlur(im,(0,0),2.2); im=(im*0.55+col*0.62).clip(0,255).astype(np.uint8); f=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC); put(f,lg,1500,520)
        y=520 if cs else 470
        if e=='drop': yy=y-(1-eo(t,0,0.25))*700; ss=1
        elif e=='punch': yy=y; ss=1+0.9*(1-eo(t,0,0.22))
        else: yy=y; ss=max(0,pop(t,0))
        put(f,hd,W//2,yy,ss*(1+0.04*t/d))
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*320,270,max(0,pop(t,0.2+0.1*j)))
        if sb is not None: put(f,sb,W//2,y+165,1,eo(t,0.3,0.2))
        chr_(f); o.w(f)
def sh_ybig(o,d,sp):
    """conclusiones: rayos amarillos girando, banda negra y texto amarillo"""
    base=np.array(BGS['rayos']); n=int(round(d*FPS)); hd=txt(wrap(sp['h'],150,1650),150,YEL,1700,st=0); sb=txt([sp['s']],52,WH,1650,INT,0) if sp.get('s') else None; cs=[cre(k,250) for k in sp.get('cr',[])]; cy=520 if cs else 470
    hh=hd.shape[0]//2+(90 if sb is not None else 20)
    for i in range(n):
        t=i/FPS; M=cv2.getRotationMatrix2D((W/2,H*1.0),3*t,1.25+0.04*t); f=cv2.warpAffine(base,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        w=int(W*eo(t,0,0.2)); f[cy-hd.shape[0]//2-10:cy-hd.shape[0]//2-10+hh*2-(0 if sb is not None else 0),W//2-w//2:W//2+w//2]=0
        put(f,hd,W//2,cy+(0),(1+0.8*(1-eo(t,0.08,0.2)))*(1+0.04*t/d),eo(t,0.05,0.1))
        if sb is not None: put(f,sb,W//2,cy+hd.shape[0]//2+45,1,eo(t,0.3,0.2))
        for j,c in enumerate(cs): put(f,c,W//2+(j-(len(cs)-1)/2)*320,250,max(0,pop(t,0.15+0.1*j)))
        chr_(f); o.w(f)
IMG={'selva':R+'lotes/img/2026-12-19/aguarico-selva.png','bus':R+'lotes/img/2026-12-19/aguarico-camino.png'}
def sh_img(o,d,sp):
    im=Image.open(IMG[sp['i']]).convert('RGB').crop((10,14,1062,1906)); im=im.resize((2100,int(2100*im.height/im.width))); a=np.array(im); n=int(round(d*FPS)); hd=txt([sp['h']],140,YEL,1500,st=8); sb=txt([sp['s']],54,WH,1500,INT,5) if sp.get('s') else None
    cs=[cre(k,250) for k in sp.get('cr',[])]; y0,y1=[int(v*(a.shape[0]-1180)) for v in sp.get('y',(0.35,0.6))]
    for i in range(n):
        t=i/FPS; u=t/d; y=int(y0+(y1-y0)*u); x=int(90*(u if sp.get('dir',1)>0 else 1-u)); f=a[y:y+H,x:x+W].copy(); f[600:]=(f[600:]*np.linspace(1,0.5,H-600)[:,None,None]).astype(np.uint8)
        put(f,hd,W//2,790,1+0.7*(1-eo(t,0.05,0.22)),eo(t,0.03,0.1))
        if sb is not None: put(f,sb,W//2,895,1,eo(t,0.3,0.2))
        for j,c in enumerate(cs): put(f,c,220,320,max(0,pop(t,0.1)))
        if i<3: f=cv2.addWeighted(f,1-0.28*(3-i),np.full_like(f,255),0.28*(3-i),0)
        chr_(f); o.w(f)
SHK={'tv':sh_tv,'full':sh_full,'crest':sh_crest,'wall':sh_wall,'big':sh_big,'img':sh_img,'ybig':sh_ybig}
SHS={'tv':[(0,'whoosh')],'full':[(0.08,'hit')],'crest':[(0.2,'thud')],'wall':[(0,'whoosh'),(0.9,'thud')],'big':[(0.2,'thud')],'img':[(0,'whoosh')],'ybig':[(0.1,'hit')]}
