# Speedtail-Front: drei Fotos gemeinsam ausrichten (Kameras + Merkmalspunkte), dann Modell darueberlegen
import numpy as np,cv2,sys
sys.path[:0]=['../speedtail-3d','.']
from scipy.optimize import least_squares
from ueber import proj as _p
def proj(c,X):u,d=_p(c[:8],X);return u+[0,(c[8]-7.5)*100],d
B='../bmwref/'
IM={'f':('s8.3',(60,780,1120,1520),1.7),'s':('c13.7',(80,960,700,1420),2.6),'q':('c6.0',(380,1100,1130,1500),2.2)}
# Punkt: Startwert (x,|y|,z), Unsicherheit, Beobachtungen {Bild:(Seite,u,v)}
L={'plak':((.04,.055,.566),.05,[('f',1,570,1296),('f',-1,635,1294),('q',1,843,1300),('q',-1,884,1300)]),
'lampin':((.22,.62,.55),.12,[('f',1,288,1263),('f',-1,893,1278),('s',-1,228,1094),('q',1,640,1302),('q',-1,1012,1286)]),
'ecke':((.46,.90,.60),.10,[('f',1,136,1190),('f',-1,1052,1200),('s',-1,478,1070),('q',1,452,1275)]),
'tip':((.28,.78,.33),.10,[('f',1,195,1350),('f',-1,1008,1360),('s',-1,328,1238),('q',1,537,1385)]),
'kante':((-.01,0,.50),.05,[('f',0,612,1358),('q',0,868,1342)]),
'lippe':((.03,0,.36),.08,[('f',0,612,1428),('q',0,868,1398)]),
'vent':((.72,.53,.71),.10,[('f',1,331,1145),('f',-1,871,1147),('q',-1,946,1245)]),
'ventb':((1.05,.46,.77),.10,[('f',1,381,1058),('f',-1,828,1050),('q',-1,850,1180),('q',1,548,1172)]),
'glas':((1.12,0,.78),.08,[('f',0,612,1055)]),
'spl':((-.10,0,.12),.06,[('f',0,612,1498),('q',0,850,1449)]),
'splecke':((.10,.86,.17),.10,[('f',1,143,1405),('f',-1,1064,1408),('q',-1,1080,1412)]),
'rad':((1.0,.985,.336),.004,[('s',-1,825,1218),('q',1,522,1330)]),
'radt':((1.0,.975,.670),.004,[('s',-1,822,1001),('q',1,520,1220)]),
'radb':((1.0,.93,.0),.004,[('s',-1,828,1436)]),
'radv':((.664,.975,.336),.004,[('s',-1,606,1218)]),
'dach':((2.35,0,1.12),.03,[('f',0,612,800)])}
N=list(L);P0=np.array([L[n][0] for n in N],float);SG=np.array([[L[n][1]]*3 for n in N]);SG[P0[:,1]==0,1]=1e-6;SG[N.index('ecke'),1]=.02;SG[N.index('dach')]=[.1,1e-6,.01];SG[N.index('glas')]=[.03,1e-6,.02]
C0={'f':[-3.2,0,1.9,1.,0,.55,1.3,0,11.9],'s':[.6,-4.2,1.0,.6,0,.5,1.6,0,11.9],'q':[-4.5,2.6,1.2,.8,0,.5,1.7,0,11.9]};CS=[1.5,1.5,.8,.5,.5,.4,.5,.03,1.]
K=['f','s','q'];c0=np.r_[[C0[k] for k in K]]
ob=[(K.index(k),i,sd,u,v) for i,n in enumerate(N) for k,sd,u,v in L[n][2]]
def res(z,full=False):
    c=z[:27].reshape(3,9);P=z[27:].reshape(-1,3);r=[]
    for k in range(3):
        o=[q for q in ob if q[0]==k];X=np.array([[P[i,0],P[i,1]*sd,P[i,2]] for _,i,sd,_,_ in o]);uv=np.array([(u,v) for *_,u,v in o]);r.append((proj(c[k],X)[0]-uv)/3)
    if full:return r
    return np.r_[np.concatenate(r).ravel(),((c-c0)/CS).ravel(),((P-P0)/SG).ravel()]
def fit():
    S=least_squares(res,np.r_[c0.ravel(),P0.ravel()],loss='soft_l1',x_scale='jac');return S.x[:27].reshape(3,9),S.x[27:].reshape(-1,3),res(S.x,True)
if __name__=='__main__':
    c,P,r=fit();np.save('front_cam.npy',c);print(np.round(c,2))
    for n,p,p0 in zip(N,P,P0):print(n,np.round(p,3),'vorher',p0)
    for k,q in zip(K,r):print(k,np.round(np.hypot(*q.T)*3,0))
