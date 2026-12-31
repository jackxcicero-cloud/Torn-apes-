"""The Tenant, the monster of Fight Back: he lives inside the walls. Cracked plaster and old wallpaper over red meat, laths where the plaster fell off,
no eyes, a crooked grin, fists for going through walls. usage: python tenant.py OUTDIR      Eyes at z=0, facing -Y, arms out. Same bones as the candy man."""
import bpy, bmesh, sys, math, os, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
OUT=sys.argv[1]; Q=os.environ.get('QUICK'); h=.0085 if Q else .0056
lo=np.array([-1.44,-.30,-1.72]); hi=np.array([1.44,.32,.26]); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]
X,Y,Z=np.meshgrid(*ax,indexing='ij'); AX=np.abs(X)
def ell(c,r,x_=None):
    x,y,z=(AX if x_ is None else x_)-c[0],Y-c[1],Z-c[2]; a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return a*(a-1)/b
def cap(a,b,ra,rb,x_=None):
    x=AX if x_ is None else x_; a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((x-a[0])*d[0]+(Y-a[1])*d[1]+(Z-a[2])*d[2])/(d@d),0,1); return np.sqrt((x-a[0]-t*d[0])**2+(Y-a[1]-t*d[1])**2+(Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
def U(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k/4
def D(a,b,k): return -U(-a,b,k)
SH,EL,WR=(.205,.05,-.300),(.60,.075,-.310),(.985,.03,-.300); HI,KN,AN=(.090,.05,-.850),(.105,.005,-1.215),(.105,.065,-1.545)
# a cage of ribs hung from very wide shoulders, a hollow belly, hip bones
f=ell((0,.055,-.450),(.185,.118,.200)); w=.0085*np.sin(Z*92+AX*10)*np.clip((-.34-Z)/.05,0,1)*np.clip((Z+.66)/.07,0,1)*np.clip((AX-.025)/.05,0,1); f=f+w
f=U(f,cap((0,.055,-.62),(0,.060,-.78),.066,.074),.09); f=U(f,ell((.052,.05,-.80),(.080,.074,.078)),.05); f=U(f,cap((.112,-.012,-.755),(.070,-.040,-.805),.016,.011),.028); f=U(f,cap((0,.05,-.86),(0,.05,-.88),.056,.046),.05)
f=U(f,cap((.02,-.040,-.292),(.200,.02,-.272),.014,.018),.022); f=U(f,cap((.045,.10,-.245),(.215,.055,-.290),.060,.066),.07); f=U(f,ell((0,.125,-.300),(.13,.055,.085)),.08)
for k in range(8): f=U(f,ell((0,.172-.006*abs(k-2),-.33-.066*k),(.019,.020,.022)),.016)
f=U(f,cap((0,.085,-.290),(0,.020,-.110),.047,.042),.05); f=U(f,cap((.020,-.022,-.285),(.048,-.004,-.130),.008,.010),.016)
# head: a lump of plaster with a jaw that hangs a little to one side
f=U(f,ell((0,.030,.055),(.104,.122,.115)),.05); f=U(f,ell((.012,-.030,-.052),(.082,.078,.082),X),.05); f=U(f,ell((.062,-.056,-.020),(.034,.036,.022)),.03); f=U(f,ell((0,-.078,.046),(.088,.032,.018)),.03); f=U(f,ell((.055,.02,.120),(.05,.06,.035),X),.03)
f=D(f,ell((-.043,-.108,.006),(.034,.060,.027),X),.010); f=D(f,ell((.046,-.108,.002),(.027,.060,.034),X),.010); f=D(f,ell((.009,-.116,-.036),(.006,.02,.014)),.005); f=U(f,ell((0,-.092,-.014),(.010,.018,.024)),.018)
MZF=lambda x:-.082+4.2*(x-.006)**2+.10*x; mouth=np.maximum(np.maximum(np.abs(Z-MZF(X))-(.026-.11*np.abs(X-.02)),np.abs(X-.008)-.090),Y+.010); f=D(f,mouth,.005)
# arms: thin, too long, and then fists like hammers
f=U(f,cap(SH,EL,.056,.036),.05); f=U(f,ell((.36,.05,-.300),(.13,.050,.054)),.04); f=U(f,ell(EL,(.050,.050,.048)),.022); f=U(f,cap(EL,WR,.040,.036),.03); f=U(f,ell((.72,.066,-.305),(.12,.052,.050)),.04)
f=U(f,cap(HI,KN,.080,.050),.05); f=U(f,ell((.102,.01,-1.02),(.064,.066,.13)),.05); f=U(f,ell((.106,-.012,-1.215),(.052,.056,.056)),.02); f=U(f,cap(KN,AN,.044,.032),.03); f=U(f,ell((.108,.075,-1.33),(.046,.052,.10)),.04)
f=U(f,cap(AN,(.110,.03,-1.580),.038,.036),.03); f=U(f,cap((.110,.05,-1.582),(.120,-.12,-1.603),.040,.034),.03)
for i in range(4): f=U(f,cap((.088+.023*i,-.12,-1.603),(.082+.028*i,-.190+.014*i,-1.612),.017,.013),.010)
f=np.maximum(f,-(Z+1.628))
PALM=(1.075,.022,-.300); f=U(f,ell(PALM,(.100,.098,.052)),.03)
FING=[[(1.135,-.048,-.292),(1.250,-.064,-.284),(1.350,-.066,-.330)],[(1.150,.016,-.290),(1.275,.018,-.280),(1.380,.020,-.330)],[(1.130,.076,-.293),(1.235,.096,-.286),(1.325,.106,-.330)]]; TH=[(1.030,-.054,-.312),(1.095,-.125,-.318),(1.160,-.180,-.340)]
for F in FING+[TH]: f=U(f,U(U(cap(F[0],F[1],.0300,.0250),ell(F[1],(.034,.033,.031)),.008),cap(F[1],F[2],.0245,.0125),.008),.012)
for F in FING: f=U(f,ell((F[0][0],F[0][1],F[0][2]+.014),(.044,.040,.040)),.010)          # knuckles
rng=np.random.default_rng(8)
def nz(s): n=gaussian_filter(rng.standard_normal(f.shape).astype(np.float32),s); return n/n.std()
big,mid,fine=nz(.052/h),nz(.020/h),nz(.008/h); full=np.pad(f+mid*.0016,1,constant_values=1.); v,t,nrm,_=marching_cubes(full,0,spacing=(h,)*3); v=v+lo-h; t=t[:,::-1].astype(np.int64)
def halve(v,t):          # every triangle becomes four, so that the paper can have a sharp pattern
    e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); k,inv=np.unique(e[:,0]*len(v)+e[:,1],return_inverse=True); m=len(v)+inv.reshape(3,-1); a,b=k//len(v),k%len(v); n=np.concatenate([v,(v[a]+v[b])/2]); return n,np.concatenate([np.stack(q,1) for q in((t[:,0],m[0],m[2]),(m[0],t[:,1],m[1]),(m[2],m[1],t[:,2]),(m[0],m[1],m[2]))])
for _ in range(1 if Q else 2): v,t=halve(v,t)
at=lambda F_:map_coordinates(F_,((v-lo)/h).T,order=1,mode='nearest'); B1,B2,B3=at(big),at(mid),at(fine); g=np.stack(np.gradient(gaussian_filter(f,1.2)),-1); N_=np.stack([map_coordinates(g[...,i],((v-lo)/h).T,order=1,mode='nearest') for i in range(3)],1); N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-6
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)]); x,y,z=v.T; a=np.abs(x); mix=lambda c,h_,m:c*(1-m[:,None])+hexc(h_)*m[:,None]
arm=sm(.21,.27,a)*(z>-.6); hd=sm(-.15,-.10,z)*(1-arm)
# where the paper still sticks, where the plaster fell off
paper=sm(-.02,.05,B1+.20*B2+.06*B3+.62*hd-.9*sm(.92,1.02,a)-.25*sm(-1.3,-1.5,z)+.42); gone=np.maximum.reduce([sm(1.15,.85,np.sqrt(((x-p[0])/p[3])**2+((y-p[1])/p[4])**2+((z-p[2])/p[5])**2)+.16*B2) for p in((.085,-.05,-.55,.085,.10,.115),(-.36,.03,-.28,.085,.09,.075),(.10,.0,-1.02,.075,.09,.10),(.74,.03,-.30,.075,.09,.07),(-.13,.13,-.40,.08,.08,.11),(-.10,.0,-1.36,.07,.09,.075))])*(1-hd)
eyes=np.maximum(sm(1.38,1.0,np.sqrt(((x+.043)/.034)**2+((z-.006)/.027)**2)+.10*B3),sm(1.38,1.0,np.sqrt(((x-.046)/.027)**2+((z-.002)/.034)**2)+.10*B3))*sm(.0,-.04,y); lips=sm(.040,.020,np.abs(z-MZF(x))+.004*B3)*sm(.112,.088,np.abs(x-.008))*sm(.02,-.03,y)
paper=paper*(1-gone)*(1-eyes)*(1-lips)
P0=rng.uniform(lo,hi,(5200,3)); d2,_=cKDTree(P0).query(v+.012*np.stack([B2,B3,-B2],1),k=2); edge=d2[:,1]-d2[:,0]; crack=sm(.0050,.0010,edge)*(1-gone)*sm(-1.2,.6,B1*.6+B2*.5-.5*paper); wide=sm(.010,.002,edge)*sm(.9,1.6,-B1+B2*.3)*(1-gone)
lathz=np.where(arm>.5,x*1.0,z); lp=np.abs(((lathz/.034)%1)-.5)*2; lath=sm(.92,.80,lp)
disp=.0034*paper-.0050*crack-.0050*wide-gone*(.0085+.0085*(1-lath))+.0012*B3*(1-paper)+.006*sm(.35,.65,paper)*sm(.95,.7,paper); v=v+N_*disp[:,None]
c=np.tile(hexc('d8d0be'),(len(v),1)); c=mix(c,'b3a790',sm(.0,1.8,B1-B2*.5)*.7); c=mix(c,'7d6d58',sm(.7,1.9,B2+B3*.4)*.55); c=mix(c,'8d2a22',sm(.030,.004,edge)*.22*sm(-.4,1.2,-B1))
# the pattern: faded green stripes with a flower between them
ang=np.arctan2(z+.30,y-.05); u=np.where(arm>.5,ang*.052,np.where(np.abs(N_[:,1])>.55,x,y+.2)); w_=np.where(arm>.5,x,z); P_=.066; cu=(u/P_)%1-.5; row=np.floor(w_/(P_*1.25)); cv=(w_/(P_*1.25))%1-.5; r=np.hypot(cu,cv*1.25); th=np.arctan2(cv,cu); flower=sm(.03,-.03,r-(.21+.085*np.cos(6*th))); eye_=sm(.075,.055,r); stem=sm(.035,.015,np.abs(cu-.10*np.sin(cv*6.28)))*(r>.25); leaf=sm(.02,-.02,np.hypot((np.abs(cu)-.17)/1.0,(np.abs(cv)-.36)/.55)-.075); stripe=sm(.455,.475,np.abs(cu))
band=sm(.40,.42,np.abs(cu)); pin=sm(.350,.362,np.abs(cu))*sm(.385,.373,np.abs(cu)); pc=np.tile(hexc('a7a87c'),(len(v),1)); pc=mix(pc,'50684a',band); pc=mix(pc,'50684a',pin*.9); pc=mix(pc,'47603f',np.maximum(stem*(1-band),leaf)*.95); pc=mix(pc,'a4473c',flower); pc=mix(pc,'e0c9a0',sm(.03,-.02,r-(.12+.05*np.cos(6*th)))*.8); pc=mix(pc,'5a1a1a',eye_); pc=mix(pc,'6b5327',sm(.3,2.0,B1*.6-B2*.4)*.55); pc=mix(pc,'3a2a14',sm(1.3,2.4,B2)*.55); pc=mix(pc,'5d4a28',sm(.55,.75,paper)*sm(1.,.9,paper)*.4)
c=c*(1-paper[:,None])+pc*paper[:,None]; c=mix(c,'e0d8c2',sm(.10,.45,paper)*sm(.92,.55,paper)*.9)
wood=np.tile(hexc('77512f'),(len(v),1))*(1+.30*np.sin((np.where(arm>.5,z,x)*90+B3*2))[:,None]*.5); meat=np.tile(hexc('6b0f0d'),(len(v),1)); meat=mix(meat,'a8322a',sm(-.2,1.4,B3)); inn=wood*lath[:,None]+meat*(1-lath[:,None]); c=c*(1-gone[:,None])+inn*gone[:,None]; c=mix(c,'e4dcc8',sm(.08,.4,gone)*sm(.85,.45,gone)*.8)
c=mix(c,'4a0a08',crack*.8); c=mix(c,'5e0c0a',wide*.95); c=mix(c,'070303',eyes); c=mix(c,'2c0706',lips); drip=sm(.012,.0,np.abs(np.sin(x*70+.6)*.022))*sm(-.020,-.04,y)*(sm(-.02,-.04,z)*sm(-.13,-.05,z)*sm(.085,.06,a)); c=mix(c,'350606',drip*.75)
kn=sm(1.02,1.10,a)*sm(.35,.0,np.abs(B2)*.2+np.abs(z+.285)*4); c=mix(c,'7a1a14',kn*.55); c=mix(c,'2b1a12',sm(1.27,1.37,a)*.8); c=mix(c,'3a2f24',sm(-1.45,-1.62,z)*.6); c=np.clip(c,0,1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; me=bpy.data.meshes.new('hi'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,3,dtype=np.int32)); me.update(calc_edges=True); me.validate(); hi_o=bpy.data.objects.new('hi',me); sc.collection.objects.link(hi_o)
bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); print('hi',len(v),flush=True)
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
low=hi_o.copy(); low.data=me.copy(); low.name='tenant'; sc.collection.objects.link(low); low.data.materials.clear()
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
act(low); d=low.modifiers.new('d','DECIMATE'); d.ratio=12500/len(low.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while low.data.color_attributes: low.data.color_attributes.remove(low.data.color_attributes[0])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
lm=bpy.data.materials.new('tenant'); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=4 if Q else 14
for nm in('paint','normal'):
    SZ=1024 if Q or nm=='normal' else 2048; im=bpy.data.images.new('p_'+nm,SZ,SZ)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    n=LN.nodes.new('ShaderNodeTexImage'); n.image=im; LN.nodes.active=n; L.new((em if nm=='paint' else B).outputs[0],O.inputs[0]); act(low,hi_o)
    bpy.ops.object.bake(type='EMIT' if nm=='paint' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.02,max_ray_distance=.05,margin=8); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/tenant_{nm}.jpg'; im.save()
bpy.data.objects.remove(hi_o); print('baked',flush=True)
bones={'spine':((0,.05,-.84),(0,.05,-.29),None),'head':((0,.03,-.13),(0,0,.14),'spine'),'jaw':((0,.0,-.048),(0,-.09,-.11),'head')}; sg=lambda p,s:(p[0]*s,p[1],p[2])
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.13,.02,-.30),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.112,-.13,-1.60),s),'shin'+S)
    for i,F in enumerate(FING+[TH]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); act(ro); bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r_) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r_: e.parent=ar.edit_bones[r_]
bpy.ops.object.mode_set(mode='OBJECT'); P=np.empty(len(low.data.vertices)*3,np.float32); low.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]; A_=np.abs(P[:,0])
for n,(p,q,_) in bones.items():
    p,q=np.array(p),np.array(q); d=q-p; t_=np.clip((P-p)@d/(d@d),0,1); r=np.linalg.norm(P-p-t_[:,None]*d,axis=1)
    if n=='spine': r=np.where(P[:,2]>-.21,9*(P[:,2]>-.12)+r,np.maximum(r-.14,.004))
    if n=='head': r=np.where(P[:,2]>-.15,np.maximum(r-.15,.004),r)
    if n=='jaw': r=np.where((P[:,2]<MZF(P[:,0]))&(P[:,2]>-.150)&(P[:,1]<.0)&(A_<.095),.002,9)
    if n[0]=='f' and n[1].isdigit(): r=np.where(A_<1.03,9,r*.8)
    if n[-1] in'LR' and len(n)>3: r=np.where((P[:,0]>0)==(n[-1]=='L'),r,9)
    if n.startswith('upper'): r=np.maximum(r-.03,.004)+np.maximum(0,.19-A_)*1.6
    if n.startswith('thigh'): r=np.maximum(r-.04,.004)+np.maximum(0,P[:,2]+.87)*1.6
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
def wedge(p,q,w,mt_,bone,flat=.45):          # a splinter: square at the root, sharp at the tip
    p,q=Vector(p),Vector(q); d=(q-p); s=d.cross(Vector((.3,.2,1))).normalized(); u=d.cross(s).normalized(); k=random.uniform(-.25,.25)*w; vs=[p+s*w+u*w*flat,p-s*w+u*w*flat,p-s*w-u*w*flat,p+s*w-u*w*flat,p+d*.6+s*(w*.55+k)+u*w*flat*.6,p+d*.6-s*(w*.6-k)+u*w*flat*.5,p+d*.6-s*(w*.6-k)-u*w*flat*.5,p+d*.6+s*(w*.55+k)-u*w*flat*.6,q]
    m_=bpy.data.meshes.new('w'); m_.from_pydata([tuple(i) for i in vs],[],[(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,8),(5,6,8),(6,7,8),(7,4,8)]); o=bpy.data.objects.new('w',m_); sc.collection.objects.link(o); add(o,mt_,bone); [setattr(f_,'use_smooth',False) for f_ in o.data.polygons]
def nail(p,d,bone,l=.045):
    p,d=Vector(p),Vector(d).normalized(); e=d.to_track_quat('Z','Y').to_euler(); bpy.ops.mesh.primitive_cylinder_add(vertices=6,radius=.0030,depth=l,location=p+d*l*.35,rotation=e); add(bpy.context.object,iron,bone); bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.0080,depth=.003,location=p+d*l*.85,rotation=e); add(bpy.context.object,iron,bone)
def strip(p,n_,w,l,bone,curl=.6):          # wallpaper that came loose and hangs
    p,n_=Vector(p),Vector(n_).normalized(); s=Vector((0,0,1)).cross(n_).normalized(); vs=[];fs=[]; q=p.copy(); a_=.25
    for i in range(6):
        k=w*(1-.10*i)*(1+random.uniform(-.12,.12)); vs+=[tuple(q-s*k/2),tuple(q+s*k/2)]; a_+=curl*random.uniform(.2,.7); q=q+(n_*math.sin(a_)*.8-Vector((0,0,1))*math.cos(a_)*.9)*l/5
    fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)]; m_=bpy.data.meshes.new('s'); m_.from_pydata(vs+[tuple(Vector(i)-n_*.0016) for i in vs],[],fs+[tuple(j+12 for j in reversed(i)) for i in fs]); o=bpy.data.objects.new('s',m_); sc.collection.objects.link(o); add(o,sheet,bone)
import random; random.seed(4); hole,pup,tooth,gum,splint,iron,sheet=smat('hole','050203',.7),smat('pupil','ffffff',.2),smat('tooth','c4ab78',.45),smat('gum','4a0d0e',.3),smat('splint','5e452c',.9),smat('iron','4b3a30',.5),smat('sheet','7c8762',.9)
for x_,z_ in((-.043,.006),(.046,.002)): ball((x_,-.044,z_),.034,hole,'head')
ball((.005,-.026,-.080),.052,hole,'head',(1.35,.8,.55))
n=15
for i in range(n):          # teeth: broken bits of wood and bone, none the same
    u_=-1+2*i/(n-1); X_=.008+u_*.078; Y_=-.092+.046*u_*u_; k=(1-.35*abs(u_))*random.choice((.45,.8,1.1,1.5)); zt=MZF(X_)+.022-.11*abs(X_-.02)*.8; zb=MZF(X_)-.022+.11*abs(X_-.02)*.8
    wedge((X_,Y_+.006,zt+.006),(X_+random.uniform(-.009,.009),Y_-.002,zt-.021*k),.0052,tooth,'head',.6); wedge((X_+.005,Y_+.008,zb-.006),(X_+.005+random.uniform(-.004,.004),Y_+.001,zb+.018*k),.0050,tooth,'jaw',.6)
for s,S in((1,'L'),(-1,'R')):
    for p,q,w_,b_ in((((.60),.115,-.300),(.555,.235,-.265),.013,'fore'),((.585,.105,-.275),(.60,.190,-.175),.010,'upper'),((.24,.10,-.235),(.30,.170,-.105),.014,'upper'),((.205,.115,-.235),(.215,.215,-.150),.010,'upper'),((.80,.075,-.300),(.76,.165,-.255),.009,'fore'),((1.12,.02,-.262),(1.16,.035,-.205),.010,'hand'),((1.125,-.045,-.264),(1.150,-.060,-.215),.008,'hand'),((.105,-.055,-1.20),(.115,-.130,-1.165),.011,'shin')):
        j=lambda k:random.uniform(-.018,.018); wedge((s*p[0],p[1]-.02,p[2]),(s*(q[0]+j(0)),q[1]+j(0),q[2]+j(0)),w_,splint,b_+S)
    for p,d_,b_ in(((1.09,.0,-.262),(0,0,1),'hand'),((1.075,.05,-.262),(.1,.2,1),'hand'),((.45,.0,-.300),(0,-1,.2),'upper'),((.90,.0,-.290),(.2,-1,.3),'fore')): nail((s*p[0],p[1],p[2]),(s*d_[0],d_[1],d_[2]),b_+S)
    strip((s*.50,.075,-.352),(0,.3,-.2),.075,.150,'upper'+S); strip((s*.88,.055,-.338),(0,-.3,-.2),.065,.125,'fore'+S); strip((s*.13,-.045,-.66),(s*.3,-1,0),.070,.170,'spine') if s<0 else strip((.12,.165,-.42),(.2,1,0),.08,.20,'spine')
for p,q in(((0,.170,-.34),(.01,.275,-.285)),((.03,.165,-.43),(.05,.255,-.40)),((-.03,.165,-.52),(-.04,.240,-.50)),((-.06,.10,.125),(-.10,.165,.185)),((.02,.12,.115),(.03,.200,.165))): wedge(p,q,.012,splint,'head' if p[2]>0 else 'spine')
nail((-.075,-.055,.085),(-.3,-1,.3),'head'); nail((.02,-.080,.095),(.1,-1,.4),'head'); nail((.070,-.070,-.030),(.5,-1,0),'head',.035)
strip((.085,-.035,-.055),(1,-.5,0),.045,.085,'head',.35); strip((-.092,-.01,.045),(-1,-.3,0),.05,.075,'head',.5)
act(low,*parts[1:]); bpy.ops.object.join(); low.parent=ro; mod=low.modifiers.new('a','ARMATURE'); mod.object=ro; print('tris',sum(len(p.vertices)-2 for p in low.data.polygons),flush=True)
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)
act(ro,low); bpy.ops.export_scene.gltf(filepath=f'{OUT}/tenant.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
