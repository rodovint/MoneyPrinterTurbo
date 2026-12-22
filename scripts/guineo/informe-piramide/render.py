exec(open('scenes.py').read())
S=[(t,[o]) for t,o,b in S]
import shutil
os.makedirs('seg',exist_ok=True); os.makedirs('png',exist_ok=True)
Image.new('RGBA',(W,H),(0,0,0,0)).save('png/empty.png')
NOCH[0]=False
ch=chrome(Image.new('RGBA',(W,H),(0,0,0,0))); ch.save('png/chrome.png'); chc=chrome(Image.new('RGBA',(W,H),(0,0,0,0)),True); chc.save('png/chrome-c.png')
NOCH[0]=True
EFF=['drop','punch','slide','rise','pop','slideL','fade']
ei=[0]; last=['']
def next_eff(pref=None):
    if pref: last[0]=pref; return pref
    while True:
        e=EFF[ei[0]%len(EFF)]; ei[0]+=1
        if e!=last[0]: last[0]=e; return e
def eff(e,d):
    A=0.45
    if e=='drop': return '[1:v]null[c]', f"x=0:y='if(lt(t,{A}),-1080*pow(1-t/{A},2),-22*sin((t-{A})*20)*exp(-(t-{A})*8))'"
    if e=='slide': return '[1:v]null[c]', f"x='if(lt(t,{A}),1920*pow(1-t/{A},3),0)':y=0"
    if e=='slideL': return '[1:v]null[c]', f"x='if(lt(t,{A}),-1920*pow(1-t/{A},3),0)':y=0"
    if e=='rise': return '[1:v]null[c]', f"x=0:y='if(lt(t,{A}),1080*pow(1-t/{A},3),0)'"
    if e=='fade': return '[1:v]fade=t=in:st=0:d=0.5:alpha=1[c]', 'x=0:y=0'
    if e=='punch': f="(1+0.6*pow(max(0,1-t/0.35),2))"
    else: f="if(lt(t,0.3),0.15+0.93*t/0.3,if(lt(t,0.45),1.08-0.08*(t-0.3)/0.15,1))"
    return f"[1:v]scale=w='trunc(1920*{f}/2)*2':h='trunc(1080*{f}/2)*2':eval=frame[c]", "x='(W-w)/2':y='(H-h)/2'"
SFX=[]
def sfx_for(e,t):
    if e=='drop': SFX.append((t+0.42,'thud'))
    elif e in('slide','slideL','rise'): SFX.append((t,'whoosh'))
    elif e in('punch','pop'): SFX.append((t+0.05,'hit'))
CH=[]  # (t,d,kind,data)
n=[0]
def seg_name(): n[0]+=1; return f'seg/{n[0]:04d}.mp4'
ENC=lambda d,out:['-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p','-an','-t',f'{d:.3f}',out]
def savep(img,tag):
    p=f'png/{tag}.png'; img.save(p); return p
pc=[0]
def P(img): pc[0]+=1; return savep(img,f'p{pc[0]}')
def render_layer(t,d,base,content,e,concl=False,drift=False):
    out=seg_name(); bp=P(base); cp=P(content); chp='png/chrome-c.png' if concl else 'png/chrome.png'
    pre,ovx=eff(e,d); sfx_for(e,t)
    bf="[0:v]scale=2016:1134,crop=1920:1080:x='96*t/%.3f':y=27[b]"%d if drift else "[0:v]null[b]"
    fc=f"{bf};{pre};[b][c]overlay={ovx}[v];[v][2:v]overlay=0:0"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',bp,'-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',cp,'-i',chp,'-filter_complex',fc]+ENC(d,out),check=True)
    return out
def render_tight(t,d,full,concl=False,z=1.12):
    out=seg_name(); fp=P(full); chp='png/chrome-c.png' if concl else 'png/chrome.png'
    sw,sh=int(W*z)//2*2,int(H*z)//2*2
    fc=f"[0:v]scale={sw}:{sh},crop=1920:1080:x='(iw-1920)/2':y='(ih-1080)/2+20*t/{d:.3f}'[b];[b][1:v]overlay=0:0"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',fp,'-i',chp,'-filter_complex',fc]+ENC(d,out),check=True)
    return out
def render_full_clip(t,d,s,ts,cred,txt):
    out=seg_name(); o=credit_ov(cred).copy()
    e=None
    if txt is not None: e=next_eff(); 
    tp=P(txt) if txt is not None else 'png/empty.png'; crp=P(credit_ov(cred))
    pre,ovx=eff(e or 'fade',d); pre=pre.replace('[1:v]','[2:v]')
    if e: sfx_for(e,t)
    fc=f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,scale=2112:1188,crop=1920:1080:x='192*t/{d:.3f}':y=54,fps={FPS},eq=brightness=-0.06[b];{pre};[b][c]overlay={ovx}[v];[v][1:v]overlay=0:0[v2];[v2][3:v]overlay=0:0"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ts),'-t',f'{d+0.2:.3f}','-i',s,'-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',crp,'-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',tp,'-i','png/chrome.png','-filter_complex',fc]+ENC(d,out),check=True)
    return out
def render_photo(t,d,p,box,cred,txt,j):
    ph=photo(p,70,box); 
    if cred: ImageDraw.Draw(ph)
    base=ph; content=txt if (txt is not None and j==0) else Image.new('RGBA',(W,H),(0,0,0,0))
    if txt is not None and j>0: base=base.convert('RGBA'); base.alpha_composite(txt); base=base.convert('RGB')
    if cred: base=base.convert('RGBA'); base.alpha_composite(credit_ov(cred)); base=base.convert('RGB')
    e=next_eff() if (txt is not None and j==0) else 'fade'
    return render_layer(t,d,base,content,e,drift=True)
def render_ficha_clip(t,d,k,idx):
    out=seg_name(); im,(fail,c2)=ficha(k); x0,y0,x1,y1=window_pos(fail); dd=ImageDraw.Draw(im)
    dd.rectangle([x0-10,y0-10,x1+10,y1+10],fill=c2); dd.rectangle([x0,y1+10,x1+10,y1+60],fill=BLK); T(dd,(x0+14,y1+35),CRED[k],INT(26),WH,'lm')
    im=im.convert('RGBA'); im.alpha_composite(Image.open('png/chrome.png')); p=P(im.convert('RGB'))
    s,ts=CLIPS[k][idx]; ww,wh=x1-x0,y1-y0; pre="crop=iw:ih*0.8:0:0," if k=="malaga" else ""
    fc=f"[1:v]{pre}scale={int(ww*1.15)}:{int(wh*1.15)}:force_original_aspect_ratio=increase,crop={int(ww*1.15)}:{int(wh*1.15)},crop={ww}:{wh}:x='(iw-{ww})*t/{d:.3f}':y='(ih-{wh})/2',fps={FPS}[c];[0:v][c]overlay={x0}:{y0}"
    subprocess.run(['ffmpeg','-v','error','-y','-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',p,'-ss',str(ts+(0 if t==0 else 0)),'-t',f'{d+0.2:.3f}','-i',s,'-filter_complex',fc]+ENC(d,out),check=True)
    if idx==0: SFX.append((t,'whoosh'))
    return out
def render_apertura(t,d):
    out=seg_name()
    subprocess.run(['ffmpeg','-v','error','-y','-i','apertura.mp4','-filter_complex',f"[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps={FPS},tpad=stop_mode=clone:stop_duration=10[v]",'-map','[v]']+ENC(d,out),check=True)
    SFX.append((t,'whoosh')); return out
segs=[]
def split(t0,t1,mx=2.4):
    D=t1-t0; n=max(1,math.ceil(D/mx)); fr=lambda x: round(x*FPS)/FPS
    pts=[fr(t0+i*D/n) for i in range(n)]+[fr(t1)]
    return [(pts[i],pts[i+1]-pts[i]) for i in range(n) if pts[i+1]-pts[i]>0]
for i,(t0,vis) in enumerate(S):
    t1=S[i+1][0] if i+1<len(S) else END
    v=vis[0]
    if v[0]=='card':
        full,base=v[1],v[2]; b,c=content_of(full,base); concl=bool(full.info.get('concl'))
        parts=split(t0,t1)
        for j,(a,d) in enumerate(parts):
            if j==0: segs.append(render_layer(a,d,b,c,next_eff(),concl, drift=False))
            else: segs.append(render_tight(a,d,full,concl,1.10 if j%2 else 1.0+0.0001))
    elif v[0]=='enum':
        mks=v[1]; times=v[2]
        bounds=[t0]+[min(max(x,t0),t1) for x in times]+[t1]
        for k in range(len(bounds)-1):
            a,b=bounds[k],bounds[k+1]
            if b<=a: continue
            kk=min(k,len(mks)-1); full,base=mks[kk]
            if kk==0: bb,cc=content_of(full,base); e=next_eff()
            else: bb,cc=content_of(full,mks[kk-1][0]); e='drop'
            for j2,(x,d) in enumerate(split(a,b,3.0)):
                if j2==0: segs.append(render_layer(x,d,bb,cc,e))
                else: segs.append(render_tight(x,d,full,False,1.08))
    elif v[0]=='apertura':
        segs.append(render_apertura(t0,t1-t0))
    elif v[0]=='clip':
        for j,(a,d) in enumerate(split(t0,t1)):
            vv=vis[j%len(vis)]; segs.append(render_ficha_clip(a,d,vv[1],vv[2] if j<2 else (j%2)))
    elif v[0]=='fclip':
        _,s,ts,cred,txt=v
        for j,(a,d) in enumerate(split(t0,t1)):
            segs.append(render_full_clip(a,d,s,ts+j*d,cred,txt if j==0 else None))
    elif v[0]=='img_photo':
        for j,(a,d) in enumerate(split(t0,t1)):
            vv=vis[j%len(vis)]; segs.append(render_photo(a,d,vv[1],vv[2],vv[3],vv[4],j if len(vis)==1 else 0))
print(len(segs),'tomas')
open('seg/list.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in segs))
json.dump(SFX,open('sfx.json','w'))
