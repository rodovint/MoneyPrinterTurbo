import json,sys,os
from motor import *; from timeline import BL
V=json.load(open('/home/claude/br/voz.json'));T={w[0]:w[2] for w in V['words']};MK=V['marks'];END=V['end'];ks=sorted(T);last=max(w[3] for w in V['words'])
fr=lambda x:round(x*FPS)
def tm(i):
    if i=='ap': return MK['ap'][0]-.15
    if i=='fin': return last+.35
    if isinstance(i,str): return MK[i][0]-(.28 if i!='1' else .1)
    j=next(k for k in ks if k>=i);return max(0,T[j]-.06) if i else 0
P=[(fr(tm(i)),s) for i,s in BL]+[(fr(END),None)];SH=[]
for (a,s),(b,_) in zip(P,P[1:]):
    assert b>a,(a,b,s);n=len(s)
    for j,x in enumerate(s): SH.append((a+(b-a)*j//n,a+(b-a)*(j+1)//n,x))
E=['golpe','der','caida','pop','izq','sube'];sd=0;ei=0
for q,(a,b,(k,p)) in enumerate(SH):
    if k in('full','crest','big','racha','marc','grid','logo'): p['e']=E[ei%6];ei+=1
    if k=='tv': p['side']='lr'[sd%2];p['e']=E[ei%6];sd+=1
if __name__=='__main__':
    m=sys.argv[1]
    lar=[(round(a/FPS,1),round((b-a)/FPS,2),k,p.get('h')) for a,b,(k,p) in SH if (b-a)/FPS>2.52 and k not in('ap','fin')];cor=[(round(a/FPS,1),round((b-a)/FPS,2),k,p.get('h')) for a,b,(k,p) in SH if (b-a)/FPS<.7]
    if m=='ver': print(len(SH),'tomas; largas',lar,'\ncortas',cor);sys.exit()
    O='/home/claude/br/seg/';os.makedirs(O,exist_ok=True)
    if m=='prueba':     # 1 cuadro por toma, al 70 %
        class Q:
            def __init__(s,d): s.fr=[];s.d=d
            def w(s,f): s.fr.append(f)
        import cv2;A,Bb=int(sys.argv[2]),int(sys.argv[3])
        for i in range(A,min(Bb,len(SH))):
            a,b,(k,p)=SH[i];q=Q(0);SHK[k](q,(b-a)/FPS,p);n=len(q.fr);f=q.fr[int(n*.72)];cv2.imwrite(f'/home/claude/br/pr/{i:03d}.jpg',cv2.resize(f[...,::-1],(480,270),interpolation=cv2.INTER_AREA),[1,82])
        sys.exit()
    r,n=int(sys.argv[2]),int(sys.argv[3])
    only=set(map(int,sys.argv[4].split(','))) if len(sys.argv)>4 else None
    for i,(a,b,(k,p)) in enumerate(SH):
        if (only is None and (i%n!=r or os.path.exists(f'{O}{i:03d}.ok'))) or (only is not None and i not in only): continue
        o=Out(f'{O}{i:03d}.mp4',b-a);SHK[k](o,(b-a)/FPS,p);o.end();open(f'{O}{i:03d}.ok','w').close()
