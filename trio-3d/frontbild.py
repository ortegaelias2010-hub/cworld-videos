import sys,numpy as np,cv2
import front,spt
from geo import normals
from front import proj
c=np.load('front_cam5.npy');D=spt.build(.5)
for k,cam in zip(front.K,c):
    fn,(x0,y0,x1,y1),s=front.IM[k];im=cv2.imread(front.B+fn+'.png');im=(255*(im/255.)**.6).astype(np.uint8);im=cv2.resize(im[y0:y1,x0:x1],None,fx=s,fy=s)
    def dot(V,m,col,uv):
        for a,b in ((uv[m]-[x0,y0])*s).astype(int):
            if 0<=a<im.shape[1] and 0<=b<im.shape[0]:cv2.circle(im,(a,b),1,col,-1)
    for n,col in(('body',(0,255,255)),('canopy',(0,255,255)),('splitter',(255,160,0)),('lampin',(60,60,255)),('mulde',(255,0,255)),('ventlip',(60,60,255)),('lamplip',(60,60,255)),('muldelip',(255,0,255))):
        if n not in D:continue
        V,F,_,A,_=D[n];Nn=normals(V,F);V=np.r_[V,V*[1,-1,1]];Nn=np.r_[Nn,Nn*[1,-1,1]];uv,d=proj(cam,V);w=V-cam[:3];cs=(w*Nn).sum(1)/np.linalg.norm(w,axis=1);dot(V,abs(cs)<.03,col,uv)
        if n=='body':
            for a,co in(('seam',(0,255,0)),('drl',(60,60,255)),('handle',(0,255,0))):dot(V,(abs(np.r_[A[a],A[a]])<.004)&(cs<0),co,uv)
            low=np.r_[A['arch'],A['arch']];dot(V,(abs(low)<.004)&(cs<0),(255,120,0),uv)
        if n in('lamplip','ventlip','muldelip','splitter'):dot(V,cs<9,col,uv)
    cv2.imwrite(f'fr_{k}.png',im)
