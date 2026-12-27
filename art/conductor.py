"""The Conductor of the Night Train: a long coat, a cap, a face punched full of holes, and a ticket punch where his mouth was.
usage: python conductor.py OUTDIR. Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector as V, Matrix
OUT=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; parts=[]; hexc=lambda s:tuple((int(s[i:i+2],16)/255)**2.2 for i in(0,2,4))
C=dict(coat='141a2b',coat2='0c0f18',red='6d1418',gold='c2932e',black='0a0a0c',skin='c9c2b0',skin2='9c8f7c',hole='050304',steel='8d9096',steel2='54575d',white='cfc8b6',ticket='d9c48a',ticket2='c98f7a',blood='4a0505',tooth='cfc08c',ink='2a1a12',wood='4a2c18')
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
# head: a long pale egg with no eyes, punched like a ticket
lathe([(.045,-.225),(.092,-.205),(.118,-.13),(.130,-.03),(.134,.06),(.122,.14),(.08,.19)],(0,.035,0),'skin','head',36,None,1.12); ball((0,-.128,-.030),.024,'skin','head',(.8,1.0,1.7)); [ball((s*.135,.045,-.02),.032,'skin2','head',(.45,.8,1.25)) for s in(1,-1)]
def hole(x,z,r,c='hole'):
    y=.035-1.12*math.sqrt(max(.0004,(.131-.10*max(0,-z-.03)**1.2)**2-x*x)); n=V((x*1.2,y-.035,0)).normalized(); q=n.to_track_quat('Z','Y').to_matrix().to_4x4()
    lathe([(r*.98,-.004),(r*1.30,.0005),(r*1.34,.0060),(r*1.08,.0085),(r*.98,.005)],(x,y,z),'skin2','head',18,q,1,.4); lathe([(r*1.02,-.002),(r*1.02,.0062),(r*.5,.0060)],(x,y,z),c,'head',18,q,1,0)
hole(-.054,.032,.027); hole(.054,.032,.027)
for x,z,r in((-.098,.060,.010),(.012,.078,.011),(-.020,.108,.009),(.075,.092,.010),(.100,-.012,.011),(-.092,-.020,.012),(-.055,-.062,.010),(.060,-.058,.009),(-.012,.030,.007),(.030,.118,.007),(-.070,.108,.008),(.088,.028,.006),(-.090,.092,.006)): hole(x,z,r)
for x,z,l in((-.054,.008,.055),(.058,.006,.075),(-.092,-.034,.045),(.100,-.024,.035)): y=.035-1.12*math.sqrt(max(.0004,.131**2-x*x))-.002; turned((x,y,z),(x*1.02,y+.006,z-l),[(.0045,0),(.0040,.7),(.0055,.92),(.001,1)],'blood','head',6,0)
# the punch bolted where his mouth was
box((0,-.095,-.118),(.120,.130,.030),'steel','head',.007); box((0,-.150,-.122),(.086,.060,.022),'steel2','head',.005); [turned((x,-.155,-.128),(x,-.155,-.156),[(.0085,0),(.0085,.8),(.004,1)],'steel','head',12,.2) for x in(-.028,0,.028)]; [lathe([(.012,0),(.012,.006),(.007,.009)],(s*.050,-.120,-.102),'gold','head',8) for s in(1,-1)]
box((0,-.085,-.188),(.112,.135,.026),'steel','jaw',.007); box((0,-.146,-.180),(.092,.064,.018),'steel2','jaw',.005); [lathe([(.0125,.0),(.0125,.006),(.008,.006)],(x,-.155,-.171),'gold','jaw',12) for x in(-.028,0,.028)]; box((.010,-.178,-.168),(.055,.030,.003),'ticket','jaw',.001,(.25,0,.2)); [turned((x,-.165,-.198),(x+.004,-.166,-.198-l),[(.006,0),(.005,.6),(.007,.9),(.002,1)],'blood','jaw',6,0) for x,l in((-.03,.05),(.022,.075),(.045,.03))]
[rod((s*.066,-.020,-.112),(s*.066,-.020,-.196),.015,.015,'steel2','head',12) for s in(1,-1)]
# cap
lathe([(.146,.105),(.150,.112),(.150,.165),(.146,.170)],(0,.030,0),'black','head',34,None,1.10); lathe([(.146,.165),(.196,.225),(.200,.240),(.16,.262),(.04,.268)],(0,.026,.0),'coat','head',34,None,1.10); lathe([(.197,.226),(.203,.234),(.197,.242)],(0,.026,0),'red','head',34,None,1.10); box((0,-.170,.104),(.205,.110,.012),'black','head',.005,(.30,0,0)); lathe([(.036,0),(.034,.010),(.012,.014)],(0,-.138,.150),'gold','head',12,Matrix.Rotation(math.pi/2,4,'X')); box((0,-.156,.150),(.012,.008,.046),'ink','head',.001)
for k,(a,t) in enumerate(((.55,.2),(-.75,-.25),(1.25,.1))): box((.158*math.sin(a),.030-.172*math.cos(a),.152),(.044,.004,.066),('ticket','ticket2')[k%2],'head',.001,(0,t,a),.6)
# coat
B='spine'; lathe([(.055,-.20),(.060,-.31)],(0,.04,0),'skin',B,18); lathe([(.10,-.262),(.112,-.255),(.125,-.305),(.10,-.32)],(0,.04,0),'coat2',B,26); lathe([(.09,-.285),(.205,-.325),(.238,-.42),(.222,-.62),(.176,-.84),(.182,-.90)],(0,.05,0),'coat',B,38,None,.76)
lathe([(.184,-.86),(.192,-.872),(.192,-.920),(.184,-.932)],(0,.05,0),'black',B,34,None,.80); box((0,-.108,-.896),(.070,.026,.060),'gold',B,.006); lathe([(.178,-.915),(.200,-1.05),(.212,-1.30),(.228,-1.60),(.252,-1.84),(.244,-1.85),(.205,-1.60)],(0,.055,0),'coat',B,36,None,.86); lathe([(.246,-1.800),(.256,-1.808),(.259,-1.846),(.250,-1.856)],(0,.055,0),'red',B,36,None,.86)
box((0,-.128,-1.36),(.012,.012,.82),'black',B,.002,(-.045,0,0)); [ball((s*.045,-.122-.055*(-z-1.0),z),.014,'gold',B,(1,.55,1)) for z in(-1.02,-1.20,-1.38,-1.56) for s in(1,-1)]
for k in range(5): z=-.40-.105*k; [ball((s*(.078-.006*k),-.112+.010*abs(k-1),z),.0155,'gold',B,(1,.55,1)) for s in(1,-1)]
for s in(1,-1): box((s*.055,-.118,-.375),(.075,.018,.17),'coat2',B,.006,(-.10,s*.35,s*.25)); lathe([(.03,0),(.062,.008),(.064,.018),(.03,.030)],(s*.225,.05,-.332),'gold',B,20); [rod((s*.225+.058*math.cos(k*.63),.05+.058*math.sin(k*.63),-.326),(s*.225+.062*math.cos(k*.63),.05+.062*math.sin(k*.63),-.352),.008,.006,'gold',B,6) for k in range(10)]
# tickets he has already taken, pinned all over him
import random; random.seed(5)
for k in range(17): a=random.uniform(-1.25,1.25); z=random.uniform(-.82,-.43); r=.236-.05*max(0,(-z-.55)/.3); box((r*math.sin(a),.05-.79*r*math.cos(a)-.010,z),(.052,.004,.030),('ticket','ticket2','white')[k%3],B,.001,(random.uniform(-.2,.2),random.uniform(-.7,.7),a),.5)
for k in range(9): a=random.uniform(-1.4,1.4); z=random.uniform(-1.75,-1.02); r=.20+.045*(-z-.95)/.85+.010; box((r*math.sin(a),.055-.88*r*math.cos(a)-.008,z),(.052,.004,.030),('ticket','ticket2')[k%2],B,.001,(-.15,random.uniform(-.7,.7),a),.5)
tcx=[(.10,-.128,-.60),(.05,-.150,-.70),(-.01,-.150,-.735),(-.07,-.130,-.70)]; [rod(p,q,.005,.005,'gold',B,6) for p,q in zip(tcx,tcx[1:])]; lathe([(.030,0),(.032,.008),(.026,.014)],(.10,-.128,-.62),'gold',B,18,Matrix.Rotation(math.pi/2,4,'X'))
SH,EL,WR=(.262,.05,-.385),(.62,.06,-.385),(.98,.03,-.38); HI,KN,AN=(.095,.05,-1.20),(.100,.02,-1.66),(.105,.06,-2.10)
FING=[[(1.085,-.040,-.378),(1.175,-.050,-.368),(1.250,-.054,-.405)],[(1.090,.005,-.376),(1.182,.006,-.364),(1.258,.007,-.404)],[(1.082,.050,-.378),(1.170,.060,-.368),(1.240,.066,-.405)]]; TH=[(1.02,-.045,-.385),(1.07,-.105,-.392),(1.13,-.145,-.410)]; sg=lambda p,s:(p[0]*s,*p[1:])
for s,S in((1,'L'),(-1,'R')):
    g=lambda p:sg(p,s); ball(g(SH),.086,'coat','upper'+S); turned(g((.27,.052,-.385)),g((.60,.06,-.385)),[(.06,0),(.085,.08),(.074,.45),(.062,.9),(.058,1)],'coat','upper'+S); ball(g(EL),.060,'coat','fore'+S); turned(g((.62,.060,-.385)),g((.955,.032,-.38)),[(.056,0),(.060,.2),(.055,.6),(.068,.72),(.072,1)],'coat','fore'+S)
    [turned(g((x,.041,-.381)),g((x+.016,.040,-.381)),[(.066,0),(.074,.3),(.074,.7),(.066,1)],'gold','fore'+S) for x in(.865,.905)]
    box(g((1.035,.008,-.380)),(.120,.110,.046),'white','hand'+S,.016)
    for i,F in enumerate(FING+[TH]): F=[g(p) for p in F]; rod(F[0],F[1],.018,.015,'white',f'f{i}a{S}',10); ball(F[1],.0165,'white',f'f{i}a{S}'); rod(F[1],F[2],.015,.009,'white',f'f{i}b{S}',10)
    turned(g((.095,.048,-1.22)),g((.100,.024,-1.66)),[(.085,0),(.084,.3),(.070,.95),(.05,1)],'coat2','thigh'+S); turned(g((.100,.022,-1.64)),g((.105,.058,-2.10)),[(.066,0),(.070,.2),(.066,.6),(.074,.96),(.06,1)],'coat2','shin'+S)
    box(g((.105,-.030,-2.165)),(.115,.300,.070),'black','foot'+S,.030); box(g((.105,-.025,-2.208)),(.125,.315,.018),'ink','foot'+S,.005)
# the big punch in his right hand
hx,hz=-1.105,-.430
for q in(1,-1): rod((hx+q*.020,.16,hz+.0),(hx+q*.055,-.10,hz),.013,.015,'steel','handR',10); rod((hx+q*.055,-.10,hz),(hx-q*.018,-.28,hz),.015,.017,'steel','handR',10)
lathe([(.030,-.020),(.034,-.016),(.034,.016),(.030,.020)],(hx+.012,-.225,hz),'gold','handR',14); box((hx-.036,-.375,hz),(.046,.210,.060),'steel','handR',.010); box((hx+.036,-.375,hz),(.046,.210,.060),'steel2','handR',.010); turned((hx-.030,-.445,hz),(hx+.052,-.445,hz),[(.020,0),(.020,.85),(.012,1)],'steel','handR',14,.2); box((hx+.062,-.440,hz),(.012,.070,.050),'blood','handR',.003,None,0)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; low=parts[0]; bpy.context.view_layer.objects.active=low; bpy.ops.object.join(); low.name='conductor'; me=low.data; print('tris',sum(len(p.vertices)-2 for p in me.polygons),flush=True)
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
# old cloth and brass: dusty on the edges, dirty in the folds
m=bpy.data.materials.new('conductor'); m.use_nodes=True; me.materials.clear(); me.materials.append(m); nt=m.node_tree; N=nt.nodes; L=nt.links; BS=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='paint'; tc=N.new('ShaderNodeTexCoord')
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
    bpy.ops.object.bake(type='EMIT' if nm=='paint' else 'NORMAL',margin=6); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/conductor_{nm}.jpg'; im.save()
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
low.select_set(True); bpy.ops.export_scene.gltf(filepath=f'{OUT}/conductor.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
