# Endbild des Nutzers als Szene mit Tiefe: Rueckgabe wie ein gerendertes Bild (linear, Tiefe, Kamera)
import numpy as np,cv2
from functools import lru_cache
SRC='zielbild.png'
CAR=[(8,1015),(22,900),(60,860),(130,825),(260,822),(330,780),(400,742),(520,730),(640,736),(730,762),(815,796),(905,787),(960,815),(984,860),(984,920),(968,985),(930,1000),(870,992),(665,1025),(620,1058),(570,1050),(300,1050),(30,1022)]
@lru_cache(1)
def scene():
    a=cv2.imread(SRC);h,w=a.shape[:2]
    m=np.full((h,w),cv2.GC_BGD,np.uint8);p=np.int32(CAR);t=np.zeros((h,w),np.uint8);cv2.fillPoly(t,[p],1)
    m[cv2.dilate(t,np.ones((17,17)))>0]=cv2.GC_PR_BGD;m[t>0]=cv2.GC_PR_FGD;m[cv2.erode(t,np.ones((25,25)))>0]=cv2.GC_FGD
    cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);car=((m==1)|(m==3)).astype(np.uint8);car=cv2.morphologyEx(cv2.morphologyEx(car,cv2.MORPH_CLOSE,np.ones((9,9))),cv2.MORPH_OPEN,np.ones((5,5)))
    cv2.fillPoly(car,[np.int32([(540,1040),(660,1015),(700,1000),(900,975),(975,975),(968,1000),(880,1006),(700,1036),(668,1058),(610,1068),(540,1062)])],1)
    e=cv2.imread('emblem.png',-1).astype(np.float32);eh,ew=e.shape[:2];S=4;big=cv2.resize(a,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.float32)
    old=np.zeros((h,w),np.uint8);cv2.ellipse(old,(181,919),(15,6),0,0,360,1,-1);big=cv2.resize(cv2.inpaint(a,old,5,cv2.INPAINT_TELEA),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC).astype(np.float32)
    dst=np.float32([[158,906],[215,903],[209,925],[150,927]])*S;M=cv2.getPerspectiveTransform(np.float32([[0,0],[ew,0],[ew,eh],[0,eh]]),dst);gr=e[...,:3].mean(2,keepdims=True);e[...,:3]=np.clip(gr*np.float32([1.06,1.0,.95])*1.25+18,0,255);e[...,:3]*=e[...,3:]/255
    q=cv2.warpPerspective(cv2.GaussianBlur(e,(0,0),2.2),M,(w*S,h*S),flags=cv2.INTER_AREA);al_=q[...,3:]/255;sh=np.roll(al_,(5,2),(0,1));big=big*(1-.55*sh)*(1-al_)+np.minimum(q[...,:3]*1.15,255);a=cv2.resize(big.clip(0,255).astype(np.uint8),(w,h),interpolation=cv2.INTER_AREA)
    # eingefrorene Flocken im Wald entfernen, damit nur bewegter Schnee bleibt
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32);o=cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));sp=(g-o>22).astype(np.uint8);y=np.arange(h)[:,None]
    n,lb,st,_=cv2.connectedComponentsWithStats(sp);keep=np.zeros(n,bool);keep[1:]=(st[1:,4]<75)&(np.maximum(st[1:,2],st[1:,3])<14);fl=(keep[lb]&(y<800)&(car==0)).astype(np.uint8)
    a=cv2.inpaint(a,cv2.dilate(fl,np.ones((3,3))),3,cv2.INPAINT_TELEA)
    # nach oben und unten erweitern auf 9:16 mit etwas Rand
    H=int(w*16/9);d=H-h;up=int(d*.35);dn=d-up
    def ext(x,b):return cv2.copyMakeBorder(x,up,dn,0,0,b)
    A=ext(a,cv2.BORDER_REFLECT_101);car=ext(car,cv2.BORDER_CONSTANT);h2=A.shape[0]
    # Tiefe: Boden aus Kamerahoehe, Auto entlang seiner Laenge, Wald hinten
    f=46.;k=f/24*h2;hz=up+745;yy,xx=np.mgrid[0:h2,0:w].astype(np.float32);zg=1.12*k/np.maximum(yy-hz,4);z=np.minimum(zg,24.);z[yy<up+800]=24.
    zc=8.6+np.clip((xx-90)/880,0,1)*3.6;z=np.where(car>0,zc,z)
    z=np.where((car==0)&(yy>up+985)&(yy<up+1075),np.minimum(z,np.maximum(zg,4)),z).astype(np.float32)
    s=A[...,::-1].astype(np.float32)/255;lin=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4).astype(np.float32)
    # Hintergrund ohne Auto: Bodenschnee und Wald in die Luecke ziehen
    ca=cv2.dilate(car,np.ones((13,13)));bg=A.copy()
    for x in range(w):
        r=np.flatnonzero(ca[:,x])
        if len(r)==0:continue
        t,b=r[0],r[-1];n=b-t+1;sp=min(up+815,b);u=np.arange(t,b+1);src=np.where(u<sp,2*t-u,2*b-u);src=np.where(u<sp,np.maximum(src,0),np.minimum(src,h2-1));bg[t:b+1,x]=A[src,x]
    fe=cv2.GaussianBlur(ca.astype(np.float32),(0,0),4)[...,None];bg=(bg*fe+A*(1-fe)).astype(np.uint8)
    zb=np.minimum(zg,24.).astype(np.float32);zb[yy<up+800]=24.;al=cv2.GaussianBlur(cv2.erode(car,np.ones((3,3))).astype(np.float32),(0,0),1.0)
    return A,car,al,bg,zc.astype(np.float32),zb,f,hz
def shot(dx,dy,dz,zoom=1.,px=0.,py=0.):
    """kleine Kamerabewegung in Metern: rechts, hoch, vor; px,py Bildausschnitt"""
    A,car,al,bg,zc,zb,f,hz=scene();h,w=zc.shape;k=f/24*h;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);xx=(xx-w/2)/zoom+w/2+px;yy=(yy-h/2)/zoom+h/2+py;cx,cy=w/2,hz
    def warp(z):
        Z=z
        for _ in range(8):
            q=np.maximum(Z-dz,.5);mx=((xx-cx)/k*q+dx)/Z*k+cx;my=((yy-cy)/k*q-dy)/Z*k+cy;mx=np.float32(mx);my=np.float32(my);Z=.5*Z+.5*cv2.remap(np.float32(z),mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return mx,my,Z
    mx,my,Zb=warp(cv2.GaussianBlur(zb,(0,0),6));B=cv2.remap(bg,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    mx,my,Zc=warp(zc);C=cv2.remap(A,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101);a=cv2.remap(al,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[...,None]
    o=B*(1-a)+C*a;return o.clip(0,255).astype(np.uint8),np.where(a[...,0]>.5,Zc,Zb)-dz,f*zoom
def finish(img,z,f,t,seed=0,dim=1.,W=1080,H=1920):
    import look
    img=cv2.resize(img,(W,H),interpolation=cv2.INTER_LANCZOS4);img=cv2.addWeighted(img,1.35,cv2.GaussianBlur(img,(0,0),1.6),-.35,0);z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST)
    x=(img[...,::-1].astype(np.float32)/255)**2.2;x=look.snow(x,z,np.array([-8.,-6.,1.1]),np.array([[-.55,-.02,-.83],[.83,-.02,-.55],[0,1.,-.03]]) if 0 else R0,f,t,focus=9.,glow=1.05)
    g=np.random.default_rng(seed).normal(0,.008,(H,W,1));return (np.clip((x*dim).clip(0,1)**(1/2.2)+g*dim,0,1)[...,::-1]*255).astype(np.uint8)
_b=np.array([-.86,-.51,.0]);_b/=np.linalg.norm(_b);_r=np.cross([0,0,1.],_b);R0=np.stack([_r,np.cross(_b,_r),_b],1)
