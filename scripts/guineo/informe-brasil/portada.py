import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from motor import *
from PIL import ImageEnhance
def base():
    im=Image.open(R+'lotes/img/2026-12-29/coloso-brasil-ia.jpg').convert('RGB').crop((36,30,1291,736)).resize((1920,1080),Image.LANCZOS)
    im=ImageEnhance.Color(im).enhance(1.22);im=ImageEnhance.Contrast(im).enhance(1.08);im=ImageEnhance.Brightness(im).enhance(1.12)
    im=im.filter(ImageFilter.UnsharpMask(3,70,2)).convert('RGBA')
    # resplandor en la grieta: es a donde debe ir el ojo
    g=Image.new('RGBA',im.size,(255,130,20,0));ImageDraw.Draw(g).ellipse((1000,680,1360,1010),fill=(255,130,20,95));im=Image.alpha_composite(im,g.filter(ImageFilter.GaussianBlur(70)))
    return im
def texto(im,lin,x,y):
    sh=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(sh);yy=y
    pos=[]
    for t,s,c in lin:
        f=ANT(s);b=d.textbbox((0,0),t,font=f,stroke_width=0);pos.append((t,f,c,x-b[0],yy-b[1],s));yy+=b[3]-b[1]+46
        d.text((pos[-1][3]+8,pos[-1][4]+14),t,font=f,fill=(0,0,0,230),stroke_width=22,stroke_fill=(0,0,0,230))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(9)));d=ImageDraw.Draw(im)
    for t,f,c,a,b,s in pos: d.text((a,b),t,font=f,fill=c,stroke_width=13,stroke_fill=(0,0,0))
    return im,yy
def crest(k,s): return Image.fromarray(cre(k,s))
def pon(im,o,cx,cy): im.alpha_composite(o,(int(cx-o.width/2),int(cy-o.height/2)))
def cierre(im,ec,br,vs=True):
    pon(im,crest(ec,250),200,890);pon(im,crest(br,250),590,890)
    ImageDraw.Draw(im).text((396,890),'VS',font=ANT(110),fill=(255,255,255),anchor='mm',stroke_width=9,stroke_fill=(0,0,0))
    l=LOGO.resize((150,150),Image.LANCZOS);pon(im,l,1815,850);return im
if __name__=='__main__':
    Y=(255,214,0);Wh=(255,255,255);O=R+'scripts/guineo/miniaturas/'
    for n,L in {'A':[('8 COPAS',270,Y),('1 GRIETA',270,Wh)],'B':[('SU PUNTO',250,Wh),('DÉBIL',330,Y)]}.items():
        im,_=texto(base(),L,64,70);im=cierre(im,sys.argv[1],sys.argv[2]).convert('RGB');im.save(O+f'informe-brasil-{n}.jpg',quality=92);im.resize((168,94),Image.LANCZOS).save(f'/home/claude/br/m{n}.png')
