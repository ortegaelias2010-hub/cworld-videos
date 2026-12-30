# Ruhige Fassung: nur Intro des Songs, lange Einstellungen, weiche Blenden
import numpy as np,cv2,sys,subprocess,look,pic
from edit import view,lights,sm,W,H,FPS,T
import os
END=32*T+.6;N=int(round(END*FPS));X=.30  # halbe Blende in s
EDL=[(0,4.5,'lamp',0,1),(4.5,8,'emblem',0,.95),(8,12,'side',.5,1),(12,16.5,'tail',0,1),(16.5,21.5,'hero',0,1),(21.5,25.5,'rear',0,1),(25.5,30.5,'hero2',0,1)]
def shot(k,j):
    a,b1,n,u0,u1=EDL[k];t=j/FPS;p=np.clip((t-(a*T-X))/((b1-a)*T+2*X),0,1);u=float(u0+(u1-u0)*p);ts=4+t*.55;loc=t-a*T
    end=1-sm((t-29.0*T)/(1.4*T)) if k==6 else 1.
    if n in('hero','hero2'):
        arg=(-.16+.36*u,.0+.05*u,-.10+.75*u,1.03+.03*u,0,60) if n=='hero' else (.30-.27*u,.06-.06*u,.95*(1-u),1.42-.415*u,-150*(1-u),130-75*u)
        im,z,f=pic.shot(*arg);o=pic.finish(im,z,f,ts,j,end)
    else:
        im,z,mi,cam,R,f,fo=view(n,u);g=1.
        if n=='lamp':
            fl=sm((t-.25)/.9);am=.004+.92*sm((t-1.05)/1.25);L=lights(im,z,cam,R,f,False);im=im*(am*(1-L)+L*fl);g=max(am,.05)
        if n=='tail':
            am=.03+.9*sm((loc-1.05)/1.1);L=lights(im,z,cam,R,f,True);im=im*(am*(1-L)+L);g=max(am,.14)
        o=look.finish(im,z,mi,cam,R,f,ts,fo,exp=.95,seed=j,amb=g)
    zo=1.012;py=H*.5;sx=4*np.sin(1.3*t+a)+1.6*np.sin(3.1*t+2*a);sy=3.4*np.sin(1.1*t+3*a)+1.4*np.sin(2.7*t+a)
    if n=='emblem':zo*=1.3;py=H*.02
    return cv2.warpAffine(o,np.float32([[zo,0,W/2*(1-zo)+sx],[0,zo,py*(1-zo)+sy]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def frame(j):
    t=j/FPS
    if t>=30.5*T:  # oeffnet, bleibt offen, schliesst
        q=int((t-30.5*T)*30);return cv2.imread(f'eye/{q if q<10 else 10 if q<31 else min(q-21,19):03d}.png')
    k=next(i for i,e in enumerate(EDL) if t<e[1]*T)
    o=shot(k,j).astype(np.float32);a,b=EDL[k][0]*T,EDL[k][1]*T
    q=k-1 if k and t-a<X else k+1 if k<6 and b-t<X else None
    if q is not None:
        w=sm((t-(a-X))/(2*X)) if q<k else 1-sm((t-(b-X))/(2*X));o=o*w+shot(q,j)*(1-w)
    return np.clip(o+.5,0,255).astype(np.uint8)
def part(a):
    k,js=a;p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f'r{k:02d}.mp4'],stdin=subprocess.PIPE)
    for j in js:p.stdin.write(frame(j).tobytes())
    p.stdin.close();return p.wait()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as E
    if len(sys.argv)>1:
        def one(j):cv2.imwrite(f'rc{j:04d}.png',cv2.resize(frame(j),(540,960),interpolation=cv2.INTER_AREA))
        with E(4) as e:list(e.map(one,map(int,sys.argv[1:])))
        sys.exit()
    with E(4) as e:print(sum(e.map(part,enumerate(np.array_split(np.arange(N),28)))),N)
