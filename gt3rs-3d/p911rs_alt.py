# Eigener Porsche 911 GT3 RS (992): x nach hinten, y zur Seite, z hoch (Meter)
import sys,os,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sp'))
from geo import *
XF,XR,RF,RR=1.00,3.45,.345,.364
Y0=[0,.24,.44,.56,.65,.74,.83,.888,.905,.905,.90]
def R(x,y,z):
    x=np.broadcast_to(x,11) if np.ndim(x)==0 else x;return list(zip(x,y,z))
def side(x,yz,s7,s8,s9,s10):return R(x,[a for a,_ in yz]+[s7[0],s8,s9,s10],[b for _,b in yz]+[s7[1],.50,.31,.15])
NET=[
R([.07,.08,.11,.15,.19,.25,.33,.43,.52,.60,.655],[0,.24,.44,.56,.64,.73,.815,.875,.905,.915,.918],[.155]*11),
R([.025,.035,.075,.12,.165,.225,.31,.42,.53,.62,.69],[0,.24,.44,.56,.65,.74,.825,.885,.915,.922,.92],[.26]*6+[.255,.24,.215,.185,.155]),
R([.003,.015,.055,.105,.155,.22,.31,.43,.56,.65,.72],[0,.24,.44,.565,.66,.75,.835,.895,.923,.926,.92],[.38]*6+[.37,.335,.28,.215,.155]),
R([.010,.024,.066,.125,.19,.28,.37,.48,.60,.69,.76],[0,.24,.44,.565,.665,.755,.84,.898,.924,.927,.92],[.47,.47,.47,.475,.485,.485,.465,.41,.34,.245,.155]),
R([.055,.07,.115,.185,.275,.385,.47,.58,.67,.75,.81],[0,.24,.44,.56,.66,.75,.84,.898,.924,.927,.92],[.545,.545,.547,.555,.572,.585,.555,.48,.385,.27,.155]),
R([.14,.155,.205,.285,.38,.49,.57,.68,.76,.82,.86],[0,.24,.44,.555,.65,.745,.84,.90,.926,.928,.92],[.605,.605,.602,.615,.655,.678,.64,.54,.425,.29,.155]),
R([.29,.305,.345,.41,.50,.60,.68,.78,.85,.89,.92],[0,.24,.43,.54,.635,.735,.84,.905,.93,.93,.92],[.668,.667,.657,.660,.725,.758,.712,.59,.455,.30,.155]),
R([.50,.51,.54,.59,.65,.73,.80,.88,.93,.96,.98],[0,.24,.43,.535,.63,.73,.84,.907,.933,.93,.92],[.738,.737,.722,.710,.782,.818,.763,.625,.475,.31,.155]),
R([.77,.775,.79,.82,.855,.90,.945,.99,1.02,1.04,1.05],[0,.24,.43,.54,.635,.735,.84,.908,.933,.93,.92],[.81,.808,.795,.770,.812,.842,.792,.65,.485,.31,.155]),
R([1.02,1.025,1.04,1.07,1.10,1.13,1.15,1.17,1.18,1.18,1.18],[0,.24,.44,.56,.65,.74,.84,.903,.926,.925,.915],[.872,.870,.858,.830,.842,.858,.808,.665,.49,.31,.155]),
R([1.22,1.23,1.27,1.33,1.39,1.42,1.42,1.42,1.42,1.42,1.42],[0,.25,.45,.58,.68,.765,.84,.888,.905,.905,.90],[.915,.913,.902,.880,.868,.866,.822,.68,.50,.31,.15]),
R([1.30,1.31,1.35,1.42,1.50,1.54,1.54,1.54,1.54,1.54,1.54],[0,.25,.45,.58,.675,.76,.835,.882,.898,.90,.895],[.945,.942,.932,.912,.893,.876,.828,.68,.50,.31,.15]),
R([1.50,1.51,1.55,1.62,1.69,1.72,1.72,1.72,1.72,1.72,1.72],[0,.25,.44,.555,.65,.75,.828,.876,.892,.898,.89],[1.055,1.05,1.035,1.005,.955,.884,.832,.68,.50,.31,.145]),
R([1.75,1.755,1.78,1.83,1.89,1.92,1.92,1.92,1.92,1.92,1.92],[0,.24,.43,.54,.64,.745,.825,.873,.89,.897,.89],[1.175,1.17,1.15,1.11,1.01,.890,.836,.68,.50,.31,.145]),
side([2.0,2.0,2.01,2.03,2.05,2.06]+[2.06]*5,[(0,1.272),(.23,1.267),(.42,1.245),(.54,1.19),(.645,1.05),(.74,.896),(.822,.84)],(.872,.68),.889,.896,.89),
side(2.30,[(0,1.312),(.23,1.307),(.42,1.283),(.54,1.222),(.645,1.065),(.738,.900),(.822,.845)],(.874,.68),.890,.896,.89),
side(2.65,[(0,1.297),(.23,1.292),(.415,1.268),(.53,1.208),(.638,1.055),(.732,.907),(.83,.855)],(.885,.69),.900,.902,.89),
side(2.98,[(0,1.235),(.23,1.229),(.405,1.203),(.52,1.145),(.628,1.02),(.722,.925),(.835,.880)],(.912,.715),.927,.92,.895),
side(3.30,[(0,1.142),(.23,1.137),(.395,1.112),(.505,1.062),(.61,.975),(.712,.930),(.835,.897)],(.938,.735),.954,.94,.90),
side(3.60,[(0,1.040),(.23,1.035),(.39,1.013),(.495,.978),(.595,.932),(.70,.915),(.83,.888)],(.942,.73),.959,.945,.90),
side(3.88,[(0,.95),(.24,.947),(.40,.935),(.51,.92),(.605,.914),(.71,.91),(.825,.877)],(.928,.725),.948,.935,.89),
R([4.12,4.12,4.115,4.11,4.10,4.09,4.07,4.05,4.04,4.03,4.0],[0,.25,.42,.54,.64,.735,.82,.90,.925,.92,.88],[.875,.875,.872,.868,.86,.845,.805,.69,.52,.34,.17]),
R([4.30,4.295,4.275,4.25,4.22,4.18,4.15,4.13,4.12,4.11,4.09],[0,.25,.42,.54,.64,.735,.81,.872,.905,.905,.87],[.835,.835,.833,.828,.818,.80,.765,.67,.52,.35,.19]),
R([4.385,4.38,4.355,4.325,4.29,4.25,4.22,4.20,4.19,4.18,4.15],[0,.25,.43,.55,.645,.735,.80,.855,.887,.89,.86],[.785,.785,.783,.778,.768,.752,.72,.64,.51,.36,.20]),
R([4.405,4.40,4.375,4.345,4.31,4.275,4.25,4.24,4.235,4.22,4.19],[0,.25,.43,.55,.645,.73,.795,.845,.872,.875,.85],[.735,.735,.734,.731,.725,.712,.685,.615,.50,.365,.21]),
R([4.435,4.43,4.405,4.375,4.34,4.31,4.285,4.275,4.27,4.26,4.22],[0,.25,.43,.55,.645,.73,.79,.838,.862,.865,.84],[.66,.66,.66,.658,.655,.648,.63,.58,.49,.37,.215]),
R([4.50,4.495,4.47,4.44,4.405,4.37,4.345,4.32,4.30,4.285,4.25],[0,.25,.435,.555,.65,.735,.79,.832,.855,.857,.83],[.55,.55,.55,.55,.55,.548,.54,.52,.46,.36,.215]),
R([4.535,4.53,4.505,4.475,4.44,4.405,4.375,4.345,4.32,4.30,4.26],[0,.25,.435,.555,.65,.735,.79,.832,.855,.857,.83],[.44]*7+[.43,.40,.34,.215]),
R([4.52,4.515,4.49,4.46,4.43,4.39,4.365,4.34,4.315,4.295,4.255],[0,.25,.435,.555,.65,.735,.79,.832,.855,.857,.83],[.33]*7+[.325,.31,.285,.21]),
R([4.46,4.455,4.43,4.40,4.37,4.34,4.32,4.30,4.285,4.275,4.25],[0,.25,.435,.555,.65,.735,.79,.832,.85,.852,.83],[.235]*7+[.23,.225,.22,.205])]
_n=np.array(NET,float)
for i_ in range(len(_n)):
    xm=_n[i_,8,0];k_=np.interp(xm,[.3,.8,1.2,1.5,2.7,3.2,3.6,4.1,4.4],[.972,.976,.980,1.,1.,.984,.980,.984,1.]);w_=np.clip((_n[i_,:,1]-.70)/.15,0,1);_n[i_,:,1]*=1+(k_-1)*w_
    if 1.7<_n[i_,0,0]<3.2:_n[i_,2,1]+=.02;_n[i_,3,1]+=.008
_n[:,1,0]=_n[:,0,0];_n[:,1,2]=_n[:,0,2]
NET=_n
P={}
def add(n,V,F,mat,A=None,mir=True):P[n]=(np.asarray(V,float),np.asarray(F,int),mat,A or {},mir)
def rot(d):                     # Ebene senkrecht zu d: (u nach aussen, v nach oben)
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross([0,0,1.],d);u/=np.linalg.norm(u);u=u if u[1]>0 else -u;v=np.cross(d,u);v=v if v[2]>0 else -v;return d,u,v
LC=np.array([.486,.692,.690]);LD=rot([-.66,.20,.72])
EA,EB=.122,.172
def lampuv(V):
    q=V-LC;return q@LD[1],q@LD[2]
def build(q=1.):
    P.clear();V,F=grid(even(NET,int(1300*q),int(620*q)));N=normals(V,F)
    if N[np.argmax(V[:,2]),2]<0:F=F[:,::-1];N=-N
    x,y,z=V.T
    # Flaechen: Sicken auf der Haube, Schweller-Einzug, Kante unter der Tuer
    hoodz=(N[:,2]>.5)*smooth(.30,.55,x)*smooth(1.25,1.02,x)
    yc=np.interp(x,[.3,1.2],[.20,.27]);dz=hoodz*(-.007*np.exp(-((y-yc)/.022)**2)+.006*np.exp(-((y-yc-.055)/.04)**2))
    sd=smooth(.4,.8,N[:,1])*smooth(1.42,1.7,x)*smooth(3.0,2.7,x);dy=sd*(.010*np.exp(-((z-.27)/.05)**2)-.012*np.exp(-((z-.42)/.09)**2)+.004*np.exp(-((z-.80)/.03)**2))
    V=V.copy();V[:,2]+=dz;V[:,1]+=dy;q_=V-LC;e_=np.hypot(q_@LD[1]/EA,q_@LD[2]/EB);m_=(V[:,0]<1.05)&(V[:,1]>.40)&(V[:,2]>.42);w_=smooth(1.55,1.02,e_)*m_;ziel=.012-.030*np.minimum(e_,1.6)**2
    V+=((ziel-q_@LD[0])*w_)[:,None]*LD[0];N=normals(V,F);x,y,z=V.T;far=np.full(len(x),9.);A={'nn':N}
    front,rear=x<.62,x>4.0
    lu,lv=lampuv(V);A['lamp']=np.where((x<1.)&(y>.45)&(z>.45),(np.hypot(lu/EA,lv/EB)-1)*.14,far)
    fr=lambda p,k=6:np.where((x<.62)&(N[:,0]<.1),poly(cr(p,k,True),y,z),far)
    ma=[(-.5,.462),(.36,.462),(.55,.468),(.615,.455),(.600,.36),(.560,.225),(.50,.198),(-.5,.198)]
    A['nr']=poly([(-.5,.412),(.33,.418),(.385,.405),(.378,.30),(.335,.232),(-.5,.232)],y,z)
    A['slit']=np.where((x<.70)&(N[:,0]<.1),poly([(.315,.499),(.535,.513),(.560,.503),(.545,.482),(.33,.476)],y,z),far)
    A['nase']=np.where((N[:,2]>.5)&(x<1.2),poly(cr([(.665,.165),(.660,.25),(.675,.355),(.735,.415),(.850,.425),(.945,.405),(.955,.30),(.900,.205),(.780,.155)],8,True),x,y),far)
    A['louv']=np.where((y>.6)&(z>.6)&(x<1.35),np.maximum(poly([(.93,.765),(.93,.90),(1.25,.90),(1.24,.78)],x,y),.752-z),far)
    A['kast']=np.where((y>.6)&(x>1.2)&(x<1.8),poly([(1.25,.10),(1.25,.60),(1.35,.632),(1.505,.640),(1.505,.10)],x,z),far)
    A['vorn']=np.where((y>.55)&(x<.80),poly([(.455,.10),(.50,.30),(.535,.40),(.575,.470),(.72,.525),(.72,.10)],x,z),far)
    A['unten']=np.where((x>3.7)&(y>-.1),np.where(x>4.0,poly([(-.5,.10),(1.2,.10),(1.2,.545),(.80,.515),(.55,.498),(-.5,.492)],y,z),np.maximum(z-.53,3.79-x)),far)
    A['mitte']=np.where((x<.70)&(N[:,0]<.1),poly(ma,y,z),far)
    s=np.where((N[:,2]>.2)&(x<1.42),line([(.066,0),(.068,.15),(.078,.31),(.088,.36),(.106,.380),(.135,.391),(.60,.488),(1.20,.622),(1.34,.655)],x,y),far)
    s=np.minimum(s,np.where((y>.55)&(z<.88),line(cr([(1.64,.90),(1.58,.80),(1.54,.72),(1.53,.50),(1.545,.30),(1.57,.232),(1.75,.225),(2.22,.237),(2.49,.268),(2.63,.34),(2.725,.466),(2.795,.60),(2.82,.72),(2.80,.90)],14),x,z),far))
    s=np.minimum(s,np.where((y>.5)&(x>3.8)&(N[:,2]<.75),line([(3.70,.748),(3.90,.765)],x,z),far))      # Heckstossfaenger
    s=np.minimum(s,np.where((y>.55)&(x>.30)&(x<.80)&(z<.70),line([(.42,.555),(.60,.572),(.74,.60)],x,z),far))
    s=np.minimum(s,np.where((N[:,2]>.3)&(x>3.55),line(cr([(3.62,.60),(3.95,.575),(4.20,.555),(4.31,.50)],10),x,y),far))      # Heckdeckel
    A['seam']=s
    top=N[:,2]>.02
    ws=[(1.245,-.5),(1.245,.0),(1.265,.25),(1.33,.45),(1.435,.60),(1.56,.665),(1.72,.622),(1.89,.550),(1.995,.47),(2.03,.25),(2.04,0),(2.04,-.5)]
    A['ws']=np.where(top,poly(ws,x,y),far)
    A['heck']=np.where(top,poly([(2.84,-.5),(2.84,.30),(2.87,.42),(2.95,.480),(3.35,.475),(3.68,.450),(3.74,.40),(3.755,0),(3.755,-.5)],x,y),far)
    win=cr([(1.655,.905),(1.86,1.03),(2.06,1.130),(2.22,1.178),(2.46,1.194),(2.70,1.178),(2.90,1.140),(3.10,1.082),(3.27,1.020),(3.40,.965),(3.395,.948),(3.20,.940),(2.80,.922),(2.30,.908),(1.80,.898)],8,True)
    A['win']=np.where((y>.42)&(N[:,1]>.22),poly(win,x,z),far)
    A['dach']=np.minimum(np.where(top&(x<1.24),poly([(.100,-.5),(.100,.10),(.125,.345),(.40,.40),(.615,.44),(.625,.10),(.80,.10),(1.22,.10),(1.22,-.5)],x,y),far),np.where(top&(z>1.0),poly([(2.05,-.5),(2.045,.25),(2.02,.44),(2.14,.475),(2.6,.468),(2.83,.44),(2.83,-.5)],x,y),far))
    A['lamella']=far
    A['blinker']=np.where((y>.6)&(x<.9),poly([(.735,.592),(.60,.555),(.60,.572),(.70,.605)],x,z),far)
    A['kiemen']=np.where((y>.6)&(x>2.7)&(x<3.4),poly(cr([(3.165,.800),(3.10,.815),(3.025,.785),(2.975,.70),(2.935,.60),(2.915,.505),(2.95,.492),(3.01,.515),(3.075,.60),(3.13,.70)],8,True),x,z),far)
    zc=np.interp(x,[3.88,4.0,4.2,4.4],[.768,.760,.742,.742]);hh=np.interp(x,[3.86,3.88,3.98,4.10],[-.02,0.,.018,.026]);un=.018*smooth(.40,.46,y)*smooth(4.0,4.10,x)
    A['rueck']=np.where((x>3.8)&(z>.6)&(z<.85),np.maximum(np.maximum(z-zc-hh*.8,zc-hh-un-z),3.88-x),far)
    A['griff']=np.where(y>.7,poly(cr([(2.51,.690),(2.60,.705),(2.70,.707),(2.725,.692),(2.69,.677),(2.59,.670)],8,True),x,z),far)
    A['fang']=np.where((x>4.1)&(y>.45),poly([(.815,.435),(.60,.412),(.655,.385),(.695,.295),(.78,.278),(.82,.31)],y,z),far)
    A['diff']=np.where((x>4.1)&(N[:,0]>0),poly([(-.5,.10),(.60,.10),(.565,.235),(.51,.268),(-.5,.272)],y,z),far)
    ar=np.minimum(np.where(y>.5,np.hypot(x-XF,z-RF)-.357,9),np.where(y>.5,np.hypot(x-XR,z-RR)-.376,9));A['arch']=ar
    nf=lambda A:A['nn']/np.linalg.norm(A['nn'],axis=1,keepdims=True)
    # Kotfluegelkante leicht ausgestellt
    V=V+N*(.010*np.exp(-(ar/.030)**2)*(y>.6))[:,None]
    V,F,A,E=clip(V,F,A,ar);nn=nf(A);E=E[abs(A['arch'][E[:,0]])<.004]
    add('archlip',*wall(V,E,-nn*.018),'paint');W,G=wall(V,E,np.array([0,-.34,0]));k=len(W)//2;W[:k,1]-=.014;add('archin',W,G,'dark')
    G0=V[(V[:,0]<.75)&(V[:,2]<.62)][::3].copy();HR=V[(V[:,0]>4.1)&(V[:,2]<.6)].copy();P['_dbg']=(V.copy(),nf(A),{k:A[k].copy() for k in A if k!='nn'})
    for nm,dep,mat,lip in(('lamp',.085,'dark',.010),('slit',.014,'gloss',.004),('nase',.060,'grille',.010),('louv',.030,'dark',.006),('kast',.16,'dark',.012),('vorn',.010,'trim',.004),('mitte',.030,'trim',.010),('kiemen',.20,'grille',.016),('ws',.006,'glass',.006),('heck',.006,'glass',.006),('win',.007,'glass',.007),('blinker',.005,'gloss',.002),('rueck',.014,'gloss',.004),('griff',.012,'paint',.0),('diff',.07,'dark',.01),('unten',.010,'trim',.004)):
        sdv=A[nm];IV,IF,IA,_=clip(V,F,A,-sdv+.003);n0=nf(IA);d=np.clip(-IA[nm],0,None)
        if mat=='glass':
            rd=-IA[nm]/(1 if nm=='win' else 2.2);rd=np.minimum(rd,abs(IV[:,0]-2.77)+.002) if nm=='win' else rd;add(nm+'glas',IV-n0*(dep*.6),IF,'pglas',{'rand':rd})
        else:
            dn=n0 if nm not in('kiemen','nase') else n0+np.array([-.4,0,0]) if nm=='nase' else n0*.75+np.array([-.25,-.25,0]);add(nm+'in',IV-dn*(dep*smooth(-.002,.02 if nm!='griff' else .012,d)+(.085*smooth(.012,-.012,IA['nr']) if nm=='mitte' else 0))[:,None]-n0*.001,IF,mat)
            if nm=='mitte':
                W0=IV-n0*(dep*smooth(-.002,.02,d)+.085*smooth(.012,-.012,IA['nr']))[:,None]-n0*.001;P.pop('mittein');a_=clip(W0,IF,IA,IA['nr']);b_=clip(W0,IF,IA,-IA['nr']);add('mittein',a_[0],a_[1],'trim');add('grill',b_[0],b_[1],'grille')
        if nm=='lamp':add('lampglas',IV+n0*.001,IF,'plinse')
        V,F,A,E=clip(V,F,A,sdv);nn=nf(A)
        if lip:add(nm+'lip',*wall(V,E,-nn*lip),'trim')
    V=V-nn*(.0030*np.exp(-(A['seam']/.0050)**2))[:,None]
    add('karosse',V,F,'paintp',{'seam':np.minimum(A['seam'],abs(A['dach'])+.0008),'dach':A['dach']});add('haut',V-nn*.014,F[:,::-1],'dark')
    S0,SF=P['karosse'][0],None
    def at(yv,zv,sel):       # Punkt auf der Karosserie
        m=S0[sel(S0)];return np.array([m[np.argmin((m[:,1]-a)**2+(m[:,2]-b)**2)] for a,b in zip(yv,zv)])
    def box(n,c,s,mat,mir=True,p=5.,tilt=0,yaw=0):
        a,b=np.meshgrid(np.linspace(0,np.pi,28),np.linspace(0,2*np.pi,57),indexing='ij');f=lambda t:np.sign(t)*abs(t)**(2/p)
        g=np.stack([f(np.sin(a)*np.cos(b))*s[0],f(np.sin(a)*np.sin(b))*s[1],f(np.cos(a))*s[2]],-1);k=np.array([[np.cos(tilt),0,np.sin(tilt)],[0,1,0],[-np.sin(tilt),0,np.cos(tilt)]]);w=np.array([[np.cos(yaw),-np.sin(yaw),0],[np.sin(yaw),np.cos(yaw),0],[0,0,1]])
        add(n,*grid(g@k.T@w.T+np.array(c)),mat,None,mir)
    # Scheinwerfer: Ring, Linse, vier Lichtpunkte
    a=np.linspace(0,2*np.pi,90);d,u,v=LD
    L=LC-d*.0
    lm=S0[(abs(np.hypot(*[c/k for c,k in zip(lampuv(S0),(EA,EB))])-1)<.03)&(S0[:,0]<1.)&(S0[:,1]>.45)&(S0[:,2]>.45)];off=((lm-LC)@d);cu,cv_=lampuv(lm);X=np.c_[cu,cv_,cu*cu,cv_*cv_,cu*cv_,np.ones(len(cu))];co=np.linalg.lstsq(X,off,rcond=None)[0]
    dep=lambda a,b:np.stack([a,b,a*a,b*b,a*b,np.ones_like(a)],-1)@co
    def lp(a,b,t):a,b=np.asarray(a,float),np.asarray(b,float);return LC+u*a[...,None]+v*b[...,None]+d*(dep(a,b)-t)[...,None]
    def disc(n,ca,cb,r,t,mat,dome=0,ry=None,m=40):
        rr=np.linspace(0,1,14)[:,None];an=np.linspace(0,2*np.pi,m+1)[None];pa,pb=ca+rr*r*np.cos(an),cb+rr*(ry or r)*np.sin(an);add(n,*grid(lp(pa,pb,t)+d*(dome*np.sqrt(1-rr**2*.999))[...,None]),mat)
    def ring(n,r1,r2,t1,t2,mat,ca=0,cb=0,e=EB/EA):
        an=np.linspace(0,2*np.pi,121);add(n,*grid(np.stack([lp(ca+r*np.cos(an),cb+r*e*np.sin(an),t) for r,t in((r1,t1),((r1+r2)/2,min(t1,t2)-.002),(r2,t2))],0)),mat)
    ring('lring',.114,.107,.004,.012,'chrome');ring('lring2',.100,.060,.016,.055,'gloss')
    disc('lgrund',0,0,.078,.060,'gloss',0,.12)
    for i,(ca,cb) in enumerate(((-.047,.058),(.047,.058),(-.047,-.050),(.047,-.050))):
        disc(f'lpunkt{i}',ca,cb,.0165,.018,'red',.004,.0145);ring(f'lfass{i}',.023,.0175,.016,.024,'chrome',ca,cb,.88)
    disc('lproj',0,-.002,.034,.040,'gloss',.020);ring('lprojr',.040,.034,.028,.040,'chrome',0,-.002,1.)
    # Tagfahrlicht-Leisten im Stossfaenger, Lamellen
    mask=P['mittein'][0]
    def vor(yv,zv,t):       # Front-x der unvertieften Flaeche
        g=G0;return np.array([g[np.argmin((g[:,1]-a)**2+(g[:,2]-b)**2),0] for a,b in zip(yv,zv)])+t
    sm=lambda a:np.convolve(np.pad(a,4,'edge'),np.ones(9)/9,'valid')
    yv=np.linspace(.335,.535,30);zv=np.interp(yv,[.33,.54],[.488,.498]);add('tfl0',*tube(np.c_[sm(vor(yv,zv,.006)),yv,zv],(.005,.0050),8),'red')
    for i in range(9):
        zz=.247+.0195*i;yv=np.linspace(0,.362,18);add(f'mlam{i}',*tube(np.c_[sm(vor(yv,yv*0+zz,.085)),yv,yv*0+zz],(.012,.0018),6),'trim')
    for i,yy in enumerate((0.,.13,.255)):
        zv=np.linspace(.236,.412,14);add(f'msteg{i}',*tube(np.c_[sm(vor(zv*0+yy,zv,.080)),zv*0+yy,zv],(.010,.0022),6),'trim')
    # Haubenauslaesse: Lippe vorn, Leitbleche innen
    ob=lambda a,b,h:np.c_[a,b,[S0h[np.argmin((S0h[:,0]-p_)**2+(S0h[:,1]-q_)**2),2]+h for p_,q_ in zip(a,b)]]
    S0h=np.concatenate([S0[(S0[:,0]<1.4)&(S0[:,2]>.55)],P['nasein'][0]+0*1.]);S0h=S0[(S0[:,0]<1.4)&(S0[:,2]>.55)]
    c=cr([(.935,.215),(.800,.140),(.672,.142),(.640,.215),(.655,.345),(.715,.425)],12);l_=ob(c[:,0],c[:,1],.0);tn=np.gradient(c,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];nn_=np.c_[-tn[:,1],tn[:,0]];nn_*=np.sign(((c-[.80,.29])*nn_).sum(1))[:,None];uu=np.linspace(0,1,len(c));k_=(smooth(0,.35,uu)*smooth(1.,.93,uu))[:,None];n3=np.c_[nn_,0*uu]
    zz=lambda h:np.c_[0*uu,0*uu,h*k_[:,0]]
    add('naslippe',*grid(np.stack([l_+n3*.070*k_,l_+n3*.030*k_+zz(.011),l_+n3*.002+zz(.022),l_-n3*.010+zz(.021),l_-n3*.006+zz(.0),l_-n3*.0+[0,0,-.03]],0)),'gloss')
    for i,(p0,p1) in enumerate((((.745,.165),(.80,.262)),((.815,.170),(.865,.268)),((.885,.205),(.925,.285)))):
        t_=np.linspace(0,1,12);a_=p0[0]+(p1[0]-p0[0])*t_;b_=p0[1]+(p1[1]-p0[1])*t_;z_=np.interp(a_,[.5,.77,1.02],[.722,.795,.858])
        add(f'nasblech{i}',*grid(np.stack([np.c_[a_,b_+o_,z_+h_] for o_,h_ in((-.004,-.06),(-.004,-.004),(.004,-.004),(.004,-.06))],0)),'trim')
    # Kotfluegel-Lamellen
    LV=P['louvin'][0]
    for i,xx in enumerate((.965,1.03,1.095,1.16,1.225)):
        yv=np.linspace(.79,.885,16);q_=np.array([LV[np.argmin((LV[:,0]-xx)**2+(LV[:,1]-b_)**2)] for b_ in yv]);z_=np.interp(np.arange(16),np.arange(16),q_[:,2]);z_=np.convolve(np.pad(z_,3,'edge'),np.ones(7)/7,'valid')
        add(f'louv{i}',*grid(np.stack([np.c_[np.full(16,xx+dx_),yv,z_+dz_] for dx_,dz_ in((-.026,.022),(-.024,.026),(.022,.010),(.020,.006),(-.026,.022))],0)),'trim')
    # Luftmesser hinter dem Vorderrad und hinter dem Hinterrad
    def blatt(n,pts,y0,ya,th=.012,mat='trim'):
        c=np.array(pts,float);m_=c.mean(0);k=len(c);V_=[];
        for s_,t_ in((.0,0),(.965,0),(.985,0),(1.,.003),(1.,th),(.985,th),(.0,th)):
            r_=m_+(c-m_)*s_;V_.append(np.c_[r_[:,0],y0+ya*(r_[:,1]-.4)-t_,r_[:,1]])
        V_=[np.r_[v_,v_[:1]] for v_ in V_];vs=[];fs=[];c0=0
        for a_,b_ in((0,1),(1,2),(2,3),(3,4),(4,5),(5,6)):
            vv,ff=grid(np.stack([V_[a_],V_[b_]],0));vs.append(vv);fs.append(ff+c0);c0+=len(vv)
        add(n,np.concatenate(vs),np.concatenate(fs),mat)
    blatt('messer',cr([(1.375,.150),(1.350,.30),(1.385,.50),(1.425,.572),(1.505,.578),(1.520,.40),(1.530,.150)],8,True),.945,-.03)
    blatt('messerh',cr([(3.835,.60),(3.90,.70),(3.945,.690),(3.965,.50),(3.94,.30),(3.875,.27),(3.875,.42)],8,True),.955,.0)
    # Frontlippe und Unterboden
    r0=surf(NET,2,200)[0];ed=r0.copy();ed[:,0]-=.052*smooth(.95,.5,ed[:,1]);ed[:,1]*=1.022;a=np.c_[ed[:,:2],np.full(len(ed),.128)];ins=a+[.35,0,.0];ins[:,1]*=.92
    add('lippe',*grid(np.stack([ins+[0,0,.02],r0+[.01,0,.004],a+[.004,0,.006],a,a+[0,0,-.012],a+[.006,0,-.018],ins-[0,0,.014]],0)),'trim')
    fx=np.array([.35,.6,1.4,3.0,4.0,4.35]);add('boden',*grid(np.stack([np.c_[fx,0*fx,np.r_[[.125]*5,.19]],np.c_[fx,[.75,.60,.88,.88,.58,.60],np.r_[[.125]*5,.19]]],1)),'dark')
    c=cr([(1.36,.895,.150),(1.6,.915,.128),(2.2,.918,.122),(2.8,.920,.126),(3.06,.905,.150)],20);add('schweller',*grid(np.stack([c+[0,-.20,.02],c+[0,-.02,.014],c,c+[0,.0,-.010],c+[0,-.20,-.014]],0)),'gloss')
    # Heck: Lichtleiste, Schrift, Spoiler, Lamellen, Auspuff
    r=surf(NET,900,200);m=np.array([np.interp(.735-.024*smooth(.60,.80,yy),*(lambda k:(k[:,2][::-1],np.arange(len(k))[::-1]))(r[(r[:,j,0]>4.05),j])) for j,yy in enumerate(r[600,:,1])]) if False else None
    yv=np.linspace(0,.700,90);zz=.742-.004*smooth(.5,.70,yv);n24=np.array(NET[24]);bx=np.interp(yv,n24[:,1],n24[:,0])
    ba=S0[S0[:,0]>4.05];bx=np.array([ba[np.argmin((ba[:,1]-q_)**2+(ba[:,2]-w_)**2),0] for q_,w_ in zip(yv,zz)]);bx=np.convolve(np.pad(bx,5,'edge'),np.ones(11)/11,'valid')
    add('lichtleiste',*tube(np.c_[bx-.002,yv,zz+.006],(.0045,.0072),10),'red')
    P['_leiste']=None;P.pop('_leiste')
    # Entenbuerzel
    w=np.linspace(0,.56,50);k_=smooth(.56,.44,w);RS_=S0[(S0[:,0]>3.6)&(S0[:,2]>.7)]
    of=lambda xx:np.convolve(np.pad(np.array([RS_[np.argmin((RS_[:,0]-xx)**2+(RS_[:,1]-b_)**2),2] for b_ in w]),4,'edge'),np.ones(9)/9,'valid')
    pr=[(3.77,.0),(3.85,.020),(3.95,.058),(4.045,.098),(4.075,.104),(4.080,.096),(4.070,.060),(4.060,.0)]
    add('buerzel',*grid(np.stack([np.c_[np.full(50,x_)-.05*(w/.56)**2,w,of(x_)-.003+h_*k_] for x_,h_ in pr],0)),'paint')
    # grosser Fluegel mit Schwanenhals
    w=np.linspace(0,.925,40);prof=lambda c,t,m,n=26:(lambda u:np.r_[np.c_[u,.5*t*np.sqrt(np.clip(np.sin(np.pi*u**.6),0,1))-m*np.sin(np.pi*u)],np.c_[u,-.5*t*np.sqrt(np.clip(np.sin(np.pi*u**.6),0,1))-m*np.sin(np.pi*u)][::-1]]*[c,1.])((1-np.cos(np.linspace(0,np.pi,n)))/2)
    def blattw(n,x0,z0,c,t,m,al):
        p_=prof(c,t,m);p_=np.r_[p_,p_[:1]];X=x0+p_[:,0]*np.cos(al)-p_[:,1]*np.sin(al);Z=z0+p_[:,0]*np.sin(al)+p_[:,1]*np.cos(al);add(n,*grid(np.stack([np.c_[np.full(40,a_)+.035*(w/.925)**2,w,np.full(40,b_)-.018*(w/.925)**2] for a_,b_ in zip(X,Z)],0)),'trim')
    blattw('fluegel',4.09,1.292,.285,.030,.018,.10);blattw('klappe',4.355,1.335,.185,.020,.010,.42)
    ep=np.concatenate([np.array([(a_[0]+(b_[0]-a_[0])*t_,a_[1]+(b_[1]-a_[1])*t_) for t_ in np.linspace(.12,.88,7)]) for a_,b_ in (lambda q:zip(q,q[1:]+q[:1]))([(4.045,1.385),(4.10,1.408),(4.545,1.452),(4.570,1.435),(4.560,1.375),(4.13,1.158),(4.075,1.155),(4.050,1.19)])])
    blatt('endplatte',ep,.935,.0,.011,'trim')
    hals=cr([(3.875,.945),(3.915,1.10),(3.965,1.24),(4.035,1.345),(4.12,1.378),(4.22,1.368),(4.315,1.335)],10)
    def strebe(n,c,b0,b1,yy,th=.0085):
        c=np.asarray(c);t_=np.gradient(c,axis=0);t_/=np.linalg.norm(t_,axis=1)[:,None];q_=np.c_[-t_[:,1],t_[:,0]];b=np.linspace(b0,b1,len(c))[:,None];add(n,*grid(np.stack([np.c_[(c+q_*b*s_)[:,0],np.full(len(c),yy+o_),(c+q_*b*s_)[:,1]] for s_,o_ in((-1,-th*.4),(-.8,-th),(.8,-th),(1,-th*.4),(1,th*.4),(.8,th),(-.8,th),(-1,th*.4),(-1,-th*.4))],0)),'trim')
    strebe('hals',hals,.040,.030,.365,.011);strebe('hals2',cr([(4.00,.945),(4.035,1.08),(4.085,1.20),(4.17,1.290)],8),.026,.022,.365,.011)
    # Dachfinnen
    xv=np.linspace(2.42,3.02,30);RF_=S0[(S0[:,0]>2.2)&(S0[:,0]<3.3)&(S0[:,2]>1.0)];yv=np.linspace(.470,.455,30);zv=np.array([RF_[np.argmin((RF_[:,0]-a_)**2+(RF_[:,1]-b_)**2),2] for a_,b_ in zip(xv,yv)]);zv=np.convolve(np.pad(zv,3,'edge'),np.ones(7)/7,'valid');h_=.040*smooth(2.42,2.85,xv)*smooth(3.03,2.97,xv)
    add('dachfinne',*grid(np.stack([np.c_[xv,yv+o_,zv+q_] for o_,q_ in((-.006,-.01*np.ones(30)),(-.004,h_),(.004,h_),(.006,-.02*np.ones(30)))],0)),'gloss')
    an=np.linspace(0,2*np.pi,60);se=lambda c_:np.sign(c_)*abs(c_)**.75
    for n_,pp,mt in(('rohr',[(4.30,.050,.050),(4.500,.052,.052),(4.508,.050,.050),(4.500,.046,.046),(4.36,.043,.043)],'chrome'),('rohrin',[(4.40,.047,.047),(4.40,.0,.0)],'dark')):
        add(n_,*grid(np.stack([np.c_[np.full(60,x_),.064+a_*np.cos(an),.222+b_*np.sin(an)] for x_,a_,b_ in pp],0)),mt)
    for i,yy in enumerate((.155,.31,.465)):
        pr2=np.array([(4.10,.150),(4.42,.262),(4.50,.250),(4.485,.19),(4.44,.105),(4.10,.120)]);k=len(pr2);v2=[(a_,yy+o,b_) for o in(-.005,.005) for a_,b_ in pr2];f2=[(0,j,j+1) for j in range(1,k-1)]+[(k,k+j+1,k+j) for j in range(1,k-1)]+[t for j in range(k) for t in((j,k+j,(j+1)%k),((j+1)%k,k+j,k+(j+1)%k))];add(f'finne{i}',v2,f2,'trim')
    yv=np.linspace(0,.165,14);k3=S0[(S0[:,0]>4.0)&(S0[:,1]<.3)];zz=np.full(14,.832);bx=np.array([(lambda m:m[np.argmin(abs(m[:,2]-.832)),0])(k3[abs(k3[:,1]-a_)<.012]) for a_ in yv]);yv=np.linspace(.635,.795,26);zv=np.interp(yv,[.60,.80],[.398,.420]);bx=np.array([(lambda m:m[np.argmin((m[:,1]-a_)**2+(m[:,2]-b_)**2),0])(HR) for a_,b_ in zip(yv,zv)]);bx=np.convolve(np.pad(bx,3,'edge'),np.ones(7)/7,'valid');add('reflektor',*tube(np.c_[bx-.006,yv,zv],(.004,.0095),8),'rueckrot')
    if 1:
     yv=np.linspace(0,.165,14);zz=np.full(14,.832);bx=np.array([(lambda m:m[np.argmin(abs(m[:,2]-.832)),0])(k3[abs(k3[:,1]-a_)<.012]) for a_ in yv]);add('bremse3',*tube(np.c_[bx+.002,yv,zz],(.003,.0055),8),'redlow')
    # Spiegel
    box('spiegel',(1.72,.965,.955),(.072,.100,.060),'gloss',True,2.7,0,.10);box('spiegelglas',(1.784,.965,.955),(.010,.084,.047),'chrome',True,3.5,0,.10);add('spiegelfuss',*tube(cr([(1.76,.80,.845),(1.75,.86,.870),(1.735,.91,.915)],8),(.040,.016),12),'trim')
    # Innenraum
    X2=np.linspace(1.35,3.0,20);add('wanne',*grid(np.stack([np.c_[X2,0*X2,np.full(20,.26)],np.c_[X2,np.full(20,.70),np.full(20,.26)],np.c_[X2,np.full(20,.72),np.full(20,.86)]],0)),'dark')
    dx=np.linspace(0,.62,24);add('armatur',*grid(np.stack([np.c_[1.48+.45*dx**2,dx,np.full(24,.86)],np.c_[np.full(24,1.70),dx,np.full(24,.905)],np.c_[np.full(24,1.80),dx,np.full(24,.87)],np.c_[np.full(24,1.82),dx,np.full(24,.5)]],0)),'dark')
    box('sitz',(2.20,.36,.44),(.26,.21,.10),'trim');box('lehne',(2.46,.36,.74),(.075,.205,.32),'trim',True,3.5,.24);box('kopf',(2.54,.36,1.04),(.045,.11,.075),'trim',True,3.,.24);box('bank',(2.86,.33,.80),(.10,.22,.22),'dark',True,3.5,.4)
    a=np.linspace(0,2*np.pi,50);add('lenkrad',*tube(np.c_[1.93+.17*np.sin(a)*.42,.36+.18*np.cos(a),.90+.17*np.sin(a)*.9],.014,10),'trim',None,False)
    yy=np.linspace(.02,.52,22)
    for i,(o,sg) in enumerate(((0,1),)):
        wx=np.interp(yy,[0,.52],[1.262,1.375]);mm=P['wsglas'][0];wz=np.array([mm[np.argmin((mm[:,0]-a_)**2+(mm[:,1]-b_)**2),2] for a_,b_ in zip(wx,yy)]);add('wischer',*tube(np.c_[wx-.006,yy,np.convolve(np.pad(wz,2,'edge'),np.ones(5)/5,'valid')+.012],.006,8),'trim')
    # Raeder
    for nm,xc,rr,rim,wd,o in(('vr',XF,RF,.270,.255,.915),('hr',XR,RR,.288,.315,.945)):
        def rev(p,n=160):
            p=np.array(p,float);a=np.linspace(0,2*np.pi,n+1);return grid(np.stack([np.c_[xc+p[:,0]*np.cos(t),p[:,1],rr+p[:,0]*np.sin(t)] for t in a],0))
        i=o-wd
        add(nm+'reifen',*rev([(rim-.006,o-.022),(rim+.010,o-.006),(rim+.022,o-.001),(rim+.024,o+.0015),(rim+.028,o+.0015),(rim+.030,o),(rim+.040,o+.001),(rr-.034,o+.001),(rr-.032,o-.0015),(rr-.026,o-.003),(rr-.010,o-.014),(rr-.001,o-.036),(rr,o-.06),(rr,i+.06),(rr-.001,i+.036),(rr-.012,i+.012),(rim,i)]),'tyre')
        add(nm+'felge',*rev([(rim+.004,o-.010),(rim+.001,o-.003),(rim-.006,o-.002),(rim-.012,o-.007),(rim-.015,o-.020),(rim-.020,o-.040),(rim*.845,o-.047),(rim*.835,o-.050),(rim*.765,o-.050),(rim*.755,o-.054),(rim*.76,o-.10),(rim*.86,i+.05),(rim-.02,i)]),'poliert')
        add(nm+'scheibe',*rev([(0,o-.150),(.085,o-.150),(.090,o-.122),(.205,o-.122),(.205,o-.158),(0,o-.158)]),'chrome')
        a=np.linspace(2.4,3.7,24) if nm=='vr' else np.linspace(-.5,.7,24);add(nm+'sattel',*grid(np.stack([np.c_[xc+r_*np.cos(a),np.full(24,y_),rr+r_*np.sin(a)] for r_,y_ in((.130,o-.15),(.130,o-.095),(.216,o-.095),(.216,o-.15))],0)),'sattel')
        vs=[];fs=[];c0=0;tw=.10 if nm=='vr' else .03
        def klinge(ax,sg,r_,off,wv,hh):
            nonlocal c0
            rad=np.array([np.cos(ax),np.sin(ax)]);tg=np.array([-np.sin(ax),np.cos(ax)]);cs=[]
            for s_,dy_ in((-1,-.034),(-1,-.0075),(-.12,0),(.12,0),(1,-.0075),(1,-.034)):
                p_=rad*r_[:,None]+tg*(sg*off+s_*wv)[:,None];cs.append(np.c_[xc+p_[:,0],hh+dy_,rr+p_[:,1]])
            vv,ff=grid(np.stack(cs,1));vs.append(vv);fs.append(ff+c0);c0+=len(vv)
        R_=rim;tief=lambda q:o-.012-.066*(1-np.clip((q/R_-.17)/.72,0,1))**1.6
        for k in range(5):
            ax=2*np.pi*k/5+tw+np.pi/2
            for sg in(-1,1):
                q=np.linspace(.13,.955,52)*R_;u_=q/R_;f_=np.interp(u_,[.13,.24,.95],[.040,.075,.300])*R_;f_=np.convolve(np.pad(f_,4,'edge'),np.ones(9)/9,'valid')
                klinge(ax,sg,q,f_,np.interp(u_,[.13,.26,.40,.80,.955],[.060,.054,.036,.027,.040])*R_,tief(q))
        add(nm+'speichen',np.concatenate(vs),np.concatenate(fs),'poliert')
        add(nm+'stern',*rev([(.20*R_,o-.112),(.225*R_,o-.082),(.20*R_,o-.072),(.165*R_,o-.070),(.0,o-.070)],100),'poliert')
        add(nm+'nabe',*rev([(.160*R_,o-.075),(.158*R_,o-.040),(.145*R_,o-.034),(.085*R_,o-.034),(.080*R_,o-.037)],90),'gloss');add(nm+'kappe',*rev([(.080*R_,o-.037),(.074*R_,o-.031),(0,o-.030)],70),'poliert')
        vs=[];fs=[];c0=0
        for k in range(40):              # Schraubenkranz
            a0=2*np.pi*(k+.5)/40;b=np.linspace(0,2*np.pi,7);cx,cz=xc+.80*R_*np.cos(a0),rr+.80*R_*np.sin(a0)
            vv,ff=grid(np.stack([np.c_[cx+q_*np.cos(b),np.full(7,h_),cz+q_*np.sin(b)] for q_,h_ in((.0044,o-.052),(.0044,o-.0445),(.0025,o-.0445),(.0022,o-.047),(0,o-.047))],0));vs.append(vv);fs.append(ff+c0);c0+=len(vv)
        pass
    return P
if __name__=='__main__':
    import time;t=time.time();build(.4);print(len(P),sum(len(v[1]) for k,v in P.items() if k!='_dbg'),round(time.time()-t,1))
