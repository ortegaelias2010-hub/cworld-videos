import sys,json,cv2,numpy as np,look
from concurrent.futures import ProcessPoolExecutor as E
def f(v):
    im,z,mi=look.load(f'x_{v}.exr');m=json.load(open(f'x_{v}.json'));o=look.finish(im,z,mi,m['cam'],m['rot'],m['f'],3.,m['focus']);cv2.imwrite(f'y_{v}.png',o);return cv2.resize(o,(540,960),interpolation=cv2.INTER_AREA)
with E(4) as e:T=list(e.map(f,sys.argv[1:]))
cv2.imwrite('s.png',np.hstack(T))
