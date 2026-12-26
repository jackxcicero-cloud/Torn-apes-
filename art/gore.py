"""Sculpts everything wet: two grubs' hands grown together and sewn shut, torn stumps, wounds, meat, bones, insides and blood.
usage: python gore.py OUTDIR PREVIEW.png [piece,piece]      Every piece is a dense sculpt, reduced and baked down to one shared picture (color + bumps).
Fur is painted in the grub's own orange so the game can dye it to match whoever it came off. gore.js gives the pieces their physics."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT,PREV=sys.argv[1:3]; ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None; SIZE=2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
RAW,CLOT,FAT,BONE,SKIN,FUR,LUNG='9c1a18','3a0506','dcb3a6','e8d8c8','f3dcb8','b06a35','b3585a'
def grid(lo,hi,h): a=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]; return np.meshgrid(*a,indexing='ij')
def ell(P,c,r): x,y,z=[P[i]-c[i] for i in range(3)]; k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return k0*(k0-1)/k1
def cap(P,a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(sum((P[i]-a[i])*d[i] for i in range(3))/(d@d),0,1); return np.sqrt(sum((P[i]-a[i]-t*d[i])**2 for i in range(3)))-(ra+(rb-ra)*t)
def tube(P,pts,r): return np.minimum.reduce([cap(P,p,q,r if np.isscalar(r) else r[i],r if np.isscalar(r) else r[i+1]) for i,(p,q) in enumerate(zip(pts,pts[1:]))])
def U(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k/4
def D(a,b,k): return -U(-a,b,k)
def nz(shape,s,seed): n=gaussian_filter(np.random.default_rng(seed).standard_normal(shape).astype(np.float32),s); return n/n.std()
def mix(c,h,m): m=np.clip(m,0,1)[:,None]; return c*(1-m)+(hexc(h) if isinstance(h,str) else h)*m
class Smooth:                                         # soft noise that can be asked for anywhere
    def __init__(s,seed,n=9): r=np.random.default_rng(seed); s.k=r.normal(size=(n,3)); s.k/=np.linalg.norm(s.k,axis=1)[:,None]; s.p=r.uniform(0,6.3,n); s.f=r.uniform(.6,1.6,n)
    def __call__(s,v,f): return np.mean([np.sin((v@k)*f*g+p) for k,p,g in zip(s.k,s.p,s.f)],0)*2
hi,lows,threads={}, {}, {}
def link(n,me): o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in (o,)+more]; bpy.context.view_layer.objects.active=o
def sculpt(n,f,P,h,paint,tris,amp=.0006,seed=1,rng_s=(3.,1.4)):
    f=f+(nz(f.shape,rng_s[0],seed)*amp+nz(f.shape,rng_s[1],seed+50)*amp*.35); f[0]=f[-1]=1; f[:,0]=f[:,-1]=1; f[:,:,0]=f[:,:,-1]=1
    v,t,_,_=marching_cubes(f,0,spacing=(h,)*3); v=v+np.array([P[0][0,0,0],P[1][0,0,0],P[2][0,0,0]]); me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],t[:,::-1].tolist()); me.update()
    bm=bmesh.new(); bm.from_mesh(me)
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    seen=set(); isl=[]                                # keep the big lump, drop crumbs
    for a in bm.verts:
        if a in seen: continue
        st=[a]; seen.add(a); g=[a]
        while st:
            for e in st.pop().link_edges:
                for w in e.verts:
                    if w not in seen: seen.add(w); st.append(w); g.append(w)
        isl.append(g)
    big=max(map(len,isl)); bmesh.ops.delete(bm,geom=[w for g in isl if len(g)<big*.04 for w in g],context='VERTS'); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=link('hi_'+n,me); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    c,fur=paint(v); A=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); A.data.foreach_set('color',np.column_stack([c,fur]).astype(np.float32).ravel()); o.data.materials.append(M_HI); hi[n]=o
    lo=o.copy(); lo.data=me.copy(); lo.name=n; lo.data.name=n; sc.collection.objects.link(lo); lo.data.materials.clear(); lo.data.color_attributes.remove(lo.data.color_attributes[0]); act(lo)
    d=lo.modifiers.new('d','DECIMATE'); d.ratio=min(1,tris/len(me.polygons)); bpy.ops.object.modifier_apply(modifier='d'); lows[n]=lo; print(n,len(v),'->',len(lo.data.polygons),flush=True); return o,v
# the clay everything is made of: fine bumps, fibres, darker creases
M_HI=bpy.data.materials.new('clay'); M_HI.use_nodes=True; nt=M_HI.node_tree; N,L=nt.nodes,nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL')
at=N.new('ShaderNodeAttribute'); at.attribute_name='Col'; tc=N.new('ShaderNodeTexCoord')
def noise(s,sc3,det=5,dist=.6):
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc3; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=dist; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
def m_(op,a,b):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b)):
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: L.new(q,n.inputs[i])
    return n.outputs[0]
fur,meat=noise(150,(.13,1,1),4),noise(210,(.22,1,1),6,1.2); hgt=m_('ADD',m_('MULTIPLY',fur,at.outputs['Alpha']),m_('MULTIPLY',meat,m_('SUBTRACT',.75,m_('MULTIPLY',at.outputs['Alpha'],.75))))
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.0042; L.new(hgt,bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal'])
ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.03; ao.samples=12; k=m_('MULTIPLY',m_('ADD',m_('MULTIPLY',hgt,.9),.6),m_('POWER',ao.outputs['AO'],1.5))
mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(at.outputs['Color'],mx.inputs[0]); L.new(k,mx.inputs['Scale']); em=N.new('ShaderNodeEmission'); L.new(mx.outputs[0],em.inputs[0])
def meaty(v,s=1):                                     # raw muscle: red with pale strings and dark blood
    n=Smooth(s); c=np.tile(hexc(RAW),(len(v),1)); w=v*np.array([.3,1,1]); c=mix(c,FAT,sm(.75,1.25,n(w,330))*.55); c=mix(c,CLOT,sm(.2,1.1,Smooth(s+9)(v,90))*.8); return c
want=lambda n:not ONLY or n in ONLY

# ---- the two hands that are one hand now. A comes from -x, B from +x ----
if want('sew'):
    h=.0021; P=grid((-.262,-.098,-.098),(.262,.098,.115),h); R=[-P[0],-P[1],P[2]]
    def hand(Q):
        f=cap(Q,(-.212,0,0),(-.13,-.004,0),.049,.045); f=U(f,ell(Q,(-.050,-.024,0),(.082,.037,.060)),.04)
        for z0,l in((.041,.0),(.002,.010),(-.037,.0)): F=[(.006,-.036,z0),(.066+l,-.047,z0-.005),(.112+l,-.020,z0-.012),(.120+l,.012,z0-.014)]; f=U(f,tube(Q,F,[.0205,.0195,.0185,.0155]),.0035)
        return U(f,tube(Q,[(-.078,-.030,.042),(-.034,-.012,.071),(.012,.018,.074)],[.024,.022,.018]),.014)
    a,b=hand(P),hand(R); g=a-b; f=U(a,b,.012); wob=nz(f.shape,7,4)*.0022; g=g+wob
    f=f-.0042*np.exp(-((np.abs(g)-.0105)/.0055)**2)+.0060*np.exp(-(g/.0042)**2)                              # split skin with swollen lips
    ring=np.abs(np.abs(P[0])-.186+.007*np.sin(np.arctan2(P[1],P[2])*3)); f=f-.0030*np.exp(-((ring-.0085)/.005)**2)+.0050*np.exp(-(ring/.0032)**2)
    f=f-.0035*np.maximum(0,nz(f.shape,5,8))*np.exp(-(P[0]/.12)**2)                                            # swelling
    smp=lambda F,v:F[tuple(np.clip(np.rint((v-np.array([P[i][0,0,0] for i in range(3)]))/h).astype(int),0,np.array(F.shape)-1).T)]
    def paint(v):
        x,y,z=v.T; G,Rg=np.abs(smp(g,v)),smp(ring,v); n=Smooth(3); c=np.tile(hexc(SKIN),(len(v),1)); arm=sm(.184,.188,np.abs(x)-.007*np.sin(np.arctan2(np.where(x<0,y,-y),z)*3)*-1); arm=sm(-.001,.001,np.abs(x)-.186+.007*np.sin(np.arctan2(y,z)*3))
        c=mix(c,'c8837c',sm(.030,.008,G)*.75+sm(.2,1.4,n(v,70))*.35); c=mix(c,'7d5a78',sm(.5,1.4,Smooth(5)(v,52))*sm(.05,.015,G)*.55)      # sore, then bruised
        c=mix(c,FUR,arm); d=np.minimum(G*.9,Rg); c=mix(c,'6e0f0e',sm(.017,.003,d+.006*n(v,140))*.85); c=mix(c,meaty(v,4),sm(.0056,.0036,d)); c=mix(c,CLOT,sm(.0022,.0008,d)*.6)
        run=sm(.35,.9,Smooth(12)(v*np.array([1,1,.10]),150))*sm(.02,-.02,z)*sm(.17,.10,np.abs(x)); c=mix(c,'5c0a0a',run*.85); return c,arm*sm(.004,.010,Rg)
    o,v=sculpt('sew',f,P,h,paint,9500,.0005); G=smp(g,v); Rg=smp(ring,v); nr=np.empty(len(v)*3,np.float32); o.data.vertices.foreach_get('normal',nr); nr=nr.reshape(-1,3)
    gr=np.stack([smp(q,v) for q in np.gradient(g,h)],1); T=[]
    def thread(p,di,nm,l,r=.0027):
        nm,di=V(nm).normalized(),V(di); di=(di-nm*di.dot(nm)).normalized(); cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=2; cu.use_fill_caps=True; sp=cu.splines.new('POLY'); sp.points.add(8)
        for i,q in enumerate(sp.points): k=i/8; q.co=(*(V(p)+di*(k*2-1)*l+nm*(.0075*math.sin(math.pi*k)**.5-.0035)),1)
        T.append(link('t',cu))
    def spaced(ix,gap):
        ix=list(ix); np.random.default_rng(2).shuffle(ix); out=[]
        for i in ix:
            if all(np.linalg.norm(v[i]-v[j])>gap for j in out): out.append(i)
        return out
    blur=lambda i:nr[np.linalg.norm(v-v[i],axis=1)<.011].mean(0)
    for i in spaced(np.nonzero(np.abs(G)<.0012)[0],.0165): nm=blur(i); s=V(gr[i]).normalized(); ax=V(nm).cross(s); T_=(s+ax*.45); thread(v[i]+nm*.004,T_,nm,.0145)
    for i in spaced(np.nonzero(Rg<.0012)[0],.0175): thread(v[i]+blur(i)*.0035,(1,.25,0),blur(i),.0125)
    # the needle he left in
    cu=bpy.data.curves.new('n','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0024; cu.bevel_resolution=2; sp=cu.splines.new('POLY'); sp.points.add(12)
    for i,q in enumerate(sp.points): t_=i/12*2.5; q.co=(.045+.034*math.cos(t_),-.012,.070+.034*math.sin(t_),1); q.radius=max(.12,min(1,(12-i)/4))
    nd=link('needle',cu); mat=bpy.data.materials.new('needle'); mat.use_nodes=True; b_=next(q for q in mat.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b_.inputs['Metallic'].default_value=1; b_.inputs['Roughness'].default_value=.25; b_.inputs['Base Color'].default_value=(.6,.6,.62,1); cu.materials.append(mat)
    tm=bpy.data.materials.new('twine'); tm.use_nodes=True; b_=next(q for q in tm.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.012,.009,.008,1); b_.inputs['Roughness'].default_value=.55
    for t_ in T: t_.data.materials.append(tm)
    act(nd,*T); bpy.ops.object.convert(target='MESH'); act(nd,*T); bpy.ops.object.join(); nd.name='sewT'; threads['sewT']=nd
    # each half belongs to somebody
    lo=lows.pop('sew'); bm0=bmesh.new(); bm0.from_mesh(lo.data)
    for n,s in(('sewA',1),('sewB',-1)):
        bm=bm0.copy(); cc=np.array([q.calc_center_median() for q in bm.faces]); kill=[q for q,z in zip(bm.faces,smp(g,cc)*s) if z>0]; bmesh.ops.delete(bm,geom=kill,context='FACES'); me=bpy.data.meshes.new(n); bm.to_mesh(me); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); lows[n]=link(n,me); hi[n]=o
    bpy.data.objects.remove(lo); hi.pop('sew'); print('stitches',len(T),flush=True)

# ---- torn off: skin in rags, muscle, bone. Points along +x ----
def stump(n,R,bones,tris,seed,L_=.05):
    h=.0016 if R<.07 else .0024; P=grid((-L_,-R*1.5,-R*1.5),(R*1.35+.02,R*1.5,R*1.5),h); x,y,z=P; r=np.sqrt(y*y+z*z); an=np.arctan2(z,y); S=Smooth(seed); rag=.010+.016*np.sin(an*3+seed)+.012*np.sin(an*7+1)+.007*np.sin(an*13+seed); rag=rag*R/.055
    lift=np.maximum(0,x+.01)*.35; skin=np.maximum(np.abs(r-(R-.0035)-lift)-.0035,x-rag); body=np.maximum(r-(R-.005),x+.012+.006*np.sin(an*5)); f=U(skin,body,.006); rr=np.random.default_rng(seed)
    for i in range(9): a=i*2.4; q=R*(.28+.5*((i*.37)%1)); e=R*(.05+.55*rr.random()); f=U(f,tube(P,[(-.03,q*math.cos(a),q*math.sin(a)),(e*.6,q*math.cos(a+.1),q*math.sin(a+.1)),(e,q*1.12*math.cos(a+.3),q*1.12*math.sin(a+.3)-.004)],[R*.25,R*.19,R*.06]),.007)
    bn=np.full(x.shape,1.,np.float32)
    for(by,bz,br,bl) in bones: s=cap(P,(-.03,by,bz),(bl,by,bz),br*1.08,br); a2=np.arctan2(z-bz,y-by); s=np.maximum(s,x-bl+br*.9*(1+np.sin(a2*2+seed)*.6+np.sin(a2*5)*.45)); s=D(s,cap(P,(bl-.02,by,bz),(bl+.02,by,bz),br*.55,br*.55),.002); bn=np.minimum(bn,s)
    f0=f; f=np.minimum(U(f,bn,.003),1); org=np.array([x[0,0,0],y[0,0,0],z[0,0,0]]); smp=lambda F,v:F[tuple(np.clip(np.rint((v-org)/h).astype(int),0,np.array(F.shape)-1).T)]
    def paint(v):
        q=np.hypot(v[:,1],v[:,2]); c=meaty(v,seed); lf=np.maximum(0,v[:,0]+.01)*.35; out=sm(R-.0045,R-.0015,q-lf); edge=smp(x-rag,v); c=mix(c,FAT,sm(R-.012,R-.006,q-lf)*(1-out)*.7); c=mix(c,FUR,out*sm(-.003,-.008,edge)); c=mix(c,'5c0a0a',out*sm(-.022,-.004,edge+.006*S(v,120))*.85)
        c=mix(c,BONE,sm(.0012,-.0004,smp(bn,v))); c=mix(c,'7a1512',sm(.0012,-.0004,smp(bn,v))*sm(.3,1.1,S(v,200))*.7); return c,out*sm(-.004,-.014,edge)
    sculpt(n,f,P,h,paint,tris,.0005,seed)
if want('stump'): stump('stump',.056,[(.004,.003,.0145,.062)],2600,3)
if want('neck'): stump('neck',.090,[(.036,0,.021,.052),(-.018,.006,.014,.030)],3000,6,.055)

# ---- pieces of meat, some with the skin still on ----
for n,(seed,r,sk) in {'meat0':(11,(.052,.036,.028),1),'meat1':(12,(.040,.034,.030),0),'meat2':(13,(.060,.026,.022),1),'meat3':(14,(.030,.026,.020),0)}.items():
    if not want(n): continue
    h=.0013; m=.014; P=grid(*[tuple(s*(q+m) for q in r) for s in(-1,1)],h); f=ell(P,(0,0,0),r); q=np.random.default_rng(seed)
    for i in range(5): d=q.normal(size=3); d/=np.linalg.norm(d); f=U(f,ell(P,d*np.array(r)*.6,np.array(r)*q.uniform(.35,.6,3)),.012)
    for i in range(4): d=q.normal(size=3); d/=np.linalg.norm(d); f=D(f,ell(P,d*np.array(r)*1.25,np.array(r)*.5),.006)          # bites out of it
    zt=r[2]*.45; f=U(f,np.maximum(np.maximum(np.abs(P[2]-zt+(P[0]**2+P[1]**2)*5)-.0035,ell(P,(0,0,zt),(r[0]*1.05,r[1]*1.05,.03))+nz(f.shape,6,seed)*.004),-1),.004) if sk else f
    def paint(v,seed=seed,zt=zt,sk=sk):
        c=meaty(v,seed); t=v[:,2]-zt+(v[:,0]**2+v[:,1]**2)*5; e=Smooth(seed)(v,70)*.002
        if sk: top=sm(.0005,.0028,t+e*.3); c=mix(c,FAT,sm(-.008,-.004,t+e)*(1-top)*.8); c=mix(c,FUR,top); return c,top
        return mix(c,FAT,sm(.4,1,Smooth(seed+3)(v,60))*.5),np.zeros(len(v))
    sculpt(n,f,P,h,paint,650,.0011,seed)
if want('bone0'):
    for n,(l,r,seed) in {'bone0':(.062,.0125,21),'bone1':(.040,.0085,22)}.items():
        h=.0010; P=grid((-l-.022,-.03,-.03),(l+.01,.03,.03),h); x,y,z=P; a=np.arctan2(z,y); f=cap(P,(-l,0,0),(l,0,0),r*1.05,r*.92); f=U(f,ell(P,(-l,.007,0),(r*1.2,r*.95,r*1.15)),.008); f=U(f,ell(P,(-l,-.007,.001),(r*1.2,r*.95,r*1.1)),.008); f=np.maximum(f,x-l*.7+r*(1.2+np.sin(a*2)*1.1+np.sin(a*5+1)*.6)); f=D(f,cap(P,(0,0,0),(l,0,0),r*.5,r*.5),.0015); f=U(f,tube(P,[(-l*.9,r*.9,0),(-l*.4,r*.8,r*.5),(0,r*.4,r*.8)],[.005,.004,.0015]),.004)
        def paint(v,l=l,r=r,seed=seed): q=Smooth(seed); c=np.tile(hexc(BONE),(len(v),1)); c=mix(c,'a8322c',sm(.1,1.2,q(v,110))*.7); c=mix(c,CLOT,sm(l*.2,l*.6,v[:,0])*sm(-.2,.9,q(v,160))*.8); c=mix(c,RAW,sm(r*.55,r*.45,np.hypot(v[:,1],v[:,2]))); return c,np.zeros(len(v))
        sculpt(n,f,P,h,paint,420,.0003,seed)

# ---- wounds that sit on somebody: ragged lips around a hole. Face +z, bent to fit a head ----
if want('wound0'):
    for n,(R,seed,st) in {'wound0':(.060,31,1.0),'wound1':(.048,32,1.5),'wound2':(.070,33,.8)}.items():
        h=.0015; P=grid((-R*1.7,-R*1.7,-.055),(R*1.7,R*1.7,.030),h); x,y,z=P; a=np.arctan2(y*st,x); q=np.sqrt(x*x+(y*st)**2); E=R*(1+.17*np.sin(a*2+seed)+.13*np.sin(a*5+seed*2)+.08*np.sin(a*9)); t=q/E; top=-(x*x+y*y)/(2*.15)
        H=top+.0085*np.exp(-((t-.93)/.16)**2)*(1+.4*np.sin(a*7+seed))-.0085*sm(.88,.45,t)-.034*sm(1.0,1.25,t)+nz(x.shape,4,seed)*.0016*sm(1.,.7,t); f=np.maximum(np.maximum((z-H)*.75,-(z-H+.012)),(t-1.24)*R*.7)
        for i in range(4): b_=i*1.7+seed; f=U(f,tube(P,[(R*.8*math.cos(b_),R*.8*math.sin(b_)/st,.002),(R*.25*math.cos(b_+.6),R*.25*math.sin(b_+.6)/st,-.004),(R*.7*math.cos(b_+2.7),R*.7*math.sin(b_+2.7)/st,.001)],[.006,.0034,.006]),.006)   # strings across the hole
        def paint(v,R=R,seed=seed,st=st):
            a=np.arctan2(v[:,1]*st,v[:,0]); q=np.hypot(v[:,0],v[:,1]*st); t=q/(R*(1+.17*np.sin(a*2+seed)+.13*np.sin(a*5+seed*2)+.08*np.sin(a*9))); c=meaty(v,seed); c=mix(c,CLOT,sm(.5,.2,t)*.6); c=mix(c,FAT,np.exp(-((t-.80)/.07)**2)*.75); c=mix(c,'7a1513',sm(.9,1.05,t)); c=mix(c,'4a0808',sm(1.1,1.3,t)); return c,np.zeros(len(v))
        sculpt(n,f,P,h,paint,900,.0006,seed)

# ---- what is inside: half of a body seen from the cut. Faces +x ----
if want('inside'):
    h=.0028; P=grid((-.055,-.105,-.80),(.05,.185,-.12),h); x,y,z=P; f=np.full(x.shape,1.,np.float32); bn=f.copy()
    for k_ in range(15): bn=np.minimum(bn,ell(P,(-.004,.118-.018*math.sin(k_*.21),-.165-k_*.040),(.022,.022,.0165)))
    for k_ in range(6): zz=-.235-k_*.046; bn=np.minimum(bn,tube(P,[(-.010,.105,zz+.012),(.004,.055,zz-.012),(-.002,-.005,zz-.026),(-.012,-.052,zz-.030)],[.0085,.0095,.0085,.006]))
    lung=U(ell(P,(-.018,.040,-.335),(.034,.066,.120)),ell(P,(-.012,-.012,-.405),(.040,.045,.052)),.02); q=[(-.012+.012*math.sin(i*1.9),.030+.062*math.sin(i*.93+.4),-.505-.0062*i+.012*math.cos(i*1.3)) for i in range(34)]; gut=tube(P,q,.0195); gut=gut-.0022*np.cos(np.sqrt((x*1.1)**2+y**2+z**2)*420)*.6
    liv=ell(P,(-.02,-.01,-.490),(.034,.080,.038)); back=np.maximum(np.maximum(np.abs(x+.040)-.010,ell(P,(-.04,.045,-.46),(.05,.125,.32))),-1); f=U(U(U(U(back,lung,.012),liv,.008),gut,.006),bn,.004); org=np.array([x[0,0,0],y[0,0,0],z[0,0,0]]); smp=lambda F,v:F[tuple(np.clip(np.rint((v-org)/h).astype(int),0,np.array(F.shape)-1).T)]
    def paint(v): c=meaty(v,41); w=lambda F:sm(.003,.0,smp(F,v)); c=mix(c,'b25a5e',w(lung)); c=mix(c,'5a1512',w(liv)); c=mix(c,'c47a72',w(gut)); c=mix(c,'8c2826',w(gut)*sm(.3,1.1,Smooth(8)(v,140))*.8); c=mix(c,BONE,w(bn)); c=mix(c,'7c1613',sm(.1,1.2,Smooth(9)(v,75))*.7); return c,np.zeros(len(v))
    sculpt('inside',f,P,h,paint,4200,.0007,41)
if want('gut'):
    h=.0011; P=grid((-.030,-.02,-.02),(.030,.02,.02),h); f=U(ell(P,(0,0,0),(.027,.0125,.0125)),ell(P,(.012,.002,.001),(.013,.0135,.0135)),.006); sculpt('gut',f,P,h,lambda v:(mix(mix(np.tile(hexc('c0716a'),(len(v),1)),'7c1613',sm(.3,1.1,Smooth(51)(v,190))),'d9a59a',sm(.5,1.3,Smooth(52)(v,150))*.6),np.zeros(len(v))),260,.0005,51)

# ---- blood is thick: drops, splats and pools with a rounded edge ----
def pool(n,balls,H_,tris,h):
    m=max(math.hypot(x,y)+r for x,y,r in balls)*1.25; P=grid((-m,-m,-.004),(m,m,H_*2.2),h); fld=sum(r*r/((P[0]-x)**2+(P[1]-y)**2+1e-6) for x,y,r in balls); e=np.clip(1-1/np.maximum(fld,1e-3),0,1); f=(P[2]-H_*np.sqrt(np.clip(e*2.6,0,1))*(1+.12*np.sin(P[0]*40)*np.cos(P[1]*37)))*.5; f=np.where(fld<1.0,np.maximum(f,.001),f); f=np.maximum(f,-(P[2]+.002)); sculpt(n,gaussian_filter(f,1.1),P,h,lambda v:(np.tile(hexc('5a0606'),(len(v),1)),np.zeros(len(v))),tris,0)
if want('pool0'):
    r=np.random.default_rng(5); pool('pool0',[(0,0,.16),(.12,.05,.10),(-.13,.04,.11),(.04,-.14,.10),(-.05,.15,.09),(.20,-.05,.05),(-.21,-.07,.045)],.0075,520,.0036)
    for i in range(3): b=[(0,0,.030)]+[(d*math.cos(a),d*math.sin(a),s) for a,d,s in((r.uniform(0,6.3),r.uniform(.035,.10),r.uniform(.006,.015)) for _ in range(11))]; pool(f'splat{i}',b,.0042,300,.0021)
    P=grid((-.014,-.014,-.014),(.014,.014,.026),.0011); f=U(ell(P,(0,0,0),(.009,.009,.009)),cap(P,(0,0,0),(0,0,.018),.007,.001),.006); sculpt('drop',f,P,.0011,lambda v:(np.tile(hexc('5a0606'),(len(v),1)),np.zeros(len(v))),90,0)

# ---- one shared picture ----
WET=('pool0','splat0','splat1','splat2','drop'); blood=bpy.data.materials.new('blood'); blood.use_nodes=True; b_=next(q for q in blood.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.085,.002,.002,1); b_.inputs['Roughness'].default_value=.09
CELL={'sewA':(0,.5,.5,.5),'sewB':(.5,.5,.5,.5),'inside':(0,.17,.36,.33),'stump':(.36,.25,.25,.25),'neck':(.61,.25,.25,.25),'wound0':(.36,.085,.16,.16),'wound1':(.52,.085,.16,.16),'wound2':(.68,.085,.16,.16),'meat0':(.86,.36,.14,.14),'meat1':(.86,.22,.14,.14),'meat2':(.86,.08,.14,.14),'meat3':(0,.05,.12,.12),'bone0':(.12,.05,.12,.12),'bone1':(.24,.05,.12,.12),'gut':(.36,0,.08,.08)}
skin=bpy.data.materials.new('ape'); skin.use_nodes=True; sn=skin.node_tree; imgs={}; sb=next(n for n in sn.nodes if n.type=='BSDF_PRINCIPLED'); sb.inputs['Roughness'].default_value=.42
for nm in('color','normal'):
    im=imgs[nm]=bpy.data.images.new('gore_'+nm,SIZE,SIZE); im.generated_color=(.25,.02,.02,1) if nm=='color' else (.5,.5,1,1); t=sn.nodes.new('ShaderNodeTexImage'); t.image=im; t.name=nm
    if nm=='normal': im.colorspace_settings.name='Non-Color'
for n,o in lows.items():
    act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.25,island_margin=.006); bpy.ops.object.mode_set(mode='OBJECT'); o.data.materials.append(blood if n in WET else skin)
    if n in WET: continue
    x,y,w,h_=CELL[n]; uv=np.empty(len(o.data.loops)*2,np.float32); u=o.data.uv_layers.active.data; u.foreach_get('uv',uv); uv=uv.reshape(-1,2)*np.array([w,h_])*.985+np.array([x,y])+.002; u.foreach_set('uv',uv.astype(np.float32).ravel())
sc.render.bake.use_clear=False
for h_ in hi.values(): h_.hide_render=True
for t_ in threads.values(): t_.hide_render=True
for nm in('color','normal'):
    L.new((em if nm=='color' else B).outputs[0],O.inputs[0]); t=sn.nodes[nm]; sn.nodes.active=t; t.select=True
    for n,o in lows.items():
        if n in WET: continue
        for q in lows.values(): q.hide_render=q is not o
        H=hi[n]; H.hide_render=False; act(o,H); bpy.ops.object.bake(type='EMIT' if nm=='color' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.006,max_ray_distance=.016,margin=5); H.hide_render=True
    im=imgs[nm]; im.file_format='JPEG'; im.filepath_raw=f'{OUT}/gore_{nm}.jpg'; im.save(); print('baked',nm,flush=True)
for h_ in set(hi.values()): bpy.data.objects.remove(h_)
sn.links.new(sn.nodes['color'].outputs[0],sb.inputs['Base Color']); q=sn.nodes.new('ShaderNodeNormalMap'); sn.links.new(sn.nodes['normal'].outputs[0],q.inputs['Color']); sn.links.new(q.outputs[0],sb.inputs['Normal'])
al=list(lows.values())+list(threads.values())
for o in al: o.hide_render=False
print('tris',sum(len(p.vertices)-2 for o in al for p in o.data.polygons)); act(al[0],*al[1:]); bpy.ops.export_scene.gltf(filepath=f'{OUT}/gore.glb',export_format='GLB',use_selection=True,export_yup=True,export_image_format='JPEG',export_jpeg_quality=86,export_animations=False)
# ---- look at it ----
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; next(n for n in W.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.16,.17,.2,1)
def lamp(l,e,c,s): d=bpy.data.lights.new('l','AREA'); d.energy=e; d.color=c; d.size=s; o=link('l',d); o.location=l; o.rotation_euler=(-o.location).to_track_quat('-Z','Y').to_euler()
lamp((-.8,-1.2,1.1),22,(1,.95,.9),.5); lamp((1.2,.4,.7),16,(.8,.88,1),.5)
AT={'sewA':(-.33,0,.23),'sewB':(-.33,0,.23),'sewT':(-.33,0,.23),'stump':(.10,0,.27),'neck':(.37,0,.24),'inside':(.80,0,.42),'wound0':(-.55,0,-.02),'wound1':(-.38,0,-.02),'wound2':(-.18,0,-.02),'meat0':(-.02,0,-.02),'meat1':(.11,0,-.02),'meat2':(.25,0,-.02),'meat3':(.37,0,-.02),'bone0':(.48,0,.0),'bone1':(.48,0,-.05),'gut':(.57,0,-.02),'pool0':(-.42,0,-.27),'splat0':(-.12,0,-.27),'splat1':(.12,0,-.27),'splat2':(.33,0,-.27),'drop':(.47,0,-.27)}
for o in al:
    o.location=AT[o.name]
    if o.name.startswith(('wound','pool','splat','meat')): o.rotation_euler=(1.1,0,0)
    if o.name in('stump','neck'): o.rotation_euler=(0,0,-1.0)
    if o.name=='inside': o.rotation_euler=(0,0,-1.35)
c=bpy.data.cameras.new('c'); c.lens=50; co=link('c',c); co.location=(.1,-1.95,.12); co.rotation_euler=(math.pi/2,0,0); sc.camera=co; sc.render.resolution_x=1500; sc.render.resolution_y=860; sc.cycles.samples=24; sc.view_settings.view_transform='Standard'; sc.render.filepath=PREV; bpy.ops.render.render(write_still=True); print('gore 0')
