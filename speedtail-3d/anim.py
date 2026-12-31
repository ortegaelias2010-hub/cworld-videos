import sys,time,json,os;from scene import *;from plan import *
out,q,spp,w,h,mode=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]
os.makedirs(out,exist_ok=True);S=make(q,w,h,spp,100)
for n in (sys.argv[7:] or SH):
    C=cams(n);I=[len(C)//2] if mode=='mid' else range(len(C))
    for i in I:
        f=os.path.abspath(f'{out}/{n}_{i:03d}')
        if os.path.exists(f+'.json'):continue
        t=time.time();cam(S,*C[i]);bpy.context.view_layer.update();S.render.filepath=f+'.exr';bpy.ops.render.render(write_still=True)
        json.dump({'cam':list(S.camera.location),'rot':[list(r) for r in S.camera.matrix_world.to_3x3()],'f':C[i][2],'focus':(Vector(C[i][0])-Vector(C[i][1])).length},open(f+'.json','w'));print('T',n,i,round(time.time()-t,1),flush=True)
open(out+'/fertig','w').write('ok')
