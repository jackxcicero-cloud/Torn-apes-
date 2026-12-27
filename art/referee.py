"""Mr. Bell, the referee of the Stitch Fight: a striped shirt, long white gloves, and a boxing bell where a head should be. The clapper is his tongue.
usage: python referee.py OUTDIR. Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector as V, Matrix
OUT=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; parts=[]; hexc=lambda s:tuple((int(s[i:i+2],16)/255)**2.2 for i in(0,2,4))
C=dict(cream_='e8dcb8',coat='141a2b',coat2='0c0f18',red='6d1418',gold='c2932e',black='0a0a0c',skin='c9c2b0',skin2='9c8f7c',hole='050304',steel='8d9096',steel2='54575d',white='cfc8b6',ticket='d9c48a',ticket2='c98f7a',blood='4a0505',tooth='cfc08c',ink='2a1a12',wood='4a2c18')
def fin(o,c,bone,smooth=True,wear=1.):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(); me=o.data
    if smooth: bpy.ops.object.shade_smooth(); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.8; bpy.ops.object.modifier_apply(modifier='e')
    n=len(me.vertices); at=me.color_attributes.new('paint','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.tile(np.array([*hexc(C[c]),wear],np.float32),n)); o.vertex_groups.new(name=bone).add(list(range(n)),1,'REPLACE'); parts.append(o); return o
def lathe(pr,at,c,bone,seg=28,rot=None,sq=1,wear=1.):
    seg=max(6,int(seg*.62)); bm=bmesh.new(); R=[[bm.verts.new((r*math.cos(a*math.tau/seg),r*sq*math.sin(a*math.tau/seg),z)) for a in range(seg)] for r,z in pr]
    for A,B in zip(R,R[1:]): [bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i])) for i in range(seg)]
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o); o.matrix_world=Matrix.Translation(at)@(rot or Matrix()); return fin(o,c,bone,True,wear)
def turned(a,b,pr,c,bone,seg=20,wear=1.): a,b=V(a),V(b); L=(b-a).length; return lathe([(r,t*L) for r,t in pr],a,c,bone,seg,(b-a).to_track_quat('Z','Y').to_matrix().to_4x4(),1,wear)
def rod(a,b,r0,r1,c,bone,seg=12,wear=1.): return turned(a,b,[(r0,0),(r1,1)],c,bone,seg,wear)
def ball(p,r,c,bone,s=(1,1,1),wear=1.): bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=r,location=p); o=bpy.context.object; o.scale=s; return fin(o,c,bone,True,wear)
def box(p,s,c,bone,bev=.008,rot=None,wear=1.): 
    bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=bpy.context.object; o.scale=s
    if rot: o.rotation_euler=rot
    bpy.ops.object.transform_apply(location=False,rotation=False); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=1; bpy.ops.object.modifier_apply(modifier='b'); return fin(o,c,bone,True,wear)
# a referee's shirt is drawn as strips, one black, one white, so the edges stay sharp
def strips(pr,at,n,bone,rot=None,sq=1,cols=('ink','white')):
    P=Matrix.Translation(at)@(rot or Matrix())
    for k in range(n):
        bm=bmesh.new(); R=[[bm.verts.new((r*math.cos((k+t/2)*math.tau/n),r*sq*math.sin((k+t/2)*math.tau/n),z)) for t in range(3)] for r,z in pr]
        for A,B in zip(R,R[1:]): [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in(0,1)]
        me=bpy.data.meshes.new('p'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('p',me); sc.collection.objects.link(o); o.matrix_world=P; fin(o,cols[k%2],bone,True,.5)
def sleeve(a,b,pr,bone,n=8): a,b=V(a),V(b); L_=(b-a).length; strips([(r,t*L_) for r,t in pr],a,n,bone,(b-a).to_track_quat('Z','Y').to_matrix().to_4x4())
# head: a boxing bell. The rim is his upper lip, the clapper is his tongue
Y=.035; lathe([(.060,-.02),(.150,-.075),(.186,-.100),(.194,-.092),(.186,-.078),(.158,-.030),(.140,.060),(.118,.140),(.070,.190),(.028,.205)],(0,Y,0),'gold','head',40,None,1.04); lathe([(.030,.20),(.034,.212),(.022,.225),(.022,.245),(.036,.252),(.030,.268)],(0,Y,0),'steel','head',18); lathe([(.150,-.052),(.158,-.046),(.156,-.036),(.146,-.034)],(0,Y,0),'steel2','head',36,None,1.04)
lathe([(.175,-.098),(.10,-.090),(.05,-.05)],(0,Y,0),'hole','head',34,None,1.04,0)
for s in(1,-1):
    e=V((s*.058,Y-.128,.020)); ball(e,.046,'white','head',(1,.75,1.12),0); ball(e+V((-s*.006,-.031,-.002)),.013,'hole','head',(1,.55,1),0); lathe([(.046,-.004),(.056,.000),(.055,.010),(.046,.012)],e+V((0,-.004,0)),'steel2','head',22,V((s*.35,-1,0)).normalized().to_track_quat('Z','Y').to_matrix().to_4x4()); box(e+V((0,-.032,.050)),(.095,.026,.018),'steel2','head',.005,(0,-s*.42,0))
    [ball((s*q*math.sin(a),Y-1.04*q*math.cos(a),z),.009,'steel','head') for a,z,q in((1.25,.078,.137),(1.05,.112,.126),(.85,.140,.118))]; rod((s*.150,Y,-.045),(s*.196,Y,-.045),.020,.020,'steel','head',12)
for k in range(17):                                  # teeth around the rim, and more on the jaw
    a=-1.25+2.5*k/16; q=V((.172*math.sin(a),Y-.178*math.cos(a),-.098)); turned(q,q+V((0,.006,-.042-.012*(k%3==0))),[(.0125,0),(.011,.5),(.002,1)],'tooth','head',8,.3)
lathe([(.10,-.205),(.150,-.196),(.164,-.176),(.158,-.168),(.10,-.172)],(0,Y,0),'steel2','jaw',32,None,1.04); [turned((.148*math.sin(a),Y-.154*math.cos(a),-.172),(.146*math.sin(a),Y-.150*math.cos(a),-.136),[(.011,0),(.010,.5),(.002,1)],'tooth','jaw',8,.3) for a in(-1.1+2.2*k/11 for k in range(12))]
tube_=[(0,Y+.02,-.10),(0,Y-.05,-.150),(.01,Y-.13,-.165),(.015,Y-.185,-.205)]; [rod(p,q,.022,.024,'blood','jaw',10,0) for p,q in zip(tube_,tube_[1:])]; ball((.016,Y-.195,-.225),.038,'steel','jaw')
B='spine'; lathe([(.050,-.16),(.056,-.31)],(0,.04,0),'steel2',B,16); [lathe([(.058,z),(.066,z-.012),(.058,z-.024)],(0,.04,0),'steel',B,16) for z in(-.215,-.245,-.275)]
# shirt, collar, bow tie, a whistle on a cord
strips([(.09,-.285),(.200,-.322),(.232,-.42),(.216,-.62),(.176,-.84),(.182,-.93)],(0,.05,0),22,B,None,.80); lathe([(.100,-.262),(.112,-.255),(.128,-.305),(.10,-.32)],(0,.04,0),'black',B,26)
for s in(1,-1): box((s*.052,-.118,-.325),(.085,.030,.062),'red',B,.012,(0,s*.18,0),.4)
ball((0,-.130,-.325),.022,'red',B); cd=[(.075,-.090,-.31),(.092,-.150,-.42),(.070,-.158,-.52),(.030,-.160,-.555)]; [rod(p,q,.0045,.0045,'red',B,6) for p,q in zip(cd,cd[1:])]; [rod((-p[0],*p[1:]),(-q[0],*q[1:]),.0045,.0045,'red',B,6) for p,q in zip(cd,cd[1:])]; lathe([(.026,-.013),(.028,-.010),(.028,.010),(.026,.013)],(0,-.168,-.585),'steel',B,20,Matrix.Rotation(math.pi/2,4,'Y')); box((0,-.198,-.568),(.022,.050,.016),'steel',B,.004)
for x,z,w,h,t in((-.085,-.52,.085,.075,.2),(.095,-.70,.075,.095,-.15),(-.06,-.77,.07,.06,.4)):      # patches, sewn on badly
    y=.05-.80*math.sqrt(max(.001,.224**2-x*x))-.006; box((x,y,z),(w,.008,h),'coat',B,.003,(0,t,x*3.4),.7); [box((x+w*.5*u,y-.006,z+h*.35*v),(.020,.005,.005),'cream_',B,.001,(0,t+.5*v,x*3.4),0) for u in(-1,1) for v in(-1,0,1)]
lathe([(.184,-.90),(.192,-.912),(.192,-.955),(.184,-.965)],(0,.05,0),'black',B,34,None,.80); box((0,-.112,-.934),(.070,.026,.060),'gold',B,.006); lathe([(.184,-.95),(.192,-1.05),(.180,-1.20),(.10,-1.26)],(0,.05,0),'coat2',B,30,None,.78)
SH,EL,WR=(.262,.05,-.385),(.62,.06,-.385),(.98,.03,-.38); HI,KN,AN=(.095,.05,-1.20),(.100,.02,-1.66),(.105,.06,-2.10)
FING=[[(1.085,-.040,-.378),(1.175,-.050,-.368),(1.250,-.054,-.405)],[(1.090,.005,-.376),(1.182,.006,-.364),(1.258,.007,-.404)],[(1.082,.050,-.378),(1.170,.060,-.368),(1.240,.066,-.405)]]; TH=[(1.02,-.045,-.385),(1.07,-.105,-.392),(1.13,-.145,-.410)]; sg=lambda p,s:(p[0]*s,*p[1:])
for s,S in((1,'L'),(-1,'R')):
    g=lambda p:sg(p,s); ball(g(SH),.084,'ink','upper'+S); sleeve(g((.25,.052,-.385)),g((.61,.06,-.385)),[(.075,0),(.086,.08),(.074,.45),(.062,.9),(.050,1)],'upper'+S); ball(g(EL),.056,'white','fore'+S); sleeve(g((.62,.060,-.385)),g((.955,.032,-.38)),[(.050,0),(.058,.1),(.052,.6),(.050,1)],'fore'+S)
    [turned(g((x,.041,-.381)),g((x+.016,.040,-.381)),[(.066,0),(.074,.3),(.074,.7),(.066,1)],'gold','fore'+S) for x in(.865,.905)]
    box(g((1.035,.008,-.380)),(.120,.110,.046),'white','hand'+S,.016)
    for i,F in enumerate(FING+[TH]): F=[g(p) for p in F]; rod(F[0],F[1],.018,.015,'white',f'f{i}a{S}',10); ball(F[1],.0165,'white',f'f{i}a{S}'); rod(F[1],F[2],.015,.009,'white',f'f{i}b{S}',10)
    turned(g((.095,.048,-1.22)),g((.100,.024,-1.66)),[(.085,0),(.084,.3),(.070,.95),(.05,1)],'coat2','thigh'+S); turned(g((.100,.022,-1.64)),g((.105,.058,-2.10)),[(.066,0),(.070,.2),(.066,.6),(.074,.96),(.06,1)],'coat2','shin'+S)
    box(g((.105,-.030,-2.165)),(.115,.300,.070),'black','foot'+S,.030); box(g((.105,-.025,-2.208)),(.125,.315,.018),'ink','foot'+S,.005)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; low=parts[0]; bpy.context.view_layer.objects.active=low; bpy.ops.object.join(); low.name='referee'; me=low.data; print('tris',sum(len(p.vertices)-2 for p in me.polygons),flush=True)
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
# old cloth and brass: dusty on the edges, dirty in the folds
m=bpy.data.materials.new('referee'); m.use_nodes=True; me.materials.clear(); me.materials.append(m); nt=m.node_tree; N=nt.nodes; L=nt.links; BS=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='paint'; tc=N.new('ShaderNodeTexCoord')
def noise(sc_,s3,d=6): mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=s3; L.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=d; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
def mt(op,p,q):
    n=N.new('ShaderNodeMath'); n.operation=op
    for i,k in enumerate((p,q)):
        if isinstance(k,(int,float)): n.inputs[i].default_value=k
        else: L.new(k,n.inputs[i])
    return n.outputs[0]
def step(v,a,b): n=N.new('ShaderNodeMapRange'); L.new(v,n.inputs[0]); n.inputs[1].default_value=a; n.inputs[2].default_value=b; return n.outputs[0]
def mix(a,b,f): 
    n=N.new('ShaderNodeMixRGB'); 
    for i,k in((1,a),(2,b)):
        if isinstance(k,tuple): n.inputs[i].default_value=(*k,1)
        else: L.new(k,n.inputs[i])
    L.new(f,n.inputs[0]); return n.outputs[0]
geo=N.new('ShaderNodeNewGeometry'); bev=N.new('ShaderNodeBevel'); bev.inputs[0].default_value=.012; dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(bev.outputs[0],dt.inputs[0]); L.new(geo.outputs['Normal'],dt.inputs[1]); edge=step(dt.outputs['Value'],.999,.93)
chip=mt('MULTIPLY',step(mt('ADD',noise(13,(1,1,1)),mt('MULTIPLY',edge,.16)),.625,.66),at.outputs['Alpha']); grain=noise(40,(1,1,.10)); woodc=mix(hexc('4b4a50'),hexc('26262e'),grain); col=mix(at.outputs['Color'],woodc,chip); ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.10; ao.samples=12
col=mix(col,hexc('1a100a'),mt('MULTIPLY',step(noise(5,(1,1,.5)),.50,.75),mt('MULTIPLY',at.outputs['Alpha'],.55))); col=mix(col,hexc('0c0705'),mt('SUBTRACT',1.,mt('POWER',ao.outputs['AO'],1.2))); em=N.new('ShaderNodeEmission'); L.new(col,em.inputs[0])
crack=step(mt('ABSOLUTE',mt('SUBTRACT',noise(9,(1,1,.35),3),.5),0.),.0,.012); hgt=mt('ADD',mt('MULTIPLY',chip,-.5),mt('ADD',mt('MULTIPLY',crack,.5),mt('MULTIPLY',grain,.15))); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.006; L.new(hgt,bp.inputs['Height']); L.new(bp.outputs[0],BS.inputs['Normal'])
sc.render.engine='CYCLES'; sc.cycles.samples=12
for nm,src,SZ in(('paint',em,2048),('normal',BS,1024)):
    im=bpy.data.images.new('c_'+nm,SZ,SZ); n=N.new('ShaderNodeTexImage'); n.image=im; N.active=n; L.new(src.outputs[0],O.inputs[0])
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    bpy.ops.object.bake(type='EMIT' if nm=='paint' else 'NORMAL',margin=6); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/referee_{nm}.jpg'; im.save()
while me.color_attributes: me.color_attributes.remove(me.color_attributes[0])
bones={'spine':((0,.05,-1.15),(0,.05,-.35),None),'head':((0,.03,-.20),(0,0,.16),'spine'),'jaw':((0,.03,-.165),(0,-.12,-.20),'head')}
for s,S in((1,'L'),(-1,'R')):
    bones['upper'+S]=(sg(SH,s),sg(EL,s),'spine'); bones['fore'+S]=(sg(EL,s),sg(WR,s),'upper'+S); bones['hand'+S]=(sg(WR,s),sg((1.09,.01,-.38),s),'fore'+S); bones['thigh'+S]=(sg(HI,s),sg(KN,s),'spine'); bones['shin'+S]=(sg(KN,s),sg(AN,s),'thigh'+S); bones['foot'+S]=(sg(AN,s),sg((.105,-.15,-2.18),s),'shin'+S)
    for i,F in enumerate(FING+[TH]): bones[f'f{i}a{S}']=(sg(F[0],s),sg(F[1],s),'hand'+S); bones[f'f{i}b{S}']=(sg(F[1],s),sg(F[2],s),f'f{i}a{S}')
ar=bpy.data.armatures.new('rig'); ro=bpy.data.objects.new('rig',ar); sc.collection.objects.link(ro); bpy.ops.object.select_all(action='DESELECT'); ro.select_set(True); bpy.context.view_layer.objects.active=ro; bpy.ops.object.mode_set(mode='EDIT')
for n,(p,q,r) in bones.items():
    e=ar.edit_bones.new(n); e.head=p; e.tail=q
    if r: e.parent=ar.edit_bones[r]
bpy.ops.object.mode_set(mode='OBJECT'); low.parent=ro; md=low.modifiers.new('a','ARMATURE'); md.object=ro
for n in[n for n in N if n.type=='TEX_IMAGE']: N.remove(n)
L.new(BS.outputs[0],O.inputs[0]); [L.remove(l) for l in list(BS.inputs['Normal'].links)]
low.select_set(True); bpy.ops.export_scene.gltf(filepath=f'{OUT}/referee.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
