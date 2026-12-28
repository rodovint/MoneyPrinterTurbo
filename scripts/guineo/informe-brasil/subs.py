# Subtítulos con lo que Mui realmente dijo (corrige nombres mal oídos por el transcriptor). Mismo número de palabras en cada par; '_' = nada
import json
V=json.load(open('/home/claude/br/voz.json'));W=[[w[0],w[1],w[2],w[3]] for w in V['words']];END=V['end']
PAR='''Quito, está|Quito está
aparece Michael Estrada, gol, y|aparece Michael Estrada, ¡gol! Y
Estrada, gol en el descuento. La O iguala|Estrada, ¡gol en el descuento! La U iguala
Verdao se salvó|Verdão se salvó
¿Sabes cuántas seguidas lleva Brasil? 8 Desde|¿Sabes cuántas seguidas lleva Brasil? 8. Desde
ese trofeo Pero|ese trofeo. Pero
te cuenta Ese gigante|te cuenta: ese gigante
Gineo Comunicaciones|Guineo Comunicaciones
en 2020 y 2021, el Mengao|en 2020 y 2021, el Mengão
Botafogo para 2024,|Botafogo en 2024,
el Verdao en|el Verdão en
esas ocho finales,|esas 8 finales,
cinco fueron entre dos|5 fueron entre 2
tres argentinos, River,|3 argentinos: River,
Los tres perdieron.|Los 3 perdieron.
26 libertadores y|26 Libertadores y
comienza, en La Plata.|comienza: en la plata.
2025, Flamengo ingresó|2025, Flamengo ingresó
Ahora, crucemos|Ahora crucemos
la Liga Pro en 2026?|la LigaPro _ en 2026?
el Mengao, en|el Mengão en
lo que tuvo contra|la que tuvo contra
con 12 Su verdugo|con 12. Su verdugo
100 millones. Según|100 millones, según
argentino Crónica, los del río casi|argentino Crónica. Los de Río casi
De tres bolsillos.|De 3 bolsillos.
Palmeira formó a Hendrik y lo vendió a Real|Palmeiras formó a Endrick y lo vendió al Real
a Estebao y|a Estêvão y
promedió 60 .000 personas|promedió 60.000 _ personas
industria. El resultado, en|industria. ¿El resultado? En
los dos jugadores|los 2 jugadores
del Verdao valían|del Verdão valían
de estudiantes de|de Estudiantes de
imán plata no sólo gana partidos también se|imán. plata no solo gana partidos. También se
del vecino El|del vecino. El
colombiano, John Arias, los dos con|colombiano, Jhon Arias. Los 2 con
Brasileirao en 2026|Brasileirão en 2026
10 ecuatorianos, Gonzalo|10 ecuatorianos: Gonzalo
los 13 en|los 3 en
en Sao Paulo. Para|en São Paulo. Para
una virilera enorme,|una vidriera enorme,
metió ocho equipos|metió 8 equipos
año, Ecuador cuatro.|año. Ecuador, 4.
la sudamericana. En las mismas ocho temporadas|la Sudamericana. En las mismas 8 temporadas
¿cuántas sudamericanas ganó? Una, solo una, Atlético Paranaense|¿cuántas Sudamericanas ganó? 1. Solo 1: Athletico Paranaense
en 2021 y Ecuador, tres, Independiente|en 2021. ¿Y Ecuador? 3. Independiente
en 2023. el triple|en 2023. El triple
la potencia y no|la potencia. Y no
ganaron 2 a 0 la final a Sao|ganaron 2-0 _ _ la final a São
le arremató el|le arrebató el
el CNI se le ganó 2 a 0 al|el Xeneize _ le ganó 2-0 _ _ al
cuenta, cinco finales consecutivas, cinco brasileños|cuenta: 5 finales consecutivas, 5 brasileños
Porque ahí se puede y en la Libertadores no.|¿Por~qué ahí se puede y en la Libertadores no?
los dos monstruos. sino|los 2 monstruos, sino
julio del 2008,|julio de 2008,
gana 3 a 1 la serie, se va|gana 3-1, _ _ la serie se va
Francisco Ceballos se|Francisco Cevallos se
única libertadora desde el|única Libertadores _ del
los salvos le|los albos le
a Internacional. Y la sudamericana, el flu.|a Internacional y la Sudamericana al Flu.
un 3 a 0 en el Monumental con doblete de Jan El Corozo.|un 3-0 _ _ en el Monumental, con doblete de Janner _ Corozo.
deja fuera a|deja fuera a
a Sao Paulo, ganándole|a São Paulo, ganándole
2026, el ídolo|2026, el Ídolo
el Fogao, y|el Fogão, y
a Mirasol en|a Mirassol en
cinco series ganadas|5 series ganadas
en dos ediciones|en 2 ediciones
goleó 3 a 0 a|goleó 3-0 _ _ a
en Sao Paulo, cayó 4 a 0.|en São Paulo, cayó 4-0. _ _
un 3 a 0 en esa|un 3-0 _ _ en esa
de nuevo el 1 a 0 de la ida, el 3 a 2 de|de nuevo: el 1-0 _ _ de la ida, el 3-2 _ _ de
2 .900 millones|2.900 _ millones
de 445, lo sigue|de 445. Lo sigue
416, pero hay|416. Pero hay
inventado. Botafogo el 30|inventado: Botafogo. El 30
el Brasileirao. Tenía|el Brasileirão. Tenía
Paris Saint -Germain, el|Paris Saint-Germain, _ el
perdió 4 -0 con|perdió 4-0 _ con
732 días Eso|732 días. Eso
del continente Hasta el descenso En|del continente hasta el descenso. En
las deudas Un plantel desarmado Y un|las deudas, un plantel desarmado y un
del club Esa|del club. Esa
descendió Internacional Otro excampeón de América La|descendió Internacional, otro excampeón de América. La
es clara El dinero|es clara: el dinero
contrario. debía 800|contrario. Debía 800
Parte 7 ¿Quién|Parte 7. ¿Quién
¿quién frena Brasil? Te dejamos tres|¿quién frena a_Brasil? Te dejamos 3
el vaca caso será|el batacazo _ será
30 % de|30_% _ de
casa. Formar, vender|casa: formar, vender
de Ecuador por|del Ecuador por
Un penal. Esa|1 penal. Esa
a ti. ¿Veremos|a ti: ¿veremos
las libertadores antes|la Libertadores antes
a Guineo Comunicaciones y|a Guineo Comunicaciones y'''
nf=0
for l in PAR.split('\n'):
    a,b=l.split('|');a=a.split();b=b.split();assert len(a)==len(b),l
    k=[i for i in range(len(W)-len(a)+1) if [w[1] for w in W[i:i+len(a)]]==a]
    if not k: print('NO ESTÁ:',l);nf+=1
    for i in k:
        for j,x in enumerate(b): W[i+j][1]='' if x=='_' else x.replace('en_','en').replace('a_Brasil','a Brasil').replace('30_%','30 %').replace('~',' ')
# palabras que el recorte dejó sin transcribir
def ins(antes,palabras,t0):   # inserta justo antes de la palabra índice 'antes'
    i=next(k for k,w in enumerate(W) if w[0]>=antes);n=len(palabras);t1=W[i][2]
    for q,x in enumerate(palabras): W.insert(i+q,[antes-.5,x,t0+(t1-t0)*q/n,t0+(t1-t0)*(q+1)/n])

k=next(i for i,w in enumerate(W) if w[0]==804);W[k][2]=306.45
for a,p,t in ((66,['El'],18.74),(133,['Parte'],49.36),(135,['El'],51.42),(288,['En'],115.24),(492,['Parte'],191.72),(496,['La'],193.86),(648,['Parte'],246.0),(804,['Primero,','porque','en','la','Sudamericana','no','suelen'],304.86),(835,['Parte'],317.66),(881,['Al','año','siguiente'],332.5),(987,['Son'],365.45),(1092,['Ahora','el'],397.9)): ins(a,p,t)
for i,w in enumerate(W):
    if w[0]==1092: w[1]=''
    if w[0]==987: w[1]='5'
# junta el tiempo de las palabras vacías con la anterior
L=[]
for w in W:
    if w[1]: L.append(w[:])
    elif L: L[-1][3]=max(L[-1][3],w[3])
cap=[tuple(v) for k,v in V['marks'].items()]
lin=[];c=[]
for i,w in enumerate(L):
    if any(a-.05<=w[2]<b for a,b in cap):
        if c: lin.append(c);c=[]
        continue
    c.append(w);t=' '.join(x[1] for x in c);nx=L[i+1] if i+1<len(L) else None;f=w[1][-1]
    if f in '.?!:' or (f==',' and len(t)>=22) or len(t)>=40 or nx is None or len(t)+1+len(nx[1])>44 or nx[2]-w[3]>.7: lin.append(c);c=[]
if c: lin.append(c)
# no dejar 1 palabrita suelta al final de una frase
M=[]
for l in lin:
    if M and len(' '.join(x[1] for x in l))<=9 and l[0][2]-M[-1][-1][3]<.25 and len(' '.join(x[1] for x in M[-1]+l))<=52 and M[-1][-1][1][-1] not in '.?!:': M[-1]=M[-1]+l
    else: M.append(l)
ts=lambda x:f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
H="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: D,Anton,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,0,2,80,80,24,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
S=[]
with open('/home/claude/br/subs.ass','w') as f:
    f.write(H)
    for i,l in enumerate(M):
        a=l[0][2];b=min(l[-1][3]+.25,M[i+1][0][2] if i+1<len(M) else l[-1][3]+.3);t=' '.join(x[1] for x in l);S.append((a,b,t));f.write(f"Dialogue: 0,{ts(a)},{ts(b)},D,,0,0,0,,{{\\fad(60,0)}}{t}\n")
hh=lambda x:f"{int(x//3600):02d}:{int(x%3600//60):02d}:{int(x%60):02d},{int(x%1*1000):03d}"
open('/home/claude/br/subs.srt','w').write(''.join(f"{i+1}\n{hh(a)} --> {hh(b)}\n{t}\n\n" for i,(a,b,t) in enumerate(S)))
if __name__=='__main__': print('\n'.join(f'{a:.1f} {t}' for a,b,t in S))
