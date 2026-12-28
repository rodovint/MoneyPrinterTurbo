import json,wave,numpy as np
w=wave.open('voz.wav');SR=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
D=json.load(open('palabras.json'))
def mn(t,r=0.10):   # punto de menor energía cerca de t
    c=np.arange(t-r,t+r,0.005);e=[np.sqrt(np.mean(x[int((u-.008)*SR):int((u+.008)*SR)]**2)) for u in c];return float(c[int(np.argmin(e))])
AP=5.6
S=[(0.0,18.45,.30,None),(22.36,47.10,.25+AP,'ap'),(47.55,48.66,.95,'1'),(49.62,109.88,.75,None),(110.42,112.78,.6,'2'),(113.14,188.72,.75,None),(189.58,191.18,.6,'3'),(191.75,243.08,.75,None),(243.72,245.40,.6,'4'),(245.88,302.10,.35,None),(305.86,317.92,.75,None),(318.66,320.82,.6,'5'),(321.08,332.78,.35,None),(337.93,370.62,.4,None),(373.40,377.45,.45,None),(mn(378.76),403.60,.75,None),(403.88,405.68,.6,'6'),(406.38,466.15,.32,None),(mn(467.02),471.52,.75,None),(471.83,473.86,.6,'7'),(474.25,513.32,1.3,None),(514.72,550.76,5.4,None)]
print('cortes finos',round(S[15][0],3),round(S[18][0],3))
out=[];t=0;words=[];marks={};n=int(.012*SR);seg=[]
for a,b,g,m in S:
    y=x[int(a*SR):int(b*SR)].copy();y[:n]*=np.linspace(0,1,n);y[-n*2:]*=np.linspace(1,0,n*2)
    if m and m!='ap': marks[m]=[t,t+len(y)/SR]
    for i,(q,s,e,p) in enumerate(D):
        c=(s+e)/2
        if a-.02<=e and c>=a and c<=b: words.append([i,q,round(max(s,a)-a+t,3),round(min(e,b)-a+t,3)])
    out.append(y);t+=len(y)/SR
    if m=='ap': marks['ap']=[t+.15,t+.15+AP]
    out.append(np.zeros(int(g*SR),np.float32));t+=int(g*SR)/SR
v=np.concatenate(out);json.dump({'words':words,'end':len(v)/SR,'marks':marks},open('voz.json','w'),ensure_ascii=False)
f=wave.open('voz-final.wav','wb');f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(v,-1,1)*32767).astype(np.int16).tobytes());f.close()
e=len(v)/SR;print('duración',f'{int(e//60)}:{e%60:04.1f}',{k:[round(q,2) for q in z] for k,z in marks.items()})
falt=[i for i in range(len(D)) if i not in {w[0] for w in words}];print('palabras quitadas',' '.join(f'{i}:{D[i][0]}' for i in falt))
