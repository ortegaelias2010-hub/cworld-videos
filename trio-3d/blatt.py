import sys,trio,bpy
G=trio.G
S=trio.build(.6);S.cycles.samples=32;S.render.resolution_x=720;S.render.resolution_y=480;S.render.resolution_percentage=100;S.view_settings.exposure=1.5
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.035,.035,.038,1)
a=trio.area('voll',(2,-G,9),(2,-G,0),16,16,900);a.visible_glossy=False
L={'bmw':(0,3.24),'con':(-G,4.36),'spt':(-2*G-.05,5.1)}
H={'bmw':['bmw'],'con':['con'],'spt':['spt']}
def kids(o):
    r=[o]
    for c in o.children:r+=kids(c)
    return r
for v in sys.argv[1:]:
    y,l=L[v];l=4.4 if v=='bmw' else l
    for k in L:
        for o in kids(bpy.data.objects[k]):
            if 'License' not in o.name:o.hide_render=k!=v
    for n,(loc,t,f) in {'v':((-4.2,y+3.4,1.35),(l*.40,y,.55),30),'h':((l+4.2,y+3.4,1.5),(l*.60,y,.60),30),'s':((l/2,y+8.5,.95),(l/2,y,.62),34),'l':((-1.7,y+1.25,.95),(.4,y+.5,.58),34)}.items():
        trio.cam(S,loc,t,f,16);S.render.filepath=f'{trio.HERE}/b_{v}_{n}.png';bpy.ops.render.render(write_still=True)
