import sys,time,bpy;from scene import *
views={'fq':((-3.6,-3.6,1.35),(2.1,0,.5),42),'side':((2.55,-11,.9),(2.55,0,.55),40),'rq':((9.0,-3.6,1.7),(3.0,0,.5),42),'front':((-5.5,0,.95),(1,0,.52),42),'fc':((-1.6,-1.9,.95),(.55,-.55,.50),42),'top':((2.55,-.01,11),(2.55,0,0),40),'rear':((9.6,0,1.1),(4,0,.5),42),'refA':((-2.6,-3.9,1.45),(2.0,-.15,.50),38)}
q,spp,w,h=float(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);S=make(q,w,h,spp,100)
for v in sys.argv[5:]:
    t=time.time();cam(S,*views[v]);S.render.filepath=f't_{v}.png';bpy.ops.render.render(write_still=True);print('T',v,round(time.time()-t,1),flush=True)
