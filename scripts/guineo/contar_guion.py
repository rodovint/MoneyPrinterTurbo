import re,sys
from num2words import num2words as n
t=open(sys.argv[1]).read();tot=0;R=[]
def hab(s):
    s=s.replace('30 %','30 por ciento');s=re.sub(r'(\d+)-(\d+)',r'\1 a \2',s);s=re.sub(r'(\d)\.(\d{3})',r'\1\2',s)
    return re.sub(r'\d+',lambda m:n(int(m[0]),lang='es'),s)
for b in re.split(r'^## ',t,flags=re.M)[1:]:
    h,c=b.split('\n',1);k=len(hab(c).split());tot+=k;R.append((h,k))
for h,k in R:print(f'{h:22} {k:5} {k/170*60:5.0f} s')
print('TOTAL hablado',tot);[print(p,'ppm ->',f'{int(tot/p)}:{int(tot/p%1*60):02d} voz,',f'{int(tot/p+.7)}:{int((tot/p+.7)%1*60):02d} video') for p in(167,170,175)]
w=re.findall(r'[a-záéíóúñü]{5,}',t.lower());from collections import Counter;print([x for x in Counter(w).most_common(45)])
# 28/12 (Mui, "Las 6"): al final del conteo, revisión de ganchos para videos largos (apertura, suspenso, cierre)
try:
    import os as _os; sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__))); import revisar_informe; revisar_informe.imprimir(sys.argv[1])
except Exception as _e: print('(sin revisión de ganchos:',_e,')')
