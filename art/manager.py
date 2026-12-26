"""Sculpts and rigs the Manager of Grubbies: a huge soft man in a shirt that does not fit, a paper hat, and a smile that goes too far round.
usage: python manager.py OUTDIR. Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; h=.0075
lo=np.array([0-.04,-.46,-2.16]); hi=np.array([1.33,.46,.24]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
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
SH,EL,WR=(.255,.05,-.375),(.64,.065,-.380),(1.05,.03,-.37); HI,KN,AN=(.125,.05,-1.08),(.135,.02,-1.52),(.135,.06,-1.98)
# head: small on top, all jowl underneath, and a mouth cut from ear to ear
skull=ell((0,.02,.030),(.108,.125,.150)); skull=U(skull,ell((0,-.010,-.110),(.140,.128,.090)),.07); skull=U(skull,ell((.090,-.045,-.085),(.060,.062,.058)),.04); skull=U(skull,ell((0,-.140,-.035),(.030,.034,.030)),.025); skull=U(skull,ell((.030,-.100,.062),(.045,.024,.014)),.02); skull=U(skull,ell((.118,.03,-.01),(.020,.034,.046)),.02)
eye_=ell((.046,-.118,.018),(.024,.044,.020)); skull=D(skull,eye_,.010)
MZ=lambda q:-.120+3.4*q*q
mo=np.maximum(np.abs(Z-MZ(AX))-(.026-.13*AX),np.maximum(AX-.118,Y+.015)); skull=D(skull,mo,.008); sack=skull
def first(x_,z_):
    i,k=int(round((x_-lo[0])/h)),int(round((z_-lo[2])/h)); c=skull[i,:,k]; return float(ax[1][np.argmax(c<0)]) if (c<0).any() else -.08
TEETH=[(.0060+.0112*k,min(-.03,-.118+4.0*(.0060+.0112*k)**2)) for k in range(9)]
f=U(skull,cap((0,.055,-.36),(0,.03,-.14),.105,.095),.06); f=U(f,ell((0,-.02,-.215),(.125,.105,.045)),.03)
# body: a barrel, and a belly that hangs over the belt
b=ell((0,.05,-.56),(.265,.190,.250)); b=U(b,cap((.05,.06,-.35),(.235,.05,-.375),.075,.070),.08); b=U(b,ell((0,-.045,-.83),(.290,.265,.235)),.10); b=U(b,ell((0,.05,-1.02),(.235,.180,.130)),.08); body=b.copy(); f=U(f,b,.04)
# apron: a stiff greasy sheet over the front of him
th2=np.arctan2(X,-(Y-.05)); hem=-1.42+.012*np.cos(th2*17); front=np.maximum(np.abs(np.minimum(body,ell((0,.02,-1.12),(.27,.24,.40)))-.014)-.009,np.maximum(np.maximum(Y-.03,hem-Z),np.maximum(Z+.52,AX-.235))); dress=front; f=np.minimum(f,front)
# sleeves rolled up over thick arms
arm=cap(SH,EL,.078,.056); arm=U(arm,cap(EL,WR,.058,.034),.04); f=U(f,arm,.03); slv=np.maximum(np.abs(arm-.012)-.010,np.maximum(AX-.47-.01*np.sin(Y*60),.26-AX)); f=np.minimum(f,slv)
FING=[[(1.165,-.024,-.366),(1.265,-.040,-.352),(1.322,-.044,-.400)],[(1.172,.014,-.363),(1.270,.016,-.346),(1.326,.018,-.396)],[(1.160,.050,-.366),(1.250,.066,-.352),(1.316,.074,-.400)]]; THUMB=[(1.090,-.035,-.380),(1.140,-.095,-.388),(1.195,-.135,-.410)]
hand=ell((1.115,.022,-.37),(.068,.046,.021))
for F in FING+[THUMB]:
    hand=U(hand,U(cap(F[0],F[1],.0140,.0110),cap(F[1],F[2],.0110,.0050),.008),.012)
    for k_ in(0,1): hand=U(hand,ell(F[k_],(.0165,.0165,.0165)),.008)
f=U(f,hand,.014)
leg_=U(cap(HI,KN,.115,.075),cap(KN,AN,.078,.050),.03); foot=U(ell((.140,-.045,-2.035),(.062,.150,.040)),ell((.135,.06,-2.02),(.050,.060,.045)),.04)
f=np.minimum(U(f,leg_,.02),U(leg_,foot,.02))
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
clo=on(dress,.008)*(z<-.50); arms_=sm(.46,.48,a)*(z>-.6); headz=sm(-.235,-.225,z)*(a<.26); shoe=sm(-1.93,-1.96,z); pants=sm(-1.03,-1.05,z)*(1-shoe)*(1-clo); shirt=(1-clo)*(1-arms_)*(1-headz)*(1-pants)*(1-shoe)
c=np.tile(hexc('c9a48c'),(len(v),1)); c=mix(c,'a8584a',sm(.2,1.6,blot(30,22,27))*.6); c=mix(c,'7d8f7a',sm(.6,1.7,blot(47,33,38))*.45); c=mix(c,'5a1512',headz*sm(.030,.004,np.abs(z-(-.120+3.4*a*a)))*(y<0)*(a<.135)); c=mix(c,'3a1c22',headz*sm(1.8,1.0,np.sqrt(((a-.046)/.036)**2+((z-.018)/.032)**2))*(y<-.03)*.9); c=mix(c,'6d1c16',sm(1.02,1.28,a)*.6)
c=mix(c,'c9c2a2',shirt); c=mix(c,'8f8650',shirt*(sm(.10,.02,np.sqrt((a-.24)**2+(z+.47)**2))+.6*sm(.4,1.5,blot(9,8,7)))); c=mix(c,'a02a1c',shirt*(np.abs(np.sin(x*62))>.965)); c=mix(c,'22242a',pants); c=mix(c,'15110f',shoe)
c=mix(c,'8e2417',clo); c=mix(c,'3b1a10',clo*sm(.2,1.4,blot(12,8,9))*.75); c=mix(c,'d9b24a',clo*sm(.012,.004,np.abs(np.sqrt(x**2+(z+.72)**2)-.085))*(y<0))
fur=np.zeros(len(v))
[me.color_attributes.new(n_,'FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([k_,fur]).astype(np.float32).ravel()) for n_,k_ in(('paint',c),)]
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
low=hi_o.copy(); low.data=me.copy(); low.name='manager'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=13000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('manager'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('paint','normal'):
    im=T[nm]=bpy.data.images.new('manager_'+nm,2048 if nm=='paint' else 1024,2048 if nm=='paint' else 1024)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/manager_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-1.05),(0,.05,-.38),None),'head':((0,.03,-.14),(0,0,.16),'spine'),'jaw':((0,.03,-.070),(0,-.11,-.150),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.17,.02,-.37),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.14,-.18,-2.04),s),'shin'+S)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.24,9*(P[:,2]>-.14)+r,np.maximum(r-.25,.004))
    if n=='head': r=np.where(P[:,2]>-.20,np.maximum(r-.16,.004),r)
    if n=='jaw': r=np.where((P[:,2]<MZ(A_))&(P[:,2]>-.21)&(P[:,1]<-.0)&(A_<.118),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.12,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.06,.004)+np.maximum(0,.27-A_)*1.4
    if n.startswith('thigh'): r=np.maximum(r-.09,.004)+np.maximum(0,P[:,2]+1.16)*1.6
    W.append(1/np.maximum(r,.003)**4)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W*=m0; W/=W.sum(1,keepdims=True)
# the skirt hangs from the waist and follows the legs a little
Sl=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([A_,P[:,1],P[:,2]])); cloth=((Sl(dress)<.007)&(P[:,2]<-1.0)&(A_<.40)); k_=.62*np.clip((-P[:,2]-1.02)/.45,0,1); L_=np.clip(P[:,0]/.20+.5,0,1); I={n:i for i,n in enumerate(bones)}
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
eye,pup,vein=smat('eye','e9dcc4',.08),smat('pupil','050404',.04),smat('eyevein','8a1a16',.3); more=smat('eye2','e9dcc4',.08); mpup=smat('pupil2','050404',.04)
def eyeat(c,r,m1,m2,d=(0,-1,0)): c,d=Vector(c),Vector(d).normalized(); ball(c,r,m1,'head'); rod(c+d*r*.90,c+d*r*1.03,r*.30,r*.24,m2,'head',18)
for s in(1,-1): eyeat((s*.046,-.098,.018),.0235,eye,pup,(s*.03,-1,0))
back=lambda x_,z_:first(abs(x_),z_)
tooth,tooth2,steel,wood_,thr=smat('tooth','e6dfc4',.2),smat('tooth2','d9cfae',.2),smat('steel','aab0b4',.18,.95),smat('knifehandle','2a1a14',.5),smat('thread','241a16',.7); rg=np.random.default_rng(8)
for s in(1,-1):
    for k,(q_,y_) in enumerate(TEETH):
        z_=MZ(q_); hh=.026-.13*q_; L=.026; rod((s*q_,y_+.012,z_+hh+.004),(s*(q_+.001),y_+.002,z_+hh-L),.0062,.0056,tooth,'head',7); rod((s*q_,y_+.013,z_-hh-.004),(s*q_,y_+.004,z_-hh+L*.8),.0060,.0054,tooth2,'jaw',7)
hat,trim,blk=smat('paperhat','e9e4d4',.8),smat('hattrim','b32018',.7),smat('headset','141416',.35)
bm=bmesh.new(); n_=28; R_=[(1.0,.128),(1.06,.215),(.86,.225),(.80,.150)]; G=[[bm.verts.new((.118*k*math.cos(t*math.tau/n_),.02+.132*k*math.sin(t*math.tau/n_),z_+.018*abs(math.sin(t*math.tau/n_)))) for t in range(n_)] for k,z_ in R_]
[bm.faces.new((A[t],A[(t+1)%n_],B_[(t+1)%n_],B_[t])) for A,B_ in zip(G,G[1:]) for t in range(n_)]; bm.faces.new(G[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); obj(bm,hat,'head')
bm=bmesh.new(); G=[[bm.verts.new((.121*math.cos(t*math.tau/n_)*k,.02+.135*math.sin(t*math.tau/n_)*k,z_+.018*abs(math.sin(t*math.tau/n_)))) for t in range(n_)] for k,z_ in((1.01,.142),(1.045,.176))]; [bm.faces.new((G[0][t],G[0][(t+1)%n_],G[1][(t+1)%n_],G[1][t])) for t in range(n_)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); obj(bm,trim,'head')
rod((.128,.03,-.01),(.156,.03,-.01),.036,.034,blk,'head',18); MIC=[(.145,.01,-.03),(.150,-.07,-.080),(.110,-.150,-.105),(.062,-.172,-.100)]; [rod(p_,q_,.0045,.0045,blk,'head',8) for p_,q_ in zip(MIC,MIC[1:])]; ball(MIC[-1],.013,blk,'head')
tie=smat('tie','7c1712',.6); bm=bmesh.new(); T_=[(.020,-.275,-.120),(.030,-.33,-.135),(.040,-.46,-.150),(.046,-.52,-.160)]; A=[(bm.verts.new((w_,y_-.012,z_)),bm.verts.new((-w_,y_-.012,z_)),bm.verts.new((0,y_-.024,z_))) for w_,z_,y_ in T_]; [(bm.faces.new((p_[0],p_[2],q_[2],q_[0])),bm.faces.new((p_[2],p_[1],q_[1],q_[2]))) for p_,q_ in zip(A,A[1:])]; bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.008); obj(bm,tie,'spine')
name=smat('nametag','e8c34a',.4); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); [setattr(v_,'co',Vector((v_.co.x*.085-.14,v_.co.y*.012-.150,v_.co.z*.032-.485))) for v_ in bm.verts]; obj(bm,name,'spine')
# kitchen knife
hx,hz=-1.150,-.420; rod((hx,.085,hz),(hx,-.060,hz),.0135,.0150,wood_,'handR',12); rod((hx,-.058,hz),(hx,-.072,hz),.0170,.0170,steel,'handR',12)
bm=bmesh.new(); O2=[(.006,-.070),(.006,-.22),(.062,-.25),(.070,-.44),(-.070,-.46),(-.062,-.25),(-.006,-.22),(-.006,-.070)]; n_=len(O2); A2=[bm.verts.new((hx+(.0030 if q_[0]>0 else .0006),q_[1],hz-q_[0])) for q_ in O2]; B2=[bm.verts.new((hx-(.0030 if q_[0]>0 else .0006),q_[1],hz-q_[0])) for q_ in O2]
bm.faces.new(A2); bm.faces.new(B2[::-1]); [bm.faces.new((A2[i],B2[i],B2[(i+1)%n_],A2[(i+1)%n_])) for i in range(n_)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); obj(bm,steel,'handR')
drip=smat('drip','4a0606',.12); [rod((hx+.0034*sd,-.36+.045*k,hz+.012*math.sin(k*2)),(hx+.0036*sd,-.33+.05*k,hz+.010+.012*math.sin(k*2)),.010,.004,drip,'handR',8) for k in range(5) for sd in(1,-1)]
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches manager_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/manager.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
