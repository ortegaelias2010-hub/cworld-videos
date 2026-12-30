../bl/bin/python - <<'P'
import scipy.io.wavfile as w,numpy as np
sr,a=w.read('../slow.wav');a=a.astype(np.float64)/32768;T=60/110.5;d=19.55-.012;i=lambda t:int(round(t*sr));x=i(.012)
A=a[i(d-8*T):i(d+8*T)+x].copy();B=a[i(d):i(d+8*T)+i(.45)].copy();f=np.linspace(0,1,x)[:,None]
A[-x:]=A[-x:]*(1-f)+B[:x]*f;o=np.r_[A,B[x:]];n=i(.12);o[:n]*=np.linspace(0,1,n)[:,None];n=i(.42);o[-n:]*=np.linspace(1,0,n)[:,None]**1.5
o=np.r_[o,np.zeros((i(24*T+.85)-len(o),2))] if len(o)<i(24*T+.85) else o;print(len(o)/sr,abs(o).max());w.write('mix.wav',sr,(o*32767*.92).clip(-32767,32767).astype(np.int16))
P
