#!/usr/bin/env python3
"""Une los tramos (salida/lista.txt) y sintetiza musica y efectos sin derechos. sonido.py CARPETA SALIDA.mp4 [voz.wav]"""
import json,subprocess,sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
S=48000;R=np.random.default_rng(1);C,OUT=sys.argv[1:3];ev,D=json.load(open(C+'/sonidos.json'))
T=lambda d:np.arange(int(d*S))/S;nz=lambda d:R.standard_normal(int(d*S))
bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=S,output='sos'),a)
def golpe(f=75,d=.35,v=13):t=T(d);return np.sin(2*np.pi*(f*t+3.6*(1-np.exp(-t*25))))*np.exp(-t*v)+.25*bp(nz(d),300,3000)*np.exp(-t*60)
def pop(f=600):t=T(.12);return np.sin(2*np.pi*f*t*(1+t*3))*np.exp(-t*40)
def barrido(d=.4):t=T(d);return bp(nz(d),500,4500)*np.sin(np.pi*t/d)**2*.6
def subida(d=.7):t=T(d);return np.sin(2*np.pi*(300*t+700*t*t))*np.sin(np.pi*t/d)*.5
def hinchada(d):t=T(d);return bp(nz(d),350,2200)*np.minimum(1,t/.3)*np.minimum(1,(d-t)/1.2)*(1+.25*np.sin(2*np.pi*2.9*t))
def campana(f=880):t=T(1.2);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(4+k))/k for k in(1,2,3))
def vocal(f,d=.13):
    t=T(d);w=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,14));return (bp(w,500,1000)+.6*bp(w,1300,2400))*np.sin(np.pi*t/d)**.6*1.4
def risa():
    o=np.zeros(int(1.7*S))
    for b,f in((0,300),(.05,360),(.09,250)):
        for i in range(8):
            q=vocal(f*(1.12-.03*(i%4)),.11);j=int((b+i*.19)*S);o[j:j+len(q)]+=q*.6
    return o
FX={'toque':lambda _:golpe(150,.15,30),'paso':lambda _:golpe(110,.15,28),'golpe':lambda _:golpe(85),'trueno':lambda _:golpe(48,.9,5),'bloque':lambda _:golpe(R.uniform(70,130),.22,20),'tic':lambda _:pop(R.uniform(500,1100)),'pop':lambda _:pop(700),'barrido':lambda _:barrido(),'subida':lambda _:subida(),'campana':lambda _:campana(),'risa':lambda _:risa(),'hinchada':lambda a:hinchada(float(a)),'silaba':lambda a:vocal([300,340,275,365,320][int(a)])}
o=np.zeros(int(D*S)+3*S);add=lambda a,t,g:o.__setitem__(slice(int(t*S),int(t*S)+len(a)),o[int(t*S):int(t*S)+len(a)]+a[:max(0,len(o)-int(t*S))]*g)
n=[262,330,392,440,392,330,294,392];b=60/112/2
for i in range(int(D/b)):
    t=T(.4);f=n[i%8]*(1.122 if i//16%2 else 1);add((np.sin(2*np.pi*f*t)+.3*np.sin(8*np.pi*f*t)*np.exp(-t*30))*np.exp(-t*9),i*b,.06)
    if i%4==0:add(golpe(60),i*b,.12)
    if i%2:add(bp(nz(.05),4000,9000)*np.exp(-T(.05)*80),i*b,.03)
for k,t,g in ev:
    k,_,z=k.partition(':');add(FX[k](z),max(0,t),g)
if len(sys.argv)>3:
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[3],'-ac','1','-ar',str(S),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,'f4');o*=.45;add(v/np.abs(v).max(),0,1)
o=o[:int(D*S)];o[-S//4:]*=np.linspace(1,0,S//4);o/=np.abs(o).max()/.85;wavfile.write(C+'/mezcla.wav',S,(o*32767).astype('int16'))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',C+'/lista.txt','-i',C+'/mezcla.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5','-ar',str(S),'-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',OUT],check=True)
