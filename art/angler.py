"""Sculpts and rigs the Angler, who went fishing a long time ago and was caught: a deep-sea head on a drowned fisherman, a yellow raincoat, and a lure that looks like somebody's lantern.
usage: python angler.py OUTDIR. Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; h=.0085
lo=np.array([0-.04,-.42,-2.28]); hi=np.array([1.36,.46,.34]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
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
SH,EL,WR=(.275,.06,-.400),(.62,.065,-.400),(.98,.03,-.385); HI,KN,AN=(.115,.05,-1.20),(.125,.02,-1.66),(.130,.06,-2.10)
# head: all mouth. The lower jaw sticks out further than the rest of the face
MZ=lambda q:-.070-1.5*q*q
hd=ell((0,.06,.01),(.232,.230,.195)); hd=U(hd,ell((0,-.06,.035),(.185,.165,.085)),.07); hd=U(hd,ell((.135,-.095,.095),(.060,.072,.050)),.05); hd=U(hd,ell((0,-.045,-.165),(.215,.232,.085)),.06); hd=U(hd,cap((.205,-.02,-.10),(.10,-.235,-.125),.034,.030),.04)
for k in range(5): hd=U(hd,cap((.03+.034*k,-.185+.028*k,.075-.01*k),(.05+.036*k,-.10+.030*k,.165-.02*k),.007,.004),.018)          # ridges over the brow
hd=D(hd,ell((.142,-.165,.088),(.040,.042,.036)),.014); mo=np.maximum(np.abs(Z-MZ(AX))-(.046-.13*AX),np.maximum(AX-.205,Y-.055)); hd=D(hd,mo,.014)
for k in range(3): hd=D(hd,cap((.232-.008*k,.095+.042*k,-.02),(.205-.008*k,.125+.042*k,-.165),.0085,.006),.010)
hd=U(hd,cap((0,.08,-.46),(0,.075,-.16),.125,.150),.06)
def first(x_,z_,lo_=-.42):
    i,k=int(round((x_-lo[0])/h)),int(round((z_-lo[2])/h)); c=hd[i,:,k]; return float(ax[1][np.argmax(c<0)]) if (c<0).any() else -.10
f=hd
# a big soft body under a raincoat
b=ell((0,.07,-.60),(.245,.185,.30)); b=U(b,ell((0,.02,-.90),(.215,.215,.24)),.10); b=U(b,ell((.12,.05,-1.18),(.13,.14,.16)),.08); f=U(f,b,.04)
q=np.clip((-Z-.36)/1.15,0,1.05); th2=np.arctan2(X,-(Y-.05)); rr=np.sqrt(X**2+((Y-.055)*1.12)**2); R_=.262+.035*np.sin(np.clip(q*2.2,0,1)*math.pi)+.055*q+.016*q*np.cos(th2*7+np.sin(Z*4)*1.2); R_=R_+.011*np.exp(-((Z+.93)/.10)**2)*np.sin(Z*88+np.sin(th2*3)*2.2)+.007*np.sin(th2*11+Z*7+np.sin(Z*9)*1.5)*np.clip((-Z-.55)/.5,0,1); hem=-1.52+.018*np.cos(th2*5+1)
coat=np.maximum(np.abs(rr-R_)*.9-.010,np.maximum(Z+.46,hem-Z)); shl=U(ell((0,.065,-.44),(.268,.225,.130)),cap((.12,.06,-.36),SH,.095,.098),.05); coat=U(coat,shl,.05); coat=D(coat,np.maximum(np.maximum(AX-.012-.085*np.clip(-Z-.92,0,1),Y),Z+.92),.010); coat=D(coat,ell((.20,-.20,-.74),(.055,.10,.085))+.012*np.sin(Z*70+X*60),.008)
coat=U(coat,np.maximum(np.abs(np.sqrt(X**2+((Y-.075)*1.02)**2)-.178-.25*(Z+.33))-.012,np.abs(Z+.315)-.055),.02); coat=U(coat,np.maximum(np.abs(X-.013)-.010-.02*(Z>0),np.maximum(np.maximum(-(Z+.92),Z+.42),np.maximum(Y,np.abs(rr-R_-.012)-.010))),.01)
slv=U(cap(SH,EL,.098,.078),cap(EL,(.925,.036,-.387),.078,.088),.03); slv=U(slv,.0+np.maximum(np.abs(np.abs(X-.925)-.0)-.018,np.sqrt((Y-.036)**2+(Z+.387)**2)-.094),.012); slv=np.maximum(slv,X-.950); slv=slv+.0075*np.sin((X-.62)*95+np.sin(Y*30)*1.4)*np.exp(-((X-.62)/.11)**2)+.0045*np.sin((X-.36)*70+Z*25)*np.exp(-((X-.36)/.07)**2); coat=U(coat,slv,.03); dress=coat; f=np.minimum(f,coat)
arm=U(cap((.90,.036,-.387),WR,.046,.040),ell((1.035,.012,-.384),(.070,.062,.030)),.03)
FING=[[(1.090,-.044,-.380),(1.195,-.062,-.366),(1.290,-.070,-.420)],[(1.096,.004,-.378),(1.205,.006,-.362),(1.302,.007,-.420)],[(1.088,.050,-.380),(1.190,.068,-.366),(1.282,.080,-.418)]]; THUMB=[(1.020,-.048,-.390),(1.078,-.115,-.398),(1.135,-.160,-.420)]
hand=arm
for F in FING+[THUMB]:
    hand=U(hand,U(cap(F[0],F[1],.0175,.0135),cap(F[1],F[2],.0135,.0045),.008),.014)
    for k_ in(0,1): hand=U(hand,ell(F[k_],(.0200,.0200,.0200)),.008)
web=np.maximum(np.abs(Z+.374-.10*(X-1.1))-.0055,np.maximum(np.abs(Y-.004)-(.050+.10*(X-1.09)),np.maximum(X-1.185-.35*np.abs(np.abs(Y-.004)-.034),1.07-X))); hand=U(hand,web,.010); f=np.minimum(f,hand)
leg_=U(cap(HI,KN,.105,.082),cap(KN,AN,.080,.074),.02); cuff=np.maximum(np.abs(np.sqrt((AX-.127)**2+(Y-.035)**2)-.090)-.012,np.abs(Z+1.80)-.030); foot=U(ell((.132,-.055,-2.165),(.070,.165,.055)),ell((.130,.075,-2.150),(.060,.060,.070)),.05); foot=np.maximum(foot,-(Z+2.205)); leg_=U(U(leg_,cuff,.012),foot,.04); f=np.minimum(U(f,leg_,.002),coat)
# his hat, still on
crown=np.maximum(ell((0,.085,.115),(.226,.232,.165)),-(Z-.115+.28*(Y-.05))); br=np.maximum(np.abs(Z-.128+.28*(Y-.05)+.35*np.maximum(AX-.17,0)-.010*np.sin(th2*5))-.0105,(X/.300)**2+((Y-.125)/.345)**2-1); hat=U(crown,br*.8,.025); f=np.minimum(f,hat)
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
clo=np.maximum(on(dress,.008),on(hat,.008)); wad=on(leg_,.010)*(1-clo); skin=(1-clo)*(1-wad)
c=np.tile(hexc('4c5a55'),(len(v),1)); c=mix(c,'1e2627',sm(.1,1.5,blot(31,22,27))*.75); c=mix(c,'8a927c',sm(.6,1.7,blot(17,29,14))*.5); c=mix(c,'9a8f7a',sm(-.10,-.24,z)*(a<.3)*(y<.0)*.55); c=mix(c,'6a3a3c',sm(.8,1.8,np.abs(np.sin(x*60+np.sin(z*50)*2.5)+np.sin(z*77+np.sin(y*44)*2)))*.55); c=mix(c,'1a2224',sm(1.02,1.28,a)*.8)
inm=sm(.012,-.012,np.abs(z-MZ(a))-(.052-.13*a))*sm(-.255,-.225,y)*(y<.09)*(a<.215)*skin; c=mix(c,'2a0508',inm); c=mix(c,'6a1512',skin*sm(.030,.0,np.abs(np.abs(z-MZ(a))-(.052-.13*a)))*(a<.215)*(y<-.03)*.7); c=mix(c,'0c0f10',sm(1.6,1.0,np.sqrt(((a-.142)/.040)**2+((z-.088)/.036)**2))*(y<-.06)*skin)
gn=np.random.default_rng(9)
def cloud(s_,sq=1.):                              # stains that run downwards
    g=gaussian_filter(gn.standard_normal((40,30,72)),(s_,s_,s_*sq)); g=(g-g.mean())/g.std(); return RG([np.linspace(-1.4,1.4,40),np.linspace(-.5,.5,30),np.linspace(-2.3,.4,72)],g,bounds_error=False,fill_value=0.)(v)
c=mix(c,'e2a408',clo); c=mix(c,'b97a06',clo*sm(-.2,1.8,cloud(2.4,2))*.55); c=mix(c,'5a5a1c',clo*sm(.5,2.0,cloud(1.2,3)+1.2*sm(-1.0,-1.5,z))*.8); c=mix(c,'2a2c14',clo*sm(1.0,2.2,cloud(.9,2.6)+.8*sm(-1.2,-1.52,z))*.8)
c=mix(c,'1d2a22',wad); c=mix(c,'3a4a36',wad*sm(.2,1.5,blot(12,8,9))*.6); c=mix(c,'8a7a4a',wad*sm(.012,.0,np.abs(z+2.150))*.6); c=mix(c,'3a0a08',clo*sm(.9,1.9,cloud(1.1,3.5)+.9*sm(-.95,-.45,z)*sm(.18,.05,a))*(y<0)*.85)
fur=clo*(1-inm*0); ro_=(.62-.34*skin*0-.47*clo-.30*wad+.10*clo*sm(.6,2.0,cloud(1.0,2)))-.22*skin*sm(-.5,1.2,cloud(1.0,1)); me.color_attributes.new('rough','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([ro_,ro_,ro_,ro_*0+1]).astype(np.float32).ravel()); me.color_attributes.new('paint','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([c,fur]).astype(np.float32).ravel())
m=bpy.data.materials.new('hi'); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='paint'; tc=N.new('ShaderNodeTexCoord')
def noise(scale,s3,det=5):
    mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=s3; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
def M_(op,p,q):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,k in enumerate((p,q)):
        if isinstance(k,(int,float)): n.inputs[i].default_value=k
        else: L.new(k,n.inputs[i])
    return n.outputs[0]
vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=62; vo.inputs['Randomness'].default_value=1; L.new(tc.outputs['Object'],vo.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); L.new(vo.outputs['Distance'],mr.inputs[0]); mr.inputs[1].default_value=.30; mr.inputs[2].default_value=.12; sel=N.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'],sel.inputs[0]); keep_=N.new('ShaderNodeMapRange'); L.new(sel.outputs[0],keep_.inputs[0]); keep_.inputs[1].default_value=.52; keep_.inputs[2].default_value=.56; drops=M_('MULTIPLY',M_('MULTIPLY',mr.outputs[0],keep_.outputs[0]),at.outputs['Alpha']); dull=M_('SUBTRACT',1.,M_('MULTIPLY',at.outputs['Alpha'],.88))
hg=M_('ADD',M_('MULTIPLY',drops,.42),M_('MULTIPLY',dull,M_('ADD',M_('MULTIPLY',noise(14,(1.6,1.6,.5)),.7),M_('MULTIPLY',noise(170,(1,1,1)),.25))))
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.012; L.new(hg,bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal'])
ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.12; ao.samples=12; k=M_('MULTIPLY',M_('ADD',M_('MULTIPLY',hg,.55),.55),M_('POWER',ao.outputs['AO'],1.3)); mx=N.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L.new(at.outputs['Color'],mx.inputs[0]); L.new(k,mx.inputs['Scale']); em=N.new('ShaderNodeEmission'); L.new(mx.outputs[0],em.inputs[0]); me.materials.append(m)
low=hi_o.copy(); low.data=me.copy(); low.name='angler'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=14500/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('angler'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=16; T={}
for nm in('paint','normal','rough'):
    im=T[nm]=bpy.data.images.new('angler_'+nm,2048 if nm=='paint' else 1024,2048 if nm=='paint' else 1024)
    if nm!='paint': im.colorspace_settings.name='Non-Color'
    if nm=='rough': at.attribute_name=nm; L.new(at.outputs['Color'],em.inputs[0])
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm!='normal' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm!='normal' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/angler_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o)
# ---- skeleton ----
bones={'spine':((0,.05,-1.15),(0,.05,-.35),None),'head':((0,.06,-.22),(0,0,.20),'spine'),'jaw':((0,.06,-.090),(0,-.20,-.17),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S_ in((1,'L'),(-1,'R')):
    bones['upper'+S_]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S_]=(sg(EL,s),sg(WR,s),'upper'+S_); bones['hand'+S_]=(sg(WR,s),sg((1.09,.01,-.38),s),'fore'+S_); bones['thigh'+S_]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S_]=(sg(KN,s),sg(AN,s),'thigh'+S_); bones['foot'+S_]=(sg(AN,s),sg((.132,-.18,-2.18),s),'shin'+S_)
    for i,F in enumerate(FING+[THUMB]): bones[f'f{i}a{S_}']=(sg(F[0],s),sg(F[1],s),'hand'+S_); bones[f'f{i}b{S_}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S_}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT')
P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.27,9*(P[:,2]>-.20)+r,np.maximum(r-.22,.004))
    if n=='head': r=np.where(P[:,2]>-.24,np.maximum(r-.28,.004),r)
    if n=='jaw': r=np.where((P[:,2]<MZ(A_))&(P[:,2]>-.265)&(P[:,1]<.02)&(A_<.235),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.05,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.07,.004)+np.maximum(0,.29-A_)*1.4
    if n.startswith('fore'): r=np.maximum(r-.05,.004)
    if n.startswith('thigh'): r=np.maximum(r-.07,.004)+np.maximum(0,P[:,2]+1.30)*1.8
    if n.startswith('shin') or n.startswith('foot'): r=np.maximum(r-.05,.004)
    W.append(1/np.maximum(r,.003)**4)
W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m0=np.zeros_like(W); np.put_along_axis(m0,keep,1,1); W*=m0; W/=W.sum(1,keepdims=True)
Sl=lambda F:RG(ax,F,bounds_error=False,fill_value=1.)(np.column_stack([A_,P[:,1],P[:,2]])); cloth=((Sl(dress)<.009)&(P[:,2]<-.95)&(A_<.45)); k_=.66*np.clip((-P[:,2]-.95)/.5,0,1); L_=np.clip(P[:,0]/.24+.5,0,1); I={n:i for i,n in enumerate(bones)}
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
rg=np.random.default_rng(5); eye,pup=smat('eye','a3b09a',.06),smat('pupil','050404',.04); t1,t2=smat('tooth','c9c3a4',.15),smat('tooth2','9a8f68',.2); steel=smat('steel','8f979a',.25,.9); line=smat('thread','c8d0cc',.3); lure=smat('lure','ffe0a0',.3); meat=smat('stalk','3a4440',.4); toggle=smat('knifehandle','2a1a14',.5); shell=smat('barnacle','a8a290',.8)
for s in(1,-1): ball((s*.142,-.140,.088),.034,eye,'head'); d=Vector((s*.35,-1,-.05)).normalized(); c0=Vector((s*.142,-.140,.088)); rod(c0+d*.031,c0+d*.0350,.0095,.0075,pup,'head',14)
# needles, all different lengths, too many to close his mouth on
for s in(1,-1):
    for k in range(9):
        q_=.010+.0215*k; hh=.046-.13*q_; z_=MZ(q_); yu=first(q_,z_+hh+.024)+.020; yl=first(q_,z_-hh-.030)+.018; L1=.030+.048*rg.random()*(1-.05*k); L2=.045+.062*rg.random()*(1-.05*k); j_=.010*(rg.random()-.5)
        rod((s*q_,yu,z_+hh+.012),(s*(q_+j_),yu-.022,z_+hh-L1),.0068,.0010,t1,'head',7); rod((s*(q_+.010),yl,z_-hh-.012),(s*(q_+.010+j_),yl-.030,z_-hh+L2),.0072,.0010,t2,'jaw',7)
# the stalk, through a hole in the hat, and what hangs from it
ST=[(0,-.085,.205),(0,-.12,.33),(.006,-.20,.43),(.004,-.31,.475),(0,-.42,.455),(0,-.485,.395)]
for k in range(5): rod(ST[k],ST[k+1],.021-.0034*k,.0176-.0034*k,meat,'head',9); ball(ST[k+1],.0180-.0034*k,meat,'head')
lx,ly,lz=0,-.490,.300; ball((lx,ly,lz),.047,lure,'head'); [rod((lx+.052*math.cos(k*math.tau/6),ly+.052*math.sin(k*math.tau/6),lz-.055),(lx+.044*math.cos(k*math.tau/6),ly+.044*math.sin(k*math.tau/6),lz+.055),.0050,.0050,meat,'head',6) for k in range(6)]; rod((lx,ly,lz+.050),(lx,ly,lz+.095),.052,.012,meat,'head',12); rod((lx,ly,lz-.070),(lx,ly,lz-.050),.050,.056,meat,'head',12); [rod((lx+.03*math.cos(k*1.3),ly+.03*math.sin(k*1.3),lz-.065),(lx+.045*math.cos(k*1.3),ly+.045*math.sin(k*1.3),lz-.13-.03*(k%3)),.0042,.0010,meat,'head',5) for k in range(5)]
# hooks he never got out, with the line still on
def hook(p,s,bone):
    p=Vector(p); R=.024; Q_=[p+Vector((s*R*(1-math.cos(t)),-.006,-R*math.sin(t)-.02)) for t in np.linspace(0,3.6,9)]; rod(p+Vector((0,-.004,.028)),Q_[0],.0030,.0030,steel,bone,6); [rod(u,w,.0030,.0028,steel,bone,6) for u,w in zip(Q_,Q_[1:])]; rod(p+Vector((0,-.004,.028)),p+Vector((s*.05,-.03,-.16)),.0012,.0012,line,bone,4)
hook((.150,first(.150,-.015)-.004,-.015),1,'head'); hook((-.105,first(.105,.045)-.004,.045),-1,'head'); hook((-.12,first(.12,-.215)-.002,-.200),-1,'jaw')
for k in range(4): z_=-.50-.115*k; yk=.055-(.262+.035*math.sin(min(1,(-z_-.36)/1.15*2.2)*math.pi)+.055*(-z_-.36)/1.15)/1.12-.026; rod((-.050,yk,z_),(.050,yk,z_),.0125,.0125,toggle,'spine',9); rod((-.060,yk+.012,z_),(.060,yk+.012,z_),.0045,.0045,line,'spine',5)
for k in range(26):                               # barnacles
    s=1 if rg.random()<.5 else -1; a_=rg.random()*2.6-.2; z_=-.62-.75*rg.random(); q_=(-z_-.36)/1.15; R0=.262+.035*math.sin(min(1,q_*2.2)*math.pi)+.055*q_+.006; p=Vector((s*R0*math.sin(a_),.055-R0*math.cos(a_)/1.12,z_)); n_=Vector((p.x,p.y-.055,0)).normalized(); r_=.010+.012*rg.random(); rod(p-n_*.006,p+n_*(.010+.008*rg.random()),r_,r_*.55,shell,'spine',7)
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)      # the game attaches angler_*.jpg
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/angler.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
