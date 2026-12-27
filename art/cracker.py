"""The Nutcracker of the toy factory: turned wood and old lacquer, a jaw as wide as his head, a mallet, and a key in his back.
usage: python cracker.py OUTDIR. Eyes sit at z=0, facing -Y, arms out. Same bones as the candy man."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector as V, Matrix
OUT=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; parts=[]; hexc=lambda s:tuple((int(s[i:i+2],16)/255)**2.2 for i in(0,2,4))
C=dict(red='a3170f',gold='c99a2e',black='17130f',white='d9ccaa',skin='d8a06a',wood='7a4a24',hair='cfc6b2',iris='1b0d08',cheek='b8402c',blood='4a0505',tooth='d6c48e',blue='1f3a63')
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
# head: a turned drum, painted once, a long time ago
lathe([(.10,-.205),(.158,-.19),(.165,-.05),(.170,.06),(.162,.135),(.12,.15)],(0,.03,0),'skin','head',34); box((0,-.145,-.030),(.040,.070,.075),'skin','head',.016); ball((0,-.182,-.050),.027,'cheek','head')
for s in(1,-1):
    ball((s*.066,-.118,.030),.036,'white','head',(1,.6,1.12),0); ball((s*.060,-.139,.026),.0105,'iris','head',(1,.45,1),0); box((s*.070,-.146,.085),(.080,.020,.020),'black','head',.006,(0,-s*.42,0)); box((s*.066,-.128,.066),(.082,.048,.022),'skin','head',.008,(0,-s*.22,0)); ball((s*.115,-.090,-.040),.028,'cheek','head',(1,.55,1)); lathe([(.05,-.02),(.052,.0),(.03,.02)],(s*.170,.03,-.01),'skin','head',16,Matrix.Rotation(math.pi/2,4,'Y'))
    for k in range(5): t=k/4; turned((s*(.012+.09*t),-.150+.03*t,-.082+.012*math.sin(t*3)),(s*(.045+.10*t),-.155+.045*t,-.100+.055*t*t),[(.017*(1-.4*t),0),(.012*(1-.4*t),.6),(.003,1)],'hair','head',10)
# the mouth: a slot right across the face, and the block that works in it
box((0,-.085,-.128),(.215,.150,.012),'black','head',.003,None,0); box((0,-.060,-.158),(.200,.085,.056),'black','head',.002,None,0)
for k in range(10): x=-.0855+.019*k; rod((x,-.152+.9*x*x*2,-.122),(x,-.152+.9*x*x*2,-.147-.006*(k%3)),.0080,.0055,'tooth','head',8,.3); rod((x,-.150+.9*x*x*2,-.186),(x,-.152+.9*x*x*2,-.158+.004*(k%2)),.0080,.0055,'tooth','jaw',8,.3)
box((0,-.070,-.222),(.205,.170,.080),'skin','jaw',.018); box((0,-.156,-.200),(.170,.008,.022),'blood','jaw',.003,None,0); [turned((x,-.158,-.206),(x+.004,-.160,-.206-l),[(.007,0),(.006,.6),(.008,.9),(.002,1)],'blood','jaw',8,0) for x,l in((-.062,.05),(-.03,.028),(.018,.07),(.056,.036))]
for k in range(13): x=-.090+.015*k; turned((x,-.115-.02*math.cos(x*14),-.300),(x*1.05+.004*math.sin(k*5),-.160-.04*math.cos(x*14),-.44-.09*math.cos(x*15)),[(.013,0),(.017,.3),(.011,.75),(.002,1)],'hair','spine',9)
for k in range(11): a=.55+k*(math.tau-1.1)/10-math.pi/2+math.pi*0; x,y=.160*math.cos(a),.03+.160*math.sin(a); (y>-.02) and turned((x,y,.06),(x*1.15,.03+(y-.03)*1.18,-.27-.03*(k%2)),[(.030,0),(.034,.35),(.022,.8),(.005,1)],'hair','head',10)
# hat
lathe([(.172,.125),(.178,.135),(.172,.19),(.185,.44),(.150,.50),(.06,.515)],(0,.03,0),'black','head',32); lathe([(.180,.130),(.187,.135),(.187,.170),(.180,.175)],(0,.03,0),'gold','head',32); box((0,-.175,.125),(.23,.11,.016),'black','head',.006,(.22,0,0)); lathe([(.052,0),(.045,.016),(.018,.024)],(0,-.145,.290),'gold','head',8,Matrix.Rotation(math.pi/2,4,'X')); ball((0,.02,.53),.035,'red','head')
# body
B='spine'; lathe([(.07,-.20),(.07,-.30)],(0,.04,0),'wood',B,20); lathe([(.10,-.285),(.215,-.315),(.250,-.40),(.235,-.62),(.175,-.86),(.180,-.90)],(0,.05,0),'red',B,36,None,.80); lathe([(.186,-.86),(.196,-.875),(.196,-.925),(.186,-.94)],(0,.05,0),'black',B,34,None,.82); box((0,-.108,-.90),(.085,.030,.070),'gold',B,.008)
lathe([(.180,-.93),(.250,-.99),(.275,-1.12),(.262,-1.135)],(0,.05,0),'red',B,34,None,.82); lathe([(.262,-1.115),(.283,-1.125),(.280,-1.15),(.262,-1.155)],(0,.05,0),'gold',B,34,None,.82); lathe([(.13,-1.05),(.17,-1.16),(.14,-1.21)],(0,.05,0),'wood',B,24)
lathe([(.13,-.275),(.150,-.285),(.145,-.325),(.12,-.33)],(0,.04,0),'gold',B,28)
for k in range(5): z=-.42-.095*k; y=-.150+.045*max(0,k-2); [ball((s*.070*(1-.05*k),y+.012,z),.017,'gold',B,(1,.6,1)) for s in(1,-1)]; box((0,y+.006,z),(.120,.012,.016),'gold',B,.004)
# the key in his back
rod((0,.24,-.55),(0,.36,-.55),.022,.022,'gold',B,14); [lathe([(.040,-.012),(.075,-.012),(.075,.012),(.040,.012)],(s*.075,.40,-.55),'gold',B,20,Matrix.Rotation(math.pi/2,4,'X')) for s in(1,-1)]; box((0,.385,-.55),(.06,.045,.05),'gold',B,.008)
SH,EL,WR=(.275,.05,-.385),(.62,.06,-.385),(.98,.03,-.38); HI,KN,AN=(.095,.05,-1.20),(.100,.02,-1.66),(.105,.06,-2.10)
FING=[[(1.085,-.040,-.378),(1.165,-.050,-.368),(1.225,-.054,-.405)],[(1.090,.005,-.376),(1.172,.006,-.364),(1.232,.007,-.404)],[(1.082,.050,-.378),(1.160,.060,-.368),(1.218,.066,-.405)]]; TH=[(1.02,-.045,-.385),(1.07,-.105,-.392),(1.12,-.140,-.410)]; sg=lambda p,s:(p[0]*s,*p[1:])
for s,S in((1,'L'),(-1,'R')):
    g=lambda p:sg(p,s); ball(g(SH),.085,'wood','upper'+S); turned(g((.30,.052,-.385)),g((.59,.06,-.385)),[(.05,0),(.082,.06),(.088,.4),(.070,.92),(.045,1)],'red','upper'+S); lathe([(.07,0),(.135,.012),(.140,.04),(.06,.075)],(s*.262,.05,-.325),'gold',B,22); [rod((s*.262+.125*math.cos(k*.52),.05+.125*math.sin(k*.52),-.315),(s*.262+.130*math.cos(k*.52),.05+.130*math.sin(k*.52),-.375),.010,.007,'gold',B,6) for k in range(12)]
    ball(g(EL),.056,'wood','fore'+S); turned(g((.65,.058,-.385)),g((.96,.032,-.38)),[(.045,0),(.066,.08),(.060,.55),(.055,.72),(.080,.75),(.080,.93),(.045,1)],'red','fore'+S); turned(g((.875,.040,-.381)),g((.935,.034,-.380)),[(.082,0),(.085,.2),(.085,.8),(.082,1)],'gold','fore'+S)
    box(g((1.035,.008,-.380)),(.115,.125,.058),'white','hand'+S,.018)
    for i,F in enumerate(FING+[TH]): F=[g(p) for p in F]; rod(F[0],F[1],.022,.020,'white',f'f{i}a{S}',10); ball(F[1],.021,'white',f'f{i}a{S}'); rod(F[1],F[2],.020,.014,'white',f'f{i}b{S}',10)
    ball(g(HI),.078,'wood','thigh'+S); turned(g((.095,.048,-1.24)),g((.100,.024,-1.62)),[(.05,0),(.088,.06),(.092,.35),(.066,.95),(.04,1)],'white','thigh'+S); ball(g(KN),.060,'wood','shin'+S); turned(g((.100,.022,-1.69)),g((.105,.058,-2.09)),[(.04,0),(.078,.05),(.086,.10),(.074,.4),(.068,.8),(.075,1)],'black','shin'+S); turned(g((.100,.024,-1.70)),g((.1005,.027,-1.735)),[(.080,0),(.092,.1),(.092,.9),(.080,1)],'gold','shin'+S)
    box(g((.105,-.020,-2.160)),(.125,.280,.075),'black','foot'+S,.028); box(g((.105,-.015,-2.205)),(.135,.300,.022),'wood','foot'+S,.006)
# mallet
hx,hz=-1.105,-.430; rod((hx,.14,hz),(hx,-.46,hz),.016,.019,'wood','handR',14); turned((hx-.13,-.46,hz),(hx+.13,-.46,hz),[(.070,0),(.080,.06),(.072,.2),(.072,.8),(.080,.94),(.070,1)],'wood','handR',22); turned((hx-.134,-.46,hz),(hx-.128,-.46,hz),[(.05,0),(.066,.5),(.05,1)],'blood','handR',16,0); [turned((hx+q,-.46,hz),(hx+q+.025,-.46,hz),[(.076,0),(.078,.5),(.076,1)],'gold','handR',22) for q in(-.09,.065)]
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; low=parts[0]; bpy.context.view_layer.objects.active=low; bpy.ops.object.join(); low.name='cracker'; me=low.data; print('tris',sum(len(p.vertices)-2 for p in me.polygons),flush=True)
while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
me.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
# old lacquer: chipped down to the wood, dirty in the corners
m=bpy.data.materials.new('cracker'); m.use_nodes=True; me.materials.clear(); me.materials.append(m); nt=m.node_tree; N=nt.nodes; L=nt.links; BS=next(n for n in N if n.type=='BSDF_PRINCIPLED'); O=next(n for n in N if n.type=='OUTPUT_MATERIAL'); at=N.new('ShaderNodeAttribute'); at.attribute_name='paint'; tc=N.new('ShaderNodeTexCoord')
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
chip=mt('MULTIPLY',step(mt('ADD',noise(13,(1,1,1)),mt('MULTIPLY',edge,.16)),.585,.60),at.outputs['Alpha']); grain=noise(40,(1,1,.10)); woodc=mix(hexc('8a5a2e'),hexc('3b2210'),grain); col=mix(at.outputs['Color'],woodc,chip); ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.10; ao.samples=12
col=mix(col,hexc('1a100a'),mt('MULTIPLY',step(noise(5,(1,1,.5)),.50,.75),mt('MULTIPLY',at.outputs['Alpha'],.55))); col=mix(col,hexc('0c0705'),mt('SUBTRACT',1.,mt('POWER',ao.outputs['AO'],1.2))); em=N.new('ShaderNodeEmission'); L.new(col,em.inputs[0])
crack=step(mt('ABSOLUTE',mt('SUBTRACT',noise(9,(1,1,.35),3),.5),0.),.0,.012); hgt=mt('ADD',mt('MULTIPLY',chip,-.5),mt('ADD',mt('MULTIPLY',crack,.5),mt('MULTIPLY',grain,.15))); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.006; L.new(hgt,bp.inputs['Height']); L.new(bp.outputs[0],BS.inputs['Normal'])
sc.render.engine='CYCLES'; sc.cycles.samples=12
for nm,src,SZ in(('paint',em,2048),('normal',BS,1024)):
    im=bpy.data.images.new('c_'+nm,SZ,SZ); n=N.new('ShaderNodeTexImage'); n.image=im; N.active=n; L.new(src.outputs[0],O.inputs[0])
    if nm=='normal': im.colorspace_settings.name='Non-Color'
    bpy.ops.object.bake(type='EMIT' if nm=='paint' else 'NORMAL',margin=6); im.file_format='JPEG'; im.filepath_raw=f'{OUT}/cracker_{nm}.jpg'; im.save()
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
low.select_set(True); bpy.ops.export_scene.gltf(filepath=f'{OUT}/cracker.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
