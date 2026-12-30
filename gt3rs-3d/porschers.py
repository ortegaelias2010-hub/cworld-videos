import sys,bpy,trio,p911rs as p911,math
from mathutils import Vector
from scene import N,mesh,text
import numpy as np,wappen
from geo import *
def paintp(M):
    s=N('x_paintp');sat=dict(**{'Coat Weight':.30,'Coat Roughness':.30,'Coat IOR':1.5})
    k=s.pbr((.0105,.0105,.0118),0,.40,**sat);g=s.pbr((.004,.004,.0045),0,.42,**{'Coat Weight':.25,'Coat Roughness':.12})
    k=s.mix(s.below(s.at('dach'),0.),k,g);M['paintp']=s.end(s.mix(s.below(s.at('seam'),.0016),k,s.pbr((.001,.001,.001),0,.7)))
    s=N('x_paintq');M['paint']=s.end(s.pbr((.0105,.0105,.0118),0,.40,**sat))
    s=N('x_poliert');M['poliert']=s.end(s.pbr((.055,.055,.060),1,.24));s=N('x_sattel');M['sattel']=s.end(s.pbr((.30,.006,.004),0,.2,**{'Coat Weight':1.}))
    s=N('x_rueckrot');M['rueckrot']=s.end(s.pbr((.22,.004,.006),0,.12,**{'Emission Color':(1,.03,.02,1),'Emission Strength':.10}))
    s=N('x_lampgrund');M['lampgrund']=s.end(s.pbr((.20,.205,.215),1,.22))
    s=N('x_grille');v=s.n('ShaderNodeTexBrick',{'Vector':s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeTexCoord').outputs['Object']}).outputs[1],'Scale':1.}) if 0 else None;M['grille']=s.end(s.pbr((.0035,.0035,.004),0,.5))
def pglas(M):
    s=N('x_pglas');M['pglas']=s.end(s.mix(s.below(s.at('rand'),.012),M_glas(s),s.pbr((.002,.002,.002),0,.18)))
def M_glas(s):return s.mix(s.n('ShaderNodeFresnel',{0:1.5}).outputs[0],s.n('ShaderNodeBsdfTransparent',{0:(.10,.105,.11,1)}).outputs[0],s.n('ShaderNodeBsdfGlossy',{0:(.9,.9,.9,1),'Roughness':.01}).outputs[0])
import subprocess
SCHR='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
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
    def seite():      # Schriftzug auf den Tueren: Balken, schwarzer Rand, Lackrand, schwarze Fuellung
        m2=N('x_band');m2=m2.end(m2.pbr((.003,.003,.0035),0,.55))
        gx,gz=np.meshgrid(np.linspace(-.72,.72,90),np.linspace(-.036,.036,8),indexing='ij');B=np.c_[gx.ravel(),gz.ravel()];BF=grid(np.zeros((90,8,3)))[1]
        for nm,(Q,FF),m,h in(('band',(B,BF),m2,.0010),('gt3rs',netz('GT3 RS',1.06,.118,.36,.010),m2,.0016),('gt3rl',netz('GT3 RS',1.044,.104,.36,.002),M['paint'],.0022),('gt3ri',netz('GT3 RS',1.030,.090,.36,-.006),m2,.0028)):
            for sg in(1,-1):
                V=[]
                for a,b in Q:
                    x=(2.285 if nm=='band' else 2.32)-sg*a;z=(.345 if nm=='band' else .366)+b+.034*(x-2.285);ok,l,n,_=K.ray_cast(Vector((x,1.6*sg,z)),Vector((0,-sg,0)));V.append(tuple(l+n*h) if ok else (x,.9*sg,z))
                o.append(mesh(f'p_{nm}{sg}',np.array(V),FF if sg>0 else FF[:,::-1],m,{},False))
    def netz(t,w,h,shear=0.,dick=.004,ab=1.02):
        cu=bpy.data.curves.new('nt','FONT');cu.body=t;cu.size=.2;cu.font=bpy.data.fonts.load(SCHR,check_existing=True);cu.shear=shear;cu.offset=dick;cu.space_character=ab;cu.resolution_u=5;ob_=bpy.data.objects.new('nt',cu);bpy.context.scene.collection.objects.link(ob_);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(ob_);me.calc_loop_triangles();T=np.array([v.co[:2] for v in me.vertices]);F=np.array([t.vertices for t in me.loop_triangles]);T-=(T.min(0)+T.max(0))/2;return T/np.ptp(T,axis=0)*[w,h],F
    def fluegel():     # PORSCHE oben und unten auf der Klappe, GT3 RS auf den Endplatten
        s=N('x_deko2');m=s.end(s.pbr((.30,.30,.315),.6,.28));T,F=netz('PORSCHE',1.50,.125);W=bpy.data.objects['p_klappe']
        for nm,x0,sz in(('o',4.365,1),('u',4.375,-1)):
            V=[]
            for a,b in T:
                x_=x0-sz*b;ok,l,n,_=W.ray_cast(Vector((x_,a,1.28+.6*sz)),Vector((0,0,-sz)));V.append((l.x,l.y,l.z+.0015*sz) if ok else (x_,a,1.25))
            o.append(mesh('p_gt3rs_'+nm,np.array(V),F if sz>0 else F[:,::-1],m,{},False))
        T,F=netz('GT3 RS',.200,.034,.36)
        for sg in(1,-1):
            a,b=T[:,0],T[:,1];V=np.c_[4.265-sg*a,np.full(len(T),sg*.9375),1.248+b-sg*a*.10];o.append(mesh(f'p_gt3rs_e{sg}',V,F if sg>0 else F[:,::-1],m,{},False))
    def schrift(t,z,h,ab,sp=1.):
        w=ab*(len(t)-1)
        for i,ch in enumerate(t):
            if ch==' ':continue
            l,n=treffer(-w/2+ab*i,z);b=text(ch,l+n*.0005,(0,0,0),h,sm,.0022);b.rotation_euler=(math.radians(90)-math.asin(max(-1,min(1,n.z))),0,math.atan2(n.y,n.x)+math.radians(90));o.append(b)
    def heck(t,w,h,z0,mat,sh=0.):
        T,F=netz(t,w,h,sh,.0 if sh else .003,1.45 if not sh else 1.0);V=[]
        for a,b in T:
            best=None
            for on in('p_karosse','p_rueckin'):
                ok,l,n,_=bpy.data.objects[on].ray_cast(Vector((6,a,z0+b)),Vector((-1,0,0)))
                if ok and (best is None or l.x>best.x):best=l
            V.append((best.x+.006,a,z0+b) if best else (4.40,a,z0+b))
        o.append(mesh('p_'+t.replace(' ','')+'_h',np.array(V),F,mat,{},False))
    heck('PORSCHE',.56,.021,.7485,M['redlow']);s=N('x_schw');heck('GT3 RS',.235,.024,.706,s.end(s.pbr((.004,.004,.004),0,.15)),.36);seite();fluegel()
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
    for m in bpy.data.materials:
        if m.use_nodes and m.name.startswith('x_paint'):
            for n in m.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED' and abs(n.inputs[0].default_value[0]-.0105)<1e-4:n.inputs[0].default_value=(.13,.15,.175,1)
    s=N('b');fl=s.end(s.pbr((.20,.20,.21),0,.6));me=bpy.data.meshes.new('b');me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);me.materials.append(fl);S.collection.objects.link(bpy.data.objects.new('boden',me))
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.16,.165,.175,1)
    for i,(l,sx,sy,p) in enumerate((((2.2,0,5),5,2.2,420),((-6,5,3),3,3,260),((9,4,3),3,3,260),((2,9,2.5),7,1,240))):trio.area(f'a{i}',l,(2.2,0,.6),sx,sy,p)
    S.render.engine='CYCLES';C=S.cycles;C.samples=40;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.transparent_max_bounces=10;S.view_settings.view_transform='AgX';S.view_settings.exposure=.6
    c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);S.collection.objects.link(o);S.camera=o;c.sensor_fit='VERTICAL';c.sensor_height=24;S.render.image_settings.file_format='PNG'
    K={'o':((6.4,2.6,1.75),(4.05,.25,1.02),55,(720,480)),'n':((-.55,-.35,1.55),(.75,.27,.72),50,(720,480)),'v':((-3.9,3.3,1.35),(1.55,.05,.52),62,(720,480)),'h':((8.0,3.6,1.75),(3.1,.1,.62),60,(720,480)),'s':((2.27,13,.9),(2.27,0,.72),78,(720,480)),'f':((-4.6,0,1.75),(1.,0,.62),56,(720,480)),'l':((-1.0,1.35,1.05),(.45,.68,.68),75,(720,480)),'r':((5.9,.0,1.1),(4.3,0,.62),30,(720,480)),'w':((-.55,.12,.95),(.17,.0,.50),60,(720,480)),'x':((3.75,4.2,.62),(3.45,.9,.37),110,(720,480)),'d':((2.6,3.6,1.5),(3.35,.6,.65),40,(720,480))}
    for v in sys.argv[2:]:
        l,t,f,(W,H)=K[v];S.render.resolution_x=W;S.render.resolution_y=H;trio.cam(S,l,t,f,16);S.render.filepath=f'{trio.HERE}/r_{v}.png';bpy.ops.render.render(write_still=True)
