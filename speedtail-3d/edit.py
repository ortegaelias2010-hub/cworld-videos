import numpy as np,cv2,json,look,sys,subprocess,os
from functools import lru_cache
from plan import SH,cams
cv2.setNumThreads(1);W,H,FPS=1080,1920,60;T=60/110.5;N=int(round((24*T+.85)*FPS))
# von, bis (Schlaege), Einstellung, Fahrt von/bis (0..1), Tempo-Kurve
EDL=[(0,2.2,'lamp',0,.62,1),(2.2,3.2,'nose',.2,.7,1),(3.2,4.2,'emblem',0,.6,1),(4.2,5.5,'side',.5,.9,1),(5.5,7.6,'tail',0,.75,1),(7.6,8,None,0,0,1),
(8,11,'hero',0,1,2),(11,12,'whf',0,1,1.6),(12,13,'intake',0,1,1.6),(13,15,'rear',0,1,1.8),(15,16,'whr',0,1,1.6),(16,17,'emblem',.3,1,1.6),(17,18,'lamp',.6,1,1.5),(18,19,'side',.55,1,1.6),(19,20,'tail',.4,1,1.5),(20,24,'hero2',0,1,1.5)]
@lru_cache(8)
def kf(n,i):
    im,z,mi=look.load(f'fin/{n}_{i:03d}.exr');m=json.load(open(f'fin/{n}_{i:03d}.json'));return im,np.minimum(z,400),mi,np.array(m['cam']),np.array(m['rot']),m['f'],m['focus']
def view(n,u):
    K=len(cams(n));s=u*(K-1);i=min(int(s),K-2);t=s-i;A,B=kf(n,i),kf(n,i+1)
    if t<.02:return A
    if t>.98:return B
    cam=A[3]*(1-t)+B[3]*t;R=A[4]*(1-t)+B[4]*t;U,_,Vt=np.linalg.svd(R);R=U@Vt;f=A[5]*(1-t)+B[5]*t;h,w=A[1].shape;yy,xx=np.mgrid[0:h,0:w].astype(np.float32);k=f/24*h;out=[]
    ray=np.stack([(xx+.5-w/2)/k,-(yy+.5-h/2)/k,-np.ones_like(xx)],-1)@R.T.astype(np.float32)
    for S in(A,B):
        z=S[1];ks=S[5]/24*h
        for _ in range(4):
            p=ray*z[...,None]+(cam-S[3]).astype(np.float32);q=p@S[4].astype(np.float32);d=np.maximum(-q[...,2],.05);mx=(q[...,0]/d*ks+w/2-.5).astype(np.float32);my=(-q[...,1]/d*ks+h/2-.5).astype(np.float32)
            z=cv2.remap(S[1],mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        out.append([cv2.remap(S[0],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0),z,cv2.remap(S[2],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)])
    a,b=out;return a[0]*(1-t)+b[0]*t,(a if t<.5 else b)[1],a[2]*(1-t)+b[2]*t,cam,R,f,A[6]*(1-t)+B[6]*t
def lights(im,z,cam,R,f,red):
    h,w=z.shape;yy,xx=np.mgrid[0:h,0:w];k=f/24*h;P=(np.stack([(xx+.5-w/2)/k,-(yy+.5-h/2)/k,-np.ones(z.shape)],-1)@R.T)*z[...,None]+cam;m=im.max(2)
    on=(im[...,0]>4*im[...,1])*np.clip((im[...,0]-.12)/.8,0,1) if red else np.clip((m-2.)/2,0,1)*(P[...,0]<.62)*(P[...,2]<.61)*(P[...,2]>.29)
    return cv2.GaussianBlur(on.astype(np.float32),(0,0),.7)[...,None]
sm=lambda x:(lambda y:y*y*(3-2*y))(min(max(x,0),1))
def eye(j):
    return cv2.imread(f'eye/{min(j,99):03d}.png') if os.path.exists(f'eye/{j:03d}.png') else np.zeros((H,W,3),np.uint8)
def frame(j):
    t=j/FPS;b=t/T
    if b>=24:return eye(int((t-24*T)*FPS)//2)
    a0,b0,n,u0,u1,e=next(x for x in EDL if x[0]<=b+1e-6<x[1] or (x[1]==24 and b<24 and b>=20))
    if n is None:return np.zeros((H,W,3),np.uint8)
    p=(b-a0)/(b0-a0);u=u0+(u1-u0)*(1-(1-p)**e)
    if n in('hero','hero2'):
        import pic
        arg=(-.16+.36*u,.0+.05*u,-.10+.75*u,1.03+.03*u,0,60) if n=='hero' else (.30-.27*u,.06-.06*u,.95*(1-u),1.42-.415*u,-150*(1-u),130-75*u)
        im,z,f=pic.shot(*arg);return post(pic.finish(im,z,f,4+t*.85,j,1-sm((b-23.05)/.9)),a0,(b-a0)*T,b)
    im,z,mi,cam,R,f,fo=view(n,u);age=(b-a0)*T;ex=1.;g=1.
    if b<2.2:        # Licht flackert an, dann kommt das Auto aus dem Dunkel
        fl=0. if t<.20 else 1. if t<.27 else .1 if t<.36 else 1. if t<.42 else .35 if t<.48 else 1.;am=.012+.90*sm((t-.62)/.50);L=lights(im,z,cam,R,f,False);im=im*(am*(1-L)+L*fl);g=max(am,.05)
    elif b<5.5:ex=.88
    elif b<8:
        L=lights(im,z,cam,R,f,True);am=.03;im=im*(am*(1-L)+L)*(1-sm((b-7.25)/.35));g=.14*(1-sm((b-7.25)/.35))
    if b>=23:im=im*(1-sm((b-23.05)/.9))
    o=look.finish(im,z,mi,cam,R,f,4+t*.85,fo,exp=ex,seed=j,amb=g*(1-sm((b-23.05)/.9) if b>=23 else 1))
    return post(o,a0,age,b)
def post(o,a0,age,b):
    zo=1+(.085 if a0==8 else .035)*np.exp(-9*age)*(b>=8);sx=sy=0
    if a0 in(8,16):s=16*np.exp(-7*age);sx,sy=s*np.sin(72*age),s*np.cos(85*age);zo+=.018*np.exp(-5*age)
    hb=b*T;sx+=5.*np.sin(2.1*hb+a0)+2.6*np.sin(5.3*hb+2*a0);sy+=4.2*np.sin(1.7*hb+3*a0)+2.2*np.sin(4.6*hb+a0);zo+=.012
    em=a0 in(3.2,16);py=H*(.02 if em else .5);zo*=1.3 if em else 1
    if zo>1.001:o=cv2.warpAffine(o,np.float32([[zo,0,W/2*(1-zo)+sx],[0,zo,py*(1-zo)+sy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    fl=(.34 if a0==8 else .28 if a0==16 else 0)*np.exp(-13*age)
    return np.clip(o+255*fl*(b>=8),0,255).astype(np.uint8) if fl>.004 else o
def part(a):
    k,js=a;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f'part{k}.mp4'],stdin=subprocess.PIPE)
    for j in js:p.stdin.write(frame(j).tobytes())
    p.stdin.close();return p.wait()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as E
    if len(sys.argv)>1:
        for j in map(int,sys.argv[1:]):cv2.imwrite(f'chk{j:04d}.png',frame(j))
        sys.exit()
    J=np.array_split(np.arange(N),24)
    with E(4) as e:print(list(e.map(part,enumerate(J))),N)
