"""Sculpts and rigs the nurse of the morgue: long limbs, a mask stitched to her face, a scalpel. usage: python nurse.py OUTDIR
Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man, so the game can walk her the same way."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; h=.0075
lo=np.array([0-.04,-.36,-2.20]); hi=np.array([1.33,.36,.24]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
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
SH,EL,WR=(.185,.05,-.355),(.62,.065,-.365),(1.02,.03,-.37); HI,KN,AN=(.085,.05,-1.10),(.095,.02,-1.62),(.10,.06,-2.05)
# head: gaunt, sockets far too big
f=ell((0,.02,.045),(.108,.130,.150)); f=U(f,ell((0,-.045,-.088),(.066,.072,.062)),.06); f=U(f,ell((.070,-.065,-.028),(.030,.034,.020)),.03); f=D(f,ell((.048,-.118,.012),(.036,.036,.034)),.018); f=U(f,cap((.018,-.112,.052),(.080,-.082,.046),.010,.007),.014)
face=f.copy(); tent=U(f,cap((0,-.112,-.030),(0,-.142,-.068),.020,.026),.05); mask=np.maximum(tent-.012,np.maximum(np.maximum(Z+.030-.10*AX,-(Z+.142)),Y+.005))+.0016*np.sin(Z*260)*(Y<-.03)
def first(x_,z_):                                        # where the front of the face is
    i,k=int(round((x_-lo[0])/h)),int(round((z_-lo[2])/h)); c=np.minimum(mask,face)[i,:,k]; return float(ax[1][np.argmax(c<0)])
MZ=lambda q:-.094+4.6*q*q
TEETH=[(.0055+.0095*k,first(.0055+.0095*k,MZ(.0055+.0095*k))) for k in range(6)]
STI=[(q,z_,first(q,z_)) for q,z_ in((.018,-.030),(.048,-.027),(.074,-.040),(.080,-.070),(.072,-.100),(.050,-.128),(.018,-.139))]
f=U(f,mask,.004); slit=np.maximum(np.abs(Z-MZ(AX))-(.0115-.09*AX),np.maximum(AX-.066,Y+.062)); f=D(f,slit,.006); mask=D(mask,slit,.006)
hair=ell((0,.045,.052),(.121,.136,.152)); hair=np.maximum(hair,-(Y+.030+.75*np.maximum(Z-.055,0))); hair=np.maximum(hair,-(Z+.075-.3*Y)); hair=U(hair,ell((0,.170,-.045),(.062,.052,.052)),.02)+.0026*np.sin(np.arctan2(X,Y+.02)*28)
for a,b,c in(((.104,-.02,.05),(.112,-.052,-.05),(.100,-.045,-.16)),((.112,.03,.0),(.122,.03,-.12),(.110,.035,-.22))): hair=U(hair,U(cap(a,b,.012,.008),cap(b,c,.008,.0025),.01),.014)
f=U(f,hair,.006); f=U(f,cap((0,.05,-.30),(0,.025,-.06),.046,.050),.05); f=U(f,cap((.022,.005,-.10),(.014,-.005,-.27),.009,.010),.014)
# dress
b=ell((0,.055,-.50),(.170,.112,.215)); b=U(b,cap((.03,.06,-.31),(.17,.05,-.345),.062,.056),.06); b=U(b,ell((0,.05,-.76),(.122,.090,.17)),.08)
q=np.clip((-Z-.82)/.76,0,1.05); th=np.arctan2(X,-(Y-.05)); rr=np.sqrt(X**2+((Y-.05)*1.10)**2); R_=.118+.155*q**.62+.012*q*np.cos(th*9+np.sin(Z*6)); hem=-1.545+.012*np.cos(th*7)+.022*np.cos(th*13+1)
sk=np.maximum((rr-R_)*.85,np.maximum(Z+.80,hem-Z)); sk=np.maximum(sk,-np.maximum((rr-R_+.026)*.85,Z+1.18)); b=U(b,sk,.04)
b=U(b,ell((.215,.05,-.350),(.095,.080,.088)),.03); b=U(b,np.maximum(np.abs(np.sqrt((Y-.055)**2+(Z+.357)**2)-.062)-.010,np.abs(AX-.300)-.020),.010); b=U(b,np.maximum(np.abs(np.sqrt(X**2+(Y-.045)**2)-.066)-.010,np.abs(Z+.300-.35*Y)-.024),.012)
ap=np.maximum(np.maximum(np.abs(b-.013)-.008,Y-.01),np.maximum(AX-.105,np.maximum(Z+.385,-(Z+.84)))); aps=np.maximum(np.abs((rr-R_-.014)*.85)-.009,np.maximum(np.maximum(AX-.150+.03*np.cos(Z*7),Y),np.maximum(Z+.80,-(Z+1.45+.02*np.sin(X*40))))); belt=np.maximum(np.abs(b-.010)-.014,np.abs(Z+.825)-.026)
dress=b.copy(); apr=np.minimum(np.minimum(ap,aps),belt); f=U(f,b,.008); f=U(f,apr,.008)
# thin arms, long rubber gloves
arm=cap(SH,EL,.050,.034); arm=U(arm,cap(EL,WR,.034,.024),.04); arm=U(arm,ell((.62,.068,-.365),(.038,.036,.036)),.03); f=U(f,arm,.012)
glove=np.maximum(cap(EL,WR,.043,.031)+.0018*np.sin(AX*170),.665-AX); glove=U(glove,np.maximum(np.abs(np.sqrt((Y-.062)**2+(Z+.366)**2)-.043)-.008,np.abs(AX-.675)-.012),.008); glove=U(glove,ell((1.105,.022,-.37),(.075,.050,.029)),.035)
FING=[[(1.160,-.022,-.366),(1.235,-.034,-.360),(1.300,-.038,-.384)],[(1.168,.014,-.363),(1.246,.016,-.356),(1.316,.018,-.382)],[(1.156,.048,-.366),(1.226,.060,-.362),(1.288,.066,-.384)]]; THUMB=[(1.075,-.035,-.380),(1.120,-.088,-.388),(1.165,-.120,-.402)]
for F in FING+[THUMB]: glove=U(glove,U(cap(F[0],F[1],.0185,.0160),cap(F[1],F[2],.0160,.0085),.012),.014)
f=U(f,glove,.005)
# legs and flat white shoes
f=np.minimum(f,U(cap(HI,KN,.064,.044),U(cap(KN,AN,.044,.031),ell((.098,.085,-1.76),(.036,.045,.12)),.04),.03)); shoe=U(ell((.104,-.055,-2.125),(.054,.135,.050)),cap((.10,.06,-2.05),(.10,.07,-2.13),.036,.046),.04); shoe=np.maximum(shoe,-(Z+2.178)); f=U(f,shoe,.008)
rng=np.random.default_rng(3); full=np.concatenate([f[:int(round(.04/h)):-1],f[int(round(.04/h)):]],0); x0=-(f.shape[0]-int(round(.04/h))-1)*h
def nz(s): n=gaussian_filter(rng.standard_normal(full.shape).astype(np.float32),s); return n/n.std()
full=full+nz(6)*.0012+nz(2.4)*.0003; full=np.pad(full,1,constant_values=1.)
v,t,_,_=marching_cubes(full,0,spacing=(h,)*3); v=v+np.array([x0-h,lo[1]-h,lo[2]-h]); t=t[:,::-1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('hi'); me.from_pydata(v.tolist(),[],t.tolist()); hi_o=bpy.data.objects.new('hi',me); sc.collection.objects.link(hi_o)
bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); print('hi',len(v),flush=True)
# ---- paint ----
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
from scipy.interpolate import RegularGridInterpolator as RG
S=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([np.abs(v[:,0]),v[:,1],v[:,2]]))
x,y,z=v.T; a=np.abs(x); mix=lambda c,h_,m:c*(1-m[:,None])+hexc(h_)*m[:,None]; blot=lambda f1,f2,f3:np.sin(x*f1+np.sin(z*f2)*2)+np.sin(z*f3+y*31+np.sin(x*f1*.7)*2)
on=lambda F,w=.006:sm(w,.001,S(F))
hr=on(hair,.016)*(z>-.24)*(1-sm(-.02,-.05,y)*sm(.02,.0,a-.085)*(z<.06)); mk=on(mask)*(z>-.16); gl=on(glove); sh_=on(shoe); ar_=on(apr); dr=on(dress)*(1-ar_); leg=(z<-1.0)*(1-dr)*(1-ar_)*(1-sh_)
c=np.tile(hexc('b7aa9c'),(len(v),1)); c=mix(c,'8b8f86',sm(.3,1.6,blot(38,27,31))*.6); c=mix(c,'6a5560',sm(.9,1.9,np.abs(np.sin(x*66+np.sin(z*60)*2.5)+np.sin(z*88+np.sin(y*50)*2)))*.5)
c=mix(c,'3a1c22',sm(1.75,.85,np.sqrt(((a-.048)/.036)**2+((z-.012)/.034)**2))*sm(-.05,-.075,y)*(1-mk)); c=mix(c,'8f8d84',leg); c=mix(c,'4a2320',leg*sm(1.1,1.8,blot(24,17,9)))
c=mix(c,'1d1416',hr); c=mix(c,'3d2a28',hr*sm(-.2,.9,np.sin(np.arctan2(x,y+.02)*56)))
c=mix(c,'cfdcd0',dr); c=mix(c,'8f9a83',dr*sm(.2,1.5,blot(9,7,6))*.65); c=mix(c,'5e1413',dr*sm(.9,1.7,blot(8,6,10)+.6*sm(-1.1,-1.5,z))*.8)
c=mix(c,'ece6d6',ar_); c=mix(c,'a99b80',ar_*sm(.2,1.4,blot(12,9,8))*.6); spl=.75*blot(17,8,12)+.45*blot(43,26,31)+.3*blot(83,51,67)+1.5*np.exp(-((z+1.0)/.22)**2)-.55*sm(.03,.13,a); c=mix(c,'6d0a0a',ar_*sm(.35,.95,spl)); c=mix(c,'300405',ar_*sm(1.2,2.0,spl)*.8)
c=mix(c,'86aeb0',mk); c=mix(c,'c4cbbd',mk*sm(.2,1.2,blot(30,22,26))*.5); c=mix(c,'5c0b0d',mk*sm(.050,.004,np.abs(z-(-.094+4.6*a*a))*(1+3*sm(.05,.09,a)))*sm(-.7,.8,blot(60,35,40)+.9)); c=mix(c,'160304',sm(.0125,.006,np.abs(z-(-.094+4.6*a*a)))*sm(.070,.060,a)*sm(-.05,-.07,y)*(z>-.16))
c=mix(c,'5f9f98',gl); c=mix(c,'3c6f6c',gl*sm(.1,1.3,blot(21,18,17))*.6); c=mix(c,'6b0909',gl*sm(-.1,1.0,blot(19,22,20)+1.4*sm(.95,1.22,a)-.5)*.95)
c=mix(c,'d8d3c4',sh_); c=mix(c,'5a1210',sh_*sm(.2,1.2,blot(16,11,14))*.85)
fur=hr
me.color_attributes.new('paint','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([c,fur]).astype(np.float32).ravel())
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
low=hi_o.copy(); low.data=me.copy(); low.name='nurse'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=13000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('nurse'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('paint','normal'):
    im=T[nm]=bpy.data.images.new('nurse_'+nm,2048 if nm!='normal' else 1024,2048 if nm!='normal' else 1024)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/nurse_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-1.05),(0,.05,-.35),None),'head':((0,.03,-.14),(0,0,.16),'spine'),'jaw':((0,-.01,-.060),(0,-.13,-.105),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.15,.02,-.37),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.104,-.18,-2.13),s),'shin'+S)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.24,9*(P[:,2]>-.10)+r,np.maximum(r-.14,.004))
    if n=='head': r=np.where(P[:,2]>-.165,np.maximum(r-.16,.004),r)
    if n=='jaw': r=np.where((P[:,2]<MZ(A_))&(P[:,2]>-.16)&(P[:,1]<-.03)&(A_<.075),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.10,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.03,.004)+np.maximum(0,.19-A_)*1.4
    if n.startswith('thigh'): r=np.maximum(r-.04,.004)+np.maximum(0,P[:,2]+1.12)*1.6
    W.append(1/np.maximum(r,.003)**4)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W*=m0; W/=W.sum(1,keepdims=True)
# the skirt hangs from the waist and follows the legs a little
Sl=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([A_,P[:,1],P[:,2]])); cloth=((np.minimum(Sl(dress),Sl(apr))<.007)&(P[:,2]<-.86)&(A_<.40)); k_=.62*np.clip((-P[:,2]-.90)/.55,0,1); L_=np.clip(P[:,0]/.20+.5,0,1); I={n:i for i,n in enumerate(bones)}
W[cloth]=0; W[cloth,I['spine']]=(1-k_)[cloth]; W[cloth,I['thighL']]=(k_*L_)[cloth]; W[cloth,I['thighR']]=(k_*(1-L_))[cloth]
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
eye,pup=smat('eye','efe6d2',.10),smat('pupil','0a0808',.05); red=smat('iris','8a1a12',.2)
for s in(1,-1): ball((s*.048,-.088,.012),.0345,eye,'head'); rod((s*.0475,-.1195,.012),(s*.0475,-.1220,.012),.0115,.0105,red,'head',20); ball((s*.0475,-.1185,.012),.0052,pup,'head')
thr,tooth,steel,grip,white,cross,lampm=smat('thread','1a1112',.6),smat('tooth','c9b98e',.35),smat('steel','b4babd',.22,.95),smat('scalpelgrip','8f979b',.35,.9),smat('cap','e6e2d4',.7),smat('cross','a01414',.5),smat('headlamp','fff6da',.2)
for s in(1,-1):
    for q_,z_,y_ in STI: p=Vector((s*q_,y_,z_)); o=Vector((s*q_*4,-.35 if q_<.07 else -.1,(z_+.085)*3)); o.normalize(); rod(p-o*.013+Vector((0,-.003,0)),p+o*.015+Vector((0,.001,0)),.0021,.0021,thr,'head',6)
    for k,(q_,y_) in enumerate(TEETH):
        z_=MZ(q_); hh=.0115-.09*q_; rod((s*q_,y_+.011,z_+hh+.004),(s*q_,y_+.008,z_-.001),.0050,.0030,tooth,'head',7); rod((s*q_,y_+.012,z_-hh-.004),(s*q_,y_+.010,z_+.000),.0047,.0028,tooth,'jaw',7)
def arc(r0,r1,z0,z1,a0,a1,mt,n=22,cy=.035,sq=1.08,t=.006):
    bm=bmesh.new(); R=[[bm.verts.new((r*math.sin(g),cy-r*sq*math.cos(g),z_)) for r,z_ in((r0,z0),(r1,z1),(r1-t,z1),(r0-t,z0))] for g in[a0+(a1-a0)*i/n for i in range(n+1)]]
    for p,q_ in zip(R,R[1:]): [bm.faces.new((p[i],q_[i],q_[(i+1)%4],p[(i+1)%4])) for i in range(4)]
    bm.faces.new(R[0]); bm.faces.new(R[-1][::-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); obj(bm,mt,'head')
arc(.098,.121,.150,.226,-1.5,1.5,white); rod((0,.036,.146),(0,.040,.205),.101,.092,white,'head',30); rod((0,.040,.204),(0,.040,.216),.092,.070,white,'head',30); arc(.1215,.1228,.211,.218,-1.5,1.5,cross)
def cube(c_,s_,mt,bone,rot=None): bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bm.transform(Matrix.Translation(c_)@(rot or Matrix())@Matrix.Diagonal((*s_,1))); obj(bm,mt,bone)
tl=Matrix.Rotation(.31,4,'X'); [cube((0,-.0835,.186),q_,cross,'head',tl) for q_ in((.046,.006,.015),(.015,.0062,.046))]
arc(.127,.127,.094,.114,-math.pi,math.pi,smat('strap','3a2a22',.7),30,.030,1.08); rod((0,-.112,.104),(0,-.128,.102),.040,.042,steel,'head',28); rod((0,-.1275,.102),(0,-.1295,.102),.036,.036,lampm,'head',28)
# scalpel, held like a knife
hx,hz=-1.135,-.418; rod((hx,.09,hz),(hx,-.12,hz),.0085,.0105,grip,'handR',12); cube((hx,-.130,hz),(.022,.030,.009),grip,'handR')
for k in range(5): rod((hx,-.050-.011*k,hz),(hx,-.054-.011*k,hz),.0125,.0125,grip,'handR',12)
bm=bmesh.new(); O2=[(-.010,-.140),(.012,-.140),(.012,-.225),(.004,-.262),(-.004,-.250),(-.016,-.205),(-.018,-.165)]; A2=[bm.verts.new((hx+q_[0],q_[1],hz+.0022)) for q_ in O2]; B2=[bm.verts.new((hx+q_[0],q_[1],hz-.0022)) for q_ in O2]; bm.faces.new(A2); bm.faces.new(B2[::-1]); [bm.faces.new((A2[i],B2[i],B2[(i+1)%7],A2[(i+1)%7])) for i in range(7)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); obj(bm,steel,'handR')
drip=smat('drip','5a0907',.15); [rod((hx-.012+.008*k,-.225+.02*k,hz+.0028),(hx-.012+.008*k,-.200+.03*k,hz+.0034),.006,.003,drip,'handR',8) for k in range(3)]
# a watch pinned upside down, stopped
rod((.07,-.077,-.475),(.07,-.086,-.478),.020,.020,steel,'spine',20); rod((.07,-.0855,-.478),(.07,-.0875,-.478),.0165,.0165,white,'spine',20)
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches nurse_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/nurse.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
