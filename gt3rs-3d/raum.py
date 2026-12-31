# Edit 09: Porsche faellt auf TON 618 zu.  python raum.py ziel spp b h shot:u ...
import sys,os,time,math,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','n9'))
import bpy,trio,loch,OpenEXR,cv2
from trio import N,mesh,area,RED
from mathutils import Matrix,Vector
NRM=(-.14,.42,.9);C0=Vector((2.25,0,.62));rad=math.radians
sm=lambda x:x*x*(3-2*x)
def sw(a):return np.repeat((a@np.array([.30,.55,.15],a.dtype))[...,None],3,-1)      # TON 618 schwarz-weiss
def himmel(D,H,nr,t,px):b=sw(loch.sky(D,H,nr,t,px));b=b*b/(b+.11);return .80*b/(1+.22*b)
def rot(y,p,r):return Matrix.Rotation(rad(y),4,'Z')@Matrix.Rotation(rad(p),4,'Y')@Matrix.Rotation(rad(r),4,'X')
def shot(k,u):
    """-> Wagenmatrix, Kameraort, Ziel, Rollen, Brennweite, Blende, Richtung Loch, Normale, Licht 0..1"""
    l=lambda a,b:a+(b-a)*u
    if k=='a':   # freier Fall: erst nach oben schauen, dann stuerzt er vorbei
        z=52*(1-u)**1.25-6.5*u;car=Matrix.Translation((9-2.6*u,.3+.9*math.sin(3*u),z))@rot(200*u+15,80-250*u,60+300*u)
        e=rad(np.interp(u,[0,.35,.7,1],[78,66,34,2]));d=(math.cos(e),0,math.sin(e));return car,(0,0,0),d,0,26,8,(1,-.05,.02),NRM,1
    if k=='b':return Matrix.Translation((0,0,l(.12,-.10)))@rot(l(4,-3),l(-9,-12),l(7,10)),(-5.9,l(2.9,2.6),l(.55,.45)),(0,l(.02,.08),l(.10,.05)),l(-3,-5),30,5.6,(1,-.34,.13),NRM,1
    if k=='c':return Matrix.Translation((0,0,0))@rot(0,-6,l(5,8)),(-4.25,l(1.75,1.62),l(.34,.28)),(-1.80,l(.60,.64),.02),l(8,5),38,2.8,(1,-.52,.20),NRM,1
    if k=='d':return rot(180,l(5,8),l(-6,-9)),(-4.6,l(-1.9,-1.7),l(.95,.85)),(-2.0,l(-.30,-.25),l(.18,.16)),l(6,3),30,4,(1,.36,.16),(.14,-.42,.9),1
    if k=='e':return Matrix.Translation((l(-.5,.7),0,l(.45,-.45)))@rot(180,l(12,15),l(2,5)),(0,-19,l(-.6,-.3)),(0,0,l(.15,0)),0,l(44,48),8,(.02,1,.03),(-.42,-.16,.9),1
def build(q=1.):
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M=trio.black();import porschers as porsche;e=trio.holder('por',porsche.put(M,q),1.,(0,0,0));w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True
    e.matrix_world=Matrix.Identity(4);bpy.context.view_layer.update();p=bpy.data.objects.new('dreh',None);S.collection.objects.link(p);e.parent=p;e.matrix_parent_inverse=Matrix.Identity(4);e.matrix_basis=Matrix.Translation(-C0)
    # Unterboden, weil man ihn beim Fallen sieht
    me=bpy.data.meshes.new('ub');X=[(.35,.60),(.95,.62),(1.0,.60),(1.75,.62),(1.85,.80),(3.0,.80),(3.1,.60),(3.9,.58),(4.35,.62)];V=[];F=[]
    for x,y in X:V+=[(x,-y,.165),(x,y,.165)]
    for i in range(len(X)-1):F.append((2*i,2*i+1,2*i+3,2*i+2))
    me.from_pydata(V,[],F);me.materials.append(M['trim']);o=bpy.data.objects.new('ub',me);S.collection.objects.link(o);o.parent=e
    S.render.engine='CYCLES';C=S.cycles;C.device='CPU';C.use_adaptive_sampling=True;C.adaptive_threshold=.03;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.transparent_max_bounces=10;C.caustics_reflective=C.caustics_refractive=False;C.sample_clamp_indirect=3
    S.render.film_transparent=True;C.film_transparent_glass=False;S.render.use_persistent_data=True;S.view_settings.view_transform='Raw'
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);S.collection.objects.link(o);S.camera=o;c.sensor_fit='VERTICAL';c.sensor_height=24
    t=w.node_tree;en=t.nodes.new('ShaderNodeTexEnvironment');en.name='ENV';t.links.new(en.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=1.8
    for nm,sx,sy,pw in(('kante',6,1.2,520),('fuell',5,3,210)):
        L=bpy.data.lights.new(nm,'AREA');L.shape='RECTANGLE';L.size=sx;L.size_y=sy;L.energy=pw;L.color=(1,1,1);lo=bpy.data.objects.new(nm,L);S.collection.objects.link(lo);lo.visible_camera=False
    REG=[]
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type=='EMISSION' and not n.inputs[1].is_linked:REG.append((n.inputs[1],n.inputs[1].default_value))
    return S,p,REG
def env(S,H,nr,k,B=9.):
    f=f'{trio.HERE}/env_{k}.exr';h,w=768,1536;y,x=np.mgrid[0:h,0:w];ph=-((x+.5)/w-.5)*2*np.pi;th=(.5-(y+.5)/h)*np.pi;d=np.stack([np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),np.sin(th)],-1)
    a=sw(loch.sky(d,H,nr,0,4e-3,False,B)).astype(np.float32);OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':a}).write(f)
    n=S.world.node_tree.nodes['ENV'];n.image=bpy.data.images.load(f,check_existing=False);n.image.colorspace_settings.name='Linear Rec.709'
def setz(S,p,REG,k,u):
    car,l,t,ro,f,fs,H,nr,li=shot(k,u);p.matrix_world=car;o=S.camera;d=Vector(t)-Vector(l) if k!='a' else Vector(t);o.matrix_world=Matrix.Translation(l)@d.to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(rad(ro),4,'Z');o.data.lens=f;o.data.dof.use_dof=k!='a';bpy.context.view_layer.update();o.data.dof.focus_distance=d.length;o.data.dof.aperture_fstop=fs
    m=car.translation;v=(Vector(l)-m).normalized() if k!='a' else (Vector(l)-m).normalized();up=Vector((0,0,1));se=v.cross(up).normalized()
    for nm,q in(('kante',m-v*4.2+up*3.6+se*1.5),('fuell',m+v*5.5+up*3.4-se*3.5)):bpy.data.objects[nm].matrix_world=Matrix.Translation(q)@(m-q).to_track_quat('-Z','Y').to_matrix().to_4x4()
    for s,b in REG:s.default_value=b*li
    return H,nr
def tone(x,a=1.):
    h=x.shape[0];b=x.copy()
    for s,g in((h/300,.10),(h/70,.08),(h/22,.07)):b+=g*cv2.GaussianBlur(np.minimum(x,30),(0,0),s)
    b=b*b/(b+.010);y=1-np.exp(-b*a*1.15);L=y.mean(-1,keepdims=True);return (y.clip(0,1)**(1/2.2))
if __name__=='__main__':
    out,spp,w,h=sys.argv[1],*map(int,sys.argv[2:5]);S,p,REG=build();S.cycles.samples=spp;S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;os.makedirs(out,exist_ok=True);im=S.render.image_settings;im.file_format='OPEN_EXR';im.color_mode='RGBA';im.color_depth='16';last=None
    for a in sys.argv[5:]:
        k,u=a.split(':');u=float(u);t=time.time();H,nr=setz(S,p,REG,k,u)
        if k!=last:env(S,H,nr,k);last=k
        f=f'{os.path.abspath(out)}/{k}_{u:.2f}';S.render.filepath=f+'.exr';bpy.ops.render.render(write_still=True);c=np.array(OpenEXR.File(f+'.exr').channels()['RGBA'].pixels,np.float32);R=np.array(S.camera.matrix_world.to_3x3());D,px=loch.rays(w,h,S.camera.data.lens,R)
        bg=himmel(D,H,nr,0,px);x=c[...,:3]+bg*(1-c[...,3:]);cv2.imwrite(f+'.png',(tone(x)[...,::-1]*255+.5).astype(np.uint8));print('T',a,round(time.time()-t,1),flush=True)
