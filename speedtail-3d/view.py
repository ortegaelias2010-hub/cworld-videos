import sys,json,cv2,numpy as np,look
from concurrent.futures import ProcessPoolExecutor as E
def f(v):
    im,z,mi=look.load(v+'.exr');m=json.load(open(v+'.json'));o=look.finish(im,z,mi,m['cam'],m['rot'],m['f'],3.,m['focus']);return cv2.resize(o,(360,640),interpolation=cv2.INTER_AREA)
with E(4) as e:T=list(e.map(f,sys.argv[1:]))
k=6;T+=[T[0]*0]*(-len(T)%k);cv2.imwrite('s.png',np.vstack([np.hstack(T[i:i+k]) for i in range(0,len(T),k)]))
