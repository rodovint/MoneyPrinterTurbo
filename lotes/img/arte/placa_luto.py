import math,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import numpy as np
F='/tmp/anthropic-skills/skills/canvas-design/canvas-fonts/'
R='/home/claude/moneyprinterturbo/'
def placa(W,H,out):
    S=2; w,h=W*S,H*S
    yy,xx=np.mgrid[0:h:4,0:w:4]; cy=h*.33
    r=np.sqrt(((xx-w/2)/(w*.75))**2+((yy-cy)/(h*.5))**2); t=np.clip(1-r,0,1)[...,None]**1.4
    a=np.array([34,52,46])*(1-t)+np.array([112,136,122])*t
    im=Image.fromarray(a.astype('uint8')).resize((w,h),Image.BICUBIC)
    n=np.random.default_rng(3).normal(0,3,(h,w,1)); im=Image.fromarray(np.clip(np.asarray(im)+n,0,255).astype('uint8')).convert('RGB')
    # vela: halo + llama + cuerpo
    k=H/1920*S*1.0; cx=w//2; fy=int(H*.30*S)
    def lay(draw,blur,col,al):
        m=Image.new('L',(w,h),0); draw(ImageDraw.Draw(m)); m=m.filter(ImageFilter.GaussianBlur(blur*k)).point(lambda v:int(v*al)); im.paste(Image.new('RGB',(w,h),col),(0,0),m)
    def el(rx,ry,dy=0): return lambda d:d.ellipse([cx-rx*k,fy+(dy-ry)*k,cx+rx*k,fy+(dy+ry)*k],fill=255)
    lay(el(250,270),110,(255,214,140),.38); lay(el(110,140),45,(255,222,150),.5)
    def flame(sc,dy):
        pts=[]
        for i in range(201):
            u=i/200*2*math.pi; y=-math.cos(u); x=math.sin(u)*(math.sin((1+y)/2*math.pi*.5+.0))**1.5
            pts.append((cx+x*46*sc*k,fy+(y*105*sc+dy)*k))
        return lambda d:d.polygon(pts,fill=255)
    top=fy+118*k
    b=Image.new('RGB',(w,h)); 
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle([cx-62*k,top,cx+62*k,top+300*k],radius=16*k,fill=255)
    g=np.zeros((h,w,3),'uint8'); xs=np.abs((np.arange(w)-cx)/(62*k)).clip(0,1)[None,:,None]; ys=((np.arange(h)-top)/(300*k)).clip(0,1)[:,None,None]
    c=(np.array([255,246,224])*(1-ys*.28))*(1-xs**2*.22); g[:]=c.astype('uint8'); im.paste(Image.fromarray(g),(0,0),m)
    d=ImageDraw.Draw(im); d.ellipse([cx-62*k,top-12*k,cx+62*k,top+22*k],fill=(255,236,196)); d.line([cx,top+4*k,cx,fy+78*k],fill=(70,58,48),width=int(6*k))
    lay(flame(1,0),3,(255,196,92),1); lay(flame(.62,30),6,(255,246,214),.95)
    # base
    d=ImageDraw.Draw(im); by=top+300*k; d.line([cx-250*k,by,cx+250*k,by],fill=(214,222,214),width=int(3*k))
    def T(s,y,f,z,c,tr=0):
        ft=ImageFont.truetype(F+f,int(z*S)); 
        wd=sum(ft.getlength(q)+tr*S for q in s)-tr*S if tr else ft.getlength(s); x=cx-wd/2
        assert wd<w*.9,(s,wd/w)
        if tr:
            for q in s: d.text((x,y*S),q,font=ft,fill=c,anchor='ls'); x+=ft.getlength(q)+tr*S
        else: d.text((x,y*S),s,font=ft,fill=c,anchor='ls')
    y=by/S; q=1 if H>1500 else .86
    CR=(250,247,238)
    T('NUESTRAS CONDOLENCIAS',y+112*q,'InstrumentSans-Regular.ttf',34*q,(214,226,216),7)
    T('Georka Heilyn Martínez',y+222*q,'Lora-Regular.ttf',84*q,CR)
    T('Abrazamos a Jordy Alcívar,',y+322*q,'Lora-Italic.ttf',50*q,CR)
    T('a sus hijos y a toda su familia.',y+389*q,'Lora-Italic.ttf',50*q,CR)
    lg=Image.open(R+'scripts/guineo/logo-guineo.png').convert('RGBA'); z=int(92*q*S); lg.thumbnail((z,z)); Y=int((H*(.865 if H>1500 else .9))*S); im.paste(lg,(cx-lg.width//2,Y-lg.height//2),lg)
    T('Guineo Comunicaciones',Y/S+(92*q),'InstrumentSans-Regular.ttf',30*q,(226,234,226),1)
    im.resize((W,H),Image.LANCZOS).save(out)
placa(1080,1350,'/tmp/luto/feed.png'); placa(1080,1920,'/tmp/luto/historia.png')
a=Image.open('/tmp/luto/feed.png'); b=Image.open('/tmp/luto/historia.png'); c=Image.new('RGB',(2200,1920),'white'); c.paste(a,(0,0)); c.paste(b,(1120,0)); c.resize((1100,960)).save('/tmp/luto/ver.jpg')
