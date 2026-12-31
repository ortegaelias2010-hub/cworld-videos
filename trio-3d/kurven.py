import numpy as np
c=np.load('front_cam5.npy');CF,CS,CQ,CP=c
def ray(c,uv):
    uv=np.atleast_2d(np.asarray(uv,float));p=c[:3];d=c[3:6]-p;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);ro=c[7];r,u=r*np.cos(ro)+u*np.sin(ro),u*np.cos(ro)-r*np.sin(ro)
    f=c[6]*1000;w=d+((uv[:,:1]-603)/f)*r-((uv[:,1:]-c[8]*100)/f)*u;return p,w/np.linalg.norm(w,axis=1,keepdims=True)
def dens(p,n=200):
    p=np.asarray(p,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];s=np.linspace(0,t[-1],n);return np.c_[np.interp(s,t,p[:,0]),np.interp(s,t,p[:,1])]
def tri(ca,a,cb,b,flip=False):   # Kurve a (Kamera ca) mit Kurve b (cb) schneiden; flip: b zeigt die andere Wagenseite
    pf,df=ray(ca,dens(a,9));ps,ds=ray(cb,dens(b));
    if flip:ps=ps*[1,-1,1];ds=ds*[1,-1,1]
    o=[]
    for d in df:
        n=np.cross(d,ds);n/=np.linalg.norm(n,axis=1,keepdims=True);g=abs(n@(ps-pf));k=np.argmin(g);e=ds[k];t=np.linalg.lstsq(np.c_[d,-e],ps-pf,rcond=None)[0];P=(pf+t[0]*d+ps+t[1]*e)/2;o.append([*np.round(P,3).tolist(),round(float(g[k]),3)])
    return o
if __name__=='__main__':
    q=[(740,1168),(600,1166),(500,1160),(400,1153),(350,1143),(300,1120),(270,1095),(253,1087)];p=[(480,1380),(600,1377),(660,1373),(750,1352),(800,1330),(837,1308)]
    print('leiste q/p',*tri(CQ,q[1:],CP,p,True),sep='\n  ')
    fl=[(612,1055),(500,1050),(430,1040),(370,1025),(320,1010),(298,995)];pr=[(480,1380),(420,1374),(360,1370),(332,1365),(325,1360)]
    print('leiste f/p (+y)',*tri(CF,fl,CP,pr),sep='\n  ')
    print('Fensterlinie oben q/p',*tri(CQ,[(265,1085),(290,1060),(330,1038),(365,1026)],CP,[(836,1305),(800,1285),(760,1268),(705,1270)],True),sep='\n  ')
