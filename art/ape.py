"""Sculpts, textures and rigs the cute player ape. usage: python ape.py OUTDIR PREVIEW.png [fused|tank|bones|stuffy|gloop|bolt]   (other bodies: looks.py)
The body is one smooth sculpt (blended volumes, not separate shapes). Eyes sit at z=0, facing -Y."""
import bpy, sys, os, math, numpy as np, cv2
from types import SimpleNamespace
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from looks import LOOKS; from styles import STYLES; LOOKS.update(STYLES)
from mathutils import Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT,PREV=sys.argv[1:3]; LOOK=LOOKS[sys.argv[3]]() if len(sys.argv)>3 else None; QUICK='QUICK' in os.environ; h=.0062 if QUICK else getattr(LOOK,'grid',.0045)          # QUICK=1: a rough one, to look at the shape
lo=np.array([-1.0,-.34,-.86]); hi=np.array([1.0,.30,.29])
ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
half=ax[0]>-.03; Xs=ax[0][half]
X,Y,Z=np.meshgrid(Xs,ax[1],ax[2],indexing='ij'); AX=np.abs(X)
def ell(c,r,p=0):                                   # ellipsoid, p = pitch
    x,y,z=AX-c[0] if c[0] else X,Y-c[1],Z-c[2]
    if p: ca,sa=math.cos(p),math.sin(p); y,z=y*ca+z*sa,-y*sa+z*ca
    k0=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); k1=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6
    return k0*(k0-1)/k1
def cap(a,b,ra,rb,flip=False):
    a,b=np.array(a),np.array(b); d=b-a; px=AX
    t=np.clip(((px-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1)
    return np.sqrt((px-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def U(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k/4
def D(a,b,k): return -U(-a,b,k)
# torso: small shoulders, round tummy, rounded stump
f=ell((0,.05,-.33),(.150,.125,.14)); f=U(f,ell((0,.025,-.50),(.172,.158,.165)),.12); f=U(f,ell((0,.035,-.63),(.140,.128,.105)),.10)
f=U(f,cap((.02,.05,-.14),(.16,.045,-.235),.075,.065),.09); f=U(f,cap((0,.04,-.22),(0,.02,-.06),.095,.10),.07)
# head: big, round, soft
g=ell((0,.025,.035),(.160,.150,.148)); g=U(g,ell((.082,-.060,-.045),(.062,.060,.056)),.06)
g=U(g,ell((0,-.112,-.052),(.080,.056,.050)),.04); g=U(g,ell((0,-.085,-.098),(.060,.060,.034)),.04)
g=U(g,cap((.030,-.118,.078),(.082,-.098,.080),.016,.013),.035)
g=U(g,ell((.172,.030,.020),(.024,.046,.052)),.018); g=D(g,ell((.198,.012,.020),(.018,.030,.036)),.014)
g=D(g,ell((.058,-.128,.022),(.038,.030,.040)),.012); g=D(g,ell((.014,-.172,-.036),(.007,.012,.005)),.006)
Z=Z-7.5*X*X; g=D(g,ell((0,-.165,-.087),(.046,.05,.0145)),.008); Z=Z+7.5*X*X   # smile
for a,b,r in (((0,.0,.17),(0,-.045,.238),.026),((.012,.03,.17),(.040,.015,.232),.022),((0,.06,.165),(0,.07,.226),.022)): g=U(g,cap(a,b,r,.005),.02)
f=U(f,g,.045)
# arm (T-pose along X)
SH,EL,WR=(.215,.04,-.235),(.475,.055,-.25),(.735,.03,-.25)
f=U(f,ell((.205,.04,-.235),(.070,.068,.070)),.05)
f=U(f,cap(SH,EL,.053,.045),.05); f=U(f,cap(EL,WR,.047,.043),.04)
# hand, palm facing down
PALM=(.80,.02,-.25); p=ell(PALM,(.070,.060,.036)); f=U(f,p,.04)
FING=[[(.845,-.018,-.247),(.905,-.030,-.243),(.955,-.036,-.262)],[(.852,.018,-.245),(.918,.020,-.240),(.972,.022,-.260)],[(.842,.054,-.248),(.898,.068,-.245),(.944,.076,-.263)]]
FING=[[tuple(np.array(q)*[.97,1,1]) for q in F] for F in FING]
THUMB=[(.775,-.035,-.262),(.812,-.082,-.270),(.848,-.108,-.284)]
for F in FING+[THUMB]:
    q=U(cap(F[0],F[1],.0245,.0225),cap(F[1],F[2],.0225,.0200),.01); q=U(q,ell(F[1],(.0225,.0225,.0225)),.012); f=U(f,q,.012)
if LOOK: f=LOOK.shape(SimpleNamespace(base=f,U=U,D=D,ell=ell,cap=cap,X=X,Y=Y,Z=Z,AX=AX,SH=SH,EL=EL,WR=WR,PALM=PALM,FING=FING,THUMB=THUMB)).astype(np.float32)
f=np.concatenate([f[:0:-1][:0],f]) ; full=np.full((len(ax[0]),)+f.shape[1:],1.,np.float32)
full[half]=f; nh=int((~half).sum()); src=np.clip(np.rint((np.abs(ax[0][~half])-Xs[0])/h).astype(int),0,len(Xs)-1); full[~half]=f[src]
# hand-sculpted feel: lumpy, uneven surface
rng=np.random.default_rng(3)
def nz(s): n=gaussian_filter(rng.standard_normal(full.shape).astype(np.float32),s); return n/n.std()
full+=(nz(9)*.0006+nz(2.6)*.0003)*(LOOK.lump if LOOK else 1)
v,t,_,_=marching_cubes(full,0,spacing=(h,)*3); v=v+lo; t=t[:,::-1]
del full
def mkmesh(name,v,t):
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],t.tolist()); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); return o
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
hi_o=mkmesh('hi',v,t)
bpy.context.view_layer.update()
if hi_o.data.polygons[0].normal.dot(Vector(hi_o.data.polygons[0].center)-Vector((0,.05,-.4)))<0 : pass
import bmesh
bm=bmesh.new(); bm.from_mesh(hi_o.data); isl=set(bm.faces); 
if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
bm.to_mesh(hi_o.data); bm.free(); print('hi verts',len(v),flush=True)
# ---- paint ----
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
x,y,z=v.T; axx=np.abs(x); w=.5+.5*np.sin(x*31+np.sin(z*23)*2)*np.sin(z*29+y*17)
c=np.tile(hexc('b06a35'),(len(v),1)); mix=lambda c,h,m:c*(1-m[:,None])+hexc(h)*m[:,None]
c=mix(c,'8a4a22',sm(.03,.16,y)*.6); c=mix(c,'c98448',w*.25)
CR='f3dcb8'; belly=sm(1.,.8,np.sqrt((x/.125)**2+((z+.49)/.175)**2))*sm(.0,-.05,y); c=mix(c,CR,belly)
heart=np.minimum(np.sqrt(((axx-.056)/.066)**2+((z-.030)/.072)**2),np.sqrt((x/.108)**2+((z+.055)/.075)**2)); face=sm(1.08,.96,heart)*sm(-.02,-.06,y); c=mix(c,CR,face)
c=mix(c,'f08f86',sm(.030,.008,np.sqrt((axx-.095)**2+(z+.045)**2))*face*.6)
sock=sm(.052,.040,np.sqrt((axx-.058)**2+(z-.022)**2))*face; c=mix(c,'a8795a',sock*.7)
mouth=sm(1.12,.95,np.sqrt((x/.049)**2+((z+.087-7.5*x*x)/.0155)**2))*sm(-.09,-.10,y); c=mix(c,'5a1a20',mouth)
ear=sm(1.,.8,np.sqrt(((y-.012)/.032)**2+((z-.02)/.038)**2))*sm(.180,.184,axx)*(axx<.23)*(z>-.06); c=mix(c,'f0b49a',ear)
patch=sm(-.004,.004,(x-.385)+.012*np.sin(z*60))*sm(.004,-.004,(x-.60)+.01*np.sin(y*70)); c=mix(c,'4f86a8',patch*.95)      # sewn-on patch
bare=sm(.715,.735,axx+.006*np.sin(z*90+y*60)); c=mix(c,CR,bare)
mask=np.clip(1-.65*face-mouth-.65*bare,0,1)
if LOOK: c,mask=LOOK.paint(None,x,y,z)
A=hi_o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); A.data.foreach_set('color',np.column_stack([c,mask]).astype(np.float32).ravel())
m=bpy.data.materials.new('fur'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL')
at=N.new('ShaderNodeAttribute'); at.attribute_name='Col'; tc=N.new('ShaderNodeTexCoord')
def noise(scale,sc3,det=4):
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc3; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=.6; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
def math_(op,a,b):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,q in enumerate((a,b)):
        if isinstance(q,(int,float)): n.inputs[i].default_value=q
        else: L.new(q,n.inputs[i])
    return n.outputs[0]
sep=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sep.inputs[0]); arm=math_('GREATER_THAN',math_('ABSOLUTE',sep.outputs[0],0),.24)
fz,fx=noise(150,(1,1,.13)),noise(150,(.13,1,1)); fur=math_('ADD',math_('MULTIPLY',fz,math_('SUBTRACT',1,arm)),math_('MULTIPLY',fx,arm))
skin=noise(120,(1,1,1),6); hgt=math_('ADD',math_('MULTIPLY',fur,at.outputs['Alpha']),math_('MULTIPLY',math_('MULTIPLY',skin,.55),math_('SUBTRACT',1,at.outputs['Alpha'])))
if getattr(LOOK,'weave',0):                         # cloth: threads crossing over and under
    mv=lambda i:math_('SINE',math_('MULTIPLY',sep.outputs[i],LOOK.weave),0); hgt=math_('ADD',math_('MULTIPLY',hgt,.35),math_('MULTIPLY',math_('ADD',math_('MULTIPLY',mv(0),mv(2)),1),.33))
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=LOOK.fur if LOOK else .0055; L.new(hgt,bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal'])
ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.07; ao.samples=16
k=math_('MULTIPLY',math_('ADD',math_('MULTIPLY',hgt,.8),.62),math_('POWER',ao.outputs['AO'],1.3))
mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(at.outputs['Color'],mx.inputs[0]); L.new(k,mx.inputs['Scale']); em=N.new('ShaderNodeEmission'); L.new(mx.outputs[0],em.inputs[0]); hi_o.data.materials.append(m)
# ---- game mesh: reduce, unwrap, bake ----
low=hi_o.copy(); low.data=hi_o.data.copy(); low.name='ape'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more):
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in (o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=(LOOK.tris if LOOK else 11000)/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('ape'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree
sc.render.engine='CYCLES'; sc.cycles.samples=3 if QUICK else 24; TX=1024 if QUICK else 2048; imgs={}
for nm in('color','normal'):
    im=imgs[nm]=bpy.data.images.new('ape_'+nm,TX,TX); 
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; n.select=True
    L.new((em if nm=='color' else B).outputs[0],O.inputs[0])
    act(low,hi_o); bpy.ops.object.bake(type='EMIT' if nm=='color' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.012,max_ray_distance=.03,margin=8)
    im.file_format='JPEG'; im.filepath_raw=f'{OUT}/ape_{nm}.jpg'; im.save()
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED'); lb.inputs['Roughness'].default_value=LOOK.rough if LOOK else .85; lb.inputs['Metallic'].default_value=LOOK.metal if LOOK else 0
ti=[n for n in LN.nodes if n.type=='TEX_IMAGE']; LN.links.new(ti[0].outputs[0],lb.inputs['Base Color']); nm=LN.nodes.new('ShaderNodeNormalMap'); LN.links.new(ti[1].outputs[0],nm.inputs['Color']); LN.links.new(nm.outputs[0],lb.inputs['Normal'])
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-.72),(0,.05,-.22),None),'head':((0,.03,-.10),(0,.0,.12),'spine'),'jaw':((0,-.01,-.085),(0,-.14,-.13),'head')}
sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((.84,.02,-.25),s),'fore'+S)
    for i,F in enumerate(FING+[THUMB]):
        bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(a,b,p) in bones.items():
    e=ar.edit_bones.new(n); e.head=a; e.tail=b
    if p: e.parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]
for n,(a,b,p) in bones.items():
    a,b=np.array(a),np.array(b); d=b-a; q=np.clip((P-a)@d/(d@d),0,1); r=np.linalg.norm(P-a-q[:,None]*d,axis=1)
    if n=='spine': r=np.maximum(r-.10,.004)
    if n=='head': r=np.maximum(r-.085,.004)
    if n[0]=='f' and n[1].isdigit(): r=np.where(np.abs(P[:,0])<.77,9,r*.8)
    if n=='jaw': r=np.where(LOOK.jaw(P) if LOOK else (P[:,2]<-.088+7.5*P[:,0]**2)&(np.abs(P[:,0])<.07)&(P[:,2]>-.15)&(P[:,1]<-.02),.002+np.maximum(0,(P[:,1]+.07))*.8,9)
    if n[-1] in 'LR': r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.02,.004)+np.maximum(0,.20-np.abs(P[:,0]))*1.2
    W.append(1/np.maximum(r,.003)**5)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W=W*m0; W/=W.sum(1,keepdims=True)
if hasattr(LOOK,'gape'):                                 # a mouth drawn on: the skin under it stretches down with the chin
    k=np.array([LOOK.gape(*p) for p in P]); bn=list(bones); hi_,ji=bn.index('head'),bn.index('jaw'); t=W[:,hi_]+W[:,ji]; W[:,hi_]=t*(1-k); W[:,ji]=t*k
for j,n in enumerate(bones):
    vg=low.vertex_groups.new(name=n)
    for i in np.nonzero(W[:,j]>.01)[0]: vg.add([int(i)],float(W[i,j]),'REPLACE')
# ---- eyes, teeth, claws, stitches ----
def smat(n,c,r=.3,e=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*hexc(c),1); b.inputs['Roughness'].default_value=r
    if e: b.inputs['Emission Color'].default_value=(*hexc(c),1); b.inputs['Emission Strength'].default_value=e
    return m
WH,PU,TO,CL,TH=smat('eye','fbf8f0',.1),smat('pupil','120c0a',.05),smat('tooth','e8757c',.4),smat('claw','ffffff',.2,1.5),smat('thread','fff3dc',.8); parts=[low]
def add(o,mt,bone):
    o.data.materials.append(mt); act(o); bpy.ops.object.transform_apply(); bpy.ops.object.shade_smooth()
    if not o.data.uv_layers: o.data.uv_layers.new(name=low.data.uv_layers[0].name)
    o.data.uv_layers[0].name=low.data.uv_layers[0].name; o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))),1,'REPLACE'); parts.append(o)
def sph(c,r,mt,bone,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=r,location=c); o=bpy.context.object; o.scale=s; add(o,mt,bone)
def spike(base,tip,r,mt,bone,bend=(0,0,0)):          # curved, tapered
    a,b=Vector(base),Vector(tip); cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(5); cu.use_fill_caps=True
    for i,q in enumerate(sp.points): k=i/5; q.co=(*(a.lerp(b,k)+Vector(bend)*math.sin(math.pi*k)),1); q.radius=max(.04,(1-k**1.6))
    o=bpy.data.objects.new('s',cu); sc.collection.objects.link(o); act(o); bpy.ops.object.convert(target='MESH'); add(bpy.context.object,mt,bone)
def stitch(c,along,across,nrm,L_,bone):
    a,b=Vector(c)-Vector(across)*L_,Vector(c)+Vector(across)*L_; cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0024; cu.bevel_resolution=1; sp=cu.splines.new('POLY'); sp.points.add(4); cu.use_fill_caps=True
    for i,q in enumerate(sp.points): k=i/4; q.co=(*(a.lerp(b,k)+Vector(nrm)*(.004*math.sin(math.pi*k)-.002)),1)
    o=bpy.data.objects.new('t',cu); sc.collection.objects.link(o); act(o); bpy.ops.object.convert(target='MESH'); add(bpy.context.object,TH,bone)
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromObject(low,bpy.context.evaluated_depsgraph_get())
def ray(o,d): return bv.ray_cast(Vector(o),Vector(d))[0]
def disc(c,r,dep,mt,bone,rot): bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=dep,location=c,rotation=rot.to_euler()); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=min(r,dep)*.2; b.segments=3; act(o); bpy.ops.object.modifier_apply(modifier='b'); add(o,mt,bone)
def torus(c,R,r,mt,bone,rot): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=36,minor_segments=10,location=c,rotation=rot.to_euler() if hasattr(rot,'to_euler') else rot); add(bpy.context.object,mt,bone)
def box(c,b_,mt,bone): bpy.ops.mesh.primitive_cube_add(size=2,location=c); o=bpy.context.object; o.scale=b_; act(o); bpy.ops.object.transform_apply(location=False); b=o.modifiers.new('b','BEVEL'); b.width=min(b_)*.45; b.segments=2; bpy.ops.object.modifier_apply(modifier='b'); add(o,mt,bone)
def wire(pts,r,mt,bone):
    cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=1; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new('w',cu); sc.collection.objects.link(o); act(o); bpy.ops.object.convert(target='MESH'); add(bpy.context.object,mt,bone)
def metal(m): next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=.8
if LOOK: LOOK.parts(SimpleNamespace(V=Vector,smat=smat,sph=sph,spike=spike,stitch=stitch,ray=ray,disc=disc,torus=torus,box=box,wire=wire,metal=metal,low=low,add=add,PU=PU,CL=CL,TH=TH,FING=FING))
else:
    for s in(1,-1):
        e=Vector((s*.058,-.108,.022)); R=.0415; sph(e,R,WH,'head',(1,1,1.08)); dr=Vector((-s*.10,-1,.0)).normalized(); r=.0285
        sph(e+dr*(R-r*.72),r,PU,'head',(1,1,1.1)); sph(e+dr*(R+.0045)+Vector((-.0095,-.001,.012)),.0068,CL,'head'); sph(e+dr*(R+.0045)+Vector((.009,0,-.010)),.0032,CL,'head')
    sph((0,-.130,-.0955),.019,TO,'jaw',(1.1,1.2,.42))
    for xx,bone in((.385,'upperL'),(.60,'foreL')):
        for i in range(14):
            a=i/14*math.tau; di=Vector((0,math.cos(a),math.sin(a))); hit=bv.ray_cast(Vector((xx,.05,-.25))+di*.2,-di)
            if hit[0]: q=hit[0]; q.x=xx-(.012*math.sin(q.z*60) if xx<.5 else .01*math.sin(q.y*70)); stitch(q,di,(1,0,0),di,.013,bone)
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro
print('ape tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/ape.glb',export_format='GLB',use_selection=True,export_yup=True,export_image_format='JPEG',export_animations=False)
if 'NOVIEW' in os.environ: sys.exit()
# ---- preview ----
def light(loc,e,c,s):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=c; l.size=s; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector((0,0,-.25))-o.location).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
light((-1.2,-1.6,1.1),60,(.85,.93,1),.8); light((1.6,.9,.6),60,(1,.78,.6),.8); light((.6,-2,-.6),22,(1,.92,.85),1.5)
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.07,.075,.10,1)
from mathutils import Matrix
def rotb(n,ax,a):
    pb=ro.pose.bones[n]; bpy.context.view_layer.update(); T=Matrix.Translation(pb.head); pb.matrix=T@Matrix.Rotation(a,4,ax)@T.inverted()@pb.matrix; bpy.context.view_layer.update()
rotb('upperL','Y',.75); rotb('foreL','Z',-.9); rotb('upperR','Y',-1.0); rotb('foreR','Z',.7)
for S in 'LR':
    for i in range(3): rotb(f'f{i}a{S}','Y',.35 if S=='L' else -.35)
sc.render.resolution_x=900; sc.render.resolution_y=900; sc.cycles.samples=48; sc.view_settings.view_transform='Standard'
ims=[]
for loc,tg,fl in(((-.55,-2.3,.15),(0,0,-.3),50),((-.12,-.62,.03),(0,0,.0),40),((1.5,1.9,.3),(0,0,-.3),50)):
    c=bpy.data.cameras.new('c'); c.lens=fl; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); sc.camera=o
    sc.render.filepath=PREV+f'{len(ims)}.png'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread(sc.render.filepath))
cv2.imwrite(PREV,np.hstack(ims))
