import cv2,numpy as np
from geo import *
W,H=600,760
sh=cr([(-.5,.60),(-.47,.62),(-.25,.60),(0,.63),(.25,.60),(.47,.62),(.5,.60)],10);seite=cr([(.5,.60),(.505,.15),(.45,-.25),(.28,-.50),(0,-.66)],14)
FORM=np.r_[sh,seite[1:],(seite*[-1,1])[::-1][1:-1]]
def bild(o):
    px=lambda p:np.round(np.c_[(np.asarray(p,float)[:,0]+.53)/1.06*W,(.66-np.asarray(p,float)[:,1])/1.36*H]).astype(np.int32)
    G=(70,150,205);D=(20,45,80);K=(12,12,12);RT=(30,25,140);a=np.zeros((H,W,3),np.uint8);a[:]=G;m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[px(FORM*.955)],255)
    f=a.copy()
    for x0,x1,y0,y1 in((.0,.5,.42,-.02),(-.5,0,-.02,-.7)):
        n=6
        for i in range(n):
            u=x0+(x1-x0)*i/n;w_=(x1-x0)/n;cv2.fillPoly(f,[px([(u,y0),(u+w_,y0),(u+w_,y1),(u,y1)])],(RT if i%2 else K))
    for sx,sy in((-1,0),(1,-1)):                # Geweihstangen
        for i in range(3):
            yy=(.34-.13*i) if sy==0 else(-.10-.12*i);p=cr([(sx*.10,yy-.02),(sx*.22,yy+.03),(sx*.36,yy+.02),(sx*.45,yy+.07)],8);cv2.polylines(f,[px(p)],False,K,13,cv2.LINE_AA)
            for q in(.2,.3,.39):cv2.line(f,tuple(px([(sx*q,yy+.02)])[0]),tuple(px([(sx*q+.02*sx,yy-.05)])[0]),K,9,cv2.LINE_AA)
    cv2.rectangle(f,tuple(px([(-.5,.62)])[0]),tuple(px([(.5,.43)])[0]),G,-1);cv2.putText(f,'PORSCHE',(66,118),cv2.FONT_HERSHEY_DUPLEX,3.05,K,9,cv2.LINE_AA)
    c=np.c_[FORM[:,0]*.42,FORM[:,1]*.44-.05];cv2.fillPoly(f,[px(c*[1.08,1.06]+[0,.003])],K);cv2.fillPoly(f,[px(c)],G)
    h=cr([(-.06,-.27),(-.03,-.14),(-.09,-.06),(-.06,.06),(.0,.13),(.03,.165),(.05,.12),(.10,.07),(.07,.05),(.03,.06),(.05,-.02),(.10,.0),(.09,-.03),(.045,-.06),(.06,-.12),(.03,-.17),(.055,-.27),(.02,-.24),(.0,-.17),(-.02,-.27)],6,True);cv2.fillPoly(f,[px(h)],K,cv2.LINE_AA)
    a[m>0]=f[m>0];e=np.zeros_like(m);cv2.polylines(e,[px(FORM*.945)],True,255,6);a[e>0]=D;cv2.imwrite(o,a)
if __name__=='__main__':bild('wappen.png')
