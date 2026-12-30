import scipy.io.wavfile as w,numpy as np
sr,a=w.read('../slow.wav');a=a.astype(float)/32768;T=60/110.5;d=19.55-.03;s=d-32*T;i=lambda t:int(round(t*sr))
o=a[i(s):i(d)].copy();n=i(.35);o[:n]*=(np.linspace(0,1,n)**1.5)[:,None];n=i(.02);o[-n:]*=np.linspace(1,0,n)[:,None]
o=np.r_[o,np.zeros((i(.6),2))]
# weicher Nachhall, damit das Ende ausklingt
rng=np.random.default_rng(1);L=i(1.4);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/sr*4.5)[:,None]
from scipy.signal import fftconvolve,butter,sosfilt
ir=sosfilt(butter(2,[250,4500],'band',fs=sr,output='sos'),ir,axis=0);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(o[:,c],ir[:,c])[:len(o)] for c in(0,1)],1);n=i(.35);o=o+.22*wet;o[-n:]*=np.linspace(1,0,n)[:,None]
print(s,len(o)/sr);w.write('intro_roh.wav',sr,(o.clip(-1,1)*32767).astype(np.int16))
