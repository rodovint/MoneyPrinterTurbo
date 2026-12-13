import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter
W,H=1920,1080; rng=np.random.default_rng(3)
def save(im,n): im.save(n+'.png')
# 1 flujo verde (flow field)
im=Image.new('RGB',(W,H),(8,20,10)); d=ImageDraw.Draw(im,'RGBA')
for k in range(2200):
    x,y=rng.uniform(0,W),rng.uniform(0,H); pts=[(x,y)]
    for s in range(60):
        a=math.sin(x*0.0021)*2.2+math.cos(y*0.0027)*2.0; x+=math.cos(a)*6; y+=math.sin(a)*6; pts.append((x,y))
    c=(120,200,40,int(rng.uniform(10,45))); d.line(pts,fill=c,width=2)
save(im.filter(ImageFilter.GaussianBlur(1)),'flujo-verde')
# 2 pizarra tactica
im=Image.new('RGB',(W,H),(10,40,22)); d=ImageDraw.Draw(im)
for i in range(0,W,160): d.rectangle([i,0,i+80,H],fill=(12,46,25))
L=(150,210,160); d.rectangle([80,60,W-80,H-60],outline=L,width=4); d.line([W//2,60,W//2,H-60],fill=L,width=4); d.ellipse([W//2-150,H//2-150,W//2+150,H//2+150],outline=L,width=4)
d.rectangle([80,H//2-220,330,H//2+220],outline=L,width=4); d.rectangle([W-330,H//2-220,W-80,H//2+220],outline=L,width=4)
for _ in range(9):
    x,y=rng.uniform(300,W-300),rng.uniform(150,H-150); d.ellipse([x-18,y-18,x+18,y+18],outline=(255,212,0),width=5)
    d.line([x-15,y+60,x+15,y+90],fill=(230,230,230),width=5); d.line([x+15,y+60,x-15,y+90],fill=(230,230,230),width=5)
im=Image.blend(im,Image.new('RGB',(W,H),(0,0,0)),0.45); save(im.filter(ImageFilter.GaussianBlur(2)),'pizarra')
# 3 rayos amarillos (conclusion)
im=Image.new('RGB',(W,H),(255,212,0)); d=ImageDraw.Draw(im,'RGBA'); cx,cy=W//2,H+200
for k in range(36):
    a0=math.pi+k*math.pi/36; a1=a0+math.pi/72
    d.polygon([(cx,cy),(cx+3000*math.cos(a0),cy+3000*math.sin(a0)),(cx+3000*math.cos(a1),cy+3000*math.sin(a1))],fill=(255,235,90,120))
save(im,'rayos-amarillos')
# 4 red de arco (malla)
im=Image.new('RGB',(W,H),(30,8,8)); d=ImageDraw.Draw(im,'RGBA'); s=70
for y in range(-s,H+s,s):
    for x in range(-s,W+s,s):
        o=s//2 if (y//s)%2 else 0
        d.polygon([(x+o,y),(x+o+s//2,y+s//2),(x+o,y+s),(x+o-s//2,y+s//2)],outline=(140,220,150,110))
g=Image.radial_gradient('L').resize((W,H)); im=Image.composite(Image.new('RGB',(W,H),(0,0,0)),im,g.point(lambda v:min(255,int(v*0.85))))
save(im,'red-arco')
# 5 bokeh de estadio
im=Image.new('RGB',(W,H),(5,12,22)); d=ImageDraw.Draw(im,'RGBA')
for _ in range(160):
    x,y,r=rng.uniform(0,W),rng.uniform(0,H*0.6),rng.uniform(10,70); c=[(255,240,200),(120,200,40),(255,212,0)][rng.integers(3)]
    d.ellipse([x-r,y-r,x+r,y+r],fill=c+(int(rng.uniform(15,60)),))
save(im.filter(ImageFilter.GaussianBlur(6)),'bokeh-estadio')
