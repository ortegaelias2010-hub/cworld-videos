# Edit 08 zusammensetzen: python edit8.py [bildnummern]  - ohne Nummern: ganzes Video in Teilen
import sys,json,cv2,numpy as np,subprocess,OpenEXR,flug
from functools import lru_cache
cv2.setNumThreads(1);W,H,FPS,T=1080,1920,60,flug.T;NF=flug.NF;EYE=95;N=NF+EYE;D='fin8/';TODO=flug.todo();TS=set(TODO)
sm=lambda x:(lambda y:y*y*(3-2*y))(min(max(x,0),1))
@lru_cache(6)
def png(j):return cv2.imread(f'{D}{j:04d}.png',-1).astype(np.float32)/65535
@lru_cache(6)
def geo(j):
    z=np.array(OpenEXR.File(f'{D}{j:04d}.exr').parts[0].channels['RenderLayer.Depth.Z'].pixels,np.float32);m=json.load(open(f'{D}{j:04d}.json'));return np.minimum(z,400),np.array(m['cam']),np.array(m['rot']),m['f']
def roh(j):
    if j in TS:return png(j)
    a=max(k for k in TODO if k<j);b=min(k for k in TODO if k>j);t=(j-a)/(b-a);A,B=geo(a),geo(b);h,w=A[0].shape
    l,g,f,_=flug.pose(j/FPS);d=g-l;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r);u=np.cross(r,d);R=np.stack([r,u,-d],1).astype(np.float32);k=f/24*h
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);ray=np.stack([(xx+.5-w/2)/k,-(yy+.5-h/2)/k,-np.ones_like(xx)],-1)@R.T;o=[]
    for S,i in((A,a),(B,b)):
        z=S[0];ks=S[3]/24*h
        for _ in range(4):
            q=(ray*z[...,None]+(l-S[1]).astype(np.float32))@S[2].astype(np.float32);e=np.maximum(-q[...,2],.05);mx=(q[...,0]/e*ks+w/2-.5).astype(np.float32);my=(-q[...,1]/e*ks+h/2-.5).astype(np.float32);z=cv2.remap(S[0],mx,my,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        o.append(cv2.remap(png(i),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,1))
    return o[0]*(1-t)+o[1]*t
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);VIG=(1-.50*np.clip(np.hypot((xx-W/2)/W*1.05,(yy-H*.45)/H*1.25)-.30,0,1)/.5).clip(.3,1)*(1-.45*np.clip((yy/H-.60)/.40,0,1)**1.3)
def frame(j):
    if j>=NF:
        k=min((j-NF)//4,19) ;return cv2.imread(f'../sp/eye/{EYES[min((j-NF),len(EYES)-1)]:03d}.png')
    t=j/FPS;b=t/T;a=cv2.resize(roh(j),(W,H),interpolation=cv2.INTER_LANCZOS4).clip(0,1)
    rm=np.clip((a[...,2]-1.12*a[...,1]-.12)*3.2,0,1)[...,None];a=a*(1-rm*np.float32([.52,.52,0]));red=rm*a          # Gluehen nur an den roten Lichtern
    s=cv2.resize(red,(W//4,H//4),interpolation=cv2.INTER_AREA);gl=.80*cv2.GaussianBlur(s,(0,0),4)+.85*cv2.GaussianBlur(s,(0,0),16)+.90*cv2.GaussianBlur(s,(0,0),48);gl=cv2.resize(gl,(W,H),interpolation=cv2.INTER_LINEAR)*np.float32([.35,.45,1.6])
    L=flug.lights(t);am=.16+.84*sm((t-1*T)/(3*T))*1. if b<4 else 1.
    if b>=28:am*=max(.0,1-sm((b-28)/1.9))
    m=rm;o=(a*(am*(1-m)+m))*VIG[...,None];o=1-(1-o)*(1-np.clip(gl,0,.9))
    if b>=30.1:o*=1-sm((b-30.1)/.45)
    # kurzer Stoss auf Drop und Halbzeit, sonst feines Handwackeln
    z=1.010;x=2.4*np.sin(2.1*t)+1.3*np.sin(5.3*t);y=2.*np.sin(1.7*t+1)+1.1*np.sin(4.6*t)
    for h in(4,20):
        g=(b-h)*T
        if 0<=g<.7:z+=.030*np.exp(-9*g);x+=9*np.exp(-8*g)*np.sin(75*g);y+=9*np.exp(-8*g)*np.cos(88*g)
    o=cv2.warpAffine(o.astype(np.float32),np.float32([[z,0,W/2*(1-z)+x],[0,z,H/2*(1-z)+y]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    n=np.random.default_rng(j).normal(0,1,(H//2,W//2)).astype(np.float32);n=cv2.resize(n,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    return np.clip(o*255+n*(1.6+5*np.sqrt(o.clip(0,1)*(1-o.clip(0,1)))*.7)+.5,0,255).astype(np.uint8)
# Auge: aufgehen, kurz halten, zugehen
EYES=[min(i//3,10) for i in range(33)]+[10]*34+[max(10-i//3,0) for i in range(1,29)]
def part(a):
    k,js=a;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f'p8_{k:02d}.mp4'],stdin=subprocess.PIPE)
    for j in js:p.stdin.write(frame(j).tobytes())
    p.stdin.close();return p.wait()
if __name__=='__main__':
    if len(sys.argv)>1:
        for j in map(int,sys.argv[1:]):cv2.imwrite(f'chk{j:04d}.png',frame(j))
        sys.exit()
    from concurrent.futures import ProcessPoolExecutor as E
    with E(4) as e:print(list(e.map(part,enumerate(np.array_split(np.arange(N),20)))),N)
