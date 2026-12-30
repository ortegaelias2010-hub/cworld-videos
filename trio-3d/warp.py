# Modell auf die an vier Fotos ausgemessenen Punkte verformen (duenne Platte, ausserhalb der Front festgehalten)
import numpy as np
from scipy.interpolate import RBFInterpolator
T=[ # alt -> neu

((.084,.561,.571),(.102,.595,.512)),((.46,.95,.60),(.448,.920,.560)),((.35,.85,.63),(.37,.835,.590)),((.246,.847,.32),(.222,.812,.297)),
((.64,.60,.70),(.60,.565,.640)),((1.08,.488,.775),(.96,.490,.752)),
((1.194,0,.787),(1.17,0,.742)),((1.295,.392,.789),(1.20,.41,.752)),((1.566,.643,.764),(1.40,.700,.785)),((1.7,.605,.86),(1.62,.685,.875)),((2.0,.608,.90),(1.96,.680,.905)),((1.70,.392,1.0),(1.66,.49,1.015)),
((.2,.8,.559),(.21,.79,.530)),((.5,.8,.723),(.5,.8,.700)),((2.35,0,1.12),(2.35,0,1.135)),((2.0,.449,1.05),(1.98,.52,1.055)),((2.4,.46,1.05),(2.4,.505,1.055)),((.25,.97,.22),(.28,.925,.185))]
Z=[(.8,.82,.815),(1.,.8,.838),(1.,.92,.81),(1.3,.82,.811),(1.35,.95,.70),(1.7,.82,.762),(2.4,.66,.80),(2.4,.9,.70),(3.,0,1.05),(3.,.55,.85),(3.,.9,.76),(3.6,0,.95),(3.6,.4,.85),(4.2,0,.82),(4.2,.8,.8),(5.1,0,.6),(5.1,.6,.6),
 (-.10,0,.28),(0,.5,.28),(-.08,0,.14),(.0,.6,.14),(1.4,.95,.14),(1.4,1.0,.4),(2.4,1.,.4),(2.4,.95,.14),(3.3,1.,.14),(4.6,.9,.3),(1.2,0,.24),(2.9,0,.24),(1.9,.02,.8)]+[(1+.355*np.cos(a),.98,.336+.38*np.sin(a)) for a in np.linspace(0,np.pi,9)]
EY=[0,.2,.4,.6,.7,.8,.92];EZ=[.506,.508,.515,.527,.535,.548,.565]   # Nasenkante im unverformten Modell
def flaeche(B):
    # Ausgangspunkte direkt von der Flaeche ablesen, Verschiebung laeuft gleichmaessig von der Mitte zur Lampe aus
    from scipy.spatial import cKDTree
    S=[];D=[];nf=B[B[:,0]<.45];ho=B[(B[:,0]<1.2)]
    for y in(0,.12,.24,.36,.48):
        f=1-(y/.60)**2
        for dz,dx,dd in((0,-.008,-.068),(.040,.050,-.082),(.074,.125,-.095),(.105,.120,-.108)):
            z=np.interp(y,EY,EZ)+dz;i=np.argmin(((nf-[0,y,z])*[.15,1,1]).__pow__(2).sum(1));p=nf[i].copy();p[1]=y;S.append(p);D.append([.018+(dx-.018)*f,.030*(1-f),-.055+(dd+.055)*f])
    for x,dz in((.25,-.100),(.50,-.074),(.80,-.052)):
        for y in(0,.15,.30,.42):
            i=np.argmin(((ho-[x,y,.75])*[1,1,.05]).__pow__(2).sum(1));p=ho[i].copy();p[0]=x;p[1]=y;S.append(p);D.append([.03 if x<.3 else 0,0,dz*(1-.18*(y/.42)**2)])
    return np.array(S),np.array(D)
def make(B):
    sf,sd=flaeche(B);a=np.r_[np.array([t[0] for t in T]+Z,float),sf];b=np.r_[np.array([t[1] for t in T]+Z,float),sf+sd];d=b-a
    m=a*[1,-1,1];k=a[:,1]>.01;a2=np.r_[a,m[k]];d2=np.r_[d,(d*[1,-1,1])[k]]
    f=RBFInterpolator(a2,d2,kernel='thin_plate_spline',smoothing=1e-3)
    def w(V):
        V=np.asarray(V,float);s=np.clip((3.3-V[:,0])/.8,0,1);s=s*s*(3-2*s);o=V.copy();j=s>0
        o[j]+=np.concatenate([f(c) for c in np.array_split(V[j],max(1,j.sum()//20000))])*s[j,None];o[V[:,1]==0,1]=0;return o
    return w
def apply(P):
    w=make(P['body'][0])
    for n,(V,*r) in list(P.items()):
        if n[:2] in('vr','hr') or not np.issubdtype(np.asarray(V).dtype,np.number):continue
        if V[:,0].min()<3.3:
            V=np.array(V,float);st=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1));x,y,z=V.T
            if n in('body','skin','mulde','muldelip'):
                d=np.interp(y,EY,EZ)-z;V[:,0]+=.034*st(0,.014,d)*st(.17,.04,d)*st(.86,.62,y)*(x<.40)
            if n=='canopy':V[:,1]*=1-.09*st(.765,.72,z)
            V=w(V);x,y,z=V.T
            if n in('body','skin'):
                # Einzug an der Seite: scharfe Unterkante, laeuft vom Vorderrad zum Lufteinlass immer tiefer
                l=np.interp(x,[1.45,1.9,2.3,2.8,3.2],[.55,.635,.70,.76,.80]);h=z-l;k=np.interp(x,[1.5,2.0,2.55,2.75,2.92],[0,.024,.050,.045,0])*st(0,.010,h)*st(.17,.03,h)*(y>.55)
                V[:,1]-=k*.95;V[:,2]-=k*.2
            if n=='body' and len(r)>2 and 'handle' in r[2]:   # Plakette gerade auf die fertige Flaeche setzen
                i=r[2]['handle']<0;xc=x[i].mean();q=np.maximum(np.c_[np.abs(y)-.047,np.abs(V[:,0]-xc)-.0095],0);r[2]['handle']=np.hypot(*q.T)-.005+np.minimum(np.maximum(np.abs(y)-.047,np.abs(V[:,0]-xc)-.0095),0)
            if n=='splitter':V[:,2]=np.where(z>.165,.165+(z-.165)*.30,z)
            if n=='pod':V[:,2]=np.where(z>.16,.16+(z-.16)*.55,z);V[:,0]+=.05;V[:,1]-=.02
            P[n]=(V,*r)
    return P
