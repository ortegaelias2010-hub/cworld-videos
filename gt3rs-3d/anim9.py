# python anim9.py ziel spp b h vor|rueck : zwei Prozesse teilen sich die Liste von beiden Enden
import sys,os,time,json,raum,plan9,numpy as np,bpy
out=os.path.abspath(sys.argv[1]);spp,w,h=map(int,sys.argv[2:5]);os.makedirs(out,exist_ok=True)
S,p,REG=raum.build();S.cycles.samples=spp;S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;S.view_layers[0].use_pass_z=True
im=S.render.image_settings;im.media_type='MULTI_LAYER_IMAGE';im.file_format='OPEN_EXR_MULTILAYER';im.color_depth='16';im.exr_codec='DWAA';last=None
J=plan9.todo();J=J if sys.argv[5]=='vor' else J[::-1]
for k,i,u in J:
    f=f'{out}/{k}{i:03d}'
    if os.path.exists(f+'.ok'):continue
    try:os.close(os.open(f+'.lock',os.O_CREAT|os.O_EXCL))
    except FileExistsError:continue
    t=time.time();H,nr=raum.setz(S,p,REG,k,u)
    if k!=last:
        raum.env(S,H,nr,k+'_'+sys.argv[5]);last=k
    S.render.filepath=f+'.exr';bpy.ops.render.render(write_still=True);open(f+'.ok','w').close();print('T',k,i,round(time.time()-t,1),flush=True)
