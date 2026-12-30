import sys,trio,flug,numpy as np,bpy
from mathutils import Vector
S=trio.build(.4);S.cycles.samples=16;S.render.resolution_x=270;S.render.resolution_y=480;S.render.resolution_percentage=100
r=int(sys.argv[1])
for i,x in enumerate(flug.P):
    if i%2!=r:continue
    e=flug.P[i+1][0] if i+1<len(flug.P) else 30;t=(x[0]+(e-x[0])*.55)*flug.T;l,g,f,_=flug.pose(t);trio.cam(S,l,g,f);S.render.filepath=f'{trio.HERE}/s_{i:02d}.png';bpy.ops.render.render(write_still=True)
