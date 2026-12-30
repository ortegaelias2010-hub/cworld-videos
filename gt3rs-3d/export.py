import sys,json,struct,numpy as np,bpy,trio,re
import porschers as po,p911rs as pc
from geo import clip,normals
Q=.34
MAT={'paint':((.022,.022,.024),0,.42),'carbon':((.007,.007,.008),0,.36),'fuge':((.002,.002,.002),0,.6),'dark':((.004,.004,.0045),0,.7),'trim':((.010,.010,.011),0,.45),'gloss':((.004,.004,.005),0,.10),'chrome':((.25,.25,.27),1,.2),'poliert':((.055,.055,.06),1,.28),'sattel':((.35,.006,.004),0,.25),'tyre':((.012,.012,.013),0,.75),'lampgrund':((.22,.225,.235),1,.25),'grille':((.003,.003,.0035),0,.6),'red':((1,.02,.012),0,.5),'redlow':((1,.02,.012),0,.5),'rueckrot':((.35,.006,.008),0,.15),'glas':((.004,.004,.005),0,.03),'linse':((.05,.05,.055),0,.02),'schrift':((.16,.16,.17),1,.3),'deko':((.42,.42,.44),.6,.3),'wappen':((1,1,1),.6,.3)}
G={k:[] for k in MAT};H=[]    # H: nicht gespiegelte Teile
FL=re.compile('finne|messer|endplatte|nasblech|louv\\d|hals|dachfinne|auspuff|kennz|diffplatte|buerzel|msteg|naslippe')
def put(m,V,F,flat=False,dst=None,uv=None):
    V=np.asarray(V,float);F=np.asarray(F,int)
    a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);F=F[a>1e-10]
    if flat:V=V[F].reshape(-1,3);uv=None;F=np.arange(len(V)).reshape(-1,3)
    u,i=np.unique(F,return_inverse=True);V=V[u];F=i.reshape(-1,3);uv=None if uv is None else uv[u]
    N=normals(V,F);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;(G[m] if dst is None else dst).append((m,V,N,F,uv))
# Fugen aus dem feinen Netz
D=pc.build(1.);V,F,_,A,_=D['karosse'];n=normals(V,F);n/=np.linalg.norm(n,axis=1,keepdims=True)
v,f,a,_=clip(V+n*.0009,F,{'s':A['seam']},.0019-A['seam']);put('fuge',v,f)
P=pc.build(Q);P={k:v for k,v in P.items() if k not in('_dbg','haut')}
for k,(V,F,m,A,mir) in P.items():
    dst=None if mir else H
    if k=='karosse':
        for s,mm in((1,'paint'),(-1,'carbon')):v,f,_,_=clip(V,F,{},s*A['dach']);put(mm,v,f)
    elif m=='pglas':
        for s,mm in((1,'glas'),(-1,'trim')):v,f,_,_=clip(V,F,{},s*(A['rand']-.012));put(mm,v,f)
    else:put({'plinse':'linse','paintp':'paint'}.get(m,m),V,F,bool(FL.match(k)),dst)
# Schriftzuege und Wappen aus Blender
bpy.ops.wm.read_factory_settings(use_empty=True);M=trio.black();po.put(M,.6);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    nm=o.name;m=o.data.materials[0].name if o.type in('MESH','FONT') and o.data.materials else ''
    mm='deko' if nm.startswith('p_gt3rs_') else 'paint' if nm.startswith('p_gt3rl') else 'fuge' if nm[:7] in('p_gt3rs','p_gt3ri','p_GT3RS') else 'redlow' if nm=='p_PORSCHE_h' else 'fuge' if nm.startswith('p_band') else 'wappen' if nm=='p_wappen' else ('redlow' if m.startswith('x_redlow') else 'schrift') if o.type=='FONT' else None
    if not mm:continue
    e=o.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();W=np.array(o.matrix_world);V=np.array([v.co for v in me.vertices]);V=V@W[:3,:3].T+W[:3,3];F=np.array([t.vertices for t in me.loop_triangles]);uv=None
    if mm=='wappen':g=lambda q:np.array([x.value for x in me.attributes[q].data]);uv=np.c_[g('wu'),1-g('wv')]
    put(mm,V,F,False,H,uv)
B=bytearray();acc=[];bv=[]
def buf(a,t,ct,tgt,**k):
    while len(B)%4:B.append(0)
    a=np.ascontiguousarray(a);st=a.strides[0];b={'buffer':0,'byteOffset':len(B),'byteLength':a.nbytes,'target':tgt}
    if tgt==34962:b['byteStride']=st
    bv.append(b);B.extend(a.tobytes());acc.append({'bufferView':len(bv)-1,'componentType':ct,'count':len(a),'type':t,**k});return len(acc)-1
SC=2.7
def prim(L,mi):
    off=0;Vs=[];Ns=[];Fs=[];U=[]
    for m,V,N,F,uv in L:Vs.append(V);Ns.append(N);Fs.append(F+off);off+=len(V);U.append(uv)
    V=np.concatenate(Vs);N=np.concatenate(Ns);F=np.concatenate(Fs);V=np.c_[V[:,0]-2.25,V[:,2],-V[:,1]]/SC;N=np.c_[N[:,0],N[:,2],-N[:,1]]
    q=np.zeros((len(V),4),np.int16);q[:,:3]=np.round(V*32767);nq=np.zeros((len(V),4),np.int8);nq[:,:3]=np.round(N*127)
    f3=lambda a:[int(x) for x in a]
    # VEC3 mit 8 bzw. 4 Byte Abstand
    def b3(arr,ct,norm,**k):
        i=buf(arr,'VEC3',ct,34962,normalized=norm,**k);return i
    at={'POSITION':b3(q,5122,True,min=f3(q[:,:3].min(0)),max=f3(q[:,:3].max(0))),'NORMAL':b3(nq,5120,True)}
    if U[0] is not None:at['TEXCOORD_0']=buf(np.concatenate(U).astype(np.float32),'VEC2',5126,34962)
    print(names[mi],len(F),end='; ');return {'attributes':at,'indices':buf(F.astype(np.uint32).reshape(-1,1),'SCALAR',5125,34963),'material':mi}
names=list(MAT);ha=[prim(G[k],i) for i,k in enumerate(names) if G[k]];hb=[]
for i,k in enumerate(names):
    L=[x for x in H if x[0]==k]
    if L:hb.append(prim(L,i))
img=open(trio.HERE+'/wappen.png','rb').read()
while len(B)%4:B.append(0)
bv.append({'buffer':0,'byteOffset':len(B),'byteLength':len(img)});B.extend(img)
ms=[]
for k,(c,me,ro) in MAT.items():
    x={'name':k,'doubleSided':True,'pbrMetallicRoughness':{'baseColorFactor':[*c,{'glas':.86,'linse':.16}.get(k,1)],'metallicFactor':me,'roughnessFactor':ro}}
    if k in('glas','linse'):x['alphaMode']='BLEND'
    if k in('red','redlow'):x['emissiveFactor']=[1,.02,.012]
    if k=='wappen':x['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    ms.append(x)
s=[SC]*3
J={'asset':{'version':'2.0'},'extensionsUsed':['KHR_mesh_quantization'],'extensionsRequired':['KHR_mesh_quantization'],'scene':0,'scenes':[{'nodes':[0,1,2]}],'nodes':[{'mesh':0,'scale':s},{'mesh':0,'scale':[SC,SC,-SC]},{'mesh':1,'scale':s}],'meshes':[{'primitives':ha},{'primitives':hb}],'materials':ms,'textures':[{'source':0}],'images':[{'bufferView':len(bv)-1,'mimeType':'image/png'}],'accessors':acc,'bufferViews':bv}
while len(B)%4:B.append(0)
J['buffers']=[{'byteLength':len(B)}];j=json.dumps(J,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
open('web/gt3rs.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B);print('\nMB',len(B)/1e6)
