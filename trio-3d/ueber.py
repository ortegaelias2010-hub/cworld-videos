# Modell-Linien ueber Referenzfotos legen
import numpy as np,cv2,p911
from scipy.optimize import least_squares
R='../por/'
D={'s':('5',[(1,.915,.345,915,1046),(3.45,.945,.364,282,1045),(1,.86,0,915,1134),(3.45,.87,0,282,1138),(4.535,.3,.44,57,1010),(2.35,.3,1.30,540,819)],(20,780,1180,1160),1.6,(2.2,12,.6)),
 'f':('7.5',[(.95,-0.925,.60,948,955),(.95,0.925,.60,238,962),(2.3,0,1.308,592,672),(0,-0.15,.35,660,1092),(0,0.15,.35,528,1096),(.05,0,.15,592,1183),(.1,-0.88,.15,948,1150) if 0 else (.05,-0.3,.15,720,1178)],(210,650,1020,1210),1.6,(-7,0,1.6)),
 'r':('1.7',[(3.5,-0.95,.60,243,970),(3.5,0.95,.60,948,970),(2.35,0,1.308,600,700),(4.52,-0.25,.50,493,1022),(4.52,0.25,.50,703,1022),(4.32,-0.685,.742,313,917),(4.32,0.685,.742,882,915),(3.45,-0.93,0,275,1158) if 0 else (4.45,0,.742,597,923)],(180,680,1060,1200),1.6,(11,0,1.4))}
def proj(p,X):
    c=p[:3];t=np.array([p[3],p[4],p[5]]);f=p[6]*1000;d=t-c;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);ro=p[7];r,u=r*np.cos(ro)+u*np.sin(ro),u*np.cos(ro)-r*np.sin(ro)
    q=X-c;w=q@d;return np.c_[603+f*(q@r)/w,750-f*(q@u)/w],d
if __name__=='__main__':
    p911.build(.45);V,N,A=p911.P['_dbg'];V2=np.r_[V,V*[1,-1,1]];N2=np.r_[N,N*[1,-1,1]]
    import sys
    for k,(t,pts,cr_,s,c0) in D.items():
        pts=np.array(pts,float);X,uv=pts[:,:3],pts[:,3:]
        p0=np.r_[c0,[2.2,0,.6],1.6,0.];fu=lambda p:np.r_[(proj(p,X)[0]-uv).ravel(),(p-p0)*[.5,.5,.5,1,1,1,1,60]]
        S=least_squares(fu,p0);p=S.x;print(k,np.round(p,2),'Fehler px',np.round(np.hypot(*(proj(p,X)[0]-uv).T),0))
        im=cv2.imread(R+f't{t}.png');im=(255*(im/255.)**.5).astype(np.uint8);x0,y0,x1,y1=cr_;im=cv2.resize(im[y0:y1,x0:x1],None,fx=s,fy=s)
        uvw,d=proj(p,V2);c=((V2-p[:3])*N2).sum(1)/np.linalg.norm(V2-p[:3],axis=1)
        def dot(m,col):
            for a,b in ((uvw[m]-[x0,y0])*s).astype(int):
                if 0<=a<im.shape[1] and 0<=b<im.shape[0]:cv2.circle(im,(a,b),1,col,-1)
        dot(abs(c)<.02,(0,255,255))
        for n,a in A.items():
            if n in('arch',):col=(255,120,0)
            elif n=='seam':dot((np.r_[a,a]<.004)&(c<0),(0,255,0));continue
            else:col=(60,60,255)
            dot((abs(np.r_[a,a])<.004)&(c<0),col)
        cv2.imwrite(f'u_{k}.png',im);np.save(f'cam_{k}.npy',p)
