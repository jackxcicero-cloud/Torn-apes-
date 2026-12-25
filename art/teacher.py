"""Sculpts and rigs the night teacher: a thin ghost in an old school dress. usage: python teacher.py OUTDIR
Eyes sit at z=0, facing -Y, arms out. Bone names match the apes so the game can pose her the same way; the skirt has its own bones."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; h=.0078
lo=np.array([0-.04,-.42,-1.72]); hi=np.array([1.16,.46,.33]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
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
SH,EL,WR=(.155,.05,-.315),(.485,.06,-.325),(.80,.035,-.325)
# head: gaunt, long nose, pointed chin, hollow eyes
f=ell((0,.015,.035),(.088,.108,.125)); f=U(f,ell((0,-.035,-.065),(.052,.060,.062)),.05); f=U(f,ell((.052,-.058,-.028),(.026,.026,.018)),.03); f=U(f,cap((0,-.098,.012),(0,-.134,-.034),.010,.013),.018); f=U(f,ell((0,-.088,-.108),(.020,.018,.018)),.02)
f=D(f,ell((.034,-.100,.004),(.024,.030,.021)),.016); f=D(f,ell((.055,-.075,-.062),(.022,.030,.034)),.03); f=U(f,cap((.016,-.104,.034),(.060,-.082,.040),.008,.006),.012)
mz=-.070-.9*AX**2*1.6; f=D(f,np.maximum(np.abs(Z-mz)-.0045,np.maximum(AX-.040,Y+.055)),.008)
skin=f.copy()
# hair: scraped back into a bun, with loose strands
hair=ell((0,.035,.065),(.099,.112,.112)); hair=np.maximum(hair,-(Y+.052+.9*(Z-.075)*(-1.))); hair=np.maximum(hair,-(Z+.045-.6*np.minimum(Y,0))); hair=U(hair,ell((0,.075,.200),(.060,.060,.050)),.02); hair=hair+.0028*np.sin(np.arctan2(X,Y+.02)*26)
for a,b,c in(((.085,-.02,.03),(.098,-.05,-.07),(.090,-.035,-.17)),((.08,.03,.02),(.105,.045,-.10),(.10,.06,-.21))): hair=U(hair,U(cap(a,b,.008,.006),cap(b,c,.006,.002),.01),.012)
f=U(f,hair,.006); f=U(f,cap((0,.045,-.07),(0,.055,-.25),.036,.040),.03); f=U(f,cap((.018,.012,-.10),(.012,.0,-.235),.008,.009),.012)
# body and dress
b=ell((0,.055,-.40),(.150,.098,.155)); b=U(b,cap((.03,.06,-.285),(.15,.05,-.315),.052,.050),.05); b=U(b,ell((0,.05,-.60),(.108,.082,.15)),.06)
q=np.clip((-Z-.64)/1.0,0,1.05); th=np.arctan2(X,-(Y-.05)); rr=np.sqrt(X**2+((Y-.05)*1.12)**2); R_=.098+.215*q**.75+.020*q*np.cos(th*11+np.sin(Z*5))+.010*q*np.cos(th*23); hem=-1.60+.05*np.cos(th*7)+.035*np.cos(th*17+1)
sk=np.maximum((rr-R_)*.8,np.maximum(Z+.62,hem-Z)); sk=np.maximum(sk,-np.maximum((rr-R_+.03)*.8,Z+.95)); b=U(b,sk,.035)
b=U(b,np.maximum(np.abs(np.sqrt(X**2+(Y-.045)**2)-.050)-.008,np.abs(Z+.225)-.036),.012)
b=U(b,ell((.205,.05,-.318),(.090,.082,.090)),.03); b=U(b,cap(SH,EL,.056,.036),.03); b=U(b,cap(EL,(.755,.04,-.325),.034,.030),.02); b=U(b,ell((.765,.038,-.325),(.018,.044,.044)),.01)
dress=b.copy(); f=U(f,b,.008)
# long thin hands
hnd=cap(EL,WR,.022,.017); hnd=U(hnd,ell((.862,.03,-.325),(.055,.040,.020)),.03)
FING=[[(.900,-.004,-.322),(.965,-.012,-.318),(1.030,-.014,-.334)],[(.906,.030,-.320),(.978,.032,-.314),(1.050,.034,-.332)],[(.896,.060,-.323),(.955,.070,-.319),(1.015,.076,-.335)]]; THUMB=[(.838,-.018,-.333),(.880,-.062,-.338),(.922,-.088,-.348)]
for F in FING+[THUMB]: hnd=U(hnd,U(cap(F[0],F[1],.0125,.0105),cap(F[1],F[2],.0105,.0042),.008),.010)
skin=np.minimum(skin,hnd); f=U(f,hnd,.006)
rng=np.random.default_rng(3); full=np.concatenate([f[:int(round(.04/h)):-1],f[int(round(.04/h)):]],0); x0=-(f.shape[0]-int(round(.04/h))-1)*h
def nz(s): n=gaussian_filter(rng.standard_normal(full.shape).astype(np.float32),s); return n/n.std()
full=full+nz(6)*.0010+nz(2.4)*.0003; full=np.pad(full,1,constant_values=1.)
v,t,_,_=marching_cubes(full,0,spacing=(h,)*3); v=v+np.array([x0-h,lo[1]-h,lo[2]-h]); t=t[:,::-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('hi'); me.from_pydata(v.tolist(),[],t.tolist()); hi_o=bpy.data.objects.new('hi',me); sc.collection.objects.link(hi_o)
bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); print('hi',len(v),flush=True)
# ---- paint ----
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
from scipy.interpolate import RegularGridInterpolator as RG
S=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([np.abs(v[:,0]),v[:,1],v[:,2]]))
x,y,z=v.T; a=np.abs(x); mix=lambda c,h_,m:c*(1-m[:,None])+hexc(h_)*m[:,None]; blot=lambda f1,f2,f3:np.sin(x*f1+np.sin(z*f2)*2)+np.sin(z*f3+y*31+np.sin(x*f1*.7)*2)
hr=sm(.006,.001,S(hair)); dr=sm(.006,.001,S(dress))*(1-sm(.772,.784,a)); hand=sm(.785,.80,a)
c=np.tile(hexc('b4c2c4'),(len(v),1)); c=mix(c,'7f93a0',sm(.5,1.7,blot(40,27,33))*.5); c=mix(c,'566a86',sm(.8,1.9,np.abs(np.sin(x*70+np.sin(z*60)*2.5)+np.sin(z*90+np.sin(y*50)*2)))*.55*(1-hr))
c=mix(c,'0a0b10',sm(1.5,.75,np.sqrt(((a-.034)/.026)**2+((z-.003)/.023)**2))*sm(-.05,-.07,y)); c=mix(c,'2c1c26',sm(.012,.004,np.abs(z-(-.070-1.44*a**2)))*sm(.050,.040,a)*sm(-.05,-.07,y)); c=mix(c,'3a4454',hand*sm(.94,1.04,a)*.85)
c=mix(c,'c9d0d6',hr); c=mix(c,'8c97a6',hr*sm(-.3,.8,np.sin(np.arctan2(x,y+.02)*52)))
c=mix(c,'2b3148',dr); c=mix(c,'1a1d2c',dr*sm(.2,1.4,blot(9,7,6))*.7); c=mix(c,'4a3038',dr*sm(1.0,1.8,blot(7,6,9))*sm(-1.0,-1.4,z)*.6); lace=np.maximum(sm(.046,.036,np.abs(z+.225))*(a<.09),np.maximum(sm(.024,.018,np.abs(a-.765)),0)); c=mix(c,'cfd3cf',dr*lace); c=mix(c,'8f98a4',dr*sm(.012,.006,np.abs(a-(.030+.05*sm(-.25,-.5,z))))*sm(-.62,-.60,z)*(y<0))
me.color_attributes.new('teach','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([c,hr]).astype(np.float32).ravel())
m=bpy.data.materials.new('hi'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='teach'; tc=N.new('ShaderNodeTexCoord')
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
low=hi_o.copy(); low.data=me.copy(); low.name='teacher'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=11000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('teacher'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('teach','normal'):
    im=T[nm]=bpy.data.images.new('teacher_'+nm,2048 if nm=='teach' else 1024,2048 if nm=='teach' else 1024)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/teacher_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-.66),(0,.05,-.30),None),'head':((0,.045,-.13),(0,0,.16),'spine'),'jaw':((0,-.02,-.055),(0,-.10,-.095),'head'),'skirta':((0,.05,-.70),(0,.05,-1.10),'spine'),'skirtb':((0,.05,-1.10),(0,.05,-1.6),'skirta')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((.90,.03,-.325),s),'fore'+S)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.20,9*(P[:,2]>-.12)+r,np.maximum(r-.12,.004))
    if n=='head': r=np.where(P[:,2]>-.115,np.maximum(r-.13,.003),r)
    if n=='jaw': r=np.where((P[:,2]<-.070-1.44*A_**2)&(P[:,2]>-.135)&(P[:,1]<-.02)&(A_<.055),.0015,9)
    if n.startswith('skirt'): r=np.where(P[:,2]<-.66,np.maximum(np.abs(np.clip(P[:,2],q[2],p[2])-P[:,2]),.004)+(.03 if n=='skirtb' else 0)*0,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<.855,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.02,.004)+np.maximum(0,.17-A_)*1.4
    if n[-1] in'LR' and len(n)>3: r=np.where(P[:,2]<-.62,9,r)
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
eye,pup=smat('eye','dfe8ea',.12),smat('pupil','0a0c10',.05)
for s in(1,-1): ball((s*.034,-.083,.003),.0165,eye,'head'); ball((s*.0335,-.0975,.003),.0042,pup,'head')
rim,tooth=smat('rim','1c1a20',.35,.7),smat('tooth','b9b39a',.4)
def loop(c_,rx,rz,t,bone,mt,n=26):
    P_=[Vector((c_[0]+rx*math.cos(k*math.tau/n),c_[1]+.012*math.cos(k*math.tau/n)*(1 if c_[0]>0 else -1),c_[2]+rz*math.sin(k*math.tau/n))) for k in range(n)]
    for k in range(n): rod(P_[k],P_[(k+1)%n],t,t,mt,bone,6)
for s in(1,-1):                                          # half-moon glasses
    loop((s*.036,-.113,-.006),.026,.017,.0016,'head',rim); rod((s*.062,-.103,-.002),(s*.090,.02,.006),.0016,.0016,rim,'head',6)
    for k in range(5): rod((s*(.004+.007*k),-.074+.0012*k*k,-.067-.0002*k*k),(s*(.004+.007*k),-.076+.0012*k*k,-.080-.0004*k*k+(.004 if k%2 else 0)),.0036,.0018,tooth,'head',6); rod((s*(.004+.007*k),-.070+.0012*k*k,-.094),(s*(.004+.007*k),-.072+.0012*k*k,-.081),.0033,.0016,tooth,'jaw',6)
rod((-.011,-.121,-.003),(.011,-.121,-.003),.0016,.0016,rim,'head',6)
for k in range(6): ball((0,-.052-.004*k if k<3 else -.048,-.30-.052*k),.0065,rim,'spine')
ball((0,-.018,-.226),.013,smat('brooch','7a1420',.15),'spine')
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches teacher_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/teacher.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
