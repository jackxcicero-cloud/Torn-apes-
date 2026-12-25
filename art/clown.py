"""Sculpts and rigs the carnival clown. usage: python clown.py OUTDIR PREVIEW.png
Same bones and layout as man.py: eyes at z=0, facing -Y, arms out."""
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
# body: pear shaped in a baggy suit, ruffled collar and cuffs
f=ell((0,.06,-.50),(.24,.17,.24)); f=U(f,ell((0,.0,-.86),(.33,.29,.30)),.18); f=U(f,ell((0,.05,-1.08),(.25,.20,.16)),.12); f=U(f,cap((.03,.07,-.24),(.25,.06,-.34),.10,.10),.12)
f=U(f,cap((0,.05,-.30),(0,.02,-.06),.09,.09),.06); f=U(f,ell((0,.03,.06),(.125,.145,.155)),.06)
f=U(f,cap(SH,EL,.098,.098),.08); f=U(f,cap(EL,(.95,.035,-.37),.100,.082),.06); f=U(f,cap((.95,.03,-.37),WR,.05,.045),.02)
f=U(f,cap(HI,KN,.150,.150),.06); f=U(f,cap(KN,(.143,.05,-1.92),.150,.118),.07); f=U(f,ell((.165,-.13,-2.11),(.105,.27,.085)),.03); f=U(f,ell((.170,-.29,-2.09),(.115,.12,.10)),.05); f=np.maximum(f,-(Z+2.178))
fold=np.sin(Z*46+np.sin(X*9)*1.5)*.0035*((Z<-1.05)|(AX>.35)); f=f+fold
ang=np.arctan2(Y-.03,AX); rr=np.hypot(AX,Y-.03); ruff=np.minimum(np.maximum(np.abs(Z+.215+.10*(rr-.1)-.030*np.sin(ang*15)*np.clip(rr/.28,0,1))-.015,np.maximum(rr-.29,.05-rr)),np.maximum(np.abs(Z+.262+.12*(rr-.1)-.026*np.sin(ang*13+1))-.013,np.maximum(rr-.335,.05-rr))); f=U(f,ruff,.008)
an2=np.arctan2(Z+.37,Y-.03); r2=np.hypot(Y-.03,Z+.37); cuff=np.maximum(np.abs(AX-.985-.018*np.sin(an2*9))-.014,r2-.125); f=U(f,cuff,.008); an3=np.arctan2(Y-.05,AX-.143); r3=np.hypot(AX-.143,Y-.05); hemr=np.maximum(np.abs(Z+1.94-.018*np.sin(an3*9))-.015,r3-.165); f=U(f,hemr,.008)
# hand
PALM=(1.11,.02,-.37); p=ell(PALM,(.080,.066,.036)); f=U(f,p,.045)
FING=[[(1.165,-.030,-.365),(1.225,-.042,-.362),(1.272,-.046,-.382)],[(1.172,.014,-.363),(1.236,.016,-.358),(1.286,.018,-.380)],[(1.16,.058,-.366),(1.216,.070,-.364),(1.26,.078,-.382)]]; THUMB=[(1.075,-.045,-.385),(1.115,-.098,-.392),(1.15,-.128,-.405)]
for F in FING+[THUMB]: f=U(f,U(cap(F[0],F[1],.0255,.0225),cap(F[1],F[2],.0225,.017),.012),.016)
# ape face worn over his own
g=ell((0,-.085,.045),(.150,.085,.165)); g=U(g,ell((0,-.150,-.045),(.122,.076,.076)),.05); g=U(g,ell((.170,-.02,.02),(.045,.022,.060)),.02); g=U(g,cap((0,-.165,.092),(.085,-.140,.108),.024,.024),.03); g=U(g,ell((.088,-.155,-.005),(.034,.034,.030)),.02)
mz=-.072+2.6*AX**2; gap=.026*np.sqrt(np.clip(1-(AX/.108)**2,0,1)); g=D(g,ell((.055,-.180,.038),(.034,.050,.034)),.010); m=np.maximum(np.abs(Z-mz)-gap,np.maximum(AX-.106,np.maximum(Y+.10,-(Y+.205)))); m=np.maximum(np.abs(Z-mz)-gap,np.maximum(AX-.106,Y+.135)); g=D(g,m,.010)
face=g; f=U(f,g,.012)
hair=ell((.195,.03,.085),(.085,.080,.080)); hair=U(hair,ell((.225,.03,.160),(.075,.070,.070)),.03); hair=U(hair,ell((.255,.03,.095),(.065,.060,.060)),.03); hair=U(hair,ell((.185,.06,.010),(.060,.065,.060)),.03); hair=U(hair,ell((.175,.03,.205),(.055,.055,.050)),.03); hair=hair+.011*np.sin(X*75+np.sin(Z*60))*np.sin(Y*70+np.sin(X*66))*np.sin(Z*78); f=U(f,hair,.012)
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
fc=sm(.012,.002,S(face))*sm(.0,.02,S(hair)); hr=sm(.014,.004,S(hair)); head=sm(-.17,-.14,z)*(a<.34); rf=np.maximum(sm(.010,.003,S(ruff)),np.maximum(sm(.010,.003,S(cuff)),sm(.010,.003,S(hemr)))); hand=sm(1.00,1.01,a); shoe=sm(-1.965,-1.985,z)
def paint(col):
    c=np.tile(hexc('d9cdb0'),(len(v),1)); L_=x>0
    st=sm(-.12,.12,np.sin(np.where(z<-1.05,(a-.14)*70+np.where(y>0,1.5,0),np.where(a>.32,z*70+y*50,x*52)))); one=mix(c,'a81f1c',st); q=np.maximum(np.sin(x*38)*np.sin(z*38+y*20),-1); two=mix(np.tile(hexc('1f6f72'),(len(v),1)),'e2b93a',sm(.62,.70,q)); c=np.where(L_[:,None],one,two)
    c=mix(c,'2a2015',sm(.2,1.9,blot(7,5,9))*.6); c=mix(c,'4a0a08',sm(.8,1.7,blot(12,9,10)+sm(-.55,-.3,z)*(a<.2)*.9)*.9)
    c=mix(c,'e6dcc4',rf); c=mix(c,'6a5a3e',rf*sm(.2,1.7,blot(17,13,21))*.7); c=mix(c,'5a0c0a',rf*sm(1.0,1.7,blot(13,17,9)))
    c=mix(c,'e8e2d2',hand); c=mix(c,'5a0e0b',hand*sm(-.2,1.3,blot(23,31,27)+sm(1.12,1.28,a)*1.3)); c=mix(c,'8a1512',shoe); c=mix(c,'d9a92e',shoe*sm(-.27,-.29,y)); c=mix(c,'1a100b',shoe*sm(.5,1.8,blot(19,11,14))*.7)
    c=mix(c,'4a2714',head*(1-rf)); c=mix(c,'c4281a',hr); c=mix(c,'6a0f0a',hr*sm(.2,1.5,blot(40,35,38))*.6)
    wh=fc*sm(.150,.140,a)*sm(-.02,-.05,y); c=mix(c,'5a2f18',fc); c=mix(c,'ece6da',wh); crk=np.abs(np.sin(x*41+np.sin(z*37)*2.2)+np.sin(z*49+np.sin(x*33)*2)); c=mix(c,'6a4a35',wh*sm(.09,.03,crk)*.8); c=mix(c,'8a7a66',wh*sm(.6,1.8,blot(21,17,19))*.45)
    dy=np.abs(a-.055)/.028+np.abs(z-.038)/.085; c=mix(c,'1d5c8c',wh*sm(1.06,.98,dy)); c=mix(c,'100a0a',wh*sm(.041,.035,np.sqrt((a-.055)**2+(z-.038)**2)))
    zz=np.abs(z-(-.072+2.6*a**2)); lip=sm(.052,.046,zz+np.maximum(a-.095,0)*1.1)*sm(.135,.128,a); c=mix(c,'a30f12',wh*lip*sm(-.10,-.12,y)); inn=sm(.030,.025,zz)*sm(.110,.104,a)*sm(-.10,-.115,y); c=mix(c,'120304',fc*inn)
    c=mix(c,'5a0808',wh*sm(.012,.004,np.abs(a-.055-.004*np.sin(z*90)))*sm(-.075,-.05,z)*sm(.01,-.005,z)*.9); return c
tan=wh_=fc*0
fur=np.clip(hr+head*(1-fc)*(1-rf),0,1)*.9
for nm,hp in(('paint',1),): me.color_attributes.new(nm,'FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([paint(hp),fur]).astype(np.float32).ravel())
m=bpy.data.materials.new('hi'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='paint'; tc=N.new('ShaderNodeTexCoord')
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
low=hi_o.copy(); low.data=me.copy(); low.name='clown'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=12000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('clown'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('paint','normal'):
    im=T[nm]=bpy.data.images.new('clown_'+nm,2048,2048)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/clown_{nm}.jpg'; im.save()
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
    if n=='spine': r=np.where(P[:,2]>-.24,9*(P[:,2]>-.10)+r,np.maximum(r-.20,.004))
    if n=='head': r=np.where(P[:,2]>-.15,np.maximum(r-.24,.004),r)
    if n=='jaw': r=np.where((P[:,2]<-.074+2.6*A_**2)&(P[:,2]>-.150)&(P[:,1]<-.10)&(A_<.115),.002,9)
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
tooth,nose,pom,hatm,bnd=smat('tooth','d8c48a',.25),smat('nose','c4100e',.12),smat('pom','d9a92e',.9),smat('hatm','191317',.5),smat('hatband','a81f1c',.6)
ball((0,-.243,.012),.038,nose,'head')
for i in range(9):
    x_=-.088+.022*i; m_=-.072+2.6*x_*x_; g_=.026*math.sqrt(1-(x_/.108)**2); y_=-.150-.076*math.sqrt(max(0,1-(x_/.125)**2))+.012; L_=.030 if i%2 else .022
    rod((x_,y_,m_+g_+.006),(x_*.98,y_,m_+g_-L_),.0115,.002,tooth,'head',7); rod((x_+.010,y_+.004,m_-g_-.006),(x_+.010,y_+.004,m_-g_+L_*.75),.0105,.002,tooth,'jaw',7)
for z_,y_ in((-.50,-.125),(-.70,-.262),(-.92,-.302)): ball((0,y_,z_),.045,pom,'spine')
for s in(1,-1): ball((s*.17,-.42,-2.05),.05,pom,'foot'+('L' if s>0 else 'R'))
T_=Vector((.35,0,1)).normalized(); H_=Vector((.045,.01,.195)); rod(H_,H_+T_*.012,.105,.105,hatm,'head',28); rod(H_,H_+T_*.105,.070,.062,hatm,'head',28); rod(H_+T_*.01,H_+T_*.032,.0725,.071,bnd,'head',28)
for k in range(5): a_=k*math.tau/5; ball(tuple(H_+T_*.045+Vector((.072+.016*math.cos(a_)*.4,-.05+.016*math.cos(a_),.018*math.sin(a_)))),.013,pom,'head')
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches clown_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/clown.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
