import sys,bpy,trio,p911,math
from mathutils import Vector
from scene import N,mesh,text
import numpy as np,wappen
from geo import *
def paintp(M):
    s=N('x_paintp');sat=dict(**{'Coat Weight':.30,'Coat Roughness':.30,'Coat IOR':1.5})
    k=s.pbr((.0105,.0105,.0118),0,.40,**sat);g=s.pbr((.003,.003,.0035),0,.05,**{'Coat Weight':1.,'Coat Roughness':.02})
    k=s.mix(s.below(s.at('dach'),0.),k,g);M['paintp']=s.end(s.mix(s.below(s.at('seam'),.0016),k,s.pbr((.001,.001,.001),0,.7)))
    s=N('x_paintq');M['paint']=s.end(s.pbr((.0105,.0105,.0118),0,.40,**sat))
    s=N('x_poliert');M['poliert']=s.end(s.pbr((.56,.565,.58),1,.17))
    s=N('x_rueckrot');M['rueckrot']=s.end(s.pbr((.22,.004,.006),0,.12,**{'Emission Color':(1,.03,.02,1),'Emission Strength':.10}))
    s=N('x_grille');v=s.n('ShaderNodeTexBrick',{'Vector':s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeTexCoord').outputs['Object']}).outputs[1],'Scale':1.}) if 0 else None;M['grille']=s.end(s.pbr((.0035,.0035,.004),0,.5))
def pglas(M):
    s=N('x_pglas');M['pglas']=s.end(s.mix(s.below(s.at('rand'),.012),M_glas(s),s.pbr((.002,.002,.002),0,.18)))
def M_glas(s):return s.mix(s.n('ShaderNodeFresnel',{0:1.5}).outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.10,.105,.11,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{0:(.9,.9,.9,1),'Roughness':.01}).outputs[0])
def put(M,q):
    M=dict(M);paintp(M);pglas(M);o=[];s=N('x_plinse');M['plinse']=s.end(s.mix(s.n('ShaderNodeMath',{0:s.n('ShaderNodeFresnel',{0:1.4}).outputs[0],1:.35},operation='MULTIPLY').outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.85,.85,.87,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{0:(1,1,1,1),'Roughness':.02}).outputs[0]))
    for n,v in p911.build(q).items():
        if n=='_dbg':continue
        V,F,mt,A,mir=v;o.append(mesh('p_'+n,V,F,M[mt],A,mir))
    bpy.context.view_layer.update();K=bpy.data.objects['p_karosse']
    # Schriften folgen der Heckflaeche
    s=N('x_schrift');sm=s.end(s.pbr((.16,.16,.17),1,.25))
    def treffer(y,z):
        ok,l,n,_=K.ray_cast(Vector((6,y,z)),Vector((-1,0,0)));return l,n
    def schrift(t,z,h,ab,sp=1.):
        w=ab*(len(t)-1)
        for i,ch in enumerate(t):
            if ch==' ':continue
            l,n=treffer(-w/2+ab*i,z);b=text(ch,l+n*.0005,(0,0,0),h,sm,.0022);b.rotation_euler=(math.radians(90)-math.asin(max(-1,min(1,n.z))),0,math.atan2(n.y,n.x)+math.radians(90));o.append(b)
    schrift('PORSCHE',.693,.032,.070);schrift('turbo S',.640,.036,.0215)
    # Wappen auf der Haube
    P=[];U=[];nu,nv=41,53;B,L=.031,.042
    for i in range(nu):
        for j in range(nv):
            u,v=-.53+1.06*i/(nu-1),-.70+1.36*j/(nv-1);y=-u*B;x=.155+v*L*.80
            ok,l,n,_=K.ray_cast(Vector((x,y+1e-5,1.5)),Vector((0,0,-1)));P.append(tuple(l+n*.0022));U.append((u,v))
    P=np.array(P);U=np.array(U);V,F=grid(P.reshape(nu,nv,3))
    if np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])[2]<0:F=F[:,::-1]
    V,F,A,E=clip(V,F,{'wu':(U[:,0]+.53)/1.06,'wv':(U[:,1]+.70)/1.36},-poly(wappen.FORM,U[:,0],U[:,1]))
    wappen.bild(trio.HERE+'/wappen.png');s=N('x_wappen');im=bpy.data.images.load(trio.HERE+'/wappen.png');im.reload();tx=s.n('ShaderNodeTexImage',{0:s.n('ShaderNodeCombineXYZ',{0:s.at('wu'),1:s.at('wv')}).outputs[0]});tx.image=im
    M['wappen']=s.end(s.pbr(tx.outputs[0],.75,.24));o.append(mesh('p_wappen',V,F,M['wappen'],A,False));o.append(mesh('p_wrand',*wall(V,E,np.array([0,0,-.004])),M['chrome'],{},False))
    return o
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M=trio.black();q=float(sys.argv[1]);put(M,q)
    s=N('b');fl=s.end(s.pbr((.20,.20,.21),0,.6));me=bpy.data.meshes.new('b');me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);me.materials.append(fl);S.collection.objects.link(bpy.data.objects.new('boden',me))
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.165,.175,1)
    for i,(l,sx,sy,p) in enumerate((((2.2,0,5),5,2.2,420),((-6,5,3),3,3,260),((9,4,3),3,3,260),((2,9,2.5),7,1,240))):trio.area(f'a{i}',l,(2.2,0,.6),sx,sy,p)
    S.render.engine='CYCLES';C=S.cycles;C.samples=40;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.transparent_max_bounces=10;S.view_settings.view_transform='AgX';S.view_settings.exposure=.6
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);S.collection.objects.link(o);S.camera=o;c.sensor_fit='VERTICAL';c.sensor_height=24;S.render.image_settings.file_format='PNG'
    K={'v':((-3.9,3.3,1.35),(1.55,.05,.52),62,(720,480)),'h':((8.0,3.6,1.75),(3.1,.1,.62),60,(720,480)),'s':((2.27,11,.9),(2.27,0,.62),82,(720,480)),'f':((-4.6,0,1.75),(1.,0,.62),56,(720,480)),'l':((-1.0,1.55,1.05),(.42,.60,.60),44,(720,480)),'r':((5.9,.0,1.1),(4.3,0,.62),30,(720,480)),'w':((-.55,.12,.95),(.17,.0,.50),60,(720,480)),'x':((3.75,4.2,.62),(3.45,.9,.37),110,(720,480)),'d':((2.6,3.6,1.5),(3.35,.6,.65),40,(720,480))}
    for v in sys.argv[2:]:
        l,t,f,(W,H)=K[v];S.render.resolution_x=W;S.render.resolution_y=H;trio.cam(S,l,t,f,16);S.render.filepath=f'{trio.HERE}/p_{v}.png';bpy.ops.render.render(write_still=True)
