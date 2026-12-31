import sys,time,json;from scene import *
V={'hero':((-7.4,-4.6,1.10),(1.95,-.02,.80),39),'side':((2.4,-9.8,.85),(2.55,0,.60),30),'rear':((11.6,-3.9,1.5),(3.75,-.05,.80),38),'lamp':((-1.55,-1.55,.86),(.28,-.45,.53),46),'wheel':((.30,-3.0,.55),(1.05,-.9,.42),42),'nose':((-3.6,-.0,.75),(.6,0,.58),36)}
q,spp,w,h=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);S=make(q,w,h,spp,100)
for v in sys.argv[5:]:
    t=time.time();cam(S,*V[v]);bpy.context.view_layer.update();S.render.filepath=f'x_{v}.exr';bpy.ops.render.render(write_still=True)
    json.dump({'cam':list(S.camera.location),'rot':[list(r) for r in S.camera.matrix_world.to_3x3()],'f':V[v][2],'focus':(Vector(V[v][0])-Vector(V[v][1])).length},open(f'x_{v}.json','w'));print('T',v,round(time.time()-t,1),flush=True)
