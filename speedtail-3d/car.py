import numpy as np
from geo import *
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
    N=normals(V,F);x,y,z=V.T
    A={}
    front=x<.75
    lamp=cr([(.44,.500),(.56,.527),(.70,.566),(.80,.592),(.835,.585),(.825,.560),(.75,.532),(.62,.503),(.52,.493)],8,True)
    A['lamp']=np.where(front,poly(lamp,y,z),9.)
    drl=np.r_[cr([(.800,.6025),(.832,.606),(.857,.592),(.852,.54),(.805,.43),(.74,.335)],10)]
    A['drl']=np.where(front,line(drl,y,z)/(np.interp(z,[.335,.42,.56],[.35,.72,1.])*np.interp(y,[.79,.835],[.35,1.])),9.)
    tri=cr([(.69,.505),(.77,.525),(.842,.555),(.832,.50),(.785,.415),(.738,.345),(.745,.41),(.725,.465)],6,True)
    A['tri']=np.where(front,poly(tri,y,z),9.)
    hood=cr([(.078,0),(.118,.22),(.24,.42),(.52,.545),(.90,.575),(1.12,.60)],16)
    s=np.where(top&(x<1.3),line(hood,x,y),9.)
    door=cr([(1.47,.80),(1.42,.62),(1.45,.42),(1.54,.27),(1.75,.205),(2.4,.20),(2.70,.24),(2.86,.42),(2.90,.62),(2.80,.80)],14)
    s=np.minimum(s,np.where((N[:,1]>.12)&(y>.55),line(door,x,z),9.))
    deck=cr([(3.55,.62),(4.0,.47),(4.45,.40),(4.72,.30),(4.78,0)],14)
    s=np.minimum(s,np.where(top&(x>3.3),line(deck,x,y),9.))
    s=np.minimum(s,np.where((x>4.4)&(N[:,2]>.2),abs(y-.40-.0*x)+9*(x<4.79),9.))
    A['seam']=s
    vent=cr([(.70,.530),(.86,.462),(1.00,.450),(1.075,.500),(1.04,.558),(.88,.556)],6,True)
    A['vent']=np.where(top,poly(vent,x,y),9.)
    inl=cr([(2.72,.735),(2.86,.742),(3.02,.765),(3.10,.80),(3.08,.84),(2.98,.835),(2.84,.79)],8,True)
    A['intake']=np.where((y>.62)&(x>2.4)&(x<3.3),poly(inl,x,z),9.)
    bump=cr([(1.135,.60),(1.0,.70),(.93,.80)],10);s2=np.where(front,np.minimum(np.hypot(y-.20,z-.40),np.hypot(y-.60,z-.42)),9.);A['handle']=np.where(front,s2-.010,9.)
    A['side']=np.where(y>.6,1.,0.)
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
    for nm,dep,mat in(('lamp',.075,'black'),('vent',.06,'black'),('intake',.16,'black')):
        # Schnitt mit kleiner Wandung, Boden = verkleinerte Innenflaeche
        sd=A[nm];IV,IF,IA,_=clip(V,F,A,-sd+.004);n0=IA['nn']/np.linalg.norm(IA['nn'],axis=1,keepdims=True)
        d=np.clip(-IA[nm],0,None);dn=n0 if nm!='intake' else n0*.35+np.array([-.55,.75,0])
        prof=dep*smooth(-.002,.022,d) if nm!='vent' else dep*smooth(0,.03,d)
        add(nm+'in',IV-dn*prof[:,None]-n0*.001,IF,nm+'mat',{k2:IA[k2] for k2 in(nm,'drl')})
        V,F,A,E=clip(V,F,A,sd);nn=A['nn']/np.linalg.norm(A['nn'],axis=1,keepdims=True)
        add(nm+'lip',*wall(V,E,-nn*.007),'black')
        if nm=='lamp':add('lampglass',IV+n0*.0,IF,'lens')
    # Mulden der Fugen als echte Rillen, Tagfahrlicht-Dreieck leicht vertieft
    dsp=-.0030*np.exp(-(A['seam']/.0060)**2)-.012*smooth(0.,-.02,A['tri'])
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
    AA['spine']=np.where((x>3.20)&(x<x.max()-.22)&(z>.6),abs(y),9.)
    AA['mesh']=np.where((x>3.15)&(y<.215),-np.minimum.reduce([x-3.15,.205-y,np.full(len(x),.2)]),9.)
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
    ed=R.copy();ed[:,0]-=.085*smooth(1.0,.5,ed[:,1])+.012;ed[:,1]*=1.012
    zt=.126+.030*smooth(.40,.62,ed[:,1])-.026*smooth(.68,.84,ed[:,1])
    a=np.c_[ed[:,:2],zt];ins=a+[.45,0,-.004];ins[:,1]*=.93;bot=a+[.006,0,-.016]
    add('splitter',*grid(np.stack([ins,a+[.012,0,.0015],a+[.002,0,-.002],a+[0,0,-.008],bot,ins-[0,0,.016]],0)),'carbon')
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
            Rc=.246 if nm=='vr' else .258
            r=np.linspace(0,Rc,90);a=np.linspace(0,2*np.pi,421);Rr,Aa=np.meshgrid(r,a,indexing='ij')
            px,pz=Rr*np.cos(Aa),Rr*np.sin(Aa);yy=o-.004+.010*(1-(Rr/Rc)**2)-.004*np.exp(-((Rr-Rc*.80)/.004)**2)-.022*np.exp(-(Rr/.05)**4)
            Q=np.stack([xc+px,yy,rr+pz],-1);cv,cf=grid(Q);qx,qz=px.ravel(),pz.ravel()
            top=.115+.10*qx-.0*qz-qz;sd=Rc-.001-np.hypot(qx,qz)   # oben offen
            for j in range(0):
                sl=np.maximum(abs((qx-.135-.030*j)-.25*(qz+.02))-.0055,abs(qz+.02)-(.085-.012*j));sd=np.minimum(sd,sl)
            cv,cf,_,ce=clip(cv,cf,{},sd);add(nm+'cover',cv,cf,'cover');add(nm+'coverlip',*wall(cv,ce,np.array([0,-.010,0])),'cover')
            add(nm+'covhub',*rev([(.030,o-.030),(.030,o-.008),(.026,o-.004),(0,o-.004)],70),'gloss')
    return P
if __name__=='__main__':
    import time,sys;t=time.time();build(float(sys.argv[1]) if len(sys.argv)>1 else .5);print({k:(len(v[0]),len(v[1])) for k,v in P.items()},time.time()-t)
