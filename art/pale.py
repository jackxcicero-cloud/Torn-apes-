"""The Pale One, the monster of NPC: far too tall, chalk white, a grin that goes most of the way around. usage: python pale.py OUTDIR
Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man, only longer."""
import bpy, bmesh, sys, math, os, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
from scipy.interpolate import RegularGridInterpolator as RG
OUT=sys.argv[1]; Q=os.environ.get('QUICK'); h=.010 if Q else .0078
lo=np.array([-.04,-.30,-2.80]); hi=np.array([1.72,.32,.34]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
X,Y,Z=np.meshgrid(*ax,indexing='ij'); AX=np.abs(X)
def ell(c,r):
    x,y,z=AX-c[0],Y-c[1],Z-c[2]; a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return a*(a-1)/b
def cap(a,b,ra,rb):
    a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((AX-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1); return np.sqrt((AX-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def U(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k/4
def D(a,b,k): return -U(-a,b,k)
SH,EL,WR=(.225,.05,-.42),(.76,.075,-.43),(1.27,.03,-.42); HI,KN,AN=(.095,.05,-1.34),(.105,.015,-2.02),(.105,.065,-2.64)
# a rib cage with skin on it, a waist that is hardly there, two hip bones
rib=ell((0,.055,-.64),(.200,.125,.27)); w=.0075*np.sin(Z*70+AX*9)*np.clip((-.50-Z)/.06,0,1)*np.clip((Z+.92)/.08,0,1)*np.clip((AX-.03)/.05,0,1); f=rib+w
f=U(f,cap((0,.05,-.95),(0,.06,-1.24),.080,.085),.10); f=U(f,ell((.055,.05,-1.27),(.085,.080,.095)),.05); f=U(f,cap((.115,-.015,-1.21),(.075,-.045,-1.27),.016,.012),.03); f=U(f,cap((0,.05,-1.33),(0,.05,-1.36),.060,.050),.06)
f=U(f,cap((.02,-.045,-.415),(.215,.02,-.395),.014,.016),.025); f=U(f,cap((.05,.09,-.36),(.225,.05,-.42),.052,.060),.08)          # collar bones and shoulders
for k in range(9): f=U(f,ell((0,.168-.004*abs(k-3),-.48-.085*k),(.020,.018,.026)),.02)          # spine
f=U(f,cap((0,.070,-.42),(0,.030,-.13),.048,.043),.06); f=U(f,cap((.020,-.030,-.40),(.050,.0,-.17),.009,.010),.018); f=U(f,cap((0,.004,-.44),(0,-.020,-.20),.040,.036),.05)          # neck with cords in it
# head: long, bald, with a chin
f=U(f,ell((0,.035,.075),(.108,.135,.135)),.05); f=U(f,ell((0,-.030,-.055),(.080,.080,.105)),.06); f=U(f,ell((.062,-.055,-.028),(.032,.040,.024)),.03); f=U(f,ell((0,-.070,.052),(.082,.034,.018)),.03)
f=D(f,ell((.044,-.108,.004),(.032,.052,.028)),.018); f=D(f,ell((.010,-.118,-.040),(.006,.02,.013)),.006); f=U(f,ell((0,-.092,-.018),(.010,.022,.030)),.02); f=U(f,ell((.108,.03,.0),(.012,.026,.036)),.012)
mz=-.094+1.05*np.power(AX/.085,2)*.036; mouth=np.maximum(np.maximum(np.abs(Z-mz)-(.020-.13*AX),AX-.088),Y+.018); f=D(f,mouth,.006)
# arms and legs: bone, two knobs, bone
f=U(f,cap(SH,EL,.052,.036),.05); f=U(f,ell((.46,.05,-.42),(.16,.044,.046)),.04); f=U(f,ell(EL,(.050,.046,.044)),.025); f=U(f,cap(EL,WR,.036,.026),.03); f=U(f,ell((.90,.066,-.425),(.13,.045,.042)),.04); f=U(f,ell((1.25,.036,-.405),(.022,.028,.024)),.015)
f=U(f,cap(HI,KN,.084,.048),.05); f=U(f,ell((.102,.01,-1.62),(.066,.068,.20)),.05); f=U(f,ell((.106,-.005,-2.02),(.052,.056,.062)),.025); f=U(f,cap(KN,AN,.046,.032),.03); f=U(f,ell((.108,.078,-2.22),(.048,.056,.16)),.04)
f=U(f,cap(AN,(.110,.03,-2.70),.038,.036),.03); f=U(f,cap((.110,.05,-2.70),(.118,-.13,-2.725),.038,.030),.03)
for i in range(4): f=U(f,cap((.090+.021*i,-.13,-2.725),(.084+.026*i,-.205+.014*i,-2.735),.016,.011),.010)
f=np.maximum(f,-(Z+2.752))
PALM=(1.36,.025,-.42); f=U(f,ell(PALM,(.080,.058,.024)),.03)
FING=[[(1.415,-.030,-.415),(1.560,-.046,-.405),(1.690,-.050,-.450)],[(1.425,.018,-.413),(1.580,.020,-.402),(1.700,.022,-.452)],[(1.410,.062,-.416),(1.540,.080,-.406),(1.655,.090,-.450)]]; TH=[(1.325,-.040,-.430),(1.400,-.105,-.435),(1.470,-.165,-.455)]
for F in FING+[TH]: f=U(f,U(U(cap(F[0],F[1],.0170,.0125),ell(F[1],(.018,.017,.016)),.008),cap(F[1],F[2],.0125,.0060),.008),.012)
n0=int(round(.04/h)); full=np.concatenate([f[:n0:-1],f[n0:]],0); x0=-(f.shape[0]-n0-1)*h; rng=np.random.default_rng(5)
def nz(s): n=gaussian_filter(rng.standard_normal(full.shape).astype(np.float32),s); return n/n.std()
full=np.pad(full+nz(7)*.0016+nz(2.2)*.0004,1,constant_values=1.); v,t,_,_=marching_cubes(full,0,spacing=(h,)*3); v=v+np.array([x0-h,lo[1]-h,lo[2]-h]); t=t[:,::-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('hi'); me.from_pydata(v.tolist(),[],t.tolist()); hi_o=bpy.data.objects.new('hi',me); sc.collection.objects.link(hi_o)
bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); print('hi',len(v),flush=True)
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)]); x,y,z=v.T; a=np.abs(x); mix=lambda c,h_,m:c*(1-m[:,None])+hexc(h_)*m[:,None]
blot=lambda f1,f2,f3:np.sin(x*f1+np.sin(z*f2)*2)+np.sin(z*f3+y*31+np.sin(x*f1*.7)*2)
c=np.tile(hexc('d6d1c6'),(len(v),1)); c=mix(c,'b9aea6',sm(.2,1.7,blot(9,7,6))*.6); c=mix(c,'97848a',sm(.9,1.8,blot(23,17,19))*.35)
r=np.minimum(np.abs(a-(.225+.55*0)),9); joints=np.maximum.reduce([np.exp(-((a-p[0])**2+(z-p[2])**2)/.0035) for p in(EL,WR,KN,AN)]); c=mix(c,'9a7f7c',joints*.55); c=mix(c,'5b4a4c',sm(1.50,1.68,a)*.85)
eye=sm(1.25,.75,np.sqrt(((a-.044)/.040)**2+((z-.004)/.036)**2))*sm(.02,-.04,y); c=mix(c,'0d0708',eye); MZ=-.094+1.05*(a/.085)**2*.036; m=sm(.034,.012,np.abs(z-MZ))*sm(.108,.084,a)*sm(.02,-.03,y); c=mix(c,'2a0a0a',m)
drip=sm(.018,.0,np.abs(np.sin(x*55)*.03))*sm(-.10,-.13,z)*sm(-.34,-.16,z)*sm(.075,.05,a)*sm(.0,-.03,y); c=mix(c,'5a0f0d',drip*.8); hands=sm(1.18,1.50,a)*sm(-.4,1.,blot(17,30,22)); c=mix(c,'4f0d0b',hands*.75)
me.color_attributes.new('paint','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([c,np.ones(len(v))]).astype(np.float32).ravel())
mt=bpy.data.materials.new('hi'); mt.use_nodes=True; nt=mt.node_tree; N=nt.nodes; L=nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='paint'; tc=N.new('ShaderNodeTexCoord')
def noise(s,s3,d=5):
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=s3; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
def M_(op,p,q):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,k in enumerate((p,q)):
        if isinstance(k,(int,float)): n.inputs[i].default_value=k
        else: L.new(k,n.inputs[i])
    return n.outputs[0]
hg=M_('ADD',M_('MULTIPLY',noise(60,(1,1,.35)),.5),M_('ADD',M_('MULTIPLY',noise(13,(1,1,1)),.5),M_('MULTIPLY',noise(190,(1,1,1)),.3))); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.007; L.new(hg,bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal'])
ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.11; ao.samples=12; k=M_('MULTIPLY',M_('ADD',M_('MULTIPLY',hg,.45),.62),M_('POWER',ao.outputs['AO'],1.5)); mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(at.outputs['Color'],mx.inputs[0]); L.new(k,mx.inputs['Scale']); em=N.new('ShaderNodeEmission'); L.new(mx.outputs[0],em.inputs[0]); me.materials.append(mt)
low=hi_o.copy(); low.data=me.copy(); low.name='pale'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=11000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('pale'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=4 if Q else 14
for nm in('paint','normal'):
    SZ=1024 if Q or nm=='normal' else 2048; im=bpy.data.images.new('p_'+nm,SZ,SZ)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm=='paint' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm=='paint' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/pale_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o); print('baked',flush=True)
bones={'spine':((0,.05,-1.30),(0,.05,-.42),None),'head':((0,.03,-.17),(0,0,.16),'spine'),'jaw':((0,.0,-.055),(0,-.09,-.12),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.41,.02,-.42),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.112,-.13,-2.72),s),'shin'+S)
    for i,F in enumerate(FING+[TH]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r_) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r_: e.parent=ar.edit_bones[r_]
bpy.ops.object.mode_set(mode='OBJECT'); P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.30,9*(P[:,2]>-.16)+r,np.maximum(r-.14,.004))
    if n=='head': r=np.where(P[:,2]>-.20,np.maximum(r-.15,.004),r)
    if n=='jaw': r=np.where((P[:,2]<-.094+1.05*(A_/.085)**2*.036)&(P[:,2]>-.175)&(P[:,1]<.0)&(A_<.095),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.32,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.03,.004)+np.maximum(0,.21-A_)*1.6
    if n.startswith('thigh'): r=np.maximum(r-.04,.004)+np.maximum(0,P[:,2]+1.36)*1.6
    W.append(1/np.maximum(r,.003)**4)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W*=m0; W/=W.sum(1,keepdims=True)
for j,n in enumerate(bones):
    vg=low.vertex_groups.new(name=n)
    for i in np.nonzero(W[:,j]>.01)[0]: vg.add([int(i)],float(W[i,j]),'REPLACE')
def smat(n,c_,r=.4):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=next(k for k in q.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*hexc(c_),1); b.inputs['Roughness'].default_value=r; return q
parts=[low]; uvn=low.data.uv_layers[0].name
def add(o,mt_,bone):
    o.data.materials.append(mt_); act(o); bpy.ops.object.transform_apply(); bpy.ops.object.shade_smooth()
    if not o.data.uv_layers: o.data.uv_layers.new(name=uvn)
    o.data.uv_layers[0].name=uvn; o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))),1,'REPLACE'); parts.append(o)
def ball(p,r,mt_,bone,s=(1,1,1)): bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=r,location=p); o=bpy.context.object; o.scale=s; add(o,mt_,bone)
hole,pup,tooth,gum=smat('hole','060304',.6),smat('pupil','ffffff',.1),smat('tooth','cdbd92',.3),smat('gum','3a0d10',.25)
for s in(1,-1): ball((s*.044,-.060,.004),.030,hole,'head'); ball((s*.043,-.088,.004),.0058,pup,'head')
ball((0,-.030,-.090),.050,hole,'head',(1.25,.85,.55))
n=13
for i in range(n):                                    # small teeth, too many of them
    u=-1+2*i/(n-1); X_=u*.074; Y_=-.092+.052*u*u; Zm=-.094+1.05*(abs(X_)/.085)**2*.036; k=1-.35*abs(u)
    ball((X_,Y_,Zm+.011*k),.0068,tooth,'head',(.92,.7,1.75*k)); ball((X_,Y_+.004,Zm-.012*k),.0062,tooth,'jaw',(.92,.7,1.6*k))
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/pale.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
