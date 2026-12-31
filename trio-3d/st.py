# Studio: ein Auto hell ansehen.  python st.py q auto ansichten...
import sys,trio,bpy
G=trio.G;S=trio.build(float(sys.argv[1]));v=sys.argv[2]
Y={'bmw':0,'por':-G,'spt':-2*G-.05}[v];L={'bmw':4.38,'por':4.53,'spt':5.14}[v]
def kids(o):
    r=[o]
    for c in o.children:r+=kids(c)
    return r
for k in('bmw','por','spt'):
    if k!=v:
        for o in kids(bpy.data.objects[k]):o.hide_render=True
for n in('leisten','soft'):bpy.data.objects[n].hide_render=True
s=trio.N('b2');fl=s.end(s.pbr((.20,.20,.21),0,.6));bpy.data.objects['boden'].data.materials[0]=fl
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.165,.175,1)
for i,(l,sx,sy,p) in enumerate((((2.2,Y,5),5,2.2,420),((-6,Y+5,3),3,3,260),((9,Y+4,3),3,3,260),((2,Y+9,2.5),7,1,240))):trio.area(f'a{i}',l,(2.2,Y,.6),sx,sy,p)
S.view_settings.exposure=.6;S.cycles.samples=24;S.render.resolution_x=720;S.render.resolution_y=480;S.render.resolution_percentage=100
K={'k':((L+.3,Y+2.6,2.1),(3.3,Y,.88),52),'d':((-1.2,Y+1.9,.75),(.30,Y+.80,.48),75),'v':((-3.9,Y+3.3,1.35),(1.55,Y+.05,.52),62),'h':((8.0,Y+3.6,1.75),(3.1,Y+.1,.62),60),'s':((L/2,Y+11,.9),(L/2,Y,.62),76),'f':((-4.6,Y,1.6),(1.,Y,.58),56),'l':((-1.0,Y+1.55,1.0),(.42,Y+.60,.58),44),'r':((L+3.0,Y,1.1),(L-.2,Y,.62),50),'x':(({'bmw':.77,'por':1.0,'spt':1.0}[v],Y+4.5,.6),({'bmw':.77,'por':1.0,'spt':1.0}[v],Y+.9,.36),105),'y':((L-1.2,Y+4.5,.6),(L-1.2,Y+.9,.36),105),'t':((L+1.4,Y+1.3,1.0),(L-.2,Y+.55,.75),50),'e':((-1.0,Y+.05,1.1),(.25,Y,.62),50)}
for n in sys.argv[3:]:
    l,t,f=K[n];trio.cam(S,l,t,f,16);S.render.filepath=f'{trio.HERE}/q_{v}_{n}.png';bpy.ops.render.render(write_still=True)
