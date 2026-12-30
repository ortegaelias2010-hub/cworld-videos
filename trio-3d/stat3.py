import sys,trio,flug,bpy
S=trio.build(1.);S.cycles.samples=32;S.render.resolution_x=720;S.render.resolution_y=1080;S.render.resolution_percentage=100
for i in map(int,sys.argv[1:]):
    x=flug.P[i];e=flug.P[i+1][0] if i+1<len(flug.P) else 30;t=(x[0]+(e-x[0])*.55)*flug.T;l,g,f,_=flug.pose(t);trio.cam(S,l,g,f);S.render.filepath=f'{trio.HERE}/s_{i:02d}.png';bpy.ops.render.render(write_still=True)
