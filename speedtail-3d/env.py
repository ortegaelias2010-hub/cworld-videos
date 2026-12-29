# Verschneiter Waldweg in der Daemmerung
import numpy as np,bpy,math
from geo import *
rng=np.random.default_rng(4)
def noise(x,y,f,seed):
    r=np.random.default_rng(seed);o=0
    for _ in range(14):
        a=r.uniform(0,2*np.pi);k=f*r.uniform(.6,1.6);o=o+np.sin((x*np.cos(a)+y*np.sin(a))*k+r.uniform(0,6.28))
    return o/14**.5
def height(x,y):
    h=.045*noise(x,y,.9,1)+.018*noise(x,y,3.,2)+.012*noise(x,y,9.,3)+.006*noise(x,y,31.,5)+.0035*noise(x,y,70.,6)
    road=smooth(2.6,1.7,abs(y));h=h*(1-.62*road)
    h=h+smooth(2.0,3.6,abs(y))*(.26+.10*noise(x,y,.7,7))+smooth(6,30,abs(y))*1.6
    for c,w in((.86,.15),(-.86,.15)):          # Reifenspuren
        e=y-c-.02*np.sin(x*.5)*smooth(5,9,x);d=abs(e)
        on=smooth(.75,1.15,x)*1.;tr=smooth(w+.05,w-.02,d);rim=np.exp(-((d-w-.055)/.035)**2)
        h=h+on*(-.042*tr+.020*rim*(1+.5*noise(x,y,22,8))+tr*.005*np.sign(np.sin(x*75+abs(e)*40)))
    return h-.0
def ax(a,b,dens):      # Achse mit feinem Kern
    c=[a]
    while c[-1]<b:c.append(c[-1]+dens(c[-1]))
    return np.array(c)
def tree(seed,H=9.):
    r=np.random.default_rng(seed);V=[];F=[];n=0
    def tri(a,b,c):
        nonlocal n;V.append(np.stack([a,b,c],1).reshape(-1,3));F.append(np.arange(n,n+3*len(a)).reshape(-1,3));n+=3*len(a)
    lv=58
    for i in range(lv):
        t=(i+r.uniform(-.3,.3))/lv;z=.5+(H-.6)*t;L=(H*.24)*(1-t)**.85+.10;k=int(9-3*t)
        for a in r.uniform(0,6.28)+np.arange(k)*6.283/k+r.uniform(-.25,.25,k):
            l=L*r.uniform(.75,1.12);s=np.linspace(0,1,8);d=np.array([np.cos(a),np.sin(a)]);sd=np.array([-d[1],d[0]])
            m=int(90+190*l);q=r.uniform(.08,1,m)**.8;c=np.c_[d*(q*l)[:,None],z-.42*l*q**1.3+.16*l*q**3]
            sg=r.choice([-1,1],m);tw=(.045+.17*l*(1-q)**.8*r.uniform(.4,1.1,m));e=c+np.c_[(d*.55+0)*tw[:,None]+sd*(sg*tw)[:,None],-.30*tw+r.normal(0,.03,m)]
            wv=np.c_[d*.030,np.zeros(1)+.0] if False else np.r_[d*.0105,0.]
            tri(c-wv,c+wv,e)
    a=np.linspace(0,2*np.pi,9);tr=grid(np.stack([np.c_[.13*(1-u)*np.cos(a)+0,.13*(1-u)*np.sin(a),np.full(9,u*H-.3)] for u in np.linspace(0,1,6)],0))
    V.append(tr[0]);F.append(tr[1]+n);return np.concatenate(V),np.concatenate(F)
def build(S,N,mesh,q):
    dx=lambda c:(lambda d:.012/q*.7 if d<0 else .012/q*.7+.035*d)(max(-1.6-c,c-7.5,0)-1e-9)
    dy=lambda c:(lambda d:.012/q*.7 if d<0 else .012/q*.7+.045*d)(max(abs(c)-1.9,0)-1e-9)
    X,Y=np.meshgrid(ax(-34,60,dx),ax(-34,34,dy),indexing='ij');Z=height(X,Y);V,F=grid(np.stack([X,Y,Z],-1))
    if normals(V,F)[0,2]<0:F=F[:,::-1]
    s=N('snow');tc=s.n('ShaderNodeTexCoord').outputs['Object']
    b1=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':55.,'Detail':6.}).outputs[0];b2=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':420.,'Detail':2.}).outputs[0]
    n=s.n('ShaderNodeBump',{'Strength':.35,'Distance':.012,'Height':b1}).outputs[0];n=s.n('ShaderNodeBump',{'Strength':.45,'Distance':.0022,'Height':b2,'Normal':n}).outputs[0]
    mesh('ground',V,F,s.end(s.pbr((.80,.85,.92),0,.55,**{'Normal':n,'Specular IOR Level':.35})),{},False)
    # Baeume
    s=N('fir');g=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2];no=s.n('ShaderNodeTexNoise',{'Vector':s.n('ShaderNodeTexCoord').outputs['Object'],'Scale':5.,'Detail':3.}).outputs[0]
    up=s.n('ShaderNodeMapRange',{0:s.ma('ADD',s.ma('ABSOLUTE',g),no),1:.95,2:1.25,3:0.,4:1.}).outputs[0]
    m=s.end(s.mix(up,s.pbr((.012,.022,.018),0,.8),s.pbr((.70,.76,.84),0,.7)))
    T=[]
    for k in range(4):
        v,f=tree(k+1,8+k*1.3);o=mesh(f'tree{k}',v,f,m,{},False);T.append(o.data);bpy.data.objects.remove(o)
    r=np.random.default_rng(11);n=0;P=[]
    while n<230:
        x,y=r.uniform(-26,44),r.uniform(7.5,30)*r.choice([-1,1])
        if y<0 and -9<x<13 and y>-13:continue
        if any((x-a)**2+(y-b)**2<2.6 for a,b in P):continue
        P.append((x,y));o=bpy.data.objects.new('t',T[r.integers(4)]);o.location=(x,y,float(height(np.array(x),np.array(y)))-.15);o.rotation_euler=(r.normal(0,.02),r.normal(0,.02),r.uniform(0,6.28));k=r.uniform(.65,1.25);o.scale=(k,k,k*r.uniform(.9,1.15));bpy.context.collection.objects.link(o);n+=1
    # Himmel: blaue Stunde, heller Streifen in Wegrichtung
    W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;t=W.node_tree;bg=t.nodes['Background'];L=t.links.new
    co=t.nodes.new('ShaderNodeTexCoord');sp=t.nodes.new('ShaderNodeSeparateXYZ');L(co.outputs['Generated'],sp.inputs[0])
    ra=t.nodes.new('ShaderNodeValToRGB');e=ra.color_ramp.elements;e[0].position=0;e[0].color=(.42,.50,.66,1);e[1].position=1;e[1].color=(.50,.66,.95,1)
    for p,c in((.10,(.62,.66,.78,1)),(.35,(.40,.54,.84,1))):ra.color_ramp.elements.new(p).color=c
    L(sp.outputs[2],ra.inputs[0]);no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=2.2;no.inputs['Detail'].default_value=5;L(co.outputs['Generated'],no.inputs['Vector'])
    mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.65;mr.inputs[4].default_value=1.35;L(no.outputs[0],mr.inputs[0])
    mu=t.nodes.new('ShaderNodeVectorMath');mu.operation='SCALE';L(ra.outputs[0],mu.inputs[0]);L(mr.outputs[0],mu.inputs['Scale']);L(mu.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.40
    W.cycles.sampling_method='MANUAL';W.cycles.sample_map_resolution=512
    # weiche Lichtkante wie Wolkenluecke, dazu Scheinwerferkegel
    from scene import area
    a=area('key',(-7,-10,7),(2.4,0,.4),5,2,1150,(1,.86,.74));a.visible_camera=False
    for y in(-.70,.70):
        l=bpy.data.lights.new('spot','SPOT');l.energy=75;l.color=(.86,.94,1);l.spot_size=math.radians(62);l.spot_blend=.8;l.shadow_soft_size=.03;o=bpy.data.objects.new('spot',l);o.location=(-.02,y,.50);o.rotation_euler=(math.radians(80),0,math.radians(90+ (6 if y>0 else -6)));S.collection.objects.link(o)
    l=area('tail',(5.16,0,.66),(8,0,.2),1.5,.05,2.2,(1,.03,.015));l.visible_camera=False
    # Nebel ueber Tiefe kommt spaeter in der Nachbearbeitung
    S.view_layers[0].use_pass_z=True;S.view_layers[0].use_pass_mist=True;W.mist_settings.start=0;W.mist_settings.depth=100;W.mist_settings.falloff='LINEAR'
    a=area('strip',(2.4,-5.0,4.6),(2.4,0,.6),9,.35,330,(.95,.97,1));a.visible_camera=False
    a=area('strip2',(2.6,5.5,4.0),(2.4,0,.6),9,.3,240,(.80,.88,1));a.visible_camera=False
