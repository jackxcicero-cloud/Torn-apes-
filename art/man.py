"""Sculpts and rigs the candy man: one body, two outfits (happy and butcher). usage: python man.py OUTDIR PREVIEW.png
Eyes sit at z=0, facing -Y, arms out. Bone names match the apes so the game can pose him the same way, plus legs."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT,PREV=sys.argv[1:3]; h=.0085
lo=np.array([0-.04,-.36,-2.20]); hi=np.array([1.30,.36,.30]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
X,Y,Z=np.meshgrid(*ax,indexing='ij'); AX=np.abs(X)
def ell(c,r,p=0):
    x,y,z=AX-c[0],Y-c[1],Z-c[2]
    if p: ca,sa=math.cos(p),math.sin(p); y,z=y*ca+z*sa,-y*sa+z*ca
    a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return a*(a-1)/b
def cap(a,b,ra,rb):
    a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((AX-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1)
    return np.sqrt((AX-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def U(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k/4
def D(a,b,k): return -U(-a,b,k)
SH,EL,WR=(.27,.05,-.36),(.66,.065,-.37),(1.02,.03,-.37); HI,KN,AN=(.125,.05,-1.10),(.14,.02,-1.62),(.145,.06,-2.05)
# body: heavy shoulders, big belly
f=ell((0,.06,-.50),(.30,.19,.25)); f=U(f,ell((0,.01,-.82),(.27,.235,.27)),.16); f=U(f,ell((0,.05,-1.06),(.23,.18,.16)),.12); f=U(f,cap((.03,.07,-.22),(.27,.06,-.33),.12,.11),.12)
f=U(f,cap((0,.05,-.30),(0,.02,-.06),.115,.105),.08); f=U(f,ell((0,.03,.06),(.125,.145,.155)),.06)
f=U(f,cap(SH,EL,.095,.072),.08); f=U(f,ell((.42,.03,-.36),(.13,.075,.08)),.05); f=U(f,cap(EL,WR,.070,.048),.05); f=U(f,ell((.77,.06,-.37),(.13,.078,.074)),.05)
f=U(f,cap(HI,KN,.125,.088),.06); f=U(f,cap(KN,AN,.085,.062),.05); f=U(f,ell((.142,.09,-1.76),(.075,.085,.14)),.05); f=U(f,cap(AN,(.15,.0,-2.13),.075,.07),.05); f=U(f,ell((.155,-.10,-2.125),(.080,.17,.066)),.05); f=np.maximum(f,-(Z+2.178))
f=U(f,-(-np.abs(np.sqrt((AX-.665)**2*0+(Y-.065)**2+(Z+.37)**2)-.078)+.012)+np.maximum(0,np.abs(AX-.665)-.02)*3,.02)     # rolled sleeve cuff
# hand
PALM=(1.11,.02,-.37); p=ell(PALM,(.080,.066,.036)); f=U(f,p,.045)
FING=[[(1.165,-.030,-.365),(1.225,-.042,-.362),(1.272,-.046,-.382)],[(1.172,.014,-.363),(1.236,.016,-.358),(1.286,.018,-.380)],[(1.16,.058,-.366),(1.216,.070,-.364),(1.26,.078,-.382)]]; THUMB=[(1.075,-.045,-.385),(1.115,-.098,-.392),(1.15,-.128,-.405)]
for F in FING+[THUMB]: f=U(f,U(cap(F[0],F[1],.0255,.0225),cap(F[1],F[2],.0225,.017),.012),.016)
# ape face worn over his own
g=ell((0,-.085,.045),(.150,.085,.165)); g=U(g,ell((0,-.150,-.035),(.095,.070,.062)),.05); g=U(g,ell((.165,-.03,.04),(.040,.022,.058)),.02); g=U(g,cap((0,-.165,.088),(.085,-.140,.092),.026,.024),.03)
g=D(g,ell((.055,-.180,.035),(.034,.050,.032)),.010); g=D(g,ell((.020,-.225,-.010),(.011,.02,.009)),.008); mz=-.060+.9*AX**2*2.2; m=np.maximum(np.abs(Z-mz)-.0065,np.maximum(AX-.075,Y+.10)); g=D(g,m,.010)
face=g; f=U(f,g,.012)
# apron: a thick sheet hanging down the front
ap=np.maximum(np.maximum(np.abs(f-.016)-.010,Y+.02),np.maximum(AX-np.where(Z>-.55,.15+.0*Z,.235),np.maximum(Z+.33,-(Z+1.52)))); skirt=np.maximum(np.abs(Y-(-.150-.05*np.cos(AX*9)-.018*np.sin(X*34)))-.011,np.maximum(AX-.245,np.maximum(Z+.98,-(Z+1.56)))); f=U(f,ap,.012); f=U(f,skirt,.012)
rng=np.random.default_rng(3); full=np.concatenate([f[:int(round(.04/h)):-1],f[int(round(.04/h)):]],0); x0=-(f.shape[0]-int(round(.04/h))-1)*h
def nz(s): n=gaussian_filter(rng.standard_normal(full.shape).astype(np.float32),s); return n/n.std()
full=full+nz(6)*.0022+nz(2.4)*.0006; full=np.pad(full,1,constant_values=1.)
v,t,_,_=marching_cubes(full,0,spacing=(h,)*3); v=v+np.array([x0-h,lo[1]-h,lo[2]-h]); t=t[:,::-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('hi'); me.from_pydata(v.tolist(),[],t.tolist()); hi_o=bpy.data.objects.new('hi',me); sc.collection.objects.link(hi_o)
bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); print('hi',len(v),flush=True)
# ---- paint two outfits ----
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
from scipy.interpolate import RegularGridInterpolator as RG
S=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([np.abs(v[:,0]),v[:,1],v[:,2]]))
x,y,z=v.T; a=np.abs(x); mix=lambda c,h_,m:c*(1-m[:,None])+hexc(h_)*m[:,None]; blot=lambda f1,f2,f3:np.sin(x*f1+np.sin(z*f2)*2)+np.sin(z*f3+y*31+np.sin(x*f1*.7)*2)
fc=sm(.012,.002,S(face)); apr=np.maximum(sm(.010,.003,S(ap)),sm(.010,.003,S(skirt)))*sm(-.01,-.05,y); head=sm(-.20,-.16,z)*(a<.24); arm=sm(.66,.68,a); pants=sm(-1.0,-1.03,z)*(1-sm(.5,.6,a)); boot=sm(-1.97,-2.0,z)
tan=np.sqrt((np.maximum(np.abs(a-.052),0)/.075)**2+((z-.055)/.085)**2); tan=np.minimum(tan,np.sqrt((x/.115)**2+((z+.045)/.085)**2)); tan=sm(1.12,.96,tan)*fc*sm(-.07,-.10,y)
def paint(happy):
    c=np.tile(hexc('fbf4ea' if happy else '8d8574'),(len(v),1))
    if happy: st=sm(-.15,.15,np.sin(x*62)) ; c=mix(c,'d6303c',st)
    else: c=mix(c,'5a5245',sm(.3,1.6,blot(11,9,13))*.7); c=mix(c,'4a0c0a',sm(.9,1.7,blot(9,14,8)+sm(.4,.7,a)*.7)*.85)
    c=mix(c,'f0b48c' if happy else 'a8806c',np.maximum(arm,head)); 
    if not happy: c=mix(c,'5d0f0d',arm*sm(-.6,1.0,blot(16,30,22)+sm(.8,1.05,a)*1.6)*.9)
    c=mix(c,'fff6ec' if happy else '2b2a2c',pants); 
    if happy: c=mix(c,'d6303c',pants*sm(-.1,.1,np.sin(x*55)))
    c=mix(c,'5a2d1a' if happy else '17130f',boot); c=mix(c,'ff9fc4' if happy else '6f5a40',apr)
    if not happy: c=mix(c,'3f0806',apr*sm(-.2,1.1,blot(15,8,11)+1.0*sm(-.6,-1.0,z)-.2)*.93)
    c=mix(c,'c97a35' if happy else '6e3f1f',fc); c=mix(c,'f8dcb4' if happy else 'a58a68',tan)
    if happy: c=mix(c,'ff8f8f',tan*sm(.034,.012,np.sqrt((a-.100)**2+(z+.012)**2)))
    else: c=mix(c,'5a1512',fc*sm(.7,1.0,np.sqrt((x/.165)**2+((z-.04)/.175)**2))*.9); c=mix(c,'4d1a16',fc*sm(.9,1.7,blot(33,21,27))*.6)
    c=mix(c,'fdfdfd' if happy else '0b0606',sm(.040,.032,np.sqrt((a-.055)**2+(z-.035)**2))*sm(-.10,-.12,y)*(1. if not happy else 0.)); c=mix(c,'7a2430' if happy else '160405',sm(.013,.008,np.abs(z-(-.060+1.98*a**2)))*sm(.084,.076,a)*sm(-.12,-.14,y)*fc); return c
fur=fc*(1-tan)
for nm,hp in(('happy',1),('gore',0)): me.color_attributes.new(nm,'FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([paint(hp),fur]).astype(np.float32).ravel())
m=bpy.data.materials.new('hi'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='happy'; tc=N.new('ShaderNodeTexCoord')
def noise(scale,s3,det=5):
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=s3; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
def M_(op,p,q):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,k in enumerate((p,q)):
        if isinstance(k,(int,float)): n.inputs[i].default_value=k
        else: L.new(k,n.inputs[i])
    return n.outputs[0]
hg=M_('ADD',M_('MULTIPLY',noise(120,(1,1,.14)),at.outputs['Alpha']),M_('ADD',M_('MULTIPLY',noise(14,(1.6,1.6,.5)),.7),M_('MULTIPLY',noise(170,(1,1,1)),.25)))
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.012; L.new(hg,bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal'])
ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.12; ao.samples=12; k=M_('MULTIPLY',M_('ADD',M_('MULTIPLY',hg,.55),.55),M_('POWER',ao.outputs['AO'],1.3)); mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(at.outputs['Color'],mx.inputs[0]); L.new(k,mx.inputs['Scale']); em=N.new('ShaderNodeEmission'); L.new(mx.outputs[0],em.inputs[0]); me.materials.append(m)
low=hi_o.copy(); low.data=me.copy(); low.name='man'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=12000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('man'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('gore','happy','normal'):
    im=T[nm]=bpy.data.images.new('man_'+nm,2048 if nm!='happy' else 1024,2048 if nm!='happy' else 1024)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/man_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-1.05),(0,.05,-.35),None),'head':((0,.03,-.14),(0,0,.16),'spine'),'jaw':((0,-.04,-.05),(0,-.18,-.08),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.15,.02,-.37),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.155,-.2,-2.13),s),'shin'+S)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.24,9*(P[:,2]>-.10)+r,np.maximum(r-.20,.004)); r=np.where((P[:,1]<-.10)&(P[:,2]<-.95)&(P[:,2]>-1.6)&(A_<.27),r*.25,r)      # the apron skirt hangs from the waist
    if n=='head': r=np.where(P[:,2]>-.16,np.maximum(r-.17,.004),r)
    if n=='jaw': r=np.where((P[:,2]<-.062+1.98*A_**2)&(P[:,2]>-.12)&(P[:,1]<-.13)&(A_<.10),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.09,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.03,.004)+np.maximum(0,.27-A_)*1.4
    if n.startswith('thigh'): r=np.maximum(r-.04,.004)+np.maximum(0,P[:,2]+1.12)*1.6
    W.append(1/np.maximum(r,.003)**4)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W*=m0; W/=W.sum(1,keepdims=True)
for j,n in enumerate(bones):
    vg=low.vertex_groups.new(name=n)
    for i in np.nonzero(W[:,j]>.01)[0]: vg.add([int(i)],float(W[i,j]),'REPLACE')
def smat(n,c,r=.4,mt=0):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=next(k for k in q.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*hexc(c),1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=mt; return q
parts=[low]; uvn=low.data.uv_layers[0].name
def add(o,mt,bone):
    o.data.materials.append(mt); act(o); bpy.ops.object.transform_apply(); bpy.ops.object.shade_smooth(); 
    if not o.data.uv_layers: o.data.uv_layers.new(name=uvn)
    o.data.uv_layers[0].name=uvn; o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))),1,'REPLACE'); parts.append(o)
def obj(bm,mt,bone): m_=bpy.data.meshes.new('p'); bm.to_mesh(m_); bm.free(); o=bpy.data.objects.new('p',m_); sc.collection.objects.link(o); add(o,mt,bone)
def ball(c,r,mt,bone): bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=14,radius=r,location=c); add(bpy.context.object,mt,bone)
def rod(p,q,r0,r1,mt,bone,seg=16): p,q=Vector(p),Vector(q); bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r0,radius2=r1,depth=(q-p).length,location=(p+q)/2,rotation=(q-p).to_track_quat('Z','Y').to_euler()); add(bpy.context.object,mt,bone)
eye,pup=smat('eye','f3eee0',.12),smat('pupil','14100e',.05)
for s in(1,-1): ball((s*.055,-.150,.035),.029,eye,'head'); ball((s*.053,-.171,.035),.0125,pup,'head')
nail,drip=smat('nail','6a625a',.35,.9),smat('drip','5a0907',.18)
for ang in(20,62,118,160,205,250,290,335):               # nails through the edge of the face
    c_,s_=math.cos(math.radians(ang)),math.sin(math.radians(ang)); p=Vector((.125*c_,-.135,.045+.140*s_)); o=Vector((c_*.35,-1,s_*.3)).normalized(); rod(p-o*.02,p+o*.035,.0045,.0045,nail,'head',10); rod(p+o*.033,p+o*.041,.014,.012,nail,'head',12); rod(p+Vector((0,-.012,.004)),p+Vector((0,-.008,-.05-.02*(ang%3))),.007,.002,drip,'head',8)
steel,grip=smat('cleaver','9aa0a4',.28,.95),smat('cleaverhandle','3a2416',.6); hx,hz=-1.135,-.425
rod((hx,.10,hz),(hx,-.10,hz),.019,.017,grip,'handR')
bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.transform(__import__('mathutils').Matrix.Translation((hx-.055,-.27,hz))@__import__('mathutils').Matrix.Diagonal((.20,.34,.012,1)))
for q in bm.verts:
    if q.co.x<hx-.1: q.co.z=hz
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-4); obj(bm,steel,'handR')
for k in range(5): ball((hx-.02-.03*k,-.20-.045*(k*2%5),hz+.004),.018,drip,'handR'); parts[-1].data.transform(__import__('mathutils').Matrix.Translation((0,0,hz+.0045))@__import__('mathutils').Matrix.Diagonal((1,1,.16,1))@__import__('mathutils').Matrix.Translation((0,0,-hz-.004)))
lol,stk,hatm,bnd=smat('lollipop','ff5fa8',.2),smat('lolstick','ffffff',.4),smat('hatm','d6303c',.6),smat('hatband','fff6ec',.6)
rod((hx,.12,hz),(hx,-.42,hz),.010,.010,stk,'handR'); rod((hx,-.52,hz-.022),(hx,-.52,hz+.022),.13,.13,lol,'handR',32)
for i in range(5): rod((hx,-.52,hz-.024-.001*i),(hx,-.52,hz+.024+.001*i),.112-.024*i,.112-.024*i,bnd if i%2==0 else lol,'handR',32)
rod((0,.02,.175),(0,.02,.190),.215,.215,hatm,'head',32); rod((0,.02,.18),(0,.025,.42),.135,.150,hatm,'head',32); rod((0,.02,.19),(0,.02,.235),.139,.141,bnd,'head',32)
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches man_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/man.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
