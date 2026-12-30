import numpy as np
c=np.load('front_cam.npy');CF,CS,CQ=c
def ray(c,uv):
    uv=np.atleast_2d(np.asarray(uv,float));p=c[:3];d=c[3:6]-p;d/=np.linalg.norm(d);r=np.cross(d,[0,0,1.]);r/=np.linalg.norm(r);u=np.cross(r,d);ro=c[7];r,u=r*np.cos(ro)+u*np.sin(ro),u*np.cos(ro)-r*np.sin(ro)
    f=c[6]*1000;w=d+((uv[:,:1]-603)/f)*r-((uv[:,1:]-c[8]*100)/f)*u;return p,w/np.linalg.norm(w,axis=1,keepdims=True)
def dens(p,n=200):
    p=np.asarray(p,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];s=np.linspace(0,t[-1],n);return np.c_[np.interp(s,t,p[:,0]),np.interp(s,t,p[:,1])]
def tri(f,s,mono=True):
    pf,df=ray(CF,f);ps,ds=ray(CS,dens(s));o=[]
    for d in df:
        n=np.cross(d,ds);n/=np.linalg.norm(n,axis=1,keepdims=True);g=abs(n@(ps-pf));k=np.argmin(g);e=ds[k];A=np.c_[d,-e];t=np.linalg.lstsq(A,ps-pf,rcond=None)[0];P=(pf+t[0]*d+ps+t[1]*e)/2;o.append((*P.round(3),round(g[k],3)))
    return o
def plane(c,uv,y=0):p,d=ray(c,uv);return (p+d*((y-p[1])/d[:,1])[:,None]).round(3)
K={'kante':([(612,1358),(700,1352),(780,1336),(860,1317),(930,1290),(1000,1258),(1040,1222)],[(135,1130),(200,1120),(250,1113),(300,1107),(350,1100),(400,1091),(445,1086),(465,1078)]),
'klinge':([(1055,1200),(1050,1260),(1040,1300),(1025,1335),(1008,1360)],[(478,1072),(470,1092),(450,1125),(420,1160),(390,1195),(360,1222),(330,1238)]),
'lippe':([(612,1430),(655,1431),(710,1427),(770,1420),(830,1411),(890,1401),(950,1385),(1005,1362)],[(148,1183),(170,1195),(200,1207),(250,1222),(290,1238),(330,1238)]),
'lampo':([(890,1278),(930,1250),(960,1228),(1000,1205),(1045,1190)],[(228,1094),(280,1070),(340,1050),(400,1041),(430,1042),(455,1053)]),
'lampu':([(890,1278),(925,1272),(960,1258),(1000,1240),(1040,1215)],[(228,1094),(270,1094),(320,1092),(380,1086),(430,1078),(450,1065)]),
'splitter':([(612,1498),(780,1485),(840,1477),(900,1479),(960,1463),(1000,1457),(1050,1435),(1064,1408)],[(125,1250),(140,1268),(190,1290),(190,1305),(250,1325),(300,1338),(400,1348),(600,1358)])}
if __name__=='__main__':
    for n,(f,s) in K.items():print(n,*tri(f,s),sep='\n   ')
    print('haube mitte',plane(CS,[(133,1118),(150,1095),(200,1055),(250,1030),(300,1005),(400,968),(500,935),(600,910),(660,900)]).tolist());print('nase unten y=0',plane(CS,[(142,1130),(148,1183),(125,1250),(190,1295)]).tolist(),'f:',)
    print('kotfluegel y=.8',plane(CS,[(400,1035),(500,990),(600,955),(700,920),(800,905),(900,903)],-.80).tolist())
