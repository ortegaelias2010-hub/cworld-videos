# Eigenes Speedtail-Modell: Geometrie in numpy. x nach hinten, y zur Seite, z hoch (Meter)
import numpy as np
from scipy.interpolate import BSpline
XF,XR,RF,RR=1.00,3.73,.336,.361
def basis(n,m,k=3,dens=None):
    kn=np.r_[[0]*k,np.linspace(0,1,n-k+1),[1]*k]
    t=np.linspace(0,1,m) if dens is None else dens
    return BSpline.design_matrix(np.clip(t,0,1-1e-9),kn,k).toarray()
def surf(net,mu,mv):
    net=np.asarray(net,float);A=basis(net.shape[0],mu);B=basis(net.shape[1],mv)
    return np.einsum('ui,vj,ijk->uvk',A,B,net)
def even(net,mu,mv):   # gleichmaessigere Netzdichte
    P=surf(net,400,120)
    a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))];b=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0))]
    u=np.interp(np.linspace(0,a[-1],mu),a,np.linspace(0,1,400));v=np.interp(np.linspace(0,b[-1],mv),b,np.linspace(0,1,120))
    net=np.asarray(net,float)
    return np.einsum('ui,vj,ijk->uvk',basis(net.shape[0],mu,dens=u),basis(net.shape[1],mv,dens=v),net)
def grid(P):
    m,n=P.shape[:2];i=np.arange(m*n).reshape(m,n)
    a,b,c,d=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()
    return P.reshape(-1,3),np.r_[np.c_[a,b,c],np.c_[a,c,d]]
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V)
    for k in range(3):np.add.at(N,F[:,k],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def clip(V,F,A,sd):
    """behaelt sd>0; A=dict Vertexattribute. Gibt auch die Schnittkanten zurueck."""
    s=sd[F]>0;k=s.sum(1);keep=[F[k==3]];new={};VV=[V];AA={n:[a] for n,a in A.items()};cnt=len(V);edges=[]
    X=F[(k==1)|(k==2)];sx=s[(k==1)|(k==2)];one=sx.sum(1)==1
    odd=np.where(one[:,None],sx,~sx).argmax(1);r=np.arange(len(X))
    a,b,c=X[r,odd],X[r,(odd+1)%3],X[r,(odd+2)%3]
    def cut(p,q):
        lo,hi=np.minimum(p,q),np.maximum(p,q);return lo.astype(np.int64)*len(V)+hi
    kk=np.r_[cut(a,b),cut(a,c)];u,inv=np.unique(kk,return_inverse=True);lo,hi=u//len(V),u%len(V)
    t=(sd[lo]/(sd[lo]-sd[hi]))[:,None]
    VV=np.r_[V,V[lo]*(1-t)+V[hi]*t];AA={n:np.r_[q,(q[lo].T*(1-t[:,0])+q[hi].T*t[:,0]).T] for n,q in A.items()}
    ab,ac=inv[:len(a)]+len(V),inv[len(a):]+len(V);o=one
    T=np.r_[keep[0],np.c_[a,ab,ac][o],np.c_[ab,b,c][~o],np.c_[ab,c,ac][~o]]
    E=np.r_[np.c_[ab,ac][o],np.c_[ac,ab][~o]]
    use=np.unique(T);m=-np.ones(len(VV),int);m[use]=np.arange(len(use))
    return VV[use],m[T],{n:q[use] for n,q in AA.items()},m[E]
def wall(V,E,off):       # Kante nach innen ziehen; off: (n,3) oder Vektor
    u,i=np.unique(E,return_inverse=True);i=i.reshape(E.shape);P=V[u];n=len(u)
    o=off[u] if np.ndim(off)==2 else off
    return np.r_[P,P+o],np.r_[np.c_[i[:,1],i[:,0],i[:,0]+n],np.c_[i[:,1],i[:,0]+n,i[:,1]+n]]
def poly(p,x,y):         # vorzeichenbehafteter Abstand, innen negativ
    p=np.asarray(p,float);d=np.full(x.shape,9.);ins=np.zeros(x.shape,bool)
    for (ax,ay),(bx,by) in zip(p,np.roll(p,-1,0)):
        ex,ey=bx-ax,by-ay;t=np.clip(((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey+1e-12),0,1);d=np.minimum(d,np.hypot(x-ax-t*ex,y-ay-t*ey))
        ins^=((ay>y)!=(by>y))&(x<ax+(y-ay)*ex/(ey if abs(ey)>1e-12 else 1e-12))
    return np.where(ins,-d,d)
def line(p,x,y):
    p=np.asarray(p,float);d=np.full(x.shape,9.)
    for (ax,ay),(bx,by) in zip(p[:-1],p[1:]):
        ex,ey=bx-ax,by-ay;t=np.clip(((x-ax)*ex+(y-ay)*ey)/(ex*ex+ey*ey+1e-12),0,1);d=np.minimum(d,np.hypot(x-ax-t*ex,y-ay-t*ey))
    return d
def cr(p,n=14,closed=False):   # glatte Kurve durch Punkte
    from scipy.interpolate import CubicSpline
    p=np.asarray(p,float);p=np.r_[p,p[:1]] if closed else p
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)**.5)]
    q=CubicSpline(t,p,bc_type='periodic' if closed else 'natural')(np.linspace(0,t[-1],n*(len(p)-1)+1));return q[:-1] if closed else q
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def tube(c,r,n=10):
    c=np.asarray(c,float);t=np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)
    up=np.tile([0,0,1.],(len(c),1));up[abs(t[:,2])>.9]=[0,1,0];s=np.cross(t,up);s/=np.linalg.norm(s,axis=1,keepdims=True);w=np.cross(s,t)
    a=np.linspace(0,2*np.pi,n+1);r=np.broadcast_to(r,(len(c),2)) if np.ndim(r) else np.full((len(c),2),r)
    return grid(c[:,None]+r[:,None,:1]*np.cos(a)[None,:,None]*s[:,None]+r[:,None,1:]*np.sin(a)[None,:,None]*w[:,None])
# ---- Kontrollnetz Karosserie (halbe Seite): Reihen vorn->hinten, Spalten Mitte->Schweller
BODY=[
[(.05,0,.29),(.06,.33,.29),(.11,.58,.285),(.22,.75,.185),(.35,.89,.150),(.46,.955,.142),(.54,.975,.140),(.59,.98,.135)],
[(.045,0,.33),(.055,.33,.33),(.105,.58,.325),(.21,.77,.245),(.345,.905,.205),(.47,.965,.19),(.56,.985,.165),(.62,.985,.135)],
[(.045,0,.41),(.06,.34,.41),(.12,.59,.41),(.225,.80,.385),(.365,.93,.34),(.51,.98,.29),(.62,.995,.21),(.68,.985,.135)],
[(-.005,0,.485),(.015,.34,.485),(.085,.60,.49),(.205,.81,.49),(.38,.94,.44),(.55,.985,.345),(.65,.998,.23),(.71,.985,.135)],
[(-.012,0,.520),(.010,.34,.522),(.085,.60,.532),(.215,.81,.55),(.40,.943,.49),(.57,.99,.37),(.67,1.0,.24),(.73,.985,.135)],
[(.035,0,.565),(.058,.34,.567),(.13,.60,.578),(.27,.81,.60),(.46,.945,.53),(.61,.995,.395),(.70,1.0,.25),(.755,.985,.135)],
[(.25,0,.635),(.29,.34,.64),(.37,.60,.655),(.50,.81,.70),(.64,.95,.62),(.75,1.0,.46),(.82,1.0,.28),(.85,.985,.14)],
[(.60,0,.70),(.62,.34,.70),(.67,.60,.70),(.76,.80,.815),(.83,.965,.71),(.89,1.005,.49),(.93,1.0,.28),(.95,.985,.14)],
[(1.0,0,.765),(1.0,.34,.765),(1.03,.59,.735),(1.06,.79,.835),(1.08,.965,.72),(1.09,1.005,.50),(1.10,1.0,.28),(1.10,.98,.14)],
[(1.45,0,.80),(1.45,.36,.80),(1.45,.60,.755),(1.45,.78,.79),(1.45,.94,.68),(1.45,.955,.47),(1.45,.97,.27),(1.45,.96,.13)],
[(2.0,0,.80),(2.0,.38,.80),(2.0,.62,.755),(2.0,.79,.765),(2.0,.905,.65),(2.0,.885,.45),(2.0,.965,.26),(2.0,.96,.12)],
[(2.6,0,.82),(2.6,.36,.82),(2.6,.60,.775),(2.6,.81,.81),(2.6,.93,.70),(2.6,.90,.47),(2.6,.975,.27),(2.6,.96,.12)],
[(3.1,0,.85),(3.1,.34,.85),(3.1,.57,.80),(3.1,.82,.90),(3.1,.965,.77),(3.1,.965,.50),(3.1,.985,.28),(3.1,.96,.13)],
[(3.55,0,.875),(3.55,.33,.87),(3.55,.56,.83),(3.55,.81,.955),(3.55,.98,.82),(3.55,1.01,.54),(3.55,1.0,.30),(3.55,.97,.14)],
[(4.05,0,.86),(4.05,.33,.855),(4.05,.56,.845),(4.05,.79,.92),(4.05,.955,.79),(4.05,.995,.53),(4.05,.99,.31),(4.05,.97,.16)],
[(4.55,0,.80),(4.55,.33,.80),(4.55,.56,.80),(4.55,.765,.83),(4.55,.90,.735),(4.53,.93,.51),(4.51,.955,.32),(4.50,.96,.19)],
[(4.92,0,.755),(4.92,.33,.755),(4.90,.56,.752),(4.87,.75,.755),(4.83,.855,.69),(4.79,.875,.50),(4.74,.915,.33),(4.70,.95,.21)],
[(5.137,0,.735),(5.13,.33,.735),(5.10,.56,.73),(5.05,.745,.715),(4.99,.835,.66),(4.94,.845,.50),(4.87,.89,.34),(4.80,.94,.23)]]
CAN=[ # Glaskuppel: Mitte -> unten aussen
[(1.02,0,.70),(1.04,.22,.70),(1.13,.45,.70),(1.27,.62,.69),(1.36,.70,.66),(1.42,.72,.60)],
[(1.22,0,.80),(1.25,.24,.80),(1.33,.47,.79),(1.45,.63,.76),(1.52,.71,.69),(1.55,.73,.60)],
[(1.55,0,.97),(1.57,.25,.968),(1.63,.46,.945),(1.71,.61,.86),(1.75,.71,.73),(1.76,.74,.60)],
[(1.95,0,1.115),(1.96,.24,1.112),(1.99,.42,1.085),(2.02,.57,.95),(2.03,.70,.77),(2.03,.75,.60)],
[(2.40,0,1.15),(2.40,.23,1.146),(2.40,.40,1.115),(2.40,.54,.97),(2.40,.68,.78),(2.40,.74,.60)],
[(2.90,0,1.115),(2.90,.21,1.11),(2.90,.36,1.075),(2.90,.48,.95),(2.90,.61,.78),(2.90,.68,.60)],
[(3.40,0,1.01),(3.40,.18,1.005),(3.40,.31,.97),(3.40,.41,.885),(3.40,.50,.77),(3.40,.56,.60)],
[(3.90,0,.90),(3.90,.15,.895),(3.90,.25,.87),(3.90,.32,.82),(3.90,.38,.74),(3.90,.42,.60)],
[(4.40,0,.79),(4.38,.10,.785),(4.36,.17,.77),(4.33,.21,.73),(4.30,.24,.68),(4.28,.26,.60)]]
