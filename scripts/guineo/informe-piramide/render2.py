import sys
src=open('render.py').read(); src=src[:src.index("for i,(t0,vis) in enumerate(S):")]
exec(src)
exec(open('shots.py').read()); exec(open('timeline.py').read())
fr=lambda x: round(x*FPS)/FPS
OV=[(fr(TL[i][0]),fr(TL[i+1][0]),TL[i][1]) for i in range(len(TL)-1) if TL[i][1]]
# tomas de fondo neutras (sin acusar a ningún club) para la segunda mitad
BR=[('cierre',12.5),('ini',5),('cierre',6.8),('ini',33.6),('ini',11),('copa',18.2),('cierre',14),('ini',36.5)]; bri=[0]
def render_cardclip(t,d,full,base):
    k,ts=BR[bri[0]%len(BR)]; bri[0]+=1; out=seg_name(); _,c=content_of(full,base); a=rgba(c); fs=frames(k,ts,d,(960,540)); o=Out(out); col=np.array(COL['guineo'],np.float32)*0.30
    for i,im in enumerate(fs):
        im=cv2.GaussianBlur(im,(0,0),3); im=(im*0.42+col).clip(0,255).astype(np.uint8); f=cv2.resize(im,(W,H)); put(f,a,W//2,H//2,1.0+0.03*i/len(fs)); chr_(f); o.w(f)
    o.end(); SFX.append((t,'whoosh')); return out
# piezas de las escenas viejas
P0=[]
def render_apertura(t,d):
    out=seg_name(); r=subprocess.run(['ffmpeg','-v','error','-i','apertura.mp4','-vf',f'scale={W}:{H},fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; k=len(r)//(W*H*3); fs=np.frombuffer(r,np.uint8).reshape(k,H,W,3); n=int(round(d*FPS)); o=Out(out)
    bgim=np.array(BGS['guineo']); cs=[cre(x,250) for x in ('pat','agu','akd','nac','olm')]
    for i in range(n):
        t2=i/FPS; im=fs[min(i,k-1)]; b=zoom(bgim,1.0+0.12*t2/d); l=im.max(axis=2).astype(np.float32); m=cv2.morphologyEx(np.clip((l-18)/40,0,1),cv2.MORPH_CLOSE,np.ones((29,29)))[...,None]
        fi=min(1,t2/0.35); f=(b*(1-m)*1.0+im*m); f=f.clip(0,255).astype(np.uint8)
        for j,c in enumerate(cs): put(f,c,560+j*285,250,max(0,pop(t2,2.5+0.42*j)))
        if i<4: f=cv2.addWeighted(f,1-0.23*(4-i),np.full_like(f,255),0.23*(4-i),0)
        o.w(f)
    o.end(); SFX.append((t,'whoosh')); SFX.extend((t+2.6+0.42*j,'thud') for j in range(5)); return out
for i,(t0,vis) in enumerate(S):
    t1=S[i+1][0] if i+1<len(S) else END; v0=vis[0]
    if v0[0]=='card':
        for j,(a,d) in enumerate(split(t0,t1)): P0.append((a,a+d,('card',v0[1],v0[2],j,None)))
    elif v0[0]=='enum':
        mks=v0[1]; B=[t0]+[min(max(x,t0),t1) for x in v0[2]]+[t1]
        for k in range(len(B)-1):
            a,b=B[k],B[k+1]
            if b<=a: continue
            kk=min(k,len(mks)-1)
            for j,(x,d) in enumerate(split(a,b)): P0.append((x,x+d,('card',mks[kk][0],mks[kk][1],j,mks[kk-1][0] if kk else None)))
    elif v0[0]=='apertura': P0.append((t0,t1,('apertura',)))
FIN=[(a,b,('ov',)+o) for a,b,o in OV]
for a,b,p in P0:
    a,b=fr(a),fr(b); part=[(a,b)]
    for x,y,_ in OV: part=[(m,n) for (s,e) in part for (m,n) in ((s,min(e,x)),(max(s,y),e)) if n-m>1e-6]
    for s,e in part: FIN.append((s,e,p if p[0]!='card' or abs(s-a)<1e-6 else p[:3]+(max(1,p[3]),p[4])))
FIN.sort(key=lambda z:z[0]); 
# funde piezas diminutas con la anterior
M=[]
for a,b,p in FIN:
    if M and b-a<0.28: M[-1]=(M[-1][0],b,M[-1][2])
    else: M.append((a,b,p))
assert abs(M[0][0])<1e-6 and all(abs(M[i][1]-M[i+1][0])<1e-6 for i in range(len(M)-1)),[(M[i],M[i+1]) for i in range(len(M)-1) if abs(M[i][1]-M[i+1][0])>1e-6][:2]
print('tomas',len(M),'max',round(max(b-a for a,b,p in M if p[0]!='apertura'),2),[ (round(a,1),round(b-a,1)) for a,b,p in M if b-a>2.55])
LIM=float(sys.argv[1]) if len(sys.argv)>1 else 1e9
if LIM<0: sys.exit()
for a,b,p in M:
    if a>=LIM: break
    d=round((b-a)*FPS)/FPS
    if p[0]=='apertura': segs.append(render_apertura(a,d))
    elif p[0]=='ov':
        k,sp=p[1],p[2]
        if k=='card':
            CUR[0]=sp['bg']; full,base=mk(sp['f']); prev=mk(sp['p'])[0] if sp.get('p') else base; bb,cc=content_of(full,prev); segs.append(render_layer(a,d,bb,cc,'drop' if sp.get('p') else next_eff()))
        else:
            out=seg_name(); o=Out(out); SHK[k](o,d,sp); o.end(); segs.append(out); SFX.extend((a+x,s) for x,s in SHS[k])
    else:
        _,full,base,j,prev=p; concl=bool(full.info.get('concl'))
        if j==0:
            if prev is None: bb,cc=content_of(full,base); e=next_eff()
            else: bb,cc=content_of(full,prev); e='drop'
            segs.append(render_layer(a,d,bb,cc,e,concl))
        elif j%2 and not concl and a>220 and full.info.get('bgk')!='rayos' and base is not None and np.asarray(base)[::50,::50].mean()<150: segs.append(render_cardclip(a,d,full,base))
        else: segs.append(render_tight(a,d,full,concl,(1.03 if concl else 1.08) if j%2 else 1.0001))
open('seg/list.txt','w').write(''.join(f"file '{os.path.basename(x)}'\n" for x in segs)); json.dump(sorted(SFX),open('sfx.json','w')); print(len(segs),'ok')
