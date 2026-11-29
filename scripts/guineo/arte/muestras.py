import numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
CF="/tmp/anthropic-skills/skills/canvas-design/canvas-fonts/"; GF="/home/claude/mpt4/scripts/guineo/fonts/"
BIG=lambda n: ImageFont.truetype(CF+"BigShoulders-Bold.ttf",n); MONO=lambda n: ImageFont.truetype(CF+"GeistMono-Bold.ttf",n)
BRI=lambda n: ImageFont.truetype(CF+"BricolageGrotesque-Bold.ttf",n); SER=lambda n: ImageFont.truetype(CF+"InstrumentSerif-Italic.ttf",n)
Y=(246,201,14); G=(125,186,47); K=(14,15,13); C=(244,238,222)
W,H=1080,1920
def grano(im,s=7):
    a=np.asarray(im.convert("RGB")).astype(np.float32); a+=np.random.default_rng(5).normal(0,s,a.shape[:2])[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def semitono(d,x0,y0,x1,y1,col,paso=22,rmax=7,dirx=True):
    for y in range(y0,y1,paso):
        for x in range(x0,x1,paso):
            t=(x-x0)/(x1-x0) if dirx else (y-y0)/(y1-y0); r=rmax*t
            if r>0.6: d.ellipse([x-r,y-r,x+r,y+r],fill=col)
def cancha(d,x0,y0,x1,y1,col,w=4):
    d.rectangle([x0,y0,x1,y1],outline=col,width=w); my=(y0+y1)//2; d.line([(x0,my),(x1,my)],fill=col,width=w)
    cx=(x0+x1)//2; r=(x1-x0)//6; d.ellipse([cx-r,my-r,cx+r,my+r],outline=col,width=w)
    aw=(x1-x0)*0.55; d.rectangle([cx-aw/2,y0,cx+aw/2,y0+(y1-y0)*0.16],outline=col,width=w); d.rectangle([cx-aw/2,y1-(y1-y0)*0.16,cx+aw/2,y1],outline=col,width=w)
def escudo(p,lado):
    e=Image.open(p).convert("RGBA"); k=lado/max(e.size); return e.resize((int(e.width*k),int(e.height*k)),Image.LANCZOS)
M="/home/claude/mpt4/lotes/img/escudos/"
# ---------- 1) REEL DE NOTICIAS: clásico del Astillero ----------
im=Image.new("RGBA",(W,H),K+(255,)); d=ImageDraw.Draw(im)
cancha(d,90,260,990,1700,(34,36,32),3)
d.polygon([(0,0),(W,0),(W,560),(0,820)],fill=Y)
semitono(d,0,560,W,900,Y,paso=26,rmax=11)
d.polygon([(0,1500),(W,1300),(W,H),(0,H)],fill=G)
semitono(d,0,1180,W,1500,G,paso=26,rmax=11,dirx=False)
d.text((70,96),"GUINEO · NOTICIAS",font=MONO(34),fill=K); d.text((W-70,96),"29.11.2026",font=MONO(34),fill=K,anchor="ra")
d.text((60,150),"CLÁSICO",font=BIG(250),fill=K); d.text((66,400),"DEL ASTILLERO",font=BIG(120),fill=K)
e1=escudo(M+"barcelona.png",300); e2=escudo(M+"emelec.png",300)
im.alpha_composite(e1,(150,930-e1.height//2)); im.alpha_composite(e2,(W-150-e2.width,930-e2.height//2))
d=ImageDraw.Draw(im); d.text((W/2,930),"vs",font=SER(150),fill=C,anchor="mm")
d.line([(140,1140),(W-140,1140)],fill=(80,82,76),width=2)
d.text((140,1170),"FECHA 15",font=MONO(30),fill=(170,170,160)); d.text((W-140,1170),"MONUMENTAL · 19:00",font=MONO(30),fill=(170,170,160),anchor="ra")
d.text((W/2,1270),"¿Quién manda en Guayaquil?",font=BRI(66),fill=C,anchor="mm")
d.text((70,H-120),"@GUINEOCOMUNICACIONES",font=MONO(34),fill=K)
grano(im).save("1-reel-noticias.png")
# ---------- 2) GUINEO ANIMACIÓN: placa de título ----------
b=Image.open("/home/claude/mpt4/lotes/img/clasificacion/kaviedes.png").convert("RGBA").resize((W,H))
im=b.copy(); d=ImageDraw.Draw(im)
som=Image.new("RGBA",(W,H),(0,0,0,0)); ds=ImageDraw.Draw(som); ds.rectangle([0,0,W,520],fill=(0,0,0,150)); ds.rectangle([0,1350,W,H],fill=(0,0,0,170)); im.alpha_composite(som.filter(ImageFilter.GaussianBlur(30)))
d=ImageDraw.Draw(im)
d.rectangle([70,110,80,330],fill=Y)
d.text((110,105),"HISTORIAS DE PLASTILINA",font=MONO(32),fill=Y); d.text((110,150),"Nº 04",font=BIG(170),fill=C)
d.text((W-70,120),"2001",font=SER(110),fill=Y,anchor="ra")
d.text((70,1430),"EL DÍA QUE",font=BIG(120),fill=C); d.text((70,1545),"ROMPIMOS",font=BIG(190),fill=Y); d.text((70,1730),"LA MALDICIÓN",font=BIG(120),fill=C)
for i in range(9): d.ellipse([W-110,1450+i*42,W-96,1464+i*42],fill=G)
grano(im,5).save("2-animacion.png")
# ---------- 3) LOGO SRF (variante) ----------
S=1080; im=Image.new("RGBA",(S,S),K+(255,)); d=ImageDraw.Draw(im)
cx=cy=S//2
for r in range(470,120,-34): d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=(30,32,28),width=2)
semitono(d,0,0,S,S,(28,30,26),paso=30,rmax=6)
d.pieslice([cx-430,cy-430,cx+430,cy+430],200,340,fill=Y); d.pieslice([cx-430,cy-430,cx+430,cy+430],20,160,fill=G)
d.ellipse([cx-330,cy-330,cx+330,cy+330],fill=K)
d.text((cx,cy-20),"SRF",font=BIG(330),fill=C,anchor="mm")
d.line([(cx-230,cy+140),(cx+230,cy+140)],fill=Y,width=6)
d.text((cx,cy+195),"SÚPER RESUMEN FUTBOLERO",font=MONO(34),fill=C,anchor="mm")
d.text((cx,cy-380),"GUINEO",font=MONO(40),fill=K,anchor="mm"); d.text((cx,cy+382),"MARTES · JUEVES",font=MONO(36),fill=K,anchor="mm")
grano(im,5).save("3-logo-srf.png")
