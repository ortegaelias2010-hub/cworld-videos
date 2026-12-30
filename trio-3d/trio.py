# Drei schwarze Autos im dunklen Raum (Look der Vorlage)
import bpy,sys,math,os,time,numpy as np
from mathutils import Vector,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));SP=os.path.join(HERE,'..','speedtail-3d');sys.path.insert(0,SP)
import scene,car
from scene import N,mesh,area
RED=(1,.035,.02,1)
def black():
    M={}
    def s1(n,*a,**k):s=N('x_'+n);M[n]=s.end(s.pbr(*a,**k))
    s1('paint',(.010,.010,.011),0,.34,**{'Coat Weight':.55,'Coat Roughness':.10,'Coat IOR':1.5})
    s1('paintc',(.010,.010,.011),0,.36,**{'Coat Weight':.5,'Coat Roughness':.19,'Coat IOR':1.5})
    s1('trim',(.006,.006,.007),0,.42);s1('dark',(.004,.004,.0045),0,.6);s1('gloss',(.004,.004,.005),0,.12,**{'Coat Weight':1.})
    s1('rim',(.030,.030,.033),1,.33);s1('tyre',(.012,.012,.013),0,.65);s1('chrome',(.10,.10,.11),1,.22)
    s1('silver',(.5,.5,.52),1,.25);s1('white',(.55,.55,.55),0,.3);s1('blue',(.01,.09,.28),0,.3)
    s=N('x_glass');M['glass']=s.end(s.mix(s.n('ShaderNodeFresnel',{0:1.45}).outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.10,.10,.11,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{0:(1,1,1,1),1:.02}).outputs[0]))
    s=N('x_lens');M['lens']=s.end(s.mix(s.n('ShaderNodeFresnel',{0:1.4}).outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.8,.8,.82,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{0:(1,1,1,1),1:.02}).outputs[0]))
    for n,p in(('red',9.),('redlow',3.)):s=N('x_'+n);M[n]=s.end(s.n('ShaderNodeEmission',{0:RED,1:p}).outputs[0])
    return M
def holder(n,obs,scale,shift,rz=0):
    e=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(e)
    for o in obs:
        if o.parent is None:o.parent=e
    e.matrix_world=Matrix.Translation(shift)@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(scale,4);return e
def build(q=.6,gap=2.75):
    bpy.ops.wm.open_mainfile(filepath=HERE+'/bm/bmw27/bmw27_cpu.blend',load_ui=False,use_scripts=False);S=bpy.context.scene
    M=black()
    # BMW 1M von Mike Pan
    for o in list(bpy.data.objects):
        if o.name in('Floor','Light','1M','Cube') or o.type in('CAMERA','LIGHT') or o.name.startswith('plate'):bpy.data.objects.remove(o)
    T={'BlackPlastic':'trim','BMWBlack':'gloss','BMWBlue':'blue','BMWSilver':'silver','BMWWhite':'white','Brake':'chrome','CarShellNew':'paint','Chrome':'chrome','ChromeMatte':'rim','Glass':'glass','HeadLightAngelEye':'red','HeadlightChrome':'chrome','HeadlightGlass':'lens','HeadLightGlass':'redlow','HeadlightMatte':'dark','Interior':'dark','MatteBlack':'dark','Tailight':'redlow','TireRubber':'tyre'}
    for o in bpy.data.objects:
        for sl in o.material_slots:
            if sl.material:sl.material=M[T.get(sl.material.name,'dark')]
    c=bpy.data.collections['1M']
    for m in [m for ob in c.objects for m in ob.modifiers if m.type=='SUBSURF']:m.render_levels=max(m.render_levels,3)
    def link(col):
        if col.name not in S.collection.children:
            try:S.collection.children.link(col)
            except RuntimeError:pass
    print('Versatz',tuple(c.instance_offset));c.instance_offset=(0,0,0)
    for k in('Tire','DiskBrake'):print(k,tuple(bpy.data.collections[k].instance_offset))
    e=bpy.data.objects.new('bmw',None);e.instance_type='COLLECTION';e.instance_collection=c;S.collection.objects.link(e);e.matrix_world=Matrix.Translation((1.78,0,0))@Matrix.Scale(.735,4)
    for col in list(S.collection.children):
        if col is not c:continue
    for vl in S.view_layers:
        def ex(lc):
            lc.exclude=True
        for lc in vl.layer_collection.children:ex(lc)
    # Konzeptauto (Khronos / Unity Fan)
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=HERE+'/con/c.glb');new=[o for o in bpy.data.objects if o not in old]
    def cm(n):
        n=n.lower()
        for k,v in(('paint','paintc'),('glass','glass'),('mirror','chrome'),('headlight','red'),('brakelight','redlow'),('signal','dark'),('rim','rim'),('tire','tyre'),('disc','chrome'),('brake','chrome'),('hardware','chrome')):
            if k in n:return v
        return 'trim' if n.startswith('material') else 'dark'
    for o in new:
        if o.type=='MESH':
            if 'License' in o.name:o.hide_render=True
            for sl in o.material_slots:
                if sl.material:sl.material=M[cm(sl.material.name)]
        if o.name not in S.collection.objects:S.collection.objects.link(o)
    holder('con',new,1.,(2.42,-gap,0),-math.pi/2)
    # Speedtail, selbst gebaut
    scene.dust=lambda s,p,am:p;old=set(bpy.data.objects);X=scene.mats()
    for n,(V,F,mt,A,mir) in car.build(q).items():mesh(n,V,F,X[mt],A,mir)
    os.chdir(SP);s=N('sv');sv=s.end(s.pbr((.45,.45,.47),1,.25));scene.text('SPEEDTAIL',(5.088,0,.640),(math.radians(90),0,math.radians(90)),.040,sv,spc=1.9);bpy.context.view_layer.update();scene.emblem(N);os.chdir(HERE)
    for n in('paint','paintplain'):
        for nd in X[n].node_tree.nodes:
            if nd.type=='VALTORGB':
                for el in nd.color_ramp.elements:el.color=(.012,.012,.013,1)
            if nd.type=='BSDF_PRINCIPLED' and nd.inputs['Coat Weight'].default_value>.5:nd.inputs['Metallic'].default_value=0;nd.inputs['Roughness'].default_value=.34;nd.inputs['Coat Weight'].default_value=.55;nd.inputs['Coat Roughness'].default_value=.10;nd.inputs['Coat IOR'].default_value=1.5
    for m in X.values():
        for nd in m.node_tree.nodes:
            if nd.type=='EMISSION' and not nd.inputs[0].is_linked:nd.inputs[0].default_value=RED;nd.inputs[1].default_value=min(nd.inputs[1].default_value*2,9.)
    new=[o for o in bpy.data.objects if o not in old]
    holder('spt',new,1.,(0,-2*gap-.05,0))
    # Boden: heller Fleck vor den Autos, nach hinten schwarz
    s=N('boden');xy=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['Position']}).outputs
    f=s.n('ShaderNodeMapRange',{0:xy[0],1:-1.,2:4.5,3:1.,4:0.},interpolation_type='SMOOTHERSTEP').outputs[0]
    col=s.n('ShaderNodeMixRGB',{0:f,1:(.002,.002,.0022,1),2:(.34,.335,.35,1)}).outputs[0]
    no=s.n('ShaderNodeTexNoise',{'Scale':1.3}).outputs[0];fl=s.end(s.pbr(col,0,.55))
    me=bpy.data.meshes.new('b');me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);me.materials.append(fl);S.collection.objects.link(bpy.data.objects.new('boden',me))
    # Lichtleisten an der Decke: nur in Spiegelungen sichtbar
    s=N('leiste');li=s.end(s.n('ShaderNodeEmission',{0:(1,.97,.98,1),1:.95}).outputs[0]);V=[];F=[]
    for k in range(17):
        x=-9+1.15*k;b=len(V);V+=[(x,-26,6.2),(x+.42,-26,6.2),(x+.42,18,6.2),(x,18,6.2)];F.append((b,b+3,b+2,b+1))
    me=bpy.data.meshes.new('l');me.from_pydata(V,[],F);me.materials.append(li);o=bpy.data.objects.new('leisten',me);S.collection.objects.link(o);o.visible_camera=False;o.visible_diffuse=False;o.visible_shadow=False
    a=area('soft',(-5.5,-gap,6.),(-4.2,-gap,0),7,13,260,(1,.97,.99));a.visible_glossy=False
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.0009,.0006,.0010,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
    S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.use_adaptive_sampling=True;C.adaptive_threshold=.04;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.transparent_max_bounces=10;C.caustics_reflective=C.caustics_refractive=False;C.sample_clamp_indirect=3
    S.use_nodes=False if hasattr(S,'use_nodes') else None
    try:S.compositing_node_group=None
    except Exception:pass
    S.render.use_border=False;S.render.film_transparent=False;S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.25;S.view_settings.gamma=1
    S.render.image_settings.file_format='PNG';c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);S.collection.objects.link(o);S.camera=o;c.sensor_fit='VERTICAL';c.sensor_height=24
    return S
def cam(S,loc,tgt,f,fs=5.6):
    o=S.camera;d=Vector(tgt)-Vector(loc);o.location=loc;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();o.data.lens=f;o.data.dof.use_dof=True;o.data.dof.focus_distance=d.length;o.data.dof.aperture_fstop=fs
G=2.75
V={'alle':((-9.6,1.3,1.75),(1.0,-2.95,.10),24),'bmw':((-2.6,1.5,1.05),(.45,.0,.55),19),'con':((-2.7,-1.35,1.0),(.45,-G,.52),19),'spt':((-2.5,-2*G+1.5,1.0),(.55,-2*G,.48),19),'emb':((-.62,.10,1.35),(.42,.0,.80),24),'lampe':((-1.5,-2*G+.95,.80),(.28,-2*G+.55,.55),34)}
if __name__=='__main__':
    q,spp,w,h=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);t=time.time();S=build(q);print('gebaut',round(time.time()-t,1),flush=True);S.cycles.samples=spp;S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100
    for v in sys.argv[5:]:
        t=time.time();cam(S,*V[v]);S.render.filepath=f'{HERE}/t_{v}.png';bpy.ops.render.render(write_still=True);print('T',v,round(time.time()-t,1),flush=True)
