import bpy,numpy as np,math,sys
from mathutils import Vector
import car
def mesh(n,V,F,mat,A,mir):
    if mir:
        k=len(V);V=np.r_[V,V*[1,-1,1]];F=np.r_[F,F[:,::-1]+k];A={a:np.r_[b,b] for a,b in A.items()}
    m=bpy.data.meshes.new(n);m.vertices.add(len(V));m.vertices.foreach_set('co',V.astype(np.float32).ravel())
    m.loops.add(len(F)*3);m.loops.foreach_set('vertex_index',F.astype(np.int32).ravel())
    m.polygons.add(len(F));m.polygons.foreach_set('loop_start',np.arange(0,len(F)*3,3,dtype=np.int32))
    m.update(calc_edges=True);m.shade_smooth()
    for a,b in A.items():m.attributes.new(a,'FLOAT','POINT').data.foreach_set('value',np.asarray(b,np.float32))
    m.materials.append(mat);o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o);return o
class N:      # kleine Hilfe fuer Shadernetze
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,t,inp={},**k):
        x=s.t.nodes.new(t)
        for a,b in k.items():setattr(x,a,b)
        for a,b in inp.items():
            if isinstance(b,bpy.types.NodeSocket):s.t.links.new(b,x.inputs[a])
            else:x.inputs[a].default_value=b
        return x
    def pbr(s,c,met=0,ro=.3,**k):
        d={'Base Color':c if isinstance(c,bpy.types.NodeSocket) else (*c,1),'Metallic':met,'Roughness':ro};d.update(k);return s.n('ShaderNodeBsdfPrincipled',d).outputs[0]
    def at(s,a):return s.n('ShaderNodeAttribute',attribute_name=a).outputs['Fac']
    def ma(s,op,a,b=0,c=0):return s.n('ShaderNodeMath',{0:a,1:b,2:c},operation=op).outputs[0]
    def below(s,a,v,w=.0006):return s.n('ShaderNodeMapRange',{0:a,1:v-w,2:v+w,3:1.,4:0.}).outputs[0]
    def mix(s,f,a,b):return s.n('ShaderNodeMixShader',{0:f,1:a,2:b}).outputs[0]
    def emi(s,c,v):return s.n('ShaderNodeEmission',{0:(*c,1),1:v}).outputs[0]
    def end(s,x):s.t.links.new(x,s.out.inputs[0]);return s.m
def dust(s,p,am):
    g=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['True Normal']}).outputs[2];tc=s.n('ShaderNodeTexCoord').outputs['Object']
    up=s.n('ShaderNodeMapRange',{0:g,1:.25,2:.95,3:0.,4:1.}).outputs[0]
    big=s.n('ShaderNodeMapRange',{0:s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':3.5,'Detail':4.}).outputs[0],1:.35,2:.68,3:.35,4:1.}).outputs[0]
    f=0.
    for sc in(120.,230.,380.):
        v=s.n('ShaderNodeTexVoronoi',{'Vector':tc,'Scale':sc});rnd=s.n('ShaderNodeSeparateColor',{0:v.outputs['Color']}).outputs[0]
        r=s.ma('MULTIPLY',s.ma('MULTIPLY',up,big),am);th=s.ma('MULTIPLY',s.ma('LESS_THAN',rnd,r),.30)
        d=s.n('ShaderNodeMapRange',{0:s.ma('SUBTRACT',v.outputs['Distance'],th),1:-.10,2:.04,3:1.,4:0.}).outputs[0];d=s.ma('MULTIPLY',d,s.ma('GREATER_THAN',th,.01));f=d if isinstance(f,float) else s.ma('MAXIMUM',f,d)
    return s.mix(f,p,s.pbr((.86,.89,.93),0,.6))
def mats(col='opal'):
    M={}
    def paint(name,body):
        s=N(name);lw=s.n('ShaderNodeLayerWeight',{0:.42}).outputs['Facing']
        r=s.n('ShaderNodeValToRGB',{0:lw});e=r.color_ramp.elements       # Opal: Ton kippt mit dem Blickwinkel
        e[0].position=.0;e[0].color=(.200,.285,.365,1);e[1].position=1.;e[1].color=(.150,.175,.240,1)
        a=r.color_ramp.elements.new(.45);a.color=(.135,.195,.258,1);a=r.color_ramp.elements.new(.75);a.color=(.095,.138,.190,1)
        tc=s.n('ShaderNodeTexCoord').outputs['Object'];v=s.n('ShaderNodeTexVoronoi',{'Vector':tc,'Scale':1400.})
        fl=s.n('ShaderNodeMixRGB',{0:.16,1:r.outputs[0],2:v.outputs['Color']},blend_type='SOFT_LIGHT').outputs[0]
        nm=s.n('ShaderNodeVectorMath',{0:v.outputs['Color'],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0]
        nm=s.n('ShaderNodeVectorMath',{0:nm,'Scale':.13},operation='SCALE').outputs[0]
        g=s.n('ShaderNodeNewGeometry').outputs['Normal'];nm=s.n('ShaderNodeVectorMath',{0:g,1:nm},operation='ADD').outputs[0]
        nm=s.n('ShaderNodeVectorMath',{0:nm},operation='NORMALIZE').outputs[0]
        p=s.pbr(fl,.88,.30,**{'Normal':nm,'Coat Weight':1.,'Coat Roughness':.008,'Coat IOR':1.75})
        if body:
            blk=s.pbr((.006,.006,.007),0,.35)
            p=s.mix(s.below(s.at('seam'),.0017),p,blk)
            p=s.mix(s.below(s.at('handle'),0.),p,blk)
            p=s.mix(s.below(s.at('drl'),.0085),p,s.pbr((.01,.01,.012),0,.2))
            s.drl=s.n('ShaderNodeEmission',{0:(.86,.94,1,1),1:3.6});s.drl.name='DRL';p=s.mix(s.ma('MULTIPLY',s.below(s.at('drl'),.0052),s.ma('LESS_THAN',s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeTexCoord').outputs['Object']}).outputs[2],.612)),p,s.drl.outputs[0])
        return s.end(dust(s,p,.40))
    M['paint']=paint('paint',1);M['paintplain']=paint('paintplain',0)
    def simple(n,*a,**k):s=N(n);M[n]=s.end(s.pbr(*a,**k))
    simple('cloth',(.018,.019,.022),0,.7);simple('leather',(.30,.29,.28),0,.45)
    simple('black',(.006,.006,.007),0,.55);simple('gloss',(.006,.007,.009),0,.12,**{'Coat Weight':1.,'Coat Roughness':.02});simple('intakemat',(.010,.010,.012),0,.5);simple('ventmat',(.012,.012,.014),0,.45)
    simple('rim',(.055,.058,.065),.9,.25,**{'Coat Weight':.6,'Coat Roughness':.05});simple('disc',(.22,.21,.21),.7,.38);simple('caliper',(.06,.32,.55),.3,.3,**{'Coat Weight':1.})
    simple('grille',(.008,.008,.009),.0,.5)
    def carbon(n,base,ro):
        s=N(n);tc=s.n('ShaderNodeTexCoord').outputs['Object'];sp=s.n('ShaderNodeSeparateXYZ',{0:tc}).outputs
        u=s.ma('MULTIPLY',s.ma('ADD',sp[0],s.ma('MULTIPLY',sp[2],.7)),260.);w=s.ma('MULTIPLY',s.ma('ADD',sp[1],s.ma('MULTIPLY',sp[2],.7)),260.)
        k=s.ma('MODULO',s.ma('ADD',s.ma('ADD',s.ma('FLOOR',u),s.ma('FLOOR',w)),20000.),4.);f=s.ma('LESS_THAN',k,2.)
        c=s.n('ShaderNodeMixRGB',{0:f,1:(*[b*.35 for b in base],1),2:(*base,1)}).outputs[0]
        M[n]=s.end(s.pbr(c,.35,ro,**{'Coat Weight':1.,'Coat Roughness':.04}))
    carbon('carbon',(.035,.037,.042),.4);carbon('cover',(.016,.017,.020),.35)
    s=N('tyre');tc=s.n('ShaderNodeTexCoord').outputs['Object'];no=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':300.}).outputs[0]
    ns=s.n('ShaderNodeTexNoise',{'Vector':tc,'Scale':38.,'Detail':6.}).outputs[0];sf=s.ma('MULTIPLY',s.n('ShaderNodeMapRange',{0:ns,1:.50,2:.60,3:0.,4:.9}).outputs[0],s.at('tr'))
    M['tyre']=s.end(s.mix(sf,s.pbr((.013,.013,.014),0,.62,**{'Normal':s.n('ShaderNodeBump',{'Strength':.08,'Height':no}).outputs[0]}),s.pbr((.8,.83,.88),0,.7)))
    s=N('red');s.n('ShaderNodeEmission',{0:(1,.012,.006,1),1:14.},name='TAIL');M['red']=s.end(s.t.nodes['TAIL'].outputs[0])
    s=N('lens');M['lens']=s.end(s.mix(s.n('ShaderNodeFresnel',{0:1.5}).outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.72,.76,.8,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{1:.02}).outputs[0]))
    # Scheinwerfer innen: dunkle Schale mit zwei LED-Linsen und Leiste
    s=N('lampmat');sp=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeTexCoord').outputs['Object']}).outputs;ay=s.ma('ABSOLUTE',sp[1])
    rib=s.ma('GREATER_THAN',s.ma('FRACT',s.ma('ADD',s.ma('MULTIPLY',s.ma('SUBTRACT',sp[2],s.ma('MULTIPLY',ay,.30)),165.),50.)),.72)
    p=s.mix(rib,s.pbr((.015,.016,.018),.3,.22),s.pbr((.16,.17,.19),.9,.22));e=s.n('ShaderNodeEmission',{0:(.88,.95,1,1),1:4.5},name='LAMP').outputs[0];d=s.at('lamp')
    for yy,zz in((.660,.533),(.712,.547),(.762,.560)):
        r=s.ma('SQRT',s.ma('ADD',s.ma('POWER',s.ma('SUBTRACT',ay,yy),2.),s.ma('POWER',s.ma('SUBTRACT',sp[2],zz),2.)))
        p=s.mix(s.below(r,.0150),p,s.pbr((.02,.02,.022),.5,.15));p=s.mix(s.below(r,.0125),p,s.pbr((.62,.64,.68),1,.08));p=s.mix(s.below(r,.0095),p,s.pbr((.03,.035,.05),.4,.04,**{'Coat Weight':1.}))
    ln=s.ma('ABSOLUTE',s.ma('SUBTRACT',sp[2],s.ma('ADD',.5245,s.ma('MULTIPLY',s.ma('SUBTRACT',ay,.60),.285))));wd=s.n('ShaderNodeMapRange',{0:ay,1:.655,2:.80,3:.0008,4:.0042}).outputs[0];bar=s.ma('MULTIPLY',s.ma('LESS_THAN',ln,wd),s.ma('MULTIPLY',s.ma('GREATER_THAN',ay,.655),s.ma('LESS_THAN',ay,.822)))
    p=s.mix(bar,p,e);M['lampmat']=s.end(p)
    # Kuppel: schwarzes Dach, getoentes Glas
    s=N('canopy');roof=s.pbr((.006,.007,.009),0,.16,**{'Coat Weight':1.,'Coat Roughness':.015})
    gl=s.pbr((.010,.016,.022),0,.03,**{'IOR':1.5,'Coat Weight':1.,'Coat Roughness':.0})
    gl=s.mix(s.n('ShaderNodeFresnel',{0:1.52}).outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.42,.47,.50,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{1:.0}).outputs[0])
    fr=s.pbr((.003,.003,.003),0,.30);p=roof
    for a in('ws','win','quarter'):
        at=s.at(a);p=s.mix(s.below(at,.010),p,fr);p=s.mix(s.below(at,0.),p,gl)
    tc=s.n('ShaderNodeTexCoord').outputs['Object'];sp=s.n('ShaderNodeSeparateXYZ',{0:tc}).outputs
    fx=lambda q,sc:s.ma('SUBTRACT',s.ma('FRACT',s.ma('ADD',s.ma('MULTIPLY',q,sc),50.)),.5)
    r=s.ma('SQRT',s.ma('ADD',s.ma('POWER',fx(sp[0],70.),2.),s.ma('POWER',fx(sp[1],70.),2.)))
    p=s.mix(s.ma('MULTIPLY',s.below(s.at('mesh'),0.),s.below(r,.30,.04)),p,s.pbr((.0,.0,.0),0,.9))
    s.n('ShaderNodeEmission',{0:(1,.02,.01,1),1:6.},name='SPINE');p=s.mix(s.below(s.at('spine'),.012),p,fr);p=s.mix(s.below(s.at('spine'),.0075),p,s.t.nodes['SPINE'].outputs[0])
    p=s.mix(s.below(s.at('cs'),.0015),p,fr);M['canopy']=s.end(dust(s,p,.22))
    return M
def text(t,loc,rot,size,mat,ex=.0012,spc=1.):
    c=bpy.data.curves.new(t,'FONT');c.body=t;c.size=size;c.extrude=ex;c.align_x='CENTER';c.align_y='CENTER';c.space_character=spc
    o=bpy.data.objects.new(t,c);o.location=loc;o.rotation_euler=rot;c.materials.append(mat);bpy.context.collection.objects.link(o);return o
def emblem(N,cx=.150,br=.150):
    """Diamant-Emblem: folgt der Haube, mit echter Dicke aus mehreren Schalen"""
    import os;bpy.context.view_layer.update();ob=bpy.data.objects['body'];im=bpy.data.images.load(os.path.abspath('emblem.png'));w,h=im.size;ho=br*h/w;nx,ny=60,100
    U,Vv=np.meshgrid(np.linspace(0,1,ny),np.linspace(0,1,nx));P=np.empty((nx,ny,3));Q=np.empty((nx,ny,3))
    for i in range(nx):
        for j in range(ny):
            x=cx+(Vv[i,j]-.5)*ho;y=(.5-U[i,j])*br;ok,l,n,_=ob.ray_cast(Vector((x,y+1e-4,1.2)),Vector((0,0,-1)));P[i,j]=l;Q[i,j]=n
    import cv2;from scipy.ndimage import map_coordinates as mc,zoom
    from geo import clip,wall
    al=(cv2.imread('emblem.png',-1)[::-1,:,3]>127).astype(np.uint8);D=cv2.distanceTransform(al,2,5)-cv2.distanceTransform(1-al,2,5);k=8
    P=np.stack([zoom(P[...,c],(k,k),order=1) for c in range(3)],-1);Q=np.stack([zoom(Q[...,c],(k,k),order=1) for c in range(3)],-1);nx,ny=P.shape[:2];U,Vv=np.meshgrid(np.linspace(0,1,ny),np.linspace(0,1,nx))
    sd=mc(cv2.GaussianBlur(D,(0,0),1.),[Vv*(h-1),U*(w-1)],order=1)
    i=np.arange(nx*ny).reshape(nx,ny);a,b,c,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel();F=np.r_[np.c_[a,b,c],np.c_[a,c,d]]
    dome=np.clip(sd,0,40)/40;V=(P+Q*(.0040+.0016*np.sqrt(dome))[...,None]).reshape(-1,3)
    V,F,A,E=clip(V,F,{'uv':np.c_[U.ravel(),Vv.ravel()],'q':Q.reshape(-1,3)},sd.ravel()-1.)
    s=N('emb');t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=im,extension='EXTEND')
    v=s.n('ShaderNodeTexVoronoi',{'Vector':s.n('ShaderNodeTexCoord').outputs['Object'],'Scale':620.});nm=s.n('ShaderNodeVectorMath',{0:v.outputs['Color'],1:(.5,.5,.5)},operation='SUBTRACT').outputs[0];nm=s.n('ShaderNodeVectorMath',{0:nm,'Scale':.9},operation='SCALE').outputs[0]
    nm=s.n('ShaderNodeVectorMath',{0:s.n('ShaderNodeVectorMath',{0:s.n('ShaderNodeNewGeometry').outputs['Normal'],1:nm},operation='ADD').outputs[0]},operation='NORMALIZE').outputs[0]
    p=s.pbr(t.outputs['Color'],.55,.10,**{'Normal':nm});m=s.end(s.n('ShaderNodeAddShader',{0:p,1:s.n('ShaderNodeEmission',{0:t.outputs['Color'],1:.62}).outputs[0]}).outputs[0])
    o=mesh('emblem',V,F,m,{},False);ul=o.data.uv_layers.new(name='UVMap');ul.data.foreach_set('uv',A['uv'][F.ravel()].astype(np.float32).ravel())
    s=N('embrand');rd=s.end(s.pbr((.55,.56,.59),1,.16));mesh('emblemrand',*wall(V,E,-A['q']*.0055),rd,{},False)
def area(n,loc,tgt,sx,sy,p,c=(1,1,1)):
    l=bpy.data.lights.new(n,'AREA');l.shape='RECTANGLE';l.size=sx;l.size_y=sy;l.energy=p;l.color=c
    o=bpy.data.objects.new(n,l);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();bpy.context.collection.objects.link(o);return o
def make(q=1.,w=1080,h=1920,spp=32,pct=50):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M=mats()
    for n,(V,F,mt,A,mir) in car.build(q).items():mesh(n,V,F,M[mt],A,mir)
    s=N('silver');sv=s.end(s.pbr((.55,.57,.6),1,.25));M['silver']=sv
    text('SPEEDTAIL',(5.088,0,.640),(math.radians(90),0,math.radians(90)),.040,sv,spc=1.9)
    emblem(N)
    import env;env.build(S,N,mesh,q)
    S.render.engine='CYCLES';C=S.cycles;C.samples=spp;C.use_adaptive_sampling=True;C.adaptive_threshold=.05;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE'
    C.max_bounces=5;C.transparent_max_bounces=8;C.caustics_reflective=C.caustics_refractive=False;C.sample_clamp_indirect=4
    S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=pct;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
    S.render.use_persistent_data=True;S.render.image_settings.media_type='MULTI_LAYER_IMAGE';S.render.image_settings.file_format='OPEN_EXR_MULTILAYER';S.render.image_settings.exr_codec='DWAA'
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;c.sensor_fit='VERTICAL';c.sensor_height=24;return S
def cam(S,loc,tgt,f,roll=0):
    o=S.camera;o.data.dof.use_dof=True;o.data.dof.aperture_fstop=7.;o.data.dof.focus_distance=(Vector(tgt)-Vector(loc)).length;o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.data.lens=f
