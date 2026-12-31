# Aus dem Turbo S (p911.py / porsche.py) den GT3 RS bauen -> p911rs.py / porschers.py
import re
s=open('p911.py').read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:70]);s=s.replace(a,b)
R('911 Turbo S (992)','911 GT3 RS (992)')
# --- Masken
i=s.index("    ma=[(-.5");j=s.index("    A['mitte']=");s=s[:i]+"""    ma=[(-.5,.462),(.36,.462),(.55,.468),(.615,.455),(.600,.36),(.560,.225),(.50,.198),(-.5,.198)]
    A['nr']=poly([(-.5,.412),(.33,.418),(.385,.405),(.378,.30),(.335,.232),(-.5,.232)],y,z)
    A['slit']=np.where((x<.70)&(N[:,0]<.1),poly([(.315,.499),(.535,.513),(.560,.503),(.545,.482),(.33,.476)],y,z),far)
    A['nase']=np.where((N[:,2]>.5)&(x<1.2),poly(cr([(.665,.165),(.660,.25),(.675,.355),(.735,.415),(.850,.425),(.945,.405),(.955,.30),(.900,.205),(.780,.155)],8,True),x,y),far)
    A['louv']=np.where((y>.6)&(z>.6)&(x<1.35),np.maximum(poly([(.93,.765),(.93,.90),(1.25,.90),(1.24,.78)],x,y),.752-z),far)
    A['kast']=np.where((y>.6)&(x>1.2)&(x<1.8),poly([(1.25,.10),(1.25,.60),(1.35,.632),(1.505,.640),(1.505,.10)],x,z),far)
    A['vorn']=np.where((y>.55)&(x<.80),poly([(.455,.10),(.50,.30),(.535,.40),(.575,.470),(.72,.525),(.72,.10)],x,z),far)
    A['unten']=np.where((x>3.7)&(y>-.1),np.where(x>4.0,poly([(-.5,.10),(1.2,.10),(1.2,.545),(.80,.515),(.55,.498),(-.5,.492)],y,z),np.maximum(z-.53,3.79-x)),far)
"""+s[j:]
s=re.sub(r"A\['diff'\]=.*","A['diff']=np.where((x>4.1)&(N[:,0]>0),poly([(-.5,.10),(.60,.10),(.565,.235),(.51,.268),(-.5,.272)],y,z),far)",s)
i=s.index("    A['kiemen']=");j=s.index("    zc=np.interp(x,[3.88");s=s[:i]+"    A['kiemen']=np.where((y>.6)&(x>2.7)&(x<3.4),poly(cr([(3.165,.800),(3.10,.815),(3.025,.785),(2.975,.70),(2.935,.60),(2.915,.505),(2.95,.492),(3.01,.515),(3.075,.60),(3.13,.70)],8,True),x,z),far)\n"+s[j:]
s=re.sub(r"A\['lamella'\]=np.where\(.*","A['lamella']=far",s)
R("A['dach']=np.where(top&(z>1.0),","A['dach']=np.minimum(np.where(top&(x<1.24),poly([(.100,-.5),(.100,.10),(.125,.345),(.40,.40),(.615,.44),(.625,.10),(.80,.10),(1.22,.10),(1.22,-.5)],x,y),far),np.where(top&(z>1.0),")
R("(2.83,.44),(2.83,-.5)],x,y),far)","(2.83,.44),(2.83,-.5)],x,y),far))")
R("('mitte',.10,'grille',.012)","('slit',.014,'gloss',.004),('nase',.060,'grille',.010),('louv',.030,'dark',.006),('kast',.16,'dark',.012),('vorn',.010,'trim',.004),('mitte',.030,'trim',.010)")
R("('lamella',.030,'dark',.008),","");R("('fang',.05,'dark',.006),('diff',.05,'dark',.01)","('diff',.07,'dark',.01),('unten',.010,'trim',.004)")
R("dn=n0 if nm!='kiemen'","dn=n0 if nm not in('kiemen','nase') else n0+np.array([-.4,0,0]) if nm=='nase'")
R("(dep*smooth(-.002,.02 if nm!='griff' else .012,d))[:,None]-n0*.001,IF,mat)","(dep*smooth(-.002,.02 if nm!='griff' else .012,d)+(.085*smooth(.012,-.012,IA['nr']) if nm=='mitte' else 0))[:,None]-n0*.001,IF,mat)\n            if nm=='mitte':\n                W0=IV-n0*(dep*smooth(-.002,.02,d)+.085*smooth(.012,-.012,IA['nr']))[:,None]-n0*.001;P.pop('mittein');a_=clip(W0,IF,IA,IA['nr']);b_=clip(W0,IF,IA,-IA['nr']);add('mittein',a_[0],a_[1],'trim');add('grill',b_[0],b_[1],'grille')")
# --- Leisten
i=s.index("    for i,dz in enumerate((0,-.026)):");j=s.index("    # Frontlippe und Unterboden");s=s[:i]+"""    yv=np.linspace(.335,.535,30);zv=np.interp(yv,[.33,.54],[.488,.498]);add('tfl0',*tube(np.c_[sm(vor(yv,zv,.006)),yv,zv],(.005,.0050),8),'red')
    for i in range(9):
        zz=.247+.0195*i;yv=np.linspace(0,.362,18);add(f'mlam{i}',*tube(np.c_[sm(vor(yv,yv*0+zz,.085)),yv,yv*0+zz],(.012,.0018),6),'trim')
    for i,yy in enumerate((0.,.13,.255)):
        zv=np.linspace(.236,.412,14);add(f'msteg{i}',*tube(np.c_[sm(vor(zv*0+yy,zv,.080)),zv*0+yy,zv],(.010,.0022),6),'trim')
    # Haubenauslaesse: Lippe vorn, Leitbleche innen
    ob=lambda a,b,h:np.c_[a,b,[S0h[np.argmin((S0h[:,0]-p_)**2+(S0h[:,1]-q_)**2),2]+h for p_,q_ in zip(a,b)]]
    S0h=np.concatenate([S0[(S0[:,0]<1.4)&(S0[:,2]>.55)],P['nasein'][0]+0*1.]);S0h=S0[(S0[:,0]<1.4)&(S0[:,2]>.55)]
    c=cr([(.935,.215),(.800,.140),(.672,.142),(.640,.215),(.655,.345),(.715,.425)],12);l_=ob(c[:,0],c[:,1],.0);tn=np.gradient(c,axis=0);tn/=np.linalg.norm(tn,axis=1)[:,None];nn_=np.c_[-tn[:,1],tn[:,0]];nn_*=np.sign(((c-[.80,.29])*nn_).sum(1))[:,None];uu=np.linspace(0,1,len(c));k_=(smooth(0,.35,uu)*smooth(1.,.93,uu))[:,None];n3=np.c_[nn_,0*uu]
    zz=lambda h:np.c_[0*uu,0*uu,h*k_[:,0]]
    add('naslippe',*grid(np.stack([l_+n3*.070*k_,l_+n3*.030*k_+zz(.011),l_+n3*.002+zz(.022),l_-n3*.010+zz(.021),l_-n3*.006+zz(.0),l_-n3*.0+[0,0,-.03]],0)),'gloss')
    for i,(p0,p1) in enumerate((((.745,.165),(.80,.262)),((.815,.170),(.865,.268)),((.885,.205),(.925,.285)))):
        t_=np.linspace(0,1,12);a_=p0[0]+(p1[0]-p0[0])*t_;b_=p0[1]+(p1[1]-p0[1])*t_;z_=np.interp(a_,[.5,.77,1.02],[.722,.795,.858])
        add(f'nasblech{i}',*grid(np.stack([np.c_[a_,b_+o_,z_+h_] for o_,h_ in((-.004,-.06),(-.004,-.004),(.004,-.004),(.004,-.06))],0)),'trim')
    # Kotfluegel-Lamellen
    LV=P['louvin'][0]
    for i,xx in enumerate((.965,1.03,1.095,1.16,1.225)):
        yv=np.linspace(.79,.885,16);q_=np.array([LV[np.argmin((LV[:,0]-xx)**2+(LV[:,1]-b_)**2)] for b_ in yv]);z_=np.interp(np.arange(16),np.arange(16),q_[:,2]);z_=np.convolve(np.pad(z_,3,'edge'),np.ones(7)/7,'valid')
        add(f'louv{i}',*grid(np.stack([np.c_[np.full(16,xx+dx_),yv,z_+dz_] for dx_,dz_ in((-.026,.022),(-.024,.026),(.022,.010),(.020,.006),(-.026,.022))],0)),'trim')
    # Luftmesser hinter dem Vorderrad und hinter dem Hinterrad
    def blatt(n,pts,y0,ya,th=.012,mat='trim'):
        c=np.array(pts,float);m_=c.mean(0);k=len(c);V_=[];
        for s_,t_ in((.0,0),(.965,0),(.985,0),(1.,.003),(1.,th),(.985,th),(.0,th)):
            r_=m_+(c-m_)*s_;V_.append(np.c_[r_[:,0],y0+ya*(r_[:,1]-.4)-t_,r_[:,1]])
        V_=[np.r_[v_,v_[:1]] for v_ in V_];vs=[];fs=[];c0=0
        for a_,b_ in((0,1),(1,2),(2,3),(3,4),(4,5),(5,6)):
            vv,ff=grid(np.stack([V_[a_],V_[b_]],0));vs.append(vv);fs.append(ff+c0);c0+=len(vv)
        add(n,np.concatenate(vs),np.concatenate(fs),mat)
    blatt('messer',cr([(1.375,.150),(1.350,.30),(1.385,.50),(1.425,.572),(1.505,.578),(1.520,.40),(1.530,.150)],8,True),.945,-.03)
    blatt('messerh',cr([(3.835,.60),(3.90,.70),(3.945,.690),(3.965,.50),(3.94,.30),(3.875,.27),(3.875,.42)],8,True),.955,.0)
"""+s[j:]
R("ed[:,0]-=.022*smooth(.9,.4,ed[:,1]);ed[:,1]*=1.006;a=np.c_[ed[:,:2],np.full(len(ed),.150)]","ed[:,0]-=.052*smooth(.95,.5,ed[:,1]);ed[:,1]*=1.022;a=np.c_[ed[:,:2],np.full(len(ed),.128)]")
R("a+[.006,0,-.018],ins-[0,0,.014]],0)),'gloss')","a+[.006,0,-.018],ins-[0,0,.014]],0)),'trim')")
# --- Heck
i=s.index("    w=np.linspace(0,.70,60);xa=4.10");j=s.index("    an=np.linspace(0,2*np.pi,60);se=lambda c_:np.sign(c_)*abs(c_)**.75")
s=s[:i]+"""    # Entenbuerzel
    w=np.linspace(0,.56,50);k_=smooth(.56,.44,w);RS_=S0[(S0[:,0]>3.6)&(S0[:,2]>.7)]
    of=lambda xx:np.convolve(np.pad(np.array([RS_[np.argmin((RS_[:,0]-xx)**2+(RS_[:,1]-b_)**2),2] for b_ in w]),4,'edge'),np.ones(9)/9,'valid')
    pr=[(3.77,.0),(3.85,.020),(3.95,.058),(4.045,.098),(4.075,.104),(4.080,.096),(4.070,.060),(4.060,.0)]
    add('buerzel',*grid(np.stack([np.c_[np.full(50,x_)-.05*(w/.56)**2,w,of(x_)-.003+h_*k_] for x_,h_ in pr],0)),'paint')
    # grosser Fluegel mit Schwanenhals
    w=np.linspace(0,.925,40);prof=lambda c,t,m,n=26:(lambda u:np.r_[np.c_[u,.5*t*np.sqrt(np.clip(np.sin(np.pi*u**.6),0,1))-m*np.sin(np.pi*u)],np.c_[u,-.5*t*np.sqrt(np.clip(np.sin(np.pi*u**.6),0,1))-m*np.sin(np.pi*u)][::-1]]*[c,1.])((1-np.cos(np.linspace(0,np.pi,n)))/2)
    def blattw(n,x0,z0,c,t,m,al):
        p_=prof(c,t,m);p_=np.r_[p_,p_[:1]];X=x0+p_[:,0]*np.cos(al)-p_[:,1]*np.sin(al);Z=z0+p_[:,0]*np.sin(al)+p_[:,1]*np.cos(al);add(n,*grid(np.stack([np.c_[np.full(40,a_)+.035*(w/.925)**2,w,np.full(40,b_)-.018*(w/.925)**2] for a_,b_ in zip(X,Z)],0)),'trim')
    blattw('fluegel',4.09,1.292,.285,.030,.018,.10);blattw('klappe',4.355,1.335,.185,.020,.010,.42)
    ep=np.concatenate([np.array([(a_[0]+(b_[0]-a_[0])*t_,a_[1]+(b_[1]-a_[1])*t_) for t_ in np.linspace(.12,.88,7)]) for a_,b_ in (lambda q:zip(q,q[1:]+q[:1]))([(4.045,1.385),(4.10,1.408),(4.545,1.452),(4.570,1.435),(4.560,1.375),(4.13,1.158),(4.075,1.155),(4.050,1.19)])])
    blatt('endplatte',ep,.935,.0,.011,'trim')
    hals=cr([(3.875,.945),(3.915,1.10),(3.965,1.24),(4.035,1.345),(4.12,1.378),(4.22,1.368),(4.315,1.335)],10)
    def strebe(n,c,b0,b1,yy,th=.0085):
        c=np.asarray(c);t_=np.gradient(c,axis=0);t_/=np.linalg.norm(t_,axis=1)[:,None];q_=np.c_[-t_[:,1],t_[:,0]];b=np.linspace(b0,b1,len(c))[:,None];add(n,*grid(np.stack([np.c_[(c+q_*b*s_)[:,0],np.full(len(c),yy+o_),(c+q_*b*s_)[:,1]] for s_,o_ in((-1,-th*.4),(-.8,-th),(.8,-th),(1,-th*.4),(1,th*.4),(.8,th),(-.8,th),(-1,th*.4),(-1,-th*.4))],0)),'trim')
    strebe('hals',hals,.040,.030,.365,.011);strebe('hals2',cr([(4.00,.945),(4.035,1.08),(4.085,1.20),(4.17,1.290)],8),.026,.022,.365,.011)
    # Dachfinnen
    xv=np.linspace(2.42,3.02,30);RF_=S0[(S0[:,0]>2.2)&(S0[:,0]<3.3)&(S0[:,2]>1.0)];yv=np.linspace(.470,.455,30);zv=np.array([RF_[np.argmin((RF_[:,0]-a_)**2+(RF_[:,1]-b_)**2),2] for a_,b_ in zip(xv,yv)]);zv=np.convolve(np.pad(zv,3,'edge'),np.ones(7)/7,'valid');h_=.040*smooth(2.42,2.85,xv)*smooth(3.03,2.97,xv)
    add('dachfinne',*grid(np.stack([np.c_[xv,yv+o_,zv+q_] for o_,q_ in((-.006,-.01*np.ones(30)),(-.004,h_),(.004,h_),(.006,-.02*np.ones(30)))],0)),'gloss')
"""+s[j:]
i=s.index("    for m_,yy in enumerate((.365,.475)):");j=s.index("    yv=np.linspace(0,.165,14);k3=");s=s[:i]+"""    for n_,pp,mt in(('rohr',[(4.30,.050,.050),(4.500,.052,.052),(4.508,.050,.050),(4.500,.046,.046),(4.36,.043,.043)],'chrome'),('rohrin',[(4.40,.047,.047),(4.40,.0,.0)],'dark')):
        add(n_,*grid(np.stack([np.c_[np.full(60,x_),.064+a_*np.cos(an),.222+b_*np.sin(an)] for x_,a_,b_ in pp],0)),mt)
    for i,yy in enumerate((.155,.31,.465)):
        pr2=np.array([(4.10,.150),(4.42,.262),(4.50,.250),(4.485,.19),(4.44,.105),(4.10,.120)]);k=len(pr2);v2=[(a_,yy+o,b_) for o in(-.005,.005) for a_,b_ in pr2];f2=[(0,j,j+1) for j in range(1,k-1)]+[(k,k+j+1,k+j) for j in range(1,k-1)]+[t for j in range(k) for t in((j,k+j,(j+1)%k),((j+1)%k,k+j,k+(j+1)%k))];add(f'finne{i}',v2,f2,'trim')
"""+s[j:]
i=s.index("        for k in range(5):\n            ax=");j=s.index("        add(nm+'speichen'");s=s[:i]+'''        for k in range(5):
            ax=2*np.pi*k/5+tw+np.pi/2
            for sg in(-1,1):
                q=np.linspace(.13,.955,52)*R_;u_=q/R_;f_=np.interp(u_,[.13,.24,.95],[.040,.075,.300])*R_;f_=np.convolve(np.pad(f_,4,'edge'),np.ones(9)/9,'valid')
                klinge(ax,sg,q,f_,np.interp(u_,[.13,.26,.40,.80,.955],[.060,.054,.036,.027,.040])*R_,tief(q))
'''+s[j:]
s=re.sub(r"(add\(nm\+'bolzen'.*)","pass",s);s=s.replace("(.216,o-.15))],0)),'gloss')","(.216,o-.15))],0)),'sattel')")
open('p911rs.py','w').write(s)
s=open('porsche.py').read();s=s.replace('import sys,bpy,trio,p911,math','import sys,bpy,trio,p911rs as p911,math')
R("M['poliert']=s.end(s.pbr((.56,.565,.58),1,.17))","M['poliert']=s.end(s.pbr((.055,.055,.060),1,.24));s=N('x_sattel');M['sattel']=s.end(s.pbr((.30,.006,.004),0,.2,**{'Coat Weight':1.}))")
R("schrift('PORSCHE',.693,.032,.070)","sm=M['redlow'];schrift('PORSCHE',.694,.043,.082);sm=s.end(s.pbr((.16,.16,.17),1,.25))");R("schrift('turbo S',.640,.036,.0215)","schrift('GT3 RS',.632,.040,.0265);seite();fluegel()")
R("    def schrift(t,z,h,ab,sp=1.):","""    def seite():      # grosser Schriftzug auf den Tueren, auf die Flaeche projiziert
        s=N('x_deko');m1=s.end(s.pbr((.30,.30,.315),.6,.28));s=N('x_band');m2=s.end(s.pbr((.003,.003,.0035),0,.06,**{'Coat Weight':1.}))
        cu=bpy.data.curves.new('gt','FONT');cu.body='GT3 RS';cu.size=.235;cu.shear=.32;cu.space_character=1.02;cu.offset=.0035;ob_=bpy.data.objects.new('gt',cu);bpy.context.scene.collection.objects.link(ob_);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(ob_);me.calc_loop_triangles();T=np.array([v.co[:2] for v in me.vertices]);TF=np.array([t.vertices for t in me.loop_triangles]);T-=(T.min(0)+T.max(0))/2
        gx,gz=np.meshgrid(np.linspace(-.70,.70,90),np.linspace(-.056,.056,10),indexing='ij');B=np.c_[gx.ravel(),gz.ravel()];BF=grid(np.zeros((90,10,3)))[1]
        for nm,Q,FF,m,h in(('band',B,BF,m2,.0010),('gt3rs',T,TF,m1,.0022)):
            for sg in(1,-1):
                V=[]
                for a,b in Q:
                    x=2.22-sg*a;z=.372+b+.030*(x-2.22);ok,l,n,_=K.ray_cast(Vector((x,1.6*sg,z)),Vector((0,-sg,0)));V.append(tuple(l+n*h) if ok else (x,.9*sg,z))
                o.append(mesh(f'p_{nm}{sg}',np.array(V),FF if sg>0 else FF[:,::-1],m,{},False))
    def netz(t,w,h,shear=0.):
        cu=bpy.data.curves.new('nt','FONT');cu.body=t;cu.size=.2;cu.shear=shear;cu.offset=.004;cu.space_character=1.15;ob_=bpy.data.objects.new('nt',cu);bpy.context.scene.collection.objects.link(ob_);bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(ob_.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(ob_);me.calc_loop_triangles();T=np.array([v.co[:2] for v in me.vertices]);F=np.array([t.vertices for t in me.loop_triangles]);T-=(T.min(0)+T.max(0))/2;return T/np.ptp(T,axis=0)*[w,h],F
    def fluegel():     # PORSCHE oben auf dem Fluegel, GT3 RS auf den Endplatten
        s=N('x_deko2');m=s.end(s.pbr((.30,.30,.315),.6,.28));T,F=netz('PORSCHE',1.42,.145);W=bpy.data.objects['p_fluegel'];V=[]
        for a,b in T:
            ok,l,n,_=W.ray_cast(Vector((4.245-b,a,1.6)),Vector((0,0,-1)));V.append((l.x,l.y,l.z+.0015) if ok else (4.245-b,a,1.32))
        o.append(mesh('p_gt3rs_f',np.array(V),F,m,{},False));T,F=netz('GT3 RS',.235,.050,.32)
        for sg in(1,-1):
            c_,s_=math.cos(.09),math.sin(.09);Q=np.c_[T[:,0]*c_-T[:,1]*s_*0,T[:,1]];V=np.c_[4.315-sg*Q[:,0],np.full(len(T),sg*.9358),1.325+Q[:,1]-sg*Q[:,0]*.09];o.append(mesh(f'p_gt3rs_e{sg}',V,F if sg>0 else F,m,{},False))
    def schrift(t,z,h,ab,sp=1.):""")
R("put(M,q)\n    s=N('b')","put(M,q)\n    for m in bpy.data.materials:\n        if m.use_nodes and m.name.startswith('x_paint'):\n            for n in m.node_tree.nodes:\n                if n.type=='BSDF_PRINCIPLED' and abs(n.inputs[0].default_value[0]-.0105)<1e-4:n.inputs[0].default_value=(.13,.15,.175,1)\n    s=N('b')")
R("/p_{v}.png","/r_{v}.png");R("(2.27,11,.9),(2.27,0,.62),82","(2.27,13,.9),(2.27,0,.72),78")
R("K={'v':","K={'o':((6.6,1.9,2.35),(4.0,.15,1.0),48,(720,480)),'n':((-.55,-.35,1.55),(.75,.27,.72),50,(720,480)),'v':");open('porschers.py','w').write(s)
