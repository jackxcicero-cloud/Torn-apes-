"""Sculpts and rigs the Host, who lives inside the television. usage: python host.py OUTDIR PREVIEW.png
Same bones and layout as man.py: eyes at z=0, facing -Y, arms out."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT,PREV=sys.argv[1:3]; h=.0085
lo=np.array([0-.04,-.36,-2.20]); hi=np.array([1.62,.36,.34]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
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
SH,EL,WR=(.22,.05,-.36),(.72,.065,-.37),(1.19,.03,-.37); HI,KN,AN=(.125,.05,-1.10),(.14,.02,-1.62),(.145,.06,-2.05)
# body: a starved man in a dinner suit that is too small, with arms that are too long
f=ell((0,.06,-.50),(.195,.125,.20)); f=U(f,ell((0,.06,-.82),(.135,.100,.26)),.12); f=U(f,ell((0,.06,-1.05),(.135,.100,.10)),.08); f=U(f,cap((.02,.07,-.31),(.21,.055,-.345),.055,.060),.08); f=U(f,ell((.20,.05,-.35),(.075,.070,.060)),.03)
f=U(f,cap((0,.07,-.32),(0,.03,-.06),.050,.046),.05); f=U(f,cap((.022,.02,-.33),(.030,-.02,-.10),.014,.012),.02)
f=U(f,cap(SH,EL,.058,.046),.06); f=U(f,ell(EL,(.050,.050,.050)),.03); f=U(f,cap(EL,WR,.036,.026),.03); f=U(f,ell((.83,.06,-.37),(.10,.040,.040)),.04); f=U(f,ell(WR,(.032,.034,.028)),.02)
f=U(f,cap(HI,KN,.068,.048),.06); f=U(f,cap(KN,AN,.050,.046),.04); f=U(f,ell((.150,-.09,-2.125),(.056,.165,.055)),.05); f=np.maximum(f,-(Z+2.178))
jk=np.maximum(np.maximum(np.abs(f-.012)-.009,np.maximum(Z+.335-.0*X,-(Z+1.16+.03*np.sin(X*31)+.02*np.sin(Y*47)))),AX-.62-.03*np.sin(np.arctan2(Z+.37,Y-.06)*5)); jk=D(jk,np.maximum(AX-(.018+.115*np.clip((Z+.80)/.42,0,1)),np.maximum(Y+.0,-(Z+.80))),.008); f=U(f,jk,.006); fold=np.sin(Z*52+np.sin(X*11)*1.6)*np.where(Z<-1.1,.0012,.0030*(AX>.30)); f=f+fold*(AX<.62)+.0016*np.sin(Z*23+Y*30)*(Z<-1.5)
# hand
PALM=(1.262,.02,-.37); p=ell(PALM,(.075,.058,.026)); f=U(f,p,.045)
FING=[[(1.320,-.028,-.366),(1.420,-.045,-.358),(1.515,-.052,-.392)],[(1.325,.014,-.364),(1.435,.018,-.352),(1.545,.020,-.390)],[(1.312,.054,-.367),(1.412,.074,-.360),(1.500,.086,-.394)]]; THUMB=[(1.235,-.042,-.382),(1.300,-.104,-.392),(1.365,-.150,-.410)]
for F in FING+[THUMB]: f=U(f,U(U(cap(F[0],F[1],.0175,.0150),ell(F[1],(.0185,.0185,.0185)),.008),cap(F[1],F[2],.0150,.0055),.008),.014)
# a long face with a grin that goes too high
g=ell((0,.035,.085),(.112,.130,.175)); g=U(g,ell((0,-.060,-.015),(.100,.085,.130)),.06); g=U(g,cap((.050,-.115,.012),(.098,-.030,.045),.026,.018),.03); g=U(g,cap((0,-.110,.118),(.080,-.078,.112),.022,.018),.035); g=U(g,ell((0,-.110,-.120),(.046,.038,.030)),.04)
g=D(g,ell((.050,-.140,.062),(.046,.074,.050)),.012); g=D(g,ell((.100,-.085,-.045),(.022,.055,.045)),.03); g=U(g,cap((0,-.112,.075),(0,-.150,.018),.011,.015),.02); g=D(g,ell((.0085,-.168,.012),(.0055,.016,.011)),.005); g=D(g,ell((.112,.01,.02),(.018,.05,.05)),.03)
mz=-.062+5.2*AX**2; gap=.0215*np.sqrt(np.clip(1-(AX/.100)**2,0,1))+.002; m=np.maximum(np.abs(Z-mz)-gap,np.maximum(AX-.098,Y+.045)); g=D(g,m,.007)
face=g; f=U(f,g,.030)
rng=np.random.default_rng(3); full=np.concatenate([f[:int(round(.04/h)):-1],f[int(round(.04/h)):]],0); x0=-(f.shape[0]-int(round(.04/h))-1)*h
def nz(s): n=gaussian_filter(rng.standard_normal(full.shape).astype(np.float32),s); return n/n.std()
full=full+nz(6)*.0012+nz(2.4)*.0005; full=np.pad(full,1,constant_values=1.)
v,t,_,_=marching_cubes(full,0,spacing=(h,)*3); v=v+np.array([x0-h,lo[1]-h,lo[2]-h]); t=t[:,::-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('hi'); me.from_pydata(v.tolist(),[],t.tolist()); hi_o=bpy.data.objects.new('hi',me); sc.collection.objects.link(hi_o)
bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); print('hi',len(v),flush=True)
# ---- paint two outfits ----
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
from scipy.interpolate import RegularGridInterpolator as RG
S=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([np.abs(v[:,0]),v[:,1],v[:,2]]))
x,y,z=v.T; a=np.abs(x); mix=lambda c,h_,m:c*(1-m[:,None])+hexc(h_)*m[:,None]; blot=lambda f1,f2,f3:np.sin(x*f1+np.sin(z*f2)*2)+np.sin(z*f3+y*31+np.sin(x*f1*.7)*2)
fc=sm(.012,.002,S(face)); jkm=sm(.008,.002,S(jk)); a=np.abs(x)
def paint(col):
    c=np.tile(hexc('b4b8a8'),(len(v),1)); c=mix(c,'8a9088',sm(.2,1.8,blot(9,7,11))*.6); vein=sm(.10,.02,np.abs(np.sin(x*27+np.sin(z*19)*2.4)+np.sin(z*31+y*23+np.sin(x*21)*2))); c=mix(c,'6b6f86',vein*.55)
    shirt=(z<-.31)&(z>-1.02)&(a<.15)&(y<.02); c=mix(c,'cfc8b4',shirt*1.); c=mix(c,'6a5a44',shirt*sm(.4,1.8,blot(13,11,9))*.7); c=mix(c,'4a0a0a',shirt*sm(.7,1.6,blot(15,8,12)+sm(-.55,-.33,z)*.8)*.95)
    pants=sm(-1.03,-1.06,z)*(a<.5); suit=np.maximum(jkm,pants); c=mix(c,'1b1c26',suit); c=mix(c,'34343c',suit*sm(.3,1.8,blot(17,12,15))*.7); lap=jkm*(y<-.0)*(z<-.36)*(z>-.80)*sm(.060,.050,a-(.018+.115*np.clip((z+.80)/.42,0,1))); c=mix(c,'0a0a10',lap); c=mix(c,'5c1116',pants*sm(.012,.006,np.abs(a-.19-.02*np.sin(z*3)))*.0)
    c=mix(c,'0d0c0e',sm(-2.05,-2.07,z)); tip=sm(1.33,1.50,a); c=mix(c,'17131a',tip*.95); c=mix(c,'4a0a0a',sm(1.15,1.45,a)*sm(.2,1.4,blot(29,31,27))*.8)
    es=np.sqrt((a-.050)**2+(z-.066)**2); c=mix(c,'0c0609',fc*sm(.078,.040,es)*sm(-.02,-.05,y)*.97); zz=np.abs(z-(-.062+5.2*a**2)); c=mix(c,'5c2430',fc*sm(.046,.022,zz)*sm(.118,.096,a)*sm(-.02,-.05,y)*.85); c=mix(c,'0a0305',fc*sm(.026,.021,zz)*sm(.104,.098,a)*sm(-.03,-.05,y)*(zz<.0215*np.sqrt(np.clip(1-(a/.100)**2,0,1))+.006))
    crk=np.abs(np.sin(x*63+np.sin(z*41)*2.2)+np.sin(z*57+np.sin(x*39)*2)); c=mix(c,'5b5a62',fc*sm(.08,.02,crk)*.6); c=mix(c,'141216',fc*sm(.02,.07,y)*sm(.10,.18,z)*.8); return c
tan=wh_=fc*0
fur=np.clip(fc*sm(.02,.07,y)*sm(.10,.18,z),0,1)*.9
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
low=hi_o.copy(); low.data=me.copy(); low.name='host'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=12000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('host'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('paint','normal'):
    im=T[nm]=bpy.data.images.new('host_'+nm,2048,2048)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/host_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-1.05),(0,.05,-.35),None),'head':((0,.03,-.14),(0,0,.16),'spine'),'jaw':((0,-.04,-.05),(0,-.18,-.08),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.32,.02,-.37),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.155,-.2,-2.13),s),'shin'+S)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.24,9*(P[:,2]>-.12)+r,np.maximum(r-.14,.004))
    if n=='head': r=np.where(P[:,2]>-.15,np.maximum(r-.15,.004),r)
    if n=='jaw': r=np.where((P[:,2]<-.062+5.2*A_**2)&(P[:,2]>-.175)&(P[:,1]<-.02)&(A_<.108),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.245,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.02,.004)+np.maximum(0,.22-A_)*1.4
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
eye,pup,tooth,rod_,tie=smat('eye','f4f6ff',.08),smat('pupil','050506',.05),smat('tooth','b8a878',.18),smat('aerial','9aa0a6',.25,.9),smat('tie','8c1016',.5)
red=smat('rim','7a1418',.15)
for s in(1,-1):
    ball((s*.050,-.078,.064),.0345,eye,'head'); ball((s*.0465,-.1105,.064),.0062,pup,'head'); rod((s*.048,-.104,.064),(s*.048,-.1105,.064),.0105,.0085,red,'head')
for i in range(15):
    x_=-.0805+.0115*i; m_=-.062+5.2*x_*x_; y_=-.060-.085*math.sqrt(max(.02,1-(x_/.1)**2-((m_+.015)/.13)**2))+.010; a_=.006*math.sin(i*5.1); b_=.007*math.sin(i*3.7+1); q_=.0014*math.sin(i*2.3)
    rod((x_,y_+.004,m_+.031),(x_+q_*2,y_-.004,m_+.001-abs(a_)*.8),.0070,.0042,tooth,'head',7); rod((x_,y_+.005,m_-.030),(x_-q_*2,y_-.002,m_-.004+abs(b_)*.6),.0066,.0040,tooth,'jaw',7)
for s,k in((1,.0),(-1,.07)):                             # a bent aerial growing out of his skull
    p0,p1,p2=(s*.035,.03,.235),(s*(.12+k),.05,.40),(s*(.12+k)+(.17 if s>0 else -.05),.09,.60 if s>0 else .47); rod(p0,p1,.0075,.006,rod_,'head',10); rod(p1,p2,.0055,.004,rod_,'head',10); ball(p1,.009,rod_,'head'); ball(p2,.013,rod_,'head'); ball(p0,.017,rod_,'head')
for s in(1,-1): rod((0,-.062,-.345),(s*.075,-.060,-.343),.010,.032,tie,'spine',10)
ball((0,-.070,-.345),.016,tie,'spine')
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches host_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/host.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
