# Edit 09 zusammensetzen: python edit9.py [bildnummern]  - ohne Nummern: ganzes Video in Teilen
import sys,os,cv2,numpy as np,subprocess,OpenEXR,math
sys.path.insert(0,'../n9');import loch,plan9,raum
from mathutils import Matrix,Vector
from functools import lru_cache
cv2.setNumThreads(1);W,H=1080,1920;FPS,N,NF=plan9.FPS,plan9.N,plan9.NF;D='fin9/'
sm=lambda x:(lambda y:y*y*(3-2*y))(min(max(x,0),1))
def kam(k,u):
    car,l,t,ro,f,fs,Hd,nr,li=raum.shot(k,u);d=Vector(t)-Vector(l) if k!='a' else Vector(t);m=Matrix.Translation(l)@d.to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(math.radians(ro),4,'Z')
    return np.array(m),np.array(car.inverted()@m),f,Hd,nr
@lru_cache(5)
def bild(k,i):
    c={}
    for p in OpenEXR.File(f'{D}{k}{i:03d}.exr').parts:
        for n,v in p.channels.items():
            a=np.array(v.pixels,np.float32)
            if 'Combined' in n:
                if a.ndim==3:c['C']=a
                else:c[n[-1]]=a
            elif 'Depth' in n:c['Z']=a if a.ndim==2 else a[...,0]
    C=c['C'] if 'C' in c else np.stack([c[x] for x in 'RGBA'],-1);Z=c['Z'];g=Z<1e4
    if g.any():     # Hintergrund bekommt die mittlere Wagentiefe, damit Kanten sauber mitwandern
        Z=np.where(g,Z,np.median(Z[g]))
        s=g.astype(np.float32);q=cv2.GaussianBlur(Z*s,(0,0),12);w=cv2.GaussianBlur(s,(0,0),12);Z=np.where(g,Z,np.where(w>.01,q/np.maximum(w,1e-6),np.median(Z[g])))
    else:Z=np.full_like(Z,20.)
    return C,Z.astype(np.float32)
def wagen(k,u):
    K=plan9.keys(k);U=[x[1] for x in K];j=int(np.searchsorted(U,u,'right'))-1;j=max(0,min(j,len(K)-1))
    if abs(U[j]-u)<1e-5 or j==len(K)-1:return bild(k,K[j][0])[0]
    a,b=K[j],K[j+1];t=(u-a[1])/(b[1]-a[1]);_,P,f,_,_=kam(k,u);o=[];v=[]
    for (i,ui) in(a,b):
        C,Z=bild(k,i);h,w=Z.shape;ks=f/24*h;_,Q,fi,_,_=kam(k,ui);ki=fi/24*h;yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        M=(np.linalg.inv(Q)@P).astype(np.float32);ray=np.stack([(xx+.5-w/2)/ks,-(yy+.5-h/2)/ks,-np.ones_like(xx)],-1);r2=ray@M[:3,:3].T;z=Z
        for _ in range(4):
            q=r2*z[...,None]+M[:3,3];e=np.maximum(-q[...,2],.05);mx=(q[...,0]/e*ki+w/2-.5).astype(np.float32);my=(-q[...,1]/e*ki+h/2-.5).astype(np.float32);z=cv2.remap(Z,mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        o.append(cv2.remap(C,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE));v.append(((mx>=0)&(mx<=w-1)&(my>=0)&(my<=h-1)).astype(np.float32)+1e-4)
    p,q=((1-t)*v[0])[...,None],(t*v[1])[...,None];return (o[0]*p+o[1]*q)/(p+q)      # ausserhalb des Bildes zaehlt nur das andere Bild
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.30*np.clip(np.hypot((xx-W/2)/W*.9,(yy-H/2)/H*1.1)-.35,0,1)/.4).clip(.5,1)[...,None]
EYES=[min(i//3,10) for i in range(33)]+[10]*34+[max(10-i//3,0) for i in range(1,29)]
def licht(t):            # rote Lampen: im Fall gedimmt, nach dem Drop flackern sie an
    g=t-3.24
    if g<0:return .75
    for a,v in((.10,0),(.20,.9),(.32,.05),(.42,1.),(.55,.25)):
        if g<a:return v
    return 1.
def frame(j):
    if j>=NF:return cv2.imread(f'../sp/eye/{EYES[min(j-NF,len(EYES)-1)]:03d}.png')
    t=j/FPS;k,a,b,_=plan9.szene(t);u=min((t-a)/(b-a),1.);cam,_,f,Hd,nr=kam(k,u);C=cv2.resize(wagen(k,u),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,60)
    if k=='a' and u>.25:     # Bewegungsunschaerfe im Sturz
        C=cv2.resize(sum(wagen(k,min(max(u+d/11*.45/60/(b-a),0),1)).clip(0,60) for d in range(-5,6))/11,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,60)
    A=C[...,3:].clip(0,1);x=C[...,:3];mx=x.max(-1,keepdims=True);r=np.clip((x[...,:1]-1.7*x[...,1:2]-.004)/(.02+.25*x[...,:1]),0,1)
    g=x@np.float32([.3,.55,.15]);x=(1-r)*g[...,None]+r*x*np.float32([1,.55,.45])*licht(t)
    dd,px=loch.rays(W,H,f,cam[:3,:3]);bg=raum.himmel(dd,Hd,nr,t*1.6,px).astype(np.float32);y=x+bg*(1-A)
    s=cv2.resize(y,(W//4,H//4),interpolation=cv2.INTER_AREA).clip(0,30);gl=sum(q*cv2.GaussianBlur(s,(0,0),z) for z,q in((2,.10),(7,.08),(22,.07)))
    rr=cv2.resize(r*x,(W//4,H//4),interpolation=cv2.INTER_AREA).clip(0,8);gl+=(.30*cv2.GaussianBlur(rr,(0,0),4)+.30*cv2.GaussianBlur(rr,(0,0),14)+.25*cv2.GaussianBlur(rr,(0,0),40))*np.float32([1,.10,.08])
    y=y+cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR);y=y*y/(y+.010);y=1-np.exp(-1.15*y);y=y.clip(0,1)**(1/2.2)*VIG
    # Blende: Anfang auf, Drop-Blitz weich, Ende zu
    y*=sm(t/.5)
    if k=='e':y*=1-sm((t-17.75)/.65)
    z=1.012;mxx=2.2*np.sin(1.9*t)+1.2*np.sin(4.9*t);myy=1.9*np.sin(1.6*t+1)+1.*np.sin(4.3*t)
    for c0,st in((3.24,1.),(7.24,.45),(11.03,.45),(14.82,.45)):
        q=t-c0
        if 0<=q<.8:z+=.035*st*np.exp(-7*q);mxx+=9*st*np.exp(-8*q)*np.sin(75*q);myy+=9*st*np.exp(-8*q)*np.cos(88*q);y=1-(1-y)*(1-.30*st*np.exp(-13*q))
    y=cv2.warpAffine(y.astype(np.float32),np.float32([[z,0,W/2*(1-z)+mxx],[0,z,H/2*(1-z)+myy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,::-1]
    n=cv2.resize(np.random.default_rng(j).normal(0,1,(H//2,W//2)).astype(np.float32),(W,H))[...,None]
    return np.clip(y*255+n*(1.4+3.2*np.sqrt(y.clip(0,1)*(1-y.clip(0,1))))+.5,0,255).astype(np.uint8)
def part(a):
    k,js=a;f=f'p9_{k:02d}.mp4'
    if os.path.exists(f):return 0
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1','tmp_'+f],stdin=subprocess.PIPE)
    for j in js:p.stdin.write(frame(j).tobytes())
    p.stdin.close();r=p.wait()
    if r==0:os.rename('tmp_'+f,f)
    print('Teil',k,r,flush=True);return r
if __name__=='__main__':
    if len(sys.argv)>1:
        import time
        for j in map(int,sys.argv[1:]):q=time.time();cv2.imwrite(f'chk9_{j:04d}.png',frame(j));print(j,round(time.time()-q,1))
        sys.exit()
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as e:print(list(e.map(part,enumerate(np.array_split(np.arange(N),40)))),N)
