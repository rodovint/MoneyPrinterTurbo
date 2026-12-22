import json,re,unicodedata
def norm(s): s=unicodedata.normalize('NFKD',s.lower()); return re.sub(r'[^a-z0-9]','',''.join(c for c in s if not unicodedata.combining(c)))
T={}
for k,f in (('P1','trans.json'),('P2','trans2.json'),('C','trans3.json'),('U','trans4.json')):
    T[k]=[(w[0].strip(),w[1],w[2]) for s in json.load(open(f)) for w in s['w']]
def find(k,ph,after=0,last=False):
    ws=T[k]; t=[norm(x) for x in ph.split()]; hits=[]
    for i in range(len(ws)-len(t)+1):
        if ws[i][1]<after: continue
        if all(norm(ws[i+j][0]).startswith(t[j]) for j in range(len(t))): hits.append(i)
    if not hits: raise Exception(f'no {k}:{ph}')
    return hits[-1] if last else hits[0]
def S(k,i): return T[k][i][1]
def E(k,i): return T[k][i][2]
