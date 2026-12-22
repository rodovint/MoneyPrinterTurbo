exec(open('words.py').read())
import subprocess,json
f=lambda k,ph,a=0,l=False: find(k,ph,a,l)
SRC={'P1':'voz.m4a','P2':'parte2.m4a','C':'corr.m4a','U':'ulti.m4a'}
P=[]  # (src, i0, i1, gap, chapter)
def add(k,i0,i1,gap,ch=None,s0=None): P.append((k,i0,min(i1,len(T[k])-1),gap,ch,s0))
iE=f('P1','el embudo')
add('P1',0,iE-1,0.6,None)
APERTURA=6.0
add('P1',iE,f('P1','además de los provinciales')+3,0.25,'El embudo')
add('P2',0,f('P2','repite'),0.25)
add('P1',f('P1','en 2024 y'),f('P1','64 equipos')+1,0.25)
add('P2',f('P2','para 2026'),f('P2','equitativos'),0.25)
add('P1',f('P1','arriba la'),f('P1','ascender',70),0.9)
add('P1',f('P1','los atrapados'),f('P1','de pichincha')+1,0.9,'Los atrapados')
add('U',0,f('U','ecuatoriano'),0.9,'La sombra de los amaños')
add('U',f('U','los clubes de papel',30,True),f('U','el ascenso',58)+1,0.9,'Los clubes de papel')
add('P1',f('P1','los que sí'),f('P1','en apenas')-1,0.25,'Los que sí pudieron')
add('P2',f('P2','en apenas'),f('P2','jugarla'),0.25)
add('P1',f('P1','y patria'),f('P1','cuidar'),0.9)
add('P2',f('P2','las voces',45,True),f('P2','deportivo quito',70)+1,0.25,'Las voces',s0=49.3)
add('C',0,f('C','muchos clubes')+1,0.9)
add('P1',f('P1','la serie c que'),f('P1','propuesta formal')+1,0.25,'La Serie C que ya se propuso')
add('P2',f('P2','18 equipos'),f('P2','comisarios'),0.25)
add('P1',f('P1','la firmaron'),f('P1','comunicaciones',180),0.9)
add('P2',f('P2','cómo lo hacen',88,True),f('P2','uno asciende')+1,0.25,'Cómo lo hacen otros países')
add('C',f('C','perú'),f('C','reservas')+1,0.25)
iD=f('P2','dos equipos')
add('P2',f('P2','argentina'),iD-1,0.0)
add('P1',f('P1','12 equipos'),f('P1','12 equipos'),0.0)
add('P2',iD+1,f('P2','222'),0.9)
iF=f('P1','las razones a favor',210)
add('P1',iF,f('P1','patrocinadores'),0.9,'Las razones a favor')
add('P1',f('P1','las razones en contra'),f('P1','las razones en contra')+3,0.4,'Las razones en contra')
add('P1',f('P1','ahora las razones',268),f('P1','la serie b',311,True)+2,0.9)
add('P1',f('P1','conclusiones'),f('P1','conclusiones'),0.6,'Conclusiones')
add('P2',f('P2','cómo funcionaría',126,True),f('P2','pocas semanas')+1,0.6,'Cómo funcionaría')
add('P1',f('P1','conclusiones')+1,f('P1','la clave')+1,0.9)
add('P1',f('P1','ahora te toca'),f('P1','como este')+2,0)
t=0.0; words=[]; chap=[]; args=[]; fl=[]
P=[(k,i0,i1,(max(gap,1.9) if (n+1<len(P) and P[n+1][4] and n>0) else gap)+(5.0 if n==len(P)-1 else 0),ch,s0) for n,(k,i0,i1,gap,ch,s0) in enumerate(P)]
for n,(k,i0,i1,gap,ch,s0) in enumerate(P):
    a=(s0 if s0 is not None else S(k,i0))-0.06; b=E(k,i1)+0.10
    if k=='P1' and i0==i1: a=S(k,i0)-0.02; b=E(k,i1)+0.02
    if ch: chap.append((round(t,2),ch))
    for j in range(i0,i1+1):
        w=T[k][j]; words.append({'w':w[0],'s':round(w[1]-a+t,3),'e':round(w[2]-a+t,3)})
    args+=['-ss',f'{a:.3f}','-t',f'{b-a:.3f}','-i',SRC[k]]
    fl.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=mono,afade=t=in:d=0.02,areverse,afade=t=in:d=0.03,areverse,apad=pad_dur={gap + (APERTURA if n==0 else 0):.3f}[p{n}]')
    t+=b-a+gap+(APERTURA if n==0 else 0)
fc=';'.join(fl)+';'+''.join(f'[p{n}]' for n in range(len(P)))+f'concat=n={len(P)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[o]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fc,'-map','[o]','-ar','48000','voz-final.wav'],check=True)
json.dump({'words':words,'end':round(t,2),'chap':chap,'apertura':[round(E('P1',iE-1)-S('P1',0)+0.16+0.6,2),APERTURA]},open('words-final.json','w'),ensure_ascii=False)
print('duración',round(t,1),'s =',int(t//60),':',round(t%60))
for c in chap: print(c)
