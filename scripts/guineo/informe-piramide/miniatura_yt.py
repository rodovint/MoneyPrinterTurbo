import os; os.chdir('/home/claude/pir/build')
exec(open('scenes.py').read().split('# ---------- tarjetas')[0]); exec(open('shots.py').read())
im=cv2.cvtColor(cv2.imread('/mnt/user-data/uploads/5e60f010-image.jpg'),cv2.COLOR_BGR2RGB); K=1920/1344
im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_LANCZOS4); bl=cv2.GaussianBlur(im,(0,0),2); im=cv2.addWeighted(im,1.5,bl,-0.5,0)
def shirt(im,x0,y0,x1,y1,rgb,g):
    s=115/900; X=lambda v:int((815+v*s)*K); Y=lambda v:int((55+v*s)*K); r=im[Y(y0):Y(y1),X(x0):X(x1)].astype(np.float32); l=r.mean(2)
    m=np.clip((178-l)/30,0,1); m=cv2.GaussianBlur(m,(0,0),0.9)[...,None]; n=np.clip((l/ max(1,np.median(l[l<170])))*g,0,1.5)[...,None]*np.array(rgb,np.float32)
    im[Y(y0):Y(y1),X(x0):X(x1)]=(r*(1-m)+n.clip(0,255)*m).astype(np.uint8)
shirt(im,190,215,410,405,(214,216,222),0.93); shirt(im,535,190,740,405,(26,150,78),0.95)
f=im.astype(np.float32)
# oscurece izquierda (texto) y vallas
xx=np.arange(1920)[None,:,None]; dk=np.clip((820-xx)/820,0,1)*0.55; f*=1-dk; f=f.clip(0,255).astype(np.uint8)
for y0,y1,x1 in ((435,600,720),(610,700,640)): 
    b=f[y0:y1,0:x1]; g=cv2.GaussianBlur(b,(0,0),7); a=(np.clip((x1-np.arange(x1))/80,0,1)*1.0)[None,:,None]; f[y0:y1,0:x1]=(b*(1-a)+g*0.62*a).astype(np.uint8)
f=cv2.convertScaleAbs(f,alpha=1.08,beta=2)
def T3(lines,size,cols):
    F=ANT(size); lh=int(size*1.14); w=int(max(F.getlength(l) for l in lines))+70; im=Image.new('RGBA',(w,lh*len(lines)+70),(0,0,0,0)); sh=im.copy(); d=ImageDraw.Draw(sh)
    for i,l in enumerate(lines): d.text((44,44+lh*i+lh//2),l,font=F,fill=(0,0,0,255),anchor='lm',stroke_width=16,stroke_fill=(0,0,0,255))
    im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(10))); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines): d.text((35,35+lh*i+lh//2),l,font=F,fill=cols[i],anchor='lm',stroke_width=11,stroke_fill=BLK)
    return rgba(im)
def base(): return f.copy()
def logo(g): lg=rgba(LOGO.resize((130,130))); put(g,lg,1825,95)
a=base(); t=T3(['222','CLUBES'],300,[YEL,YEL]); s=T3(['SOLO 2 SUBEN'],150,[WH]); put(a,t,45+t.shape[1]//2,395); put(a,s,45+s.shape[1]//2,825)
put(a,cre('pat',150),1090,150); put(a,cre('agu',165),1412,150); put(a,cre('akd',200),1330,890); logo(a)
b=base(); t=T3(['SOLO 2','SUBEN'],280,[YEL,YEL]); s=T3(['DE 222 CLUBES'],140,[WH]); put(b,s,45+s.shape[1]//2,190); put(b,t,45+t.shape[1]//2,590); put(b,cre('akd',200),1330,890); logo(b)
os.makedirs('/mnt/user-data/outputs/port',exist_ok=True)
for n,x in (('A',a),('B',b)):
    i=Image.fromarray(x); i.resize((1280,720),Image.LANCZOS).save(f'/mnt/user-data/outputs/port/portada-youtube-{n}.png'); i.resize((168,94),Image.LANCZOS).save(f'/tmp/t/mini{n}.png')
c=Image.new('RGB',(1300,760),(60,60,60)); c.paste(Image.fromarray(a).resize((860,484)),(0,0)); c.paste(Image.fromarray(b).resize((430,242)),(866,0)); c.paste(Image.open('/tmp/t/miniA.png'),(20,520)); c.paste(Image.open('/tmp/t/miniB.png'),(220,520)); c.paste(Image.fromarray(a[60:260,1040:1480]).resize((620,282)),(440,490)); c.save('/tmp/t/yt.jpg')
Image.fromarray(base()).save('/home/claude/pir/clips/piramide-ia.png')
