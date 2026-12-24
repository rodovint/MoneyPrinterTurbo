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
# tono lugubre (Mui, 24/12): capas largas 'nombre:segundos'
env=lambda n,a,b:np.minimum(1,np.minimum(np.arange(n)/S/a,(n-np.arange(n))/S/b)).clip(0)
def dron(z):
    t=T(float(z));w=sum(np.sin(2*np.pi*f*t+q)*(1+.5*np.sin(2*np.pi*r*t+q))*g for f,q,r,g in((55,0,.09,.5),(55.6,1,.07,.4),(82.4,2,.11,.3),(110.4,.5,.13,.22),(130.8,1.7,.05,.16),(164.8,3,.08,.07)));return w*env(len(t),1.2,.12)
def lluvia(z):n=float(z);t=T(n);return (.5*bp(nz(n),1500,8000)+.25*bp(nz(n),300,900))*env(len(t),.5,.1)*.5
def viento(z):n=float(z);t=T(n);return bp(nz(n),180,620)*(.55+.45*np.sin(2*np.pi*.23*t))*env(len(t),.8,.6)*1.3
def canon(_):t=T(2.4);return 1.5*np.sin(2*np.pi*(44*t+5*(1-np.exp(-t*14))))*np.exp(-t*2.6)+bp(nz(2.4),60,700)*np.exp(-t*2.9)*2+.5*bp(nz(2.4),900,4000)*np.exp(-t*16)
def bala(_):t=T(.32);return bp(nz(.32),1200,6000)*np.exp(-t*45)*2+.35*np.sin(2*np.pi*(2600*t-2300*t*t))*np.exp(-t*9)*np.minimum(1,t/.05)*R.uniform(.3,1)
def choque(_):t=T(.5);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*q)/k for f,q,k in((1870,14,2),(2930,18,2.6),(4310,24,3),(5210,30,4)))*.8+bp(nz(.5),1500,7000)*np.exp(-t*70)
def pala(_):t=T(.4);return bp(nz(.4),500,3500)*np.sin(np.pi*np.minimum(1,t/.28))**2*1.4+golpe(95,.4,22)*.5
def nota(f,d=1.8):t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.6+k*1.3))/k**1.7 for k in range(1,6))*np.minimum(1,t/.006)
def calida(z):
    n=float(z);o=np.zeros(int((n+2)*S));b=.42;m=[(196,294,392),(220,330,440),(247,370,494),(196,330,494)];mel=[587,494,440,494,587,659,587,494,440,392,440,494,587,659,740,784]
    for i in range(int(n/b)):
        j=int(i*b*S);a=nota(mel[i%16])*.5
        if i%4==0:
            for f in m[i//4%4]:q=nota(f/2,1.9)*.45;o[j:j+len(q)]+=q
        o[j:j+len(a)]+=a[:len(o)-j]
    o=o[:int(n*S)];return o*env(len(o),.15,.35)
def final(z):
    n=float(z);t=T(n);o=sum(np.sin(2*np.pi*f*t)*g for f,g in((110,.3),(165,.2),(220,.14),(277.2,.06)))*env(len(t),.8,1);b=.84
    for i in range(int(n/b)):q=nota([440,554,659,554][i%4],1.9)*.35;j=int(i*b*S);q=q[:len(o)-j];o[j:j+len(q)]+=q
    return o
def risas(z):
    n=float(z);o=hinchada(max(1.6,n))[:int(n*S)]*.5;o=o*env(len(o),.2,.4)
    for b in np.arange(.3,n-1.8,1.5):q=risa()*.35;j=int(b*S);q=q[:len(o)-j];o[j:j+len(q)]+=q
    return o
def maullido(z):
    d=.75*float(z);t=T(d);u=t/d;f=430+390*np.sin(np.pi*np.minimum(1,u*1.25))**1.3-150*u;ph=2*np.pi*np.cumsum(f)/S;w=sum(np.sin(k*ph)/k**.8 for k in range(1,14));m=u.clip(0,1)
    return (bp(w,700,1500)*(1-m*.6)+.8*bp(w,1800,3200)*np.sin(np.pi*m)+.4*w*.3)*np.minimum(1,t/.06)*np.minimum(1,(d-t)/.18)*.55
def grillos(z):n=float(z);t=T(n);return np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*31*t).clip(0)**2)*((t*1.7)%1<.45)*.5*env(len(t),.3,.3)
def fuegos(z):
    n=float(z);o=bp(nz(n),120,900)*.5*env(len(T(n)),.3,.2)
    for _ in range(int(n*16)):j=int(R.uniform(0,n-.05)*S);q=bp(nz(.03),1500,8000)*np.exp(-T(.03)*180)*R.uniform(.5,2.2);o[j:j+len(q)]+=q[:len(o)-j]
    return o
def ollas(_):t=T(.3);b=R.uniform(.92,1.1);return sum(np.sin(2*np.pi*f*b*t)*np.exp(-t*q)/k for f,q,k in((740,16,1.6),(1390,20,2),(2210,26,2.4),(3380,34,3)))*.8+bp(nz(.3),1200,5000)*np.exp(-t*90)*.6
FX.update(maullido=maullido,grillos=grillos,fuegos=fuegos,ollas=ollas,dron=dron,lluvia=lluvia,viento=viento,canon=canon,bala=bala,choque=choque,pala=pala,calida=calida,final=final,risas=risas)
LUG=any(e[0]=='lugubre' for e in ev);ev=[e for e in ev if e[0]!='lugubre']
o=np.zeros(int(D*S)+3*S);add=lambda a,t,g:o.__setitem__(slice(int(t*S),int(t*S)+len(a)),o[int(t*S):int(t*S)+len(a)]+a[:max(0,len(o)-int(t*S))]*g)
n=[262,330,392,440,392,330,294,392];b=60/112/2
for i in range(0 if LUG else int(D/b)):
    t=T(.4);f=n[i%8]*(1.122 if i//16%2 else 1);add((np.sin(2*np.pi*f*t)+.3*np.sin(8*np.pi*f*t)*np.exp(-t*30))*np.exp(-t*9),i*b,.06)
    if i%4==0:add(golpe(60),i*b,.12)
    if i%2:add(bp(nz(.05),4000,9000)*np.exp(-T(.05)*80),i*b,.03)
for k,t,g in ev:
    k,_,z=k.partition(':');add(FX[k](z),max(0,t),g)
if len(sys.argv)>3:
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[3],'-ac','1','-ar',str(S),'-f','f32le','-'],stdout=subprocess.PIPE,check=True).stdout,'f4');o*=.45
    if LUG: # el fondo se agacha con la voz: unos 10 dB por debajo; en los huecos vuelve la guerra
        o=np.tanh(o*1.1)*.5;w=np.sqrt(np.convolve((v/np.abs(v).max())**2,np.ones(4800)/4800,'same'));h=np.convolve((w>.03).astype(float),np.ones(9600)/9600,'same').clip(0,1);n0=min(len(o),len(h));o[:n0]*=1-.48*h[:n0]
        v=np.tanh(v/np.abs(v).max()*1.5)
    add(v/np.abs(v).max(),0,1)
o=o[:int(D*S)];o[-S//4:]*=np.linspace(1,0,S//4);o/=np.abs(o).max()/.85;wavfile.write(C+'/mezcla.wav',S,(o*32767).astype('int16'))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',C+'/lista.txt','-i',C+'/mezcla.wav','-map','0:v','-map','1:a','-c:v','copy','-af','loudnorm=I=-14:TP=-1.5' if not LUG else 'volume=3.5dB,alimiter=limit=.84:level=0,loudnorm=I=-14:TP=-1.3:LRA=9','-ar',str(S),'-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',OUT],check=True)
