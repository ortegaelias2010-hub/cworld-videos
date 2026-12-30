# Nachbearbeitung: Dunst, Glühen, Schneefall in 3D mit Tiefe, AgX kommt aus Blender-OCIO
import numpy as np,cv2,OpenEXR
def load(f):
    c=OpenEXR.File(f).parts;ch={}
    for p in c:
        for k,v in p.channels.items():ch[(k)]=v.pixels
    rgb=z=None
    for k,v in ch.items():
        l=k.lower()
        if 'combined' in l:rgb=v[...,:3] if v.ndim==3 else rgb
        if 'depth' in l:z=v if v.ndim==2 else v[...,0]
    if rgb is None:
        g=lambda s:next(v for k,v in ch.items() if 'combined' in k.lower() and k.endswith(s));rgb=np.stack([g('.R'),g('.G'),g('.B')],-1)
    mi=next(v if v.ndim==2 else v[...,0] for k,v in ch.items() if 'mist' in k.lower())
    return rgb.astype(np.float32),z.astype(np.float32),mi.astype(np.float32)*100
def tone(x,exp=1.):          # filmische Kurve, haelt Lichter weich
    x=np.maximum(x*exp,0)*.72;a,b,c,d,e=2.51,.03,2.43,.59,.14
    m=np.array([[.86,.09,.05],[.05,.90,.05],[.04,.08,.88]],np.float32);x=x@m.T
    y=np.clip(x*(a*x+b)/(x*(c*x+d)+e),0,1);return np.where(y<=.0031308,y*12.92,1.055*y**(1/2.4)-.055)
R=np.random.default_rng(5);NF=150000;BOX=np.array([18.,18.,6.5]);P0=R.uniform(0,1,(NF,3))*BOX;SZ=R.lognormal(0,.38,NF)*.0019;PH=R.uniform(0,6.28,NF);VZ=R.uniform(.75,1.25,NF)
def flakes(t,cam):           # Flocken fuellen immer den Raum um die Kamera
    p=P0+np.stack([.55*t+.10*np.sin(1.7*t+PH),.25*t+.10*np.cos(1.3*t+PH),-1.05*VZ*t],1)
    lo=np.array([cam[0]-9.,cam[1]-9.,-.1]);return lo+np.mod(p-lo,BOX)
def snow(img,z,cam,rot,f,t,dt=1/60*.28,focus=4.,seed=0,glow=1.):
    """img linear, rot 3x3 Kamera->Welt, f Brennweite bei 24mm Sensorhoehe"""
    H,W=img.shape[:2];S=4;k=f/24*H
    def pr(p):
        q=(p-cam)@rot;d=-q[:,2];return q[:,0]/d*k+W/2,-q[:,1]/d*k+H/2,d
    a=flakes(t,cam);x0,y0,d=pr(a);a2=a+np.stack([np.full(NF,.55),np.full(NF,.25),-1.05*VZ],1)*dt;x1,y1,_=pr(a2)
    ok=(d>1.1)&(x0>-60)&(x0<W+60)&(y0>-60)&(y0<H+60);ok&=np.hypot(x1-x0,y1-y0)<250
    lay=np.zeros((H,W),np.float32)
    for i in np.flatnonzero(ok)[np.argsort(-d[ok])]:
        cx,cy=int(np.clip(x0[i],0,W-1)),int(np.clip(y0[i],0,H-1))
        if d[i]>z[cy,cx]:continue
        r=SZ[i]*k/d[i];coc=abs(1/d[i]-1/focus)*k*.0032;ra=np.hypot(r,coc)+.35;L=np.hypot(x1[i]-x0[i],y1[i]-y0[i])
        al=min(.95,1.7*(r*r+.10)/(ra*ra+.10+ra*L*.64))
        if al<.012:continue
        w=int(ra+L)+3;X0,Y0=int(x0[i])-w,int(y0[i])-w;xa,ya,xb,yb=max(X0,0),max(Y0,0),min(X0+2*w,W),min(Y0+2*w,H)
        if xb<=xa or yb<=ya:continue
        yy,xx=np.mgrid[ya:yb,xa:xb].astype(np.float32);ex,ey=x1[i]-x0[i],y1[i]-y0[i];tt=np.clip(((xx-x0[i])*ex+(yy-y0[i])*ey)/(L*L+1e-6),0,1)
        D=np.hypot(xx-x0[i]-tt*ex,yy-y0[i]-tt*ey);m=al*np.exp(-(D/(ra*.82))**2*1.1)
        s=lay[ya:yb,xa:xb];s[:]=1-(1-s)*(1-m)
    amb=np.array([.60,.66,.76],np.float32)*.46*glow+.35*cv2.blur(img,(61,61))
    amb=np.maximum(amb,img*1.04);return img*(1-lay[...,None])+amb*lay[...,None]
def finish(img,z,mi,cam,rot,f,t,focus=4.,W=1080,H=1920,exp=1.,fall=True,seed=0,amb=1.):
    img=cv2.resize(img,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,60);z=cv2.resize(z,(W,H),interpolation=cv2.INTER_NEAREST)
    mi=cv2.resize(mi,(W,H),interpolation=cv2.INTER_LINEAR);fog=np.clip(1-np.exp(-np.maximum(np.minimum(mi,80)-8,0)*.017),0,.80)[...,None];img=img*(1-fog)+np.array([.150,.168,.208],np.float32)*.95*fog*amb
    if fall:img=snow(img,z,np.asarray(cam,float),np.asarray(rot,float),f,t,focus=focus,glow=amb)
    hi=np.clip(img-1.6,0,8);b=0
    for s,w in((5,.10),(18,.06),(60,.035)):
        q=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA);b=b+w*cv2.resize(cv2.GaussianBlur(q,(0,0),s/2),(W,H))
    y,x=np.mgrid[0:H,0:W];v=1-.30*(((x/W-.5)*1.1)**2+((y/H-.5))**2)*1.6
    o=tone((img+b)*v[...,None]*np.array([.97,1.,1.05],np.float32),exp*1.20);l=o.mean(2,keepdims=True);o=l+(o-l)*1.0;o=o+.10*(o-.42)*(1-abs(2*o-1))
    o=o-.035*(.5-np.abs(o-.5))*(o<.5);g=np.random.default_rng(seed).normal(0,.010,(H,W,1));return (np.clip(o+g,0,1)[...,::-1]*255).astype(np.uint8)
