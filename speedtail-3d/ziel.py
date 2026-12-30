import sys,time,json;from scene import *
q,spp,w,h=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);t=time.time();S=make(q,w,h,spp,100);print('T bau',round(time.time()-t,1),flush=True)
c=((-8.2,-6.1,1.10),(2.15,-.02,.72),45);cam(S,*c);bpy.context.view_layer.update();S.render.filepath=os.path.abspath('z.exr') if 'os' in globals() else __import__('os').path.abspath('z.exr');t=time.time();bpy.ops.render.render(write_still=True);print('T bild',round(time.time()-t,1))
json.dump({'cam':list(S.camera.location),'rot':[list(r) for r in S.camera.matrix_world.to_3x3()],'f':c[2],'focus':(Vector(c[0])-Vector(c[1])).length},open('z.json','w'))
