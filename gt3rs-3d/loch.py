# TON 618: Schwarzes Loch mit Lichtkruemmung (Schwarzschild, rs=1), pro Bildpunkt berechnet
import numpy as np,cv2,os
from scipy.ndimage import map_coordinates
R0=30.;RIN,ROUT=2.6,15.;DP=.01;NP=1000
AC=np.arcsin(1.5*3**.5/R0*np.sqrt(1-1/R0));S0,NA=.0015,6000
s2a=lambda s:AC+S0*np.sinh(s);a2s=lambda a:np.arcsinh((a-AC)/S0)
SL,SH=a2s(1e-4),a2s(np.pi-1e-3)
def table():
    f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'tab.npz')
    if os.path.exists(f):z=np.load(f);return z['U'],z['E']
    a=s2a(np.linspace(SL,SH,NA));u=np.full(NA,1/R0);v=np.cos(a)/np.sin(a)/R0*np.sqrt(1-1/R0);U=np.zeros((NP,NA),np.float32);E=np.full(NA,-1.);live=np.ones(NA,bool);h=DP
    f_=lambda u:1.5*u*u-u
    for i in range(NP):
        U[i]=np.where(live,u,-1)
        k1u,k1v=v,f_(u);k2u,k2v=v+h/2*k1v,f_(u+h/2*k1u);k3u,k3v=v+h/2*k2v,f_(u+h/2*k2u);k4u,k4v=v+h*k3v,f_(u+h*k3u)
        un=u+h/6*(k1u+2*k2u+2*k3u+k4u);vn=v+h/6*(k1v+2*k2v+2*k3v+k4v)
        esc=live&(un<=0);E[esc]=(i+u[esc]/(u[esc]-un[esc]))*h;live&=~esc&(un<1);u=np.clip(un,-.1,1.2);v=np.clip(vn,-9,9)
    np.savez(f,U=U,E=E);return U,E
U,E=table();VOL=np.random.default_rng(5).random((64,64,64)).astype(np.float32)
def fbm(p,o=5,f=2.):
    r=0;g=1;t=0
    for i in range(o):r=r+g*map_coordinates(VOL,(p*f+7.3*i).reshape(-1,3).T,order=1,mode='grid-wrap').reshape(p.shape[:-1]);t+=g;g*=.5;f*=2.03
    return r/t
def stars(d,px,cells,thr,gain,seed):
    # Sterne: Zufallspunkt pro Zelle auf dem Wuerfel, px = Winkel eines Bildpunkts
    ax=np.argmax(abs(d),-1);m=np.take_along_axis(d,ax[...,None],-1)[...,0];o=np.stack([np.take_along_axis(d,((ax+k)%3)[...,None],-1)[...,0]/abs(m) for k in(1,2)],-1)
    c=np.floor((o+1)/2*cells).astype(np.int64);h=(c[...,0]*73856093^c[...,1]*19349663^((ax*2+(m>0)+1)*83492791+seed*7919))&0x7fffffff
    r=[((h*k+b)%1000003)/1000003. for k,b in((48271,11),(69621,37),(40692,91),(16807,53))]
    q=((o+1)/2*cells-c);w=np.clip(px*cells*.62,.02,.18);D=((q[...,0]-.2-.6*r[0])**2+(q[...,1]-.2-.6*r[1])**2)/w**2
    b=np.where(r[2]>thr,((r[2]-thr)/(1-thr))**5*gain+gain*.03,0)*np.exp(-D);T=r[3][...,None];return b[...,None]*(np.float32([1,.78,.58])*(1-T)+np.float32([.66,.80,1.])*T)
def disc(r,phi,g,t):
    w=.55*(r/3)**-1.5;p=phi-w*t*.5;l=np.log(r)
    q=np.stack([np.cos(p)*(1.1+l*.4),np.sin(p)*(1.1+l*.4),l*7.5],-1);n=fbm(q,5,1.4);q2=np.stack([np.cos(p)*2.,np.sin(p)*2.,l*30],-1);n=.55*n+.45*fbm(q2,3,1.1)
    n=np.clip((n-.30)/.42,0,1);ed=np.clip((r-RIN)/.5,0,1)*np.clip((ROUT-r)/7,0,1)**1.3
    I=(r/3)**-1.9*(.10+1.9*n**2.2)*ed*g**2.6;k=np.clip((r-2.8)/7,0,1)[...,None];c=np.float32([1.,.90,.80])*(1-k)+np.float32([1.,.52,.26])*k
    c=c*np.clip(g,.6,1.5)[...,None]**np.float32([-.25,.12,.5]);return I[...,None]*c,np.clip((.25+1.1*n)*ed*1.3,0,.97)
def sky(d,H,n,t=0.,px=1e-3,fein=True,B=9.):
    """d: Blickrichtungen (...,3), H: Richtung zum Loch, n: Scheibennormale"""
    H=np.asarray(H,float);H/=np.linalg.norm(H);n=np.asarray(n,float);n/=np.linalg.norm(n);e1=-H;ca=d@H;e2=d-ca[...,None]*H;sa=np.linalg.norm(e2,axis=-1);e2/=np.maximum(sa,1e-9)[...,None];a=np.arctan2(sa,ca)
    s=((a2s(np.clip(a,1e-4,np.pi-1e-3))-SL)/(SH-SL)*(NA-1)).astype(np.float32);pe=np.interp(s,np.arange(NA),E);pe=np.where((pe<0)|(np.interp(s,np.arange(NA),(E<0)*1.)>.5),-1,pe)
    x=np.stack([e1[0]*0+0*a]*3,-1);T=np.ones(a.shape);c1=e1@n;c2=e2@n;p0=np.arctan2(-c1*np.ones_like(c2),c2)%np.pi
    b1=np.cross(n,[.3,.2,.9]);b1/=np.linalg.norm(b1);b2=np.cross(n,b1);lk=lambda p:cv2.remap(U,s,(p/DP).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=-1)
    for k in range(3):
        p=p0+k*np.pi;u=lk(p);ok=(u>1/ROUT)&(u<1/RIN)&((pe<0)|(p<pe))
        if not ok.any():continue
        P=np.cos(p)[...,None]*e1+np.sin(p)[...,None]*e2;Q=-np.sin(p)[...,None]*e1+np.cos(p)[...,None]*e2;r=1/np.where(ok,u,.2);du=(lk(p+.02)-lk(p-.02))/.04;tg=(-du*r*r)[...,None]*P+r[...,None]*Q;tg/=np.linalg.norm(tg,axis=-1,keepdims=True)
        v=np.sqrt(.5/(r-1));g=np.sqrt(1-1.5/r)/(1+v*(np.cross(n,P)*tg).sum(-1));I,A=disc(r,np.arctan2(P@b2,P@b1),g,t);x+=np.where(ok,T,0)[...,None]*I*B;T=T*np.where(ok,1-A,1)
    f=np.where(pe[...,None]>0,np.cos(pe)[...,None]*e1+np.sin(pe)[...,None]*e2,d);m=fbm(f+.35*fbm(f,3,1.7)[...,None],6 if fein else 4,1.6);m2=fbm(f+3.1,5 if fein else 3,2.6)
    neb=np.clip((m-.47)/.25,0,1)**1.6*np.clip((m2-.30)/.4,0,1);bg=neb[...,None]*np.float32([.105,.095,.115])+np.float32([.0035,.0035,.005])
    if fein:bg=bg+stars(f,px,46,.72,9,1)+stars(f,px,110,.70,2.2,2)+stars(f,px,260,.6,.5,3)*(.4+neb[...,None])
    return (x+np.where(pe>0,T,0)[...,None]*bg).astype(np.float32)
def rays(w,h,f,R):         # f in mm bei 24 mm Bildhoehe-Sensor, R: Kameramatrix
    k=f/24*h;y,x=np.mgrid[0:h,0:w];d=np.stack([(x+.5-w/2)/k,-(y+.5-h/2)/k,-np.ones((h,w))],-1);return (d/np.linalg.norm(d,axis=-1,keepdims=True))@R.T,1/k
def look(d,up=(0,0,1)):
    d=np.asarray(d,float);d/=np.linalg.norm(d);r=np.cross(d,up);r/=np.linalg.norm(r);return np.stack([r,np.cross(r,d),-d],1)
if __name__=='__main__':
    import time;t=time.time();n=(-.14,.42,.9)
    I=[]
    for H,d,f in(((1,0,.12),(1,0,0),30),((1,0,.05),(1,-.12,.0),60)):
        D,px=rays(540,960,f,look(d));x=sky(D,H,n,0,px);print(time.time()-t)
        b=x.copy()
        for s,g in((6,.10),(25,.08),(80,.06)):b+=g*cv2.GaussianBlur(x,(0,0),s)
        b=1-np.exp(-b*1.);I.append(b)
    cv2.imwrite('q.png',(np.hstack(I)[...,::-1].clip(0,1)**(1/2.2)*255).astype(np.uint8))
