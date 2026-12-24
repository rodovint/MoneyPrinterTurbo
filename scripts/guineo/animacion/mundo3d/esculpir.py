#!/usr/bin/env python3
"""Esculpe al futbolista estilo anime (referencia de Mui, 23/12) con campos de distancia. Piezas lisas con pesos para los huesos.
python3 -I esculpir.py        -> modelos/heroe.json/.bin        (primer plano)
python3 -I esculpir.py leve   -> modelos/heroe-leve.json/.bin   (personajes de fondo)     Necesita numpy y scikit-image."""
import json,sys,numpy as np
from pathlib import Path
from skimage.measure import marching_cubes
OUT=Path(__file__).resolve().parent/'modelos';OUT.mkdir(exist_ok=True);LEVE='leve' in sys.argv;FH=1.6 if LEVE else 1.;GR=.02 if LEVE else .013
A=.6;D=np.array([np.sin(A),-np.cos(A),0]);S=np.array([.165,1.13,0]);E=S+.2*D;W=E+.165*D;PX=.08
v=lambda *a:np.array(a,float);ln=lambda q:np.sqrt((q**2).sum(-1));ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(np.clip((x-a)/(b-a),0,1))
def su(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def rs(a,b,k):return -su(-a,b,k)
def el(p,c,r):q=p-v(*c);r=v(*r);a=ln(q/r);return a*(a-1)/np.maximum(ln(q/r**2),1e-6)
def cap(p,a,b,ra,rb=None):
    a,b=np.asarray(a,float),np.asarray(b,float);rb=ra if rb is None else rb;ba=b-a;h=np.clip(((p-a)@ba)/(ba@ba),0,1);return ln(p-a-h[...,None]*ba)-(ra+(rb-ra)*h)
ax=lambda p:np.stack([np.abs(p[...,0]),p[...,1],p[...,2]],-1);C=lambda p:(p[...,0],p[...,1],p[...,2]);mx=lambda *a:np.maximum.reduce(a)
def craneo(p):
    m=ax(p);d=el(p,(0,1.45,-.012),(.165,.18,.172));d=su(d,el(p,(0,1.345,.035),(.122,.10,.115)),.07);d=su(d,el(p,(0,1.268,.088),(.045,.03,.036)),.055);d=su(d,el(m,(.095,1.365,.07),(.045,.05,.05)),.05);return su(d,el(p,(0,1.40,.1),(.09,.09,.052)),.04)
def cabeza(p):
    m=ax(p);d=su(craneo(p),cap(p,(0,1.398,.153),(0,1.368,.171),.006,.0135),.018);o=el(m,(.168,1.405,-.012),(.028,.056,.04));o=rs(o,el(m,(.196,1.408,.012),(.017,.036,.024)),.01);d=su(d,o,.014);return su(d,cap(p,(0,1.10,-.012),(0,1.29,-.014),.054,.052),.03)
def puas(estilo):
    R=np.random.default_rng(7);L=[]
    for i in range(95):
        c=1-(i+.5)/95*.83;f=i*2.39996;s=np.sqrt(1-c*c);n=v(np.cos(f)*s,c,np.sin(f)*s);q=v(0,1.45,-.012)+n*v(.162,.176,.168)
        if q[2]>.05 and q[1]<1.545 or q[1]<1.47+(.05 if q[2]>0 else -.06) :continue
        if estilo=='puas':w=n*.75+v(-.8,.42,-.12);l=R.uniform(.10,.165)*(.65+.5*c)
        elif estilo=='cresta':
            w=v(n[0]*.2,1,-.35);l=.15-.62*abs(q[0])
            if abs(q[0])>.075:continue
        else:w=n*.35+v(-.55*np.sign(q[0]+.03),-.25,.55 if q[2]>-.02 else -.5);l=R.uniform(.09,.13)
        w/=np.linalg.norm(w);L.append((q-n*.012,q+w*l+v(*R.normal(0,.009,3)),R.uniform(.03,.042)))
    if estilo!='cresta':
        for i in range(9): # flequillo en picos
            a=-1.0+i*.25;b=v(np.sin(a)*.15,1.555,np.cos(a)*.142);L.append((b,b+v(-.035 if estilo=='puas' else .02,-.058-.014*(i%2),.018*np.cos(a)),.027))
    return L
def pelo(p,estilo):
    x,y,z=np.abs(p[...,0]),p[...,1],p[...,2];lin=1.552-.12*ss(.09,.16,x)-.2*ss(.05,-.09,z);d=np.maximum(craneo(p)-.011,(lin-y)*.8);d=np.maximum(d,-el(ax(p),(.18,1.40,.004),(.035,.066,.05)))
    if estilo=='corto':return d-.004
    for a,b,r in puas(estilo):d=su(d,cap(p,a,b,r,.0025),.007)
    return d
def brazo(p):
    d=su(cap(p,S,E,.045,.038),cap(p,E,W,.041,.029),.02);n=v(np.cos(A),np.sin(A),0);loc=lambda a,b,c:W+a*D+b*n+v(0,0,c);d=su(d,cap(p,loc(.02,0,.002),loc(.055,0,.004),.034,.037),.022)
    for i,c in enumerate((.036,.014,-.009,-.03)):
        l=(.03,.035,.033,.026)[i];a,b,e=loc(.072,0,c),loc(.072+l,-.012,c),loc(.068+l*1.3,-.04,c);d=su(d,cap(p,a,b,.0155,.015),.006);d=su(d,cap(p,b,e,.015,.0135),.004)
    a,b,e=loc(.025,-.008,.032),loc(.052,-.022,.058),loc(.08,-.034,.056);return su(su(d,cap(p,a,b,.018,.0165),.012),cap(p,b,e,.0165,.014),.005)
def pierna(p):
    d=su(cap(p,(PX,.70,0),(PX,.42,.003),.074,.053),cap(p,(PX,.42,.003),(PX,.09,-.01),.05,.036),.02);d=su(d,el(p,(PX,.425,.032),(.036,.042,.03)),.02);return su(d,el(p,(PX,.30,-.025),(.05,.09,.042)),.03)
def media(p):y=p[...,1];d=pierna(p)-.010;d=su(d,mx(pierna(p)-.0165,np.abs(y-.368)-.02),.005);return mx(d,y-.39,.05-y)
def bota(p):
    q=p-v(PX,0,0);y=q[...,1];d=el(q,(0,.062,-.022),(.052,.055,.062));d=su(d,el(q,(0,.052,.078),(.053,.043,.082)),.045);d=su(d,cap(q,(0,.07,-.02),(0,.115,-.024),.047,.05),.025);return mx(d,.026-y)
def zapato(p):q=p-v(PX,0,0);return rs(bota(p),cap(q,(0,.12,-.02),(0,.2,-.02),.044),.008)
def suela(p):q=p-v(PX,0,0);w=su(el(q,(0,.02,-.022),(.056,.12,.068)),el(q,(0,.02,.078),(.058,.12,.088)),.04);return np.maximum(w,np.abs(q[...,1]-.022)-.008)
def tacos(p):q=ax(p-v(PX,0,0));return np.minimum.reduce([mx(ln(q[...,[0,2]]-v(.03,z))-.0095,np.abs(q[...,1]-.008)-.009) for z in(.03,.065,.115)]+[mx(ln((p-v(PX,0,0))[...,[0,2]]*v(1,1)-v(s*.028,-.05))-.0095,np.abs(q[...,1]-.008)-.009) for s in(1,-1)])
def rayas(p):q=p-v(PX,0,0);y,z=q[...,1],q[...,2];u=z+.55*y;return mx(np.abs(bota(p))-.004,np.minimum(np.abs(u-.062)-.0075,np.abs(u-.090)-.0075),.03-np.abs(q[...,0]),.034-y,y-.088)
def cordon(p):
    q=p-v(PX,0,0);d=1.
    for i in range(4):
        z=.012+i*.021;h=.1085-i*.0085
        d=np.minimum(d,cap(q,(-.024,h-.004,z),(.024,h-.004,z+.012),.0052))
    return np.minimum(d,np.minimum(cap(q,(0,.114,.004),(.03,.112,.0),.005),cap(q,(0,.114,.004),(-.03,.112,.0),.005)))
def arrugas(p):x,y,z=C(p);m=np.abs(x);return .0035*np.sin(75*(y+.5*m)+8*z)*ss(.08,.15,m)*ss(.86,1.0,y)*ss(1.16,1.1,y)+.004*np.sin(52*y+20*x+8*np.sign(z))*ss(.92,.80,y)*(.35+.65*ss(.02,.13,m))
def torso(p):
    m=ax(p);d=su(el(p,(0,1.04,-.002),(.165,.15,.108)),el(p,(0,.87,.002),(.138,.17,.10)),.07);d=su(d,mx(ln((p-v(0,0,.002))[...,[0,2]]*v(1,1.38))-.15,np.abs(p[...,1]-.79)-.07),.05);d=su(d,cap(m,(0,1.15,-.008),(.15,1.125,0),.046,.05),.04);return su(d,cap(m,S-.02*D,S+.18*D,.06,.08),.03)
def hueco(p):x,y,z=C(p);return np.minimum(mx(ln(np.stack([x,z+.008],-1))-.066,1.09-y),mx((np.abs(x)*.95-(y-1.098))*.72,-z+.02))
def camiseta(p):m=ax(p);f=torso(p)+arrugas(p);return mx(f,-(f+GR),.748-p[...,1],np.minimum((m-S)@D-.142,m[...,0]-.185),-hueco(p))
def cuello(p):f=torso(p);return mx(np.abs(f+.002)-.0085,np.abs(hueco(p)-.006)-.0095,1.08-p[...,1])
def fshort(p):m=ax(p);d=su(cap(m,(.072,.72,0),(.098,.51,.003),.082,.101),el(p,(0,.745,0),(.15,.07,.107)),.04);return d+.004*np.sin(65*p[...,1]+24*m[...,0]+6*p[...,2])*ss(.72,.6,p[...,1])
def corto(p):f=fshort(p);return mx(f,-(f+GR),.503-p[...,1],p[...,1]-.782)
def cuerpo(p):m=ax(p);return np.minimum.reduce([cabeza(p),torso(p),brazo(m),fshort(p),pierna(m),bota(m)])
def malla(f,lo,hi,h):
    lo,hi=v(*lo),v(*hi);h=h*FH;g=[np.arange(a,b+h,h) for a,b in zip(lo,hi)];P=np.stack(np.meshgrid(*g,indexing='ij'),-1);V=np.concatenate([f(P[i:i+16]) for i in range(0,len(P),16)]);q,t,_,_=marching_cubes(V,0,spacing=(h,)*3);q=q+lo;G=np.stack([f(q+e)-f(q-e) for e in np.eye(3)*h*.6],-1);G/=np.maximum(ln(G),1e-9)[:,None];c=np.cross(q[t[:,1]]-q[t[:,0]],q[t[:,2]]-q[t[:,0]])
    return q,G,(t[:,::-1] if (c*G[t[:,0]]).sum()<0 else t)
def oclusion(q,n):return np.clip(1-.4*sum(np.clip(h-cuerpo(q+n*h),0,h)/h*.5**i for i,h in enumerate((.02,.045,.09))),.4,1)
man=[];buf=bytearray()
def uvp(y0,h): # proyección de frente y de espalda: la tela se pinta en un lienzo 2D
    def f(Q,F):b=np.repeat(Q[F].mean(1)[:,2]<0,3);P=Q[F.reshape(-1)];x=(P[:,0]*np.where(b,-1,1)+.45)/.9;return np.stack([x*.5+.5*b,(P[:,1]-y0)/h],-1)
    return f
def guardar(nom,m,huesos,w=None,uv=None,espejo=False):
    q,n,t=m;w=np.ones((len(q),1)) if w is None else w;ao=oclusion(q,n)
    for s in((1,-1) if espejo else (1,)):
        Q,N,F=q*v(s,1,1),n*v(s,1,1),t if s>0 else t[:,::-1];H=[h+'ID'[s>0] if espejo else h for h in huesos];U=None;a,ww=ao,w
        if uv:U=uv(Q,F);i=F.reshape(-1);Q,N,a,ww,F=Q[i],N[i],ao[i],w[i],np.arange(len(i)).reshape(-1,3)
        e={'n':nom,'h':H,'nv':len(Q),'nt':len(F)}
        for k,z,ty in(('p',Q,'<f4'),('q',N,'<f4'),('a',a,'<f4'),('w',ww,'<f4'),('u',U,'<f4'),('t',F,'<u4')):
            if z is not None:e[k]=len(buf);buf.extend(np.ascontiguousarray(z).astype(ty).tobytes())
        man.append(e)
rig=lambda k:np.stack([1-k,k],-1)
guardar('cabeza',malla(cabeza,(-.22,1.09,-.22),(.22,1.66,.22),.0062),['cue'])
for es in('puas','corto','cresta','lacio'):guardar('pelo_'+es,malla(lambda p:pelo(p,es),(-.38,1.2,-.36),(.3,1.86,.3),.0066),['cue'])
m=malla(brazo,(.12,.7,-.07),(.48,1.19,.09),.0048);guardar('brazo',m,['b','c'],rig(ss(-.045,.045,(m[0]-E)@D)),espejo=True)
m=malla(lambda p:mx(pierna(p),.35-p[...,1],p[...,1]-.61),(0,.34,-.1),(.17,.8,.1),.0065);guardar('pierna',m,['p','r'],rig(ss(.04,-.04,m[0][:,1]-.42)),espejo=True)
guardar('media',malla(media,(0,.04,-.1),(.16,.4,.08),.0052),['r'],uv=uvp(0,.45),espejo=True)
for n_,f_ in(('zapato',zapato),('suela',suela),('tacos',tacos),('rayas',rayas),('cordon',cordon)):guardar(n_,malla(f_,(.01,-.012,-.11),(.15,.15,.19),.0042 if n_ in('zapato','suela') else .003),['r'],espejo=True)
def pesos(q):s=(ax(q)-S)@D;k=ss(-.04,.07,s)*ss(.10,.17,np.abs(q[:,0]))*ss(.13,.08,cap(ax(q),S,S+.3*D,0));return np.stack([1-k,k*(q[:,0]<0),k*(q[:,0]>=0)],-1)
m=malla(camiseta,(-.36,.735,-.15),(.36,1.21,.15),.0056);guardar('camiseta',m,['col','bI','bD'],pesos(m[0]),uv=uvp(.72,.5));m=malla(cuello,(-.12,1.05,-.12),(.12,1.24,.15),.004);guardar('cuello',m,['col'])
m=malla(corto,(-.23,.49,-.14),(.23,.79,.14),.0056);q=m[0];k=ss(.0,-.1,q[:,1]-.70)*ss(0,.025,np.abs(q[:,0]));guardar('short',m,['cad','pI','pD'],np.stack([1-k,k*(q[:,0]<0),k*(q[:,0]>=0)],-1),uv=uvp(.48,.32))
X,Yy=np.meshgrid(np.linspace(-.14,.14,45),np.linspace(1.545,1.265,45));Z=np.full(X.shape,.4)
for _ in range(80):Z-=np.maximum(su(craneo(np.stack([X,Yy,Z],-1)),cap(np.stack([X,Yy,Z],-1),(0,1.398,.153),(0,1.368,.171),.006,.0135),.018),0)*.7
N='heroe-leve' if LEVE else 'heroe';(OUT/f'{N}.bin').write_bytes(buf);(OUT/f'{N}.json').write_text(json.dumps({'piezas':man,'cara':np.round(np.stack([X,Yy,Z],-1).reshape(-1,3),4).tolist(),'nc':45}));print(N,sum(e['nt'] for e in man if '_' not in e['n']),'triangulos',len(buf)//1024,'KB')
