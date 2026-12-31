s=open('porschers_alt.py').read()
def X(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
def Z(a,e,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);i=s.index(a);j=s.index(e,i+1);s=s[:i]+b+s[j:]
Z("    def seite():","    def netz(","""    def seite():      # Schriftzug auf den Tueren: Balken, schwarzer Rand, Lackrand, schwarze Fuellung
        m2=N('x_band');m2=m2.end(m2.pbr((.003,.003,.0035),0,.55))
        gx,gz=np.meshgrid(np.linspace(-.72,.72,90),np.linspace(-.036,.036,8),indexing='ij');B=np.c_[gx.ravel(),gz.ravel()];BF=grid(np.zeros((90,8,3)))[1]
        for nm,(Q,FF),m,h in(('band',(B,BF),m2,.0010),('gt3rs',netz('GT3 RS',1.06,.118,.36,.010),m2,.0016),('gt3rl',netz('GT3 RS',1.044,.104,.36,.002),M['paint'],.0022),('gt3ri',netz('GT3 RS',1.030,.090,.36,-.006),m2,.0028)):
            for sg in(1,-1):
                V=[]
                for a,b in Q:
                    x=(2.285 if nm=='band' else 2.32)-sg*a;z=(.345 if nm=='band' else .366)+b+.034*(x-2.285);ok,l,n,_=K.ray_cast(Vector((x,1.6*sg,z)),Vector((0,-sg,0)));V.append(tuple(l+n*h) if ok else (x,.9*sg,z))
                o.append(mesh(f'p_{nm}{sg}',np.array(V),FF if sg>0 else FF[:,::-1],m,{},False))
""")
Z("    def netz(","    def schrift(","""    def netz(t,w,h,shear=0.,dick=.004,ab=1.02):
        cu=bpy.data.curves.new('nt','FONT');cu.body=t;cu.size=.2;cu.font=bpy.data.fonts.load(SCHR,check_existing=True);cu.shear=shear;cu.offset=dick;cu.space_character=ab;cu.resolution_u=5;ob_=bpy.data.objects.new('nt',cu);bpy.context.scene.collection.objects.link(ob_);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(ob_);me.calc_loop_triangles();T=np.array([v.co[:2] for v in me.vertices]);F=np.array([t.vertices for t in me.loop_triangles]);T-=(T.min(0)+T.max(0))/2;return T/np.ptp(T,axis=0)*[w,h],F
    def fluegel():     # PORSCHE oben und unten auf der Klappe, GT3 RS auf den Endplatten
        s=N('x_deko2');m=s.end(s.pbr((.30,.30,.315),.6,.28));T,F=netz('PORSCHE',1.50,.125);W=bpy.data.objects['p_klappe']
        for nm,x0,sz in(('o',4.365,1),('u',4.375,-1)):
            V=[]
            for a,b in T:
                x_=x0-sz*b;ok,l,n,_=W.ray_cast(Vector((x_,a,1.28+.6*sz)),Vector((0,0,-sz)));V.append((l.x,l.y,l.z+.0015*sz) if ok else (x_,a,1.25))
            o.append(mesh('p_gt3rs_'+nm,np.array(V),F if sz>0 else F[:,::-1],m,{},False))
        T,F=netz('GT3 RS',.200,.034,.36)
        for sg in(1,-1):
            a,b=T[:,0],T[:,1];V=np.c_[4.265-sg*a,np.full(len(T),sg*.9375),1.248+b-sg*a*.10];o.append(mesh(f'p_gt3rs_e{sg}',V,F if sg>0 else F[:,::-1],m,{},False))
""")
X("def put(M,q):","import subprocess\nSCHR='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'\ndef put(M,q):")
Z("    sm=M['redlow'];schrift(","    # Wappen","""    def heck(t,w,h,z0,mat,sh=0.):
        T,F=netz(t,w,h,sh,.0 if sh else .003,1.45 if not sh else 1.0);V=[]
        for a,b in T:
            best=None
            for on in('p_karosse','p_rueckin'):
                ok,l,n,_=bpy.data.objects[on].ray_cast(Vector((6,a,z0+b)),Vector((-1,0,0)))
                if ok and (best is None or l.x>best.x):best=l
            V.append((best.x+.006,a,z0+b) if best else (4.40,a,z0+b))
        o.append(mesh('p_'+t.replace(' ','')+'_h',np.array(V),F,mat,{},False))
    heck('PORSCHE',.56,.021,.7485,M['redlow']);s=N('x_schw');heck('GT3 RS',.235,.024,.706,s.end(s.pbr((.004,.004,.004),0,.15)),.36);seite();fluegel()
""")
X("g=s.pbr((.003,.003,.0035),0,.05,**{'Coat Weight':1.,'Coat Roughness':.02})","g=s.pbr((.004,.004,.0045),0,.42,**{'Coat Weight':.25,'Coat Roughness':.12})")
X("    s=N('x_grille')","    s=N('x_lampgrund');M['lampgrund']=s.end(s.pbr((.20,.205,.215),1,.22))\n    s=N('x_grille')")
open('porschers.py','w').write(s)
