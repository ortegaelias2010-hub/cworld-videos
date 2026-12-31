# Modell aus der Fotokamera:  python vgl911.py q S Q R H   -> Foto oben, Modell unten
import sys,bpy,trio,math,cv2,numpy as np,kam911
import porschers as po
from mathutils import Matrix,Vector
from scene import N
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;M=trio.black();po.put(M,float(sys.argv[1]))
for m in bpy.data.materials:
    if m.use_nodes and m.name.startswith('x_paint'):
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED' and abs(n.inputs[0].default_value[0]-.0105)<1e-4:n.inputs[0].default_value=(.13,.135,.14,1)
s=N('b');fl=s.end(s.pbr((.16,.15,.14),0,.8));me=bpy.data.meshes.new('b');me.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);me.materials.append(fl);S.collection.objects.link(bpy.data.objects.new('boden',me))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;t=w.node_tree;e=t.nodes.new('ShaderNodeTexEnvironment')
import glob
hd=sorted(glob.glob(trio.HERE+'/../ph/**/*.hdr',recursive=True)+glob.glob(trio.HERE+'/../ph/**/*.exr',recursive=True));hd=[h for h in hd if h.endswith('.hdr') or 'puresky' in h or 'k.exr' in h] or hd;print('HDRI',hd[:4])
e.image=bpy.data.images.load(hd[0]);t.links.new(e.outputs[0],t.nodes['Background'].inputs[0]);t.nodes['Background'].inputs[1].default_value=float(1.0)
S.render.engine='CYCLES';C=S.cycles;C.samples=10;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;S.view_settings.view_transform='AgX';S.view_settings.exposure=.5
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('cam',c);S.collection.objects.link(o);S.camera=o;c.sensor_fit='HORIZONTAL';c.sensor_width=36
K=np.load('kam911.npz')
for k in sys.argv[2:]:
    f,_,(x0,y0,x1,y1),_,_=kam911.D[k];p=K[k];c0=Vector(p[:3]);d=(Vector(p[3:6])-c0).normalized();r=d.cross(Vector((0,0,1))).normalized();u=r.cross(d);ro=p[7];r,u=r*math.cos(ro)+u*math.sin(ro),u*math.cos(ro)-r*math.sin(ro)
    o.matrix_world=Matrix.Translation(c0)@Matrix((r,u,-d)).transposed().to_4x4();W,H=x1-x0,y1-y0;c.lens=p[6]*1000/W*36;mx,my=kam911.mitte(k);c.shift_x=((x0+x1)/2-mx)/W;c.shift_y=-((y0+y1)/2-my)/W
    S.render.resolution_x=W;S.render.resolution_y=H;S.render.resolution_percentage=100;S.render.filepath=f'{trio.HERE}/g_{k}.png';bpy.ops.render.render(write_still=True)
    a=cv2.imread('../rsref/'+f)[y0:y1,x0:x1];b=cv2.imread(f'g_{k}.png');cv2.imwrite(f'gg_{k}.png',np.vstack([a,b]))
