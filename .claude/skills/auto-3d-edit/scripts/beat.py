#!/usr/bin/env python3
"""beat.py ton.wav [von bis]: Tempo, Taktlage und Bass-Einsaetze (braucht numpy, scipy)
Zahl in Klammern = Sicherheit. Unter 0.25 oder bei Widerspruch zwischen den Zeilen nicht glauben,
sondern den ganzen Song messen und mit den Bass-Einsaetzen am Drop vergleichen."""
import sys,numpy as np,scipy.io.wavfile as w,scipy.signal as s
sr,a=w.read(sys.argv[1]);a=a.astype(float);a=a.mean(1) if a.ndim>1 else a;a/=abs(a).max()+1e-9
t0,t1=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (0,len(a)/sr);fr=200;h=sr//fr
f,_,Z=s.stft(a,sr,nperseg=1024,noverlap=1024-h);D=np.maximum(np.diff(np.log1p(100*abs(Z)),axis=1),0)
i=np.arange(D.shape[1])*h/sr;m=(i>=t0)&(i<t1)
def huell(x):x=np.maximum(x-s.medfilt(x,81),0);return x*m
for name,band in(('Bass',f<150),('alles',f>0),('Hoehen',f>4000)):
    o=huell(D[band].sum(0));r=[];b=[]
    for bpm in np.arange(70,180,.1):
        T=60/bpm;z=(o*np.exp(2j*np.pi*i/T)).sum();r.append((abs(z)/(o.sum()+1e-9),bpm,(np.angle(z)/(2*np.pi)*T)%T))
    for x in sorted(r,reverse=True):
        if all(abs(x[1]-y[1])>2 for y in b):b.append(x)
        if len(b)==3:break
    print(f'{name:7}','  |  '.join(f'{x[1]:.1f} BPM ({x[0]:.2f}), erster Schlag {x[2]:.3f} s' for x in b))
o=huell(D[f<150].sum(0));p=s.find_peaks(o,height=o.max()*.3,distance=25)[0];print('Bass-Einsaetze:',' '.join(f'{i[k]:.2f}' for k in p))
L=s.sosfilt(s.butter(4,110,fs=sr,output='sos'),a);e=[np.sqrt((L[k:k+sr//2]**2).mean()) for k in range(0,len(L)-sr//2,sr//2)]
print('Bass-Lautstaerke je 0,5 s (Drop = grosser Sprung):',' '.join(f'{x:.2f}' for x in e))
