"""Sculpts and rigs Tucker, the thing that comes to the sleepover: a pillowcase for a face, a torn nightshirt, legs far too long, a kitchen knife.
usage: python tucker.py OUTDIR. Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man plus a second pair of arms (worn on the hardest nights)."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; h=.0075
lo=np.array([0-.04,-.36,-2.72]); hi=np.array([1.33,.36,.24]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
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
SH,EL,WR=(.175,.05,-.345),(.62,.065,-.360),(1.05,.03,-.37); HI,KN,AN=(.080,.05,-1.02),(.092,.02,-1.80),(.098,.06,-2.55)
# head: a long skull under a pillowcase pulled tight and tied at the neck
skull=ell((0,.02,.035),(.104,.128,.178)); skull=U(skull,ell((0,-.040,-.115),(.066,.078,.080)),.07); skull=U(skull,cap((.030,-.105,.060),(.088,-.075,.050),.012,.009),.03); skull=U(skull,ell((.066,-.070,-.030),(.026,.032,.022)),.04)
th=np.arctan2(X,-(Y-.02)); sack=skull-.012+.0035*np.sin(th*13+Z*30)*np.clip((.02-Z)/.16,0,1); sack=U(sack,ell((0,.05,.190),(.092,.070,.035)),.06)
for a,b,c in(((.070,.05,.195),(.135,.055,.235),(.178,.05,.165)),): sack=U(sack,U(cap(a,b,.034,.022),cap(b,c,.022,.006),.03),.05)
sack=np.maximum(sack,-(Z+.215)); neckc=np.maximum(np.abs(np.sqrt(X**2+((Y-.02)*1.05)**2)-.066)-.034-.010*np.sin(th*9),np.abs(Z+.232)-.030); sack=U(sack,neckc,.02)
eye_=ell((.047,-.125,.018),(.034,.050,.040)); sack=D(sack,eye_,.014); skull=D(skull,ell((.047,-.118,.018),(.034,.036,.036)),.012)
MZ=lambda q:-.100+2.2*q*q
mo=np.maximum(np.abs(Z-MZ(AX))-(.034-.30*AX),np.maximum(AX-.080,Y+.045)); sack=D(sack,mo,.010); skull=D(skull,np.maximum(np.maximum(np.abs(Z-MZ(AX))-(.024-.24*AX),AX-.070),Y+.060),.010)
def first(x_,z_):
    i,k=int(round((x_-lo[0])/h)),int(round((z_-lo[2])/h)); c=skull[i,:,k]; return float(ax[1][np.argmax(c<0)]) if (c<0).any() else -.08
TEETH=[(.0050+.0088*k,first(.0050+.0088*k,MZ(.0050+.0088*k)+.034)) for k in range(7)]
f=np.minimum(skull,sack); f=U(f,cap((0,.055,-.34),(0,.025,-.10),.040,.044),.05); f=U(f,cap((.022,.005,-.13),(.014,-.005,-.29),.009,.010),.014)
# a starved body
b=ell((0,.055,-.48),(.150,.100,.205)); b=U(b,cap((.03,.06,-.31),(.165,.05,-.338),.048,.044),.06); b=U(b,ell((0,.06,-.80),(.088,.066,.20)),.08); b=U(b,ell((0,.055,-1.00),(.118,.080,.075)),.06)
for k in range(5): b=U(b,np.maximum(np.abs(np.sqrt((AX/(.150-.006*k))**2+((Y-.05)/.102)**2)-1)*.09-.009,np.abs(Z+.42+.052*k+.35*(Y+.03)*.4)-.009),.018)
body=b.copy(); f=U(f,b,.03)
# nightshirt: hangs off the shoulders, torn open and ragged at the bottom
q=np.clip((-Z-.32)/.95,0,1.1); th2=np.arctan2(X,-(Y-.05)); rr=np.sqrt(X**2+((Y-.05)*1.22)**2); R_=.150+.055*q+.020*q*np.cos(th2*8+np.sin(Z*5)*1.3)+.004*np.sin(th2*21); hem=-1.235+.055*np.cos(th2*5+1)+.045*np.cos(th2*11)+.03*np.cos(th2*23+2)
sh=np.maximum(np.abs(rr-R_)*.85-.008,np.maximum(Z+.36,hem-Z)); yoke=np.maximum(np.abs(np.minimum(body,cap(SH,EL,.050,.034))-.013)-.008,np.maximum(np.maximum(-(Z+.42),AX-.36-.03*np.sin(th2*3+Y*60)),Z+.285)); sh=U(sh,yoke,.02)
rip=np.minimum(ell((.075,-.09,-.66),(.052,.12,.115)),ell((.03,-.10,-.42),(.035,.10,.10))); sh=D(sh,rip+.012*np.sin(Z*90+X*70),.006); f=np.minimum(f,sh); dress=sh
# arms like broom handles, hands with far too much finger
arm=cap(SH,EL,.040,.025); arm=U(arm,cap(EL,WR,.027,.019),.03); arm=U(arm,ell((.62,.070,-.360),(.034,.034,.034)),.025); f=U(f,arm,.012)
FING=[[(1.165,-.024,-.366),(1.265,-.040,-.352),(1.322,-.044,-.400)],[(1.172,.014,-.363),(1.270,.016,-.346),(1.326,.018,-.396)],[(1.160,.050,-.366),(1.250,.066,-.352),(1.316,.074,-.400)]]; THUMB=[(1.090,-.035,-.380),(1.140,-.095,-.388),(1.195,-.135,-.410)]
hand=ell((1.115,.022,-.37),(.068,.046,.021))
for F in FING+[THUMB]:
    hand=U(hand,U(cap(F[0],F[1],.0140,.0110),cap(F[1],F[2],.0110,.0050),.008),.012)
    for k_ in(0,1): hand=U(hand,ell(F[k_],(.0165,.0165,.0165)),.008)
f=U(f,hand,.014)
# legs like a wading bird's
leg_=U(cap(HI,KN,.050,.029),U(cap(KN,AN,.031,.022),ell((.095,.085,-2.00),(.028,.036,.15)),.04),.02); leg_=U(leg_,ell((.092,.008,-1.80),(.043,.046,.050)),.02); foot=U(ell((.100,-.050,-2.625),(.044,.125,.026)),ell((.098,.065,-2.600),(.032,.040,.036)),.04)
for k in range(4): foot=U(foot,cap((.068+.021*k,-.13,-2.628),(.060+.026*k,-.215+.012*k,-2.640),.0125,.0095),.012)
f=np.minimum(U(f,leg_,.002),U(leg_,foot,.03)); f=np.minimum(f,sh)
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
clo=on(dress,.007)*(z<-.27); sk_=on(sack,.007)*(z>-.275); skin=(1-clo)*(1-sk_)
c=np.tile(hexc('a39a92'),(len(v),1)); c=mix(c,'6f7672',sm(.3,1.6,blot(38,27,31))*.6); c=mix(c,'5b3a48',sm(.7,1.8,np.abs(np.sin(x*66+np.sin(z*60)*2.5)+np.sin(z*88+np.sin(y*50)*2)))*.7)
c=mix(c,'3b2a2e',sm(1.0,1.36,a)*.75); c=mix(c,'2b2224',sm(-2.2,-2.66,z)*.8); c=mix(c,'6b3438',sm(.075,.02,np.abs(z+1.80))*.5*(z<-1.4))
c=mix(c,'c9c0a4',sk_); c=mix(c,'8a7a55',sk_*sm(.2,1.5,blot(26,18,22))*.65); c=mix(c,'8d9bb0',sk_*(np.abs(np.sin(x*115))>.93)*.55); c=mix(c,'4a1512',sk_*sm(.075,.0,np.sqrt(x**2*.9+(z+.13)**2*.8))*sm(-1.2,1.0,blot(50,31,44))*(y<.0)); c=mix(c,'2a0c0c',sk_*sm(1.75,1.0,np.sqrt(((a-.047)/.036)**2+((z-.018)/.042)**2))*(y<-.03)); c=mix(c,'4a1512',sk_*sm(.012,.003,np.abs(a-.047+.006*np.sin(z*70)))*(z<.0)*(z>-.17)*(y<-.03)*.8)
c=mix(c,'bdb9a6',clo); c=mix(c,'6f86a3',clo*(np.sin(np.arctan2(x,-(y-.05))*26)>.45)*.75); c=mix(c,'7d6f4e',clo*sm(.2,1.5,blot(9,7,6))*.7); c=mix(c,'4f0f0e',clo*sm(.55,1.4,blot(11,7,10)+.9*sm(-.8,-1.25,z)))
gore=mix(c,'5e0a0a',sm(.0,1.1,blot(15,9,12))*(.55+.4*clo)); gore=mix(gore,'240304',sm(.9,1.8,blot(23,14,17))*.9); gore=mix(gore,'8c1f1c',skin*sm(.6,1.5,blot(33,29,37))*.8)
fur=np.zeros(len(v))
[me.color_attributes.new(n_,'FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([k_,fur]).astype(np.float32).ravel()) for n_,k_ in(('paint',c),('gore',gore))]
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
low=hi_o.copy(); low.data=me.copy(); low.name='tucker'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=13000/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('tucker'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('paint','gore','normal'):
    im=T[nm]=bpy.data.images.new('tucker_'+nm,2048 if nm=='paint' else 1024,2048 if nm=='paint' else 1024)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    else: at.attribute_name=nm
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/tucker_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-1.00),(0,.05,-.35),None),'head':((0,.03,-.14),(0,0,.16),'spine'),'jaw':((0,-.01,-.060),(0,-.13,-.105),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.17,.02,-.37),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.104,-.18,-2.62),s),'shin'+S)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.27,9*(P[:,2]>-.12)+r,np.maximum(r-.14,.004))
    if n=='head': r=np.where(P[:,2]>-.20,np.maximum(r-.16,.004),r)
    if n=='jaw': r=np.where((P[:,2]<MZ(A_))&(P[:,2]>-.20)&(P[:,1]<-.03)&(A_<.075),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.12,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.03,.004)+np.maximum(0,.19-A_)*1.4
    if n.startswith('thigh'): r=np.maximum(r-.04,.004)+np.maximum(0,P[:,2]+1.12)*1.6
    W.append(1/np.maximum(r,.003)**4)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W*=m0; W/=W.sum(1,keepdims=True)
# the skirt hangs from the waist and follows the legs a little
Sl=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([A_,P[:,1],P[:,2]])); cloth=((Sl(dress)<.007)&(P[:,2]<-.86)&(A_<.40)); k_=.62*np.clip((-P[:,2]-.88)/.45,0,1); L_=np.clip(P[:,0]/.20+.5,0,1); I={n:i for i,n in enumerate(bones)}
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
for s in(1,-1): eyeat((s*.047,-.100,.018),.0315,eye,pup,(s*.05,-1,0)); [rod((s*(.047+.020*math.cos(k_)),-.1225,.018+.020*math.sin(k_)),(s*(.047+.029*math.cos(k_)),-.1125,.018+.029*math.sin(k_)),.0009,.0016,vein,'head',5) for k_ in np.linspace(0,6.0,9)]
back=lambda x_,z_:first(abs(x_),z_)
for x_,z_,r_ in((.0,.092,.024),(-.070,.098,.016),(.062,.120,.018),(.088,-.045,.014),(-.086,-.052,.017),(.020,.150,.012),(-.030,.140,.014)): eyeat((x_,back(x_,z_)-.004,z_),r_,more,mpup,(x_*5,-1,.2))      # hard nights: it opens the rest of them
tooth,tooth2,steel,wood_,thr=smat('tooth','c2ad78',.3),smat('tooth2','a88f5c',.3),smat('steel','aab0b4',.18,.95),smat('knifehandle','2a1a14',.5),smat('thread','241a16',.7); rg=np.random.default_rng(8)
for s in(1,-1):
    for k,(q_,y_) in enumerate(TEETH):
        z_=MZ(q_); hh=.024-.24*q_; L=.020+.010*rg.random(); rod((s*q_,y_+.012,z_+hh+.004),(s*(q_+.001),y_+.002,z_+hh-L),.0052,.0016,tooth,'head',7); rod((s*q_,y_+.013,z_-hh-.004),(s*q_,y_+.004,z_-hh+L*.8),.0048,.0015,tooth2,'jaw',7)
    for t_ in range(7): z_=.075+.014*t_; y_=back(.0,z_)-.014; rod((-.012*s+.004*rg.random(),y_,z_-.004),(.012*s,y_-.002,z_+.004),.0016,.0016,thr,'head',5)
# rope round the neck of the pillowcase
for k in range(26): a0,a1=k*math.tau/26,(k+1.25)*math.tau/26; rod((.082*math.sin(a0),.02-.080*math.cos(a0),-.212+.004*math.sin(k*2.6)),(.082*math.sin(a1),.02-.080*math.cos(a1),-.206+.004*math.sin(k*2.6)),.0085,.0085,smat('rope','7a6240',.9) if k==0 else bpy.data.materials['rope'],'head',7)
# kitchen knife
hx,hz=-1.150,-.420; rod((hx,.085,hz),(hx,-.060,hz),.0135,.0150,wood_,'handR',12); rod((hx,-.058,hz),(hx,-.072,hz),.0170,.0170,steel,'handR',12)
bm=bmesh.new(); O2=[(.020,-.070),(.022,-.20),(.018,-.31),(.002,-.375),(-.016,-.345),(-.036,-.26),(-.040,-.15),(-.034,-.070)]; n_=len(O2); A2=[bm.verts.new((hx+(.0030 if q_[0]>0 else .0006),q_[1],hz-q_[0])) for q_ in O2]; B2=[bm.verts.new((hx-(.0030 if q_[0]>0 else .0006),q_[1],hz-q_[0])) for q_ in O2]
bm.faces.new(A2); bm.faces.new(B2[::-1]); [bm.faces.new((A2[i],B2[i],B2[(i+1)%n_],A2[(i+1)%n_])) for i in range(n_)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); obj(bm,steel,'handR')
drip=smat('drip','4a0606',.12); [rod((hx+.0034*sd,-.36+.045*k,hz+.012*math.sin(k*2)),(hx+.0036*sd,-.33+.05*k,hz+.010+.012*math.sin(k*2)),.010,.004,drip,'handR',8) for k in range(5) for sd in(1,-1)]
# the second pair of arms: cut from the first, smaller, growing out of the ribs
ex=low.data.copy(); xo=bpy.data.objects.new('extra',ex); sc.collection.objects.link(xo); names=[g.name for g in low.vertex_groups]; [xo.vertex_groups.new(name=n) for n in names if n not in xo.vertex_groups]
bm=bmesh.new(); bm.from_mesh(ex); bmesh.ops.delete(bm,geom=[v_ for v_ in bm.verts if abs(v_.co.x)<.36 or v_.co.z<-.55],context='VERTS'); bm.to_mesh(ex); bm.free(); K_=.74
def shift(p): sd=1 if p[0]>0 else -1; return Vector((sd*(.105+(abs(p[0])-.34)*K_),.075+(p[1]-.06)*K_,-.60+(p[2]+.36)*K_))
for v_ in ex.vertices: v_.co=shift(v_.co)
m2=bpy.data.materials.new('tucker2'); ex.materials.clear(); ex.materials.append(m2); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n in[n for n in bones if n[-1] in'LR' and(n.startswith(('upper','fore','hand')) or n[0]=='f' and n[1].isdigit())]:
    p_,q_,par=bones[n]; e=ar.edit_bones.new('x'+n); e.head=shift((math.copysign(max(abs(p_[0]),.34),p_[0]),*p_[1:])); e.tail=shift(q_); e.parent=ar.edit_bones['spine' if par=='spine' else 'x'+par]
bpy.ops.object.mode_set(mode='OBJECT')
for g in list(xo.vertex_groups):
    if g.name in bones and 'x'+g.name in ar.bones: g.name='x'+g.name
parts.append(xo)
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
lb=next(n for n in LN.nodes if n.type=='BSDF_PRINCIPLED')
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches tucker_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/tucker.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
