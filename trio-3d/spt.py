import numpy as np
from geo import *
import os
BODY=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'netz.npy'))
CAN=np.array(CAN,float);CAN[:,1,0]=CAN[:,0,0]+.004;CAN[:,1,2]=CAN[:,0,2]
P={}                                        # Name -> (V,F,Material,Attribute,spiegeln)
def add(n,V,F,mat,A=None,mir=True):P[n]=(np.asarray(V,float),np.asarray(F,int),mat,A or {},mir)
MU,MV=1100,430
def build(q=1.):
    V,F=grid(even(BODY,int(MU*q),int(MV*q)));F=F[:,::-1] if normals(V,F)[len(V)//2,2]<0 else F
    N=normals(V,F)
    if N[np.argmax(V[:,2]),2]<0:F=F[:,::-1];N=-N
    x,y,z=V.T
    # Lufteinlass hinter der Tuer: weiche Mulde
    top=N[:,2]>.35
    # Flaechenspannung: Klinge unten an der Tuer
    side=smooth(.45,.75,N[:,1])*smooth(1.42,1.75,x)*smooth(3.35,3.0,x)
    fold=np.interp(x,[1.4,2.2,3.3],[.20,.30,.42]);V=V.copy();V[:,1]+=side*(.020*np.exp(-((z-fold)/.035)**2)-.018*np.exp(-((z-fold-.12)/.07)**2))
    # Haube: scharfe Kante vom Luftschlitz nach vorn, daneben faellt die Flaeche in einen Kanal ab
    ho=cr([(-.052,0),(-.047,.10),(-.018,.22),(.045,.325),(.14,.415),(.36,.530),(.62,.592),(.80,.592),(.98,.550),(1.10,.482)],20);i=np.argsort(ho[:,0]);OX,OY=ho[i,0],ho[i,1];k_=cr([(.04,.275),(.25,.325),(.50,.365),(.80,.410),(1.10,.460)],16);KX,KY=k_[:,0],k_[:,1]
    Oy=np.interp(x,OX,OY);Ky=np.interp(x,KX,KY);t=np.clip((y-Ky)/np.maximum(Oy-Ky,.01),0,1);kd=np.interp(x,[.04,.15,.35,.60,.80,1.00,1.10],[0,.012,.030,.052,.066,.058,.0])
    V[:,2]-=np.where((N[:,2]>.2)&(x>.02)&(x<1.12),kd*t*(1-smooth(0,.009,y-Oy)),0)
    N=normals(V,F);x,y,z=V.T
    A={}
    front=x<.75
    lamp=cr([(.50,.553),(.56,.572),(.648,.597),(.72,.613),(.821,.626),(.895,.622),(.912,.603),(.885,.580),(.80,.565),(.70,.561),(.60,.556)],8,True)
    A['lamp']=np.where(front,poly(lamp,y,z),9.)
    drl=np.r_[cr([(.895,.6375),(.940,.624),(.968,.588),(.964,.50),(.938,.412),(.895,.350),(.848,.316)],10)]
    A['drl']=np.where(front,line(drl,y,z)/(np.interp(z,[.32,.42,.52,.60],[1.3,1.5,1.8,1.7])*np.interp(y,[.885,.94],[.45,1.])*np.where(z<.40,1.,1.)),9.)
    tri=np.r_[cr([(-.05,.505),(0,.506),(.18,.508),(.33,.517),(.49,.530),(.644,.536),(.814,.542),(.925,.556)],8),cr([(.948,.560),(.954,.545),(.948,.48),(.921,.408),(.880,.352),(.838,.322)],8),[(.70,.30),(.60,.10),(-.05,.10)]]
    A['tri']=np.where(front,poly(tri,y,z),9.)
    hood=ho[ho[:,0]<.66]+[0,.003]
    s=np.where(top&(x<1.3),line(hood,x,y),9.)
    door=cr([(1.47,.80),(1.42,.62),(1.45,.42),(1.54,.27),(1.75,.205),(2.4,.20),(2.70,.24),(2.86,.42),(2.90,.62),(2.80,.80)],14)
    s=np.minimum(s,np.where((N[:,1]>.12)&(y>.55),line(door,x,z),9.))
    deck=cr([(3.55,.62),(4.0,.47),(4.45,.40),(4.72,.30),(4.78,0)],14)
    s=np.minimum(s,np.where(top&(x>3.3),line(deck,x,y),9.))
    s=np.minimum(s,np.where((x>4.4)&(N[:,2]>.2),abs(y-.40-.0*x)+9*(x<4.79),9.))
    A['seam']=s
    xs=np.linspace(.655,1.085,30);vo=np.interp(xs,OX,OY);vk=np.interp(xs,KX,KY);vent=np.r_[np.c_[xs,vo+.001],np.c_[xs,vo-(vo-vk)*np.interp(xs,[.655,.72,.95,1.085],[.05,.62,.80,.90])][::-1]]
    A['vent']=np.where(top,poly(vent,x,y),9.)
    inl=cr([(2.72,.735),(2.86,.742),(3.02,.765),(3.10,.80),(3.08,.84),(2.98,.835),(2.84,.79)],8,True)
    A['intake']=np.where((y>.62)&(x>2.4)&(x<3.3),poly(inl,x,z),9.)
    bump=cr([(1.135,.60),(1.0,.70),(.93,.80)],10);A['handle']=np.where(x<.1,np.maximum(abs(y)-.052,abs(z-.580)-.0115),9.)
    top0=N[:,2]>.15;hz=(x[top0],y[top0],z[top0]);A['side']=np.where(y>.6,1.,0.)
    ar=np.minimum(np.where(y>.5,np.hypot(x-XF,(z-RF)*1.0)-.372,9),np.where(y>.5,np.hypot(x-XR,z-RR)-.398,9))
    cp=np.asarray(CAN);A['arch']=ar;A['nn']=N
    pl=[(1.16,0),(1.20,.24),(1.33,.47),(1.47,.60),(1.62,.655),(2.0,.665),(2.45,.63),(2.86,.54),(2.90,.0)]
    A['cab']=np.where(N[:,2]>.2,poly(pl,x,y),9.);ar=np.minimum(ar,A['cab'])
    V,F,A,E=clip(V,F,A,ar);nn=A['nn']/np.linalg.norm(A['nn'],axis=1,keepdims=True)
    # Radlauf: umgelegte Kante + dunkle Schale
    E=E[abs(A['arch'][E[:,0]])<.004]
    c=np.where(V[:,:1]<2.4,[[XF,0,RF]],[[XR,0,RR]]);rad=(V-c)*[1,0,1];rad/=np.linalg.norm(rad,axis=1,keepdims=True)+1e-9
    add('archlip',*wall(V,E,-nn*.016-rad*0),'paintplain');W,G=wall(V,E,np.array([0,-.34,0]))
    k=len(W)//2;W[:k]-=0;W[:k,1]-=.012;add('archin',W,G,'black')
    for nm,dep,mat in(('lamp',.060,'black'),('vent',.06,'black'),('intake',.16,'black')):
        # Schnitt mit kleiner Wandung, Boden = verkleinerte Innenflaeche
        sd=A[nm];IV,IF,IA,_=clip(V,F,A,-sd+.004);n0=IA['nn']/np.linalg.norm(IA['nn'],axis=1,keepdims=True)
        d=np.clip(-IA[nm],0,None);dn=n0 if nm!='intake' else n0*.35+np.array([-.55,.75,0])
        prof=dep*smooth(-.002,.022,d) if nm!='vent' else dep*smooth(0,.03,d)
        add(nm+'in',IV-dn*prof[:,None]-n0*.001,IF,nm+'mat',{k2:IA[k2] for k2 in(nm,'drl')})
        V,F,A,E=clip(V,F,A,sd);nn=A['nn']/np.linalg.norm(A['nn'],axis=1,keepdims=True)
        add(nm+'lip',*wall(V,E,-nn*.007),'black')
        if nm=='lamp':add('lampglass',IV+n0*.0,IF,'lens')
    # Nasenmulde: scharfe Kante oben, Lichtklinge aussen, Lippe unten
    sd=A['tri'];IV,IF,IA,_=clip(V,F,A,-sd);yy,zz=IV[:,1],IV[:,2];zo=np.interp(yy,[0,.33,.644,.95],[.506,.517,.536,.558]);zu=np.interp(yy,[0,.6,.84,.95],[.335,.326,.322,.47])
    w=np.clip((zz-zu)/(zo-zu+1e-6),0,1);dep=np.interp(yy,[0,.4,.7,.85,.95],[.034,.045,.075,.095,.07])*smooth(0,.035,-IA['tri'])*smooth(0,.75,w)
    IV=IV+dep[:,None]*np.c_[np.ones(len(yy)),-.45*smooth(.5,.9,yy),np.zeros(len(yy))]
    dl2=np.array([(.918,.548),(.862,.462),(.795,.392),(.812,.362),(.846,.318)]);IA['drl']=line(dl2,yy,zz)*1.45;IA['gl']=smooth(0,.03,-poly(np.r_[dl2,[(.895,.350),(.938,.412),(.960,.50)]],yy,zz));IA['seam'][:]=9
    add('mulde',IV,IF,'paint',{k:IA[k] for k in('drl','seam','handle','arch','gl')});V,F,A,E=clip(V,F,A,sd);nn=A['nn']/np.linalg.norm(A['nn'],axis=1,keepdims=True)
    # Mulden der Fugen als echte Rillen, Tagfahrlicht-Dreieck leicht vertieft
    dsp=-.0065*np.exp(-(A['seam']/.0050)**2)
    V=V+nn*dsp[:,None];add('body',V,F,'paint',{k:A[k] for k in('drl','seam','handle','arch')})
    add('skin',V-nn*.012,F[:,::-1],'black')
    # Kuppel
    CV,CF=grid(even(CAN,int(620*q),int(240*q)));CN=normals(CV,CF)
    if CN[np.argmax(CV[:,2]),2]<0:CF=CF[:,::-1];CN=-CN
    x,y,z=CV.T;AA={}
    ws=np.interp(y,[0,.25,.42,.55,.66,.72],[1.93,1.94,1.92,1.83,1.68,1.60])      # Oberkante Scheibe
    AA['ws']=np.where(x<2.3,x-ws+.03,9.)
    win=cr([(1.80,.77),(2.02,.99),(2.25,1.055),(2.60,1.045),(2.90,.985),(2.84,.80),(2.4,.775)],10,True)
    AA['win']=np.where(y>.3,poly(win,x,z),9.)
    qu=cr([(2.98,.955),(3.30,.885),(3.55,.835),(3.4,.80),(2.96,.805)],8,True);AA['quarter']=np.where(y>.2,poly(qu,x,z),9.)
    AA['cs']=np.minimum.reduce([abs(x-2.93-(y-.4)*.1),np.where((x>3.1),abs(y-.215),9.),np.where(x<3.0,abs(y-.40+.05*(x-2)),9.) if False else np.full(len(x),9.)])
    AA['spine']=np.full(len(x),9.)
    from scipy.interpolate import LinearNDInterpolator
    k=slice(None,None,5);bz=LinearNDInterpolator(np.c_[hz[0][k],hz[1][k]],hz[2][k])(x,y);AA['base']=np.where(np.isfinite(bz)&(z>.6),(z-bz)/np.sqrt(np.clip(1-CN[:,2]**2,.02,1)),9.)/np.interp(x,[1.3,2.9,3.8,4.2],[1.3,1.3,3.2,4.6])
    AA['mesh']=np.where(y<.4,poly([(3.72,.040),(3.99,.030),(4.02,.045),(3.98,.090),(3.80,.150),(3.73,.140)],x,y),9.)
    cx=np.linspace(2.98,4.16,60);j=y<.004;o_=np.argsort(x[j]);cz=np.interp(cx,x[j][o_],z[j][o_]);add('finne',*tube(np.c_[cx,0*cx,cz+.004],(.0028,.010)),'rim',None,False)
    add('canopy',CV-CN*(.003*np.exp(-(AA['cs']/.0028)**2))[:,None],CF,'canopy',AA)
    def box(n,c,s,mat,mir=True,p=5.,tilt=0):
        a,b=np.meshgrid(np.linspace(0,np.pi,24),np.linspace(0,2*np.pi,49),indexing='ij');f=lambda t:np.sign(t)*abs(t)**(2/p)
        q=np.stack([f(np.sin(a)*np.cos(b))*s[0],f(np.sin(a)*np.sin(b))*s[1],f(np.cos(a))*s[2]],-1);k=np.array([[np.cos(tilt),0,np.sin(tilt)],[0,1,0],[-np.sin(tilt),0,np.cos(tilt)]])
        add(n,*grid(q@k.T+np.array(c)),mat,None,mir)
    add('tub',*grid(np.stack([np.c_[np.linspace(1.15,3.0,20),np.zeros(20),np.full(20,.24)],np.c_[np.linspace(1.15,3.0,20),np.full(20,.70),np.full(20,.24)],np.c_[np.linspace(1.15,3.0,20),np.full(20,.74),np.full(20,.72)]],0)),'cloth')
    add('bulk',*grid(np.stack([np.c_[np.full(9,2.93),np.linspace(0,.60,9),np.full(9,.24)],np.c_[np.full(9,2.95),np.linspace(0,.42,9),np.full(9,.98)]],0)),'cloth')
    dx=np.linspace(0,.66,24);add('dash',*grid(np.stack([np.c_[1.19+.55*dx**2*1.2,dx,np.full(24,.765)],np.c_[np.full(24,1.60),dx,np.full(24,.80)],np.c_[np.full(24,1.72),dx,np.full(24,.765)],np.c_[np.full(24,1.74),dx,np.full(24,.45)]],0)),'cloth')
    box('seatM',(2.22,0,.40),(.27,.20,.09),'leather',False);box('backM',(2.47,0,.66),(.075,.21,.31),'leather',False,3.5,.28);box('headM',(2.575,0,.955),(.045,.105,.075),'leather',False,3.,.28)
    box('seatS',(2.50,.38,.34),(.22,.16,.08),'leather');box('backS',(2.70,.35,.55),(.055,.155,.25),'leather',True,3.5,.22);box('headS',(2.76,.32,.80),(.035,.08,.055),'leather',True,3.,.22)
    a=np.linspace(0,2*np.pi,50);lw=np.c_[1.90+.17*np.sin(a)*.42,.18*np.cos(a),.80+.17*np.sin(a)*.9];add('wheel',*tube(lw,.013,10),'cloth',None,False);box('whub',(1.885,0,.80),(.03,.055,.05),'cloth',False)
    for i,(p0,p1) in enumerate((((1.215,.05,.812),(1.40,.50,.862)),)):
        yy=np.linspace(.02,.50,22);wx=np.interp(yy,[0,.5],[1.235,1.44]);m=CV[(CV[:,0]<1.9)];wz=np.array([m[np.argmin((m[:,0]-a)**2+(m[:,1]-b)**2),2] for a,b in zip(wx,yy)])
        add('wiper',*tube(np.c_[wx-.006,yy,np.convolve(np.pad(wz,2,'edge'),np.ones(5)/5,'valid')+.010],.006,8),'black',None,False)
    # Frontlippe, Maul, Splitter
    R=surf(BODY,2,260)[0]
    m=len(R);inn=R+np.c_[np.full(m,.17),-R[:,1]*.10,np.full(m,-.03)]
    add('mouthtop',*grid(np.stack([R,R+[.006,0,-.006],inn],0)),'black')
    add('mouthback',*grid(np.stack([inn,inn*[1,1,0]+[.03,0,.11]],0)),'grille')
    ed=cr([(-.075,0,.150),(-.060,.25,.150),(-.030,.50,.158),(-.008,.66,.166),(-.008,.77,.190),(.002,.835,.222),(.045,.892,.214),(.15,.955,.180),(.33,1.0,.158),(.62,1.012,.130)],24);zt=ed[:,2]
    a=np.c_[ed[:,:2],zt];ins=a*[1,.93,0]+np.c_[np.full(len(a),.42),np.zeros(len(a)),np.minimum(zt,.150)-.004];bot=a+[.006,0,-.016]
    add('splitter',*grid(np.stack([ins,a+[.012,0,.0015],a+[.002,0,-.002],a+[0,0,-.008],bot,ins-[0,0,.016]],0)),'carbon')
    pa=cr([(.42,.84,.150),(.26,.80,.155),(.14,.77,.165),(.03,.80,.195)],10);pb=cr([(.42,.93,.155),(.26,.905,.176),(.12,.880,.202),(.015,.836,.226)],10);pc=cr([(.42,.89,.300),(.28,.862,.292),(.15,.838,.272),(.030,.815,.238)],10)
    add('pod',*grid(np.stack([pa,pa*.35+pb*.65-[0,0,.008],pb,pb*.6+pc*.4+[-.012,.012,0],pb*.15+pc*.85+[-.008,.006,.004],pc,pc*.5+pa*.5,pa],0)),'paintplain')
    # Carbon-Keil in der Mitte unter der Nase, seitlich bleiben die dreieckigen Oeffnungen frei
    q=np.linspace(0,1,40);kt=np.c_[-.045+.075*q**2,.36*q,.312-.012*q**2];kb=np.c_[np.interp(q,[0,1],[-.066,-.020]),.60*q,np.full(40,.156)]
    sm=lambda u,w:kt*(1-u)+kb*u+np.c_[np.full(40,w)*(1-.35*q),0*q,0*q];add('keil',*grid(np.stack([kt+[.12,0,.0],kt+[.004,0,.004],kt,sm(.15,.020),sm(.35,.034),sm(.6,.032),sm(.85,.014),kb],0)),'carbon')
    se=np.stack([(kt*(1-u)+kb*u)[-1]+[w*.65,0,0] for u,w in((0,0),(.15,.020),(.35,.034),(.6,.032),(.85,.014),(1,0))]);add('keilseite',*grid(np.stack([se,se+[.30,-.06,0]],0)),'black')
    # Schweller + Boden
    c=cr([(1.40,.955,.125),(1.7,.99,.112),(2.4,1.0,.108),(3.0,.995,.112),(3.32,.965,.125)],20)
    add('sill',*grid(np.stack([c+[0,-.25,.02],c+[0,-.03,.008],c,c+[0,0,-.008],c+[0,-.25,-.012]],0)),'carbon')
    fx=np.array([.35,.6,1.4,3.3,4.2,4.6]);add('floor',*grid(np.stack([np.c_[fx,0*fx,np.r_[[.115]*5,.15]],np.c_[fx,[.75,.62,.95,.95,.60,.60],np.r_[[.115]*5,.15]]],1)),'black')
    # Heck
    T=surf(BODY,2,300)[-1];n=len(T);zc=.50
    ins=lambda d,k:np.c_[T[:,0]-d,T[:,1]*(1-k),T[:,2]-(T[:,2]-zc)*k*1.2]
    add('tailrim',*grid(np.stack([T,T+[.004,0,-.004],ins(.004,.018),ins(.13,.05)],0)),'gloss')
    add('tailcap',*grid(np.stack([ins(.13,.05),np.c_[np.full(n,4.78),T[:,1]*.55,.42+(T[:,2]-zc)*.35],np.c_[np.full(n,4.76),T[:,1]*0,np.full(n,.42)]],0)),'black')
    q0=T[T[:,1]<.79];L=np.c_[q0[:,0]-.055,q0[:,1]*.965,q0[:,2]-.040]
    add('taillight',*tube(L[(L[:,1]>.27)&(L[:,1]<.745)],(.005,.0085)),'red');add('tailpanel',*grid(np.stack([L+[.01,0,-.018],L+[-.03,0,-.10]],0)),'gloss')
    b=cr([(5.085,0,.535),(5.07,.35,.532),(5.03,.60,.515),(4.98,.76,.475),(4.92,.87,.38),(4.84,.945,.27),(4.72,.975,.215)],20)
    w=np.interp(np.linspace(0,1,len(b)),[0,.5,1],[.030,.028,.012])[:,None]
    add('tailblade',*grid(np.stack([b+[-.22,0,.02],b+w*[-.3,0,.8],b+w*[0,0,.25],b+w*[0,0,-.4],b+w*[-.4,0,-1],b+[-.22,0,-.05]],0)),'carbon')
    dd=cr([(4.98,0,.40),(4.97,.35,.40),(4.94,.60,.38),(4.86,.80,.30)],16)
    add('diffuser',*grid(np.stack([b[np.linspace(0,len(b)*.72,len(dd)).astype(int)]+[-.06,0,-.05],dd,np.c_[dd[:,0]-.30,dd[:,1]*.98,dd[:,2]*0+.18],np.c_[dd[:,0]-.75,dd[:,1]*.95,dd[:,2]*0+.12]],0)),'carbon')
    for i,yy in enumerate((.13,.36,.58)):
        pr=np.array([(4.30,.125),(4.70,.17),(4.95,.37),(4.99,.30),(4.93,.17),(4.7,.115),(4.3,.10)]);k=len(pr);v=[]
        for o in(-.004,.004):v+=[(a,yy+o,b2) for a,b2 in pr]
        f=[(0,j,j+1) for j in range(1,k-1)]+[(k,k+j+1,k+j) for j in range(1,k-1)]+[t for j in range(k) for t in((j,k+j,(j+1)%k),((j+1)%k,k+j,k+(j+1)%k))]
        add(f'fin{i}',v,f,'carbon')
    # Kamera statt Spiegel, Haube-Emblemplatte
    c=np.array([(1.62,.86,.665),(1.62,.93,.672),(1.63,.965,.676),(1.64,.99,.678)])
    add('campod',*tube(cr(c,6),(.042,.011),14),'gloss')
    # Raeder
    for nm,xc,rr,rim,wd,yo in(('vr',XF,RF,.262,.235,.985),('hr',XR,RR,.276,.315,.985)):
        def rev(p,n=160):
            p=np.array(p,float);a=np.linspace(0,2*np.pi,n+1);return grid(np.stack([np.c_[xc+p[:,0]*np.cos(t),p[:,1],rr+p[:,0]*np.sin(t)] for t in a],0))
        o=yo;i=yo-wd;e=.03
        add(nm+'tyre',*rev([(rim-.006,o-.022),(rim+.010,o-.006),(rim+.022,o-.001),(rim+.024,o+.0015),(rim+.028,o+.0015),(rim+.030,o),(rim+.040,o+.001),(rr-.042,o),(rr-.040,o+.002),(rr-.034,o+.001),(rr-.032,o-.0015),(rr-.026,o-.003),(rr-.010,o-.014),(rr-.001,o-.036),(rr,o-.06),(rr,i+.06),(rr-.001,i+.036),(rr-.012,i+.012),(rim,i)]),'tyre');v_=P[nm+'tyre'];v_[3]['tr']=smooth(rr-.050,rr-.012,np.hypot(v_[0][:,0]-xc,v_[0][:,2]-rr))
        for g in range(4):
            yy=o-.055-(wd-.11)*g/3;add(f'{nm}g{g}',*rev([(rr+.0004,yy+.004),(rr+.0006,yy),(rr+.0004,yy-.004)]),'black')
        add(nm+'rim',*rev([(rim+.002,o-.014),(rim-.006,o-.008),(rim-.012,o-.014),(rim-.018,o-.045),(rim-.03,i+.05),(rim-.02,i)]),'rim')
        add(nm+'disc',*rev([(.0,o-.150),(.075,o-.150),(.080,o-.128),(.195,o-.128),(.195,o-.156),(.0,o-.156)]),'disc')
        a=np.linspace(2.3,3.6,24) if nm=='vr' else np.linspace(-.5,.8,24)
        add(nm+'cal',*grid(np.stack([np.c_[xc+r*np.cos(a),np.full(24,yy),rr+r*np.sin(a)] for r,yy in((.125,o-.15),(.125,o-.105),(.208,o-.105),(.208,o-.15))],0)),'caliper')
        ns=10;vs=[];fs=[];c0=0
        for k in range(ns):
            for br in(-1,1):
                t=np.linspace(0,1,14);r=.045+t*(rim-.055);an=2*np.pi*k/ns+br*(.035+.115*t**1.6)+.10*t
                h=o-.052+.034*t**1.3;wv=(.0125-.005*t)
                rad=np.c_[np.cos(an),np.sin(an)];tg=np.c_[-np.sin(an),np.cos(an)]
                cs=[]
                for s,dy in((-1,-.026),(-1,-.004),(-.35,0),(.35,0),(1,-.004),(1,-.026)):
                    p=rad*r[:,None]+tg*(s*wv)[:,None];cs.append(np.c_[xc+p[:,0],h+dy,rr+p[:,1]])
                vv,ff=grid(np.stack(cs,1));vs.append(vv);fs.append(ff+c0);c0+=len(vv)
        add(nm+'spokes',np.concatenate(vs),np.concatenate(fs),'rim')
        add(nm+'hub',*rev([(.052,o-.07),(.050,o-.042),(.040,o-.036),(.026,o-.036),(.024,o-.024),(.0,o-.022)],80),'rim')
        if nm=='vr':     # feste Aero-Kappe
            Rc=.250 if nm=='vr' else .258
            r=np.linspace(0,Rc,90);a=np.linspace(0,2*np.pi,421);Rr,Aa=np.meshgrid(r,a,indexing='ij')
            px,pz=Rr*np.cos(Aa),Rr*np.sin(Aa);tp=poly(cr([(-.085,.022),(-.050,.082),(.040,.112),(.140,.128),(.190,.095),(.200,.050),(.045,-.085),(-.050,-.062)],8,True),px,pz);yy=o-.006+.008*(1-(Rr/Rc)**2)+.007*smooth(.004,-.004,tp)-.030*smooth(.078,.030,Rr)
            Q=np.stack([xc+px,yy,rr+pz],-1);cv,cf=grid(Q);qx,qz=px.ravel(),pz.ravel()
            kp=np.r_[[(-.200,.150),(-.165,.150),(-.108,.112),(-.04,.104),(.085,.130),(.165,.146),(.195,.125),(.226,.045),(.215,.020),(.165,-.030),(.172,-.150),(.180,-.186)],[(.40*np.cos(t),.40*np.sin(t)) for t in np.linspace(-.80,-3.75,30)]]
            sd=np.minimum(Rc-.001-np.hypot(qx,qz),-poly(kp,qx,qz))   # oben und hinten offen, Speichen sichtbar
            for j in range(0):
                sl=np.maximum(abs((qx-.135-.030*j)-.25*(qz+.02))-.0055,abs(qz+.02)-(.085-.012*j));sd=np.minimum(sd,sl)
            cv,cf,_,ce=clip(cv,cf,{},sd);add(nm+'cover',cv,cf,'gloss');add(nm+'coverlip',*wall(cv,ce,np.array([0,-.010,0])),'rim')
            add(nm+'covhub',*rev([(.026,o-.040),(.026,o-.012),(.022,o-.009),(.016,o-.012),(.014,o-.030),(0,o-.031)],70),'rim')
    import warp;return warp.apply(P)
if __name__=='__main__':
    import time,sys;t=time.time();build(float(sys.argv[1]) if len(sys.argv)>1 else .5);print({k:(len(v[0]),len(v[1])) for k,v in P.items()},time.time()-t)
