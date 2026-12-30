# Verschneiter Waldweg in der Daemmerung
import numpy as np,bpy,math
from geo import *
rng=np.random.default_rng(4)
def noise(x,y,f,seed):
    r=np.random.default_rng(seed);o=0
    for _ in range(14):
        a=r.uniform(0,2*np.pi);k=f*r.uniform(.6,1.6);o=o+np.sin((x*np.cos(a)+y*np.sin(a))*k+r.uniform(0,6.28))
    return o/14**.5
def lumps():
    r=np.random.default_rng(21);x0,y0,px=-12.,-10.,.01;G=np.zeros((2800,2000),np.float32)
    def splat(n,cx,cy,lo,hi,fl):
        for i in range(n):
            x,y=cx(i),cy(i);R=lo*(hi/lo)**(r.random()**2.2);k=int(R/px)+2;i0,j0=int((x-x0)/px),int((y-y0)/px)
            if i0-k<0 or j0-k<0 or i0+k>=2800 or j0+k>=2000:continue
            u,v=np.mgrid[-k:k+1,-k:k+1]*px;e=r.uniform(.7,1.4);d=(u*u*e+v*v/e)/(R*R);h=R*fl*np.sqrt(np.clip(1-d,0,1));q=G[i0-k:i0+k+1,j0-k:j0+k+1];np.maximum(q,h+q*.35*(h>0),out=q)
    splat(60000,lambda i:r.uniform(-12,16),lambda i:r.uniform(-10,10),.006,.026,.55)
    for c in TR:
        for sd in(-.21,.21):splat(9000,lambda i:r.uniform(-12,16),lambda i:c+sd+r.normal(0,.075),.007,.034,.75)
    splat(420,lambda i:r.uniform(-12,16),lambda i:r.uniform(-10,10),.03,.075,.55)
    return G
HDRI,HROT,HSTR='path01.hdr',0.,.45
TR=(-.86,.86,-2.35,-3.75,2.5,-5.6,4.0);_G=None
def height(x,y):
    global _G
    if _G is None:
        import os
        if os.path.exists('lumps.npy'):_G=np.load('lumps.npy')
        else:_G=lumps();np.save('lumps.npy',_G)
    h=.040*noise(x,y,.9,1)+.016*noise(x,y,3.,2)+.012*noise(x,y,9.,3)+.007*noise(x,y,31.,5)+.004*noise(x,y,70.,6)
    h=h*(1-.4*smooth(5.,3.5,abs(y)))+smooth(4.6,7.,abs(y))*(.42+.16*noise(x,y,.9,7))+smooth(8,30,abs(y))*1.6
    ground=smooth(.55,.80,x)*smooth(4.6,4.2,x)*smooth(1.05,.98,abs(y))   # unter dem Auto nur flach
    for c in TR:
        o=c in(-.86,.86);w=.15 if o else .17;e=y-c-(0 if o else .10*np.sin(x*.35+c));d=abs(e);on=smooth(.75,1.15,x) if o else .8
        tr=smooth(w+.05,w-.03,d);h=h+on*(-.030*tr+.014*np.exp(-((d-w-.06)/.045)**2)*(1+.7*noise(x,y,18,8))+tr*.006*np.sign(np.sin(x*75+d*40))*(1 if o else .4))
    import cv2
    u=np.float32((np.asarray(y)+10)/.01);v=np.float32((np.asarray(x)+12)/.01);sh=np.shape(u)
    if len(sh)==2:
        L=np.concatenate([cv2.remap(_G,u[i:i+900],v[i:i+900],cv2.INTER_LINEAR,borderValue=0) for i in range(0,sh[0],900)]) if sh[1]<32000 else 0
        tr=np.max([smooth(.20,.13,abs(y-c)) for c in TR],0)*.75;h=h+L*(1-tr)*(1-ground)
    return h-.012
def ax(a,b,dens):      # Achse mit feinem Kern
    c=[a]
    while c[-1]<b:c.append(c[-1]+dens(c[-1]))
    return np.array(c)
def tree(seed,H=12.):
    r=np.random.default_rng(seed);V=[];F=[];W=[];n=0
    def add(v,f,w):
        nonlocal n;V.append(v);F.append(f+n);W.append(np.full(len(v),w));n+=len(v)
    def tri(a,b,c):v=np.stack([a,b,c],1).reshape(-1,3);add(v,np.arange(len(v)).reshape(-1,3),0.)
    lv=int(H*5.2);lob=r.uniform(0,6.28,3)
    for i in range(lv):
        t=(i+r.uniform(-.4,.4))/lv;z=.7+(H-.8)*max(t,0);L=(H*.215)*(1-t)**.80+.12;k=int(8-3*t)
        for a in r.uniform(0,6.28)+np.arange(k)*6.283/k+r.uniform(-.35,.35,k):
            l=L*r.uniform(.55,1.2)*(1+.15*np.sin(a*2+lob[0]+z*.8))
            if r.random()<.08:continue
            dr=r.uniform(.30,.60);d=np.array([np.cos(a),np.sin(a)]);sd=np.array([-d[1],d[0]]);cu=r.uniform(-.15,.15)
            C=lambda q:np.c_[d*(q*l)[:,None]+sd*(cu*l*q**2)[:,None],z-dr*l*q**1.25+.22*l*q**3]
            m=int(80+190*l);q=r.uniform(.05,1,m)**.75;c=C(q);sg=r.choice([-1,1],m);tw=(.05+.24*l*(1-q)**.7*r.uniform(.35,1.1,m))
            e=c+np.c_[d*.6*tw[:,None]+sd*(sg*tw)[:,None],-.55*tw+r.normal(0,.03,m)];wv=np.r_[d*.013,0.];tri(c-wv,c+wv,e)
            m2=4*m;p=r.integers(0,m,m2);u=r.uniform(.15,1,m2)[:,None];c2=c[p]*(1-u)+e[p]*u;dv=r.normal(0,1,(m2,3))*[1,1,.6];dv/=np.linalg.norm(dv,axis=1,keepdims=True);dv[:,2]-=.45;ln=r.uniform(.05,.13,(m2,1))
            tri(c2-wv*.5,c2+wv*.5,c2+dv*ln)
            for _ in range(r.integers(1,5) if r.random()<.75 else 0):   # Schneepolster
                q0=r.uniform(.15,.85);q1=min(q0+r.uniform(.12,.30),1.04);ns=7;off=r.normal(0,.10*l*(1-q0)+.01);qq=np.linspace(q0,q1,ns);cc=C(qq);nu=7;an=np.linspace(0,2*np.pi,nu)
                w=(.035+.085*l*(1-.55*qq))*np.sin(np.linspace(.35,2.9,ns))*r.uniform(.45,1.25,ns)*r.uniform(.6,1.15);th=.045*r.uniform(.6,1.5,ns)*np.sin(np.linspace(.3,2.95,ns))+.008
                cc=cc+np.r_[sd*off,-.4*abs(off)];g=cc[:,None]+np.r_[sd,0.][None,None]*(w[:,None]*np.cos(an))[...,None]+np.array([0,0,1.])*((th[:,None]*np.sin(an))*1.0+.025-abs(w[:,None]*np.cos(an))*.40)[...,None]
                g=g+r.normal(0,.013,g.shape);g[:,-1]=g[:,0];v,f=grid(g);add(v,f,1.)
    a=np.linspace(0,2*np.pi,9);tr=grid(np.stack([np.c_[.15*(1-u)*np.cos(a),.15*(1-u)*np.sin(a),np.full(9,u*H-.3)] for u in np.linspace(0,1,8)],0));add(tr[0],tr[1],0.)
    return np.concatenate(V),np.concatenate(F),np.concatenate(W)
def build(S,N,mesh,q):
    dx=lambda c:(lambda d:.014/q if d<0 else .014/q+.035*d)(max(-4.2-c,c-8.,0)-1e-9)
    dy=lambda c:(lambda d:.014/q if d<0 else .014/q+.045*d)(max(-4.6-c,c-3.2,0)-1e-9)
    X,Y=np.meshgrid(ax(-34,60,dx),ax(-34,34,dy),indexing='ij');Z=height(X,Y);V,F=grid(np.stack([X,Y,Z],-1))
    if normals(V,F)[0,2]<0:F=F[:,::-1]
    s=N('snow');tc=s.n('ShaderNodeTexCoord').outputs['Object']
    b1=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':55.,'Detail':6.}).outputs[0];b2=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':420.,'Detail':2.}).outputs[0]
    n=s.n('ShaderNodeBump',{'Strength':.35,'Distance':.012,'Height':b1}).outputs[0];n=s.n('ShaderNodeBump',{'Strength':.45,'Distance':.0022,'Height':b2,'Normal':n}).outputs[0]
    x_,y_=V[:,0],V[:,1];sl=np.zeros(len(V))
    for c in TR:
        o=c in(-.86,.86);d=abs(y_-c-(0 if o else .10*np.sin(x_*.35+c)));sl=np.maximum(sl,smooth(.24,.08,d)*(smooth(.75,1.15,x_) if o else 1.))
    dn=s.n('ShaderNodeTexNoise',{'Vector':s.n('ShaderNodeVectorMath',{0:tc,1:(.35,1.,1.)},operation='MULTIPLY').outputs[0],'Scale':26.,'Detail':8.,'Roughness':.72}).outputs[0]
    dk=s.n('ShaderNodeMapRange',{0:s.ma('ADD',dn,s.ma('MULTIPLY',s.at('sl'),.20)),1:.60,2:.76,3:0.,4:.26}).outputs[0]
    col=s.n('ShaderNodeMixRGB',{0:dk,1:(.80,.82,.88,1),2:(.10,.11,.13,1)}).outputs[0]
    PH='polyhaven/'
    def tex(f,sc,rot,data):
        im=bpy.data.images.load(PH+f,check_existing=True);im.colorspace_settings.name='Non-Color' if data else 'sRGB'
        mp=s.n('ShaderNodeMapping',{'Vector':tc,'Scale':(sc,)*3,'Rotation':(0,0,rot)}).outputs[0];return s.n('ShaderNodeTexImage',{'Vector':mp},image=im).outputs[0]
    mixn=s.n('ShaderNodeMapRange',{0:s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':.55,'Detail':4.}).outputs[0],1:.42,2:.58,3:0.,4:1.}).outputs[0]
    mc=lambda a,b,f:s.n('ShaderNodeMixRGB',{0:f,1:a,2:b}).outputs[0]
    ph=mc(tex('snow_02/Diffuse.jpg',.42,.3,0),tex('snow_02/Diffuse.jpg',.31,2.1,0),mixn);hh=mc(tex('snow_02/Displacement.jpg',.42,.3,1),tex('snow_02/Displacement.jpg',.31,2.1,1),mixn)
    n=s.n('ShaderNodeBump',{'Strength':.8,'Distance':.035,'Height':hh,'Normal':n}).outputs[0]
    col=s.n('ShaderNodeMixRGB',{0:.75,1:col,2:s.n('ShaderNodeMixRGB',{0:1.,1:col,2:s.n('ShaderNodeVectorMath',{0:ph,'Scale':1.75},operation='SCALE').outputs[0]},blend_type='MULTIPLY').outputs[0]}).outputs[0]
    mesh('ground',V,F,s.end(s.pbr(col,0,.55,**{'Normal':n,'Specular IOR Level':.35})),{'sl':sl},False)
    # Baeume
    bpy.context.preferences.filepaths.use_scripts_auto_execute=False
    with bpy.data.libraries.load(PH+'fir/fir.blend') as (src,dst):dst.objects=[x for x in src.objects if x in('fir_tree_01_a_LOD0','fir_tree_01_b_LOD0','fir_tree_01_c_LOD0')]
    T=[o.data for o in dst.objects];print('Tannen',[(o.name,len(o.data.polygons),[round(x,1) for x in o.dimensions]) for o in dst.objects],flush=True)
    SINK=[]
    for me in T:      # Hoehe, ab der die Krone voll ist: der kahle Stamm verschwindet im Schnee
        i=next(j for j,m in enumerate(me.materials) if m and 'twig' in m.name);mi=np.zeros(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi);c=np.zeros(len(me.polygons)*3,np.float32);me.polygons.foreach_get('center',c);SINK.append(float(np.percentile(c.reshape(-1,3)[mi==i,2],9)))
    print('Kronenansatz',SINK,flush=True)
    seen=set()
    for me in T:
        for m in me.materials:
            if m is None or m.name in seen:continue
            seen.add(m.name);t=m.node_tree;out=next(x for x in t.nodes if x.type=='OUTPUT_MATERIAL' and x.is_active_output);old=out.inputs[0].links[0].from_socket
            s=N.__new__(N);s.m=m;s.t=t;s.out=out;tw='twig' in m.name
            g=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];tc=s.n('ShaderNodeTexCoord').outputs['Object']
            no=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':1.9,'Detail':5.,'Roughness':.62}).outputs[0]
            up=s.n('ShaderNodeMapRange',{0:s.ma('ADD',s.ma('MULTIPLY',s.ma('ABSOLUTE',g) if tw else g,.42),no),1:.60,2:.78,3:0.,4:.95}).outputs[0]
            sn=s.pbr((.76,.80,.87),0,.7)
            if tw:
                al=[x for x in t.nodes if x.type=='TEX_IMAGE' and x.image and 'alpha' in x.image.name]
                if al:sn=s.mix(al[0].outputs[0],s.n('ShaderNodeBsdfTransparent').outputs[0],sn)
            s.end(s.mix(up,old,sn))
    r=np.random.default_rng(11);n=0;P=[]
    while n<300:
        x,y=r.uniform(-26,44),(8.5+24*r.random()**1.3)*r.choice([-1,1])
        if y<0 and -10<x<14 and y>-13:continue
        if any((x-a)**2+(y-b)**2<3.2 for a,b in P):continue
        P.append((x,y));j=r.integers(len(T));o=bpy.data.objects.new('t',T[j]);sink=SINK[j];o.rotation_euler=(r.normal(0,.035),r.normal(0,.035),r.uniform(0,6.28));k=r.uniform(.62,1.05);o.scale=(k,k,k);o.location=(x,y,float(height(np.array(x),np.array(y)))-sink*k);bpy.context.collection.objects.link(o);n+=1
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;bg=t.nodes['Background'];L=t.links.new
    co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,HROT);L(co.outputs['Generated'],mp.inputs[0])
    en=t.nodes.new('ShaderNodeTexEnvironment');en.image=bpy.data.images.load(PH+HDRI);L(mp.outputs[0],en.inputs[0])
    hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=.42;L(en.outputs[0],hs.inputs['Color'])
    L(hs.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=HSTR
    # weiche Lichtkante wie Wolkenluecke, dazu Scheinwerferkegel
    from scene import area
    a=area('key',(-7,-10,7),(2.4,0,.4),12,7,40,(.95,.96,1));a.visible_camera=False
    for y in(-.70,.70):
        l=bpy.data.lights.new('spot','SPOT');l.energy=10;l.color=(.86,.94,1);l.spot_size=math.radians(62);l.spot_blend=.8;l.shadow_soft_size=.03;o=bpy.data.objects.new('spot',l);o.location=(-.02,y,.50);o.rotation_euler=(math.radians(80),0,math.radians(90+ (6 if y>0 else -6)));S.collection.objects.link(o)
    l=area('tail',(5.16,0,.66),(8,0,.2),1.5,.05,1.4,(1,.03,.015));l.visible_camera=False
    # Nebel ueber Tiefe kommt spaeter in der Nachbearbeitung
    S.view_layers[0].use_pass_z=True;S.view_layers[0].use_pass_mist=True;W.mist_settings.start=0;W.mist_settings.depth=100;W.mist_settings.falloff='LINEAR'
    a=area('strip',(2.4,-5.0,4.6),(2.4,0,.6),9,2.5,14,(.95,.97,1));a.visible_camera=False
    a=area('strip2',(2.6,5.5,4.0),(2.4,0,.6),9,2.5,14,(.80,.88,1));a.visible_camera=False
