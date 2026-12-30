# Edit 08 rendern: python anim8.py ziel samples b h [vor|rueck|j,j,j]   - zwei Prozesse teilen sich die Liste von beiden Enden
import sys,os,json,time,trio,flug,bpy
from mathutils import Vector
out=os.path.abspath(sys.argv[1]);spp,w,h=map(int,sys.argv[2:5]);mode=sys.argv[5];os.makedirs(out,exist_ok=True)
S=trio.build(1.);S.cycles.samples=spp;S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;S.render.motion_blur_shutter=.5
S.view_layers[0].use_pass_z=True
# Lichter je Auto regelbar machen (gemeinsame Materialien vorher trennen)
def root(o):
    while o.parent:o=o.parent
    return o
REG=[[],[],[]];cop={}
def wagen(o):
    r=root(o).matrix_world.translation.y;return min(range(3),key=lambda i:abs(r+i*flug.G))
used={}
for o in bpy.data.objects:
    if o.type not in('MESH','CURVE','FONT') or o.name in('boden','leisten') or not o.data:continue
    k=wagen(o)
    for sl in o.material_slots:
        m=sl.material
        if not m or not m.use_nodes or not any(n.type=='EMISSION' for n in m.node_tree.nodes):continue
        if (m.name,k) not in cop:
            c=m
            if m.name in used and used[m.name]!=k:c=m.copy()
            used.setdefault(m.name,k);cop[(m.name,k)]=c;t=c.node_tree
            for n in list(t.nodes):
                if n.type=='EMISSION':
                    i=n.inputs[1]
                    if i.is_linked:
                        q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';t.links.new(i.links[0].from_socket,q.inputs[0]);q.inputs[1].default_value=1.;t.links.new(q.outputs[0],i);REG[k].append((q.inputs[1],1.))
                    else:REG[k].append((i,i.default_value))
        c=cop[(m.name,k)]
        if c is not m:
            sl.link='OBJECT';sl.material=c
print('Lichter je Auto',[len(r) for r in REG],flush=True)
# Scheiben spiegeln das grosse Kantenlicht nicht (sonst weisse Flecken)
gl=[o for o in bpy.data.objects if o.type=='MESH' and any(m and any(k in m.name.lower() for k in('glass','glas','canopy','scheibe')) and 'lamp' not in m.name.lower() for m in o.data.materials)]
print('Glas',[(o.name,[m.name for m in o.data.materials if m]) for o in gl],flush=True)
co=bpy.data.collections.new('ohne_glas')
for o in gl:co.objects.link(o)
for x in co.collection_objects:x.light_linking.link_state='EXCLUDE'
for n in('kante','haube1'):
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name.startswith(n):o.light_linking.receiver_collection=co;print('verknuepft',o.name)
last=[None]*3
def bild(j):
    f=f'{out}/{j:04d}';t0=time.time();t=j/flug.FPS;L=flug.lights(t);wh=flug.pose(t)[3]
    for k in range(3):
        if last[k]!=L[k]:
            for s,b in REG[k]:s.default_value=b*L[k]
            last[k]=L[k]
    cam=S.camera;cam.animation_data_clear();cam.data.animation_data_clear();S.render.use_motion_blur=bool(wh);S.cycles.samples=spp if not wh else max(8,spp*7//12)
    if wh:
        for d in(-1,0,1):
            l,g,fo,_=flug.pose((j+d)/flug.FPS);trio.cam(S,l,g,fo);cam.keyframe_insert('location',frame=10+d);cam.keyframe_insert('rotation_euler',frame=10+d);cam.data.keyframe_insert('lens',frame=10+d)
        S.frame_set(10)
    l,g,fo,_=flug.pose(t)
    if not wh:trio.cam(S,l,g,fo)
    im=S.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='DWAA';S.render.filepath=f+'.exr';bpy.ops.render.render(write_still=True)
    im.media_type='IMAGE';im.file_format='PNG';im.color_mode='RGB';im.color_depth='16';bpy.data.images['Render Result'].save_render(f+'.png',scene=S)
    json.dump({'cam':list(cam.matrix_world.translation),'rot':[list(r) for r in cam.matrix_world.to_3x3()],'f':fo,'wh':bool(wh)},open(f+'.json','w'));print('T',j,int(wh),round(time.time()-t0,1),flush=True)
if mode in('vor','rueck'):
    J=flug.todo();J=[j for j in J if not flug.pose(j/flug.FPS)[3]]+[j for j in J if flug.pose(j/flug.FPS)[3]]
    for j in(J if mode=='vor' else J[::-1]):
        f=f'{out}/{j:04d}'
        if os.path.exists(f+'.json'):continue
        try:os.close(os.open(f+'.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError:continue
        bild(j)
else:
    for j in map(int,mode.split(',')):bild(j)
