# Modell aus derselben Kamera wie das echte Foto: python vergleich.py q f|q [dunkel]
import sys;sys.argv,A=['st.py',sys.argv[1],'spt'],sys.argv
import runpy,numpy as np,cv2,bpy
g=runpy.run_path('st.py');S=g['S'];trio=g['trio'];Y=g['Y'];c=np.load('front_cam5.npy');import front
k=A[2];p=c['fsqp'.index(k)];fn=front.IM[k][0];y0,y1={'f':(740,1560),'q':(960,1500),'p':(1210,1660),'s':(880,1420)}[k];h=y1-y0
S.render.resolution_x=1206;S.render.resolution_y=h;S.cycles.samples=32
trio.cam(S,(p[0],p[1]+Y,p[2]),(p[3],p[4]+Y,p[5]),30,16);d=S.camera.data;d.sensor_fit='HORIZONTAL';d.sensor_width=36;d.lens=p[6]*1000/1206*36;d.shift_y=(p[8]*100-(y0+y1)/2)/1206;d.dof.use_dof=False
S.render.filepath=f'{trio.HERE}/v_{k}.png';bpy.ops.render.render(write_still=True)
a=cv2.imread(front.B+fn+'.png')[y0:y1];b=cv2.imread(f'v_{k}.png');cv2.imwrite(f'vv_{k}.png',np.vstack([a,b]))
