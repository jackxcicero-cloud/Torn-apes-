"""Things for Escape and Lights Out: the exit and its door, fuses, lamps, a torch, batteries, and the puddle the Drowned turns into. Colours on the corners. usage: python escape.py OUT.glb"""
import bpy,math,random,sys,numpy as np
from mathutils import Vector as V, Matrix as M, noise
OUT=sys.argv[1]; random.seed(3); bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; keep=[]
lin=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
def act(*o): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in o]; C.view_layer.objects.active=o[0]
def mat(n,r,m,e=None):
    q=bpy.data.materials.new(n); q.use_nodes=True; b=next(k for k in q.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; a=q.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; q.node_tree.links.new(a.outputs[0],b.inputs['Base Color']); return q
MT=dict(b=mat('ebits',.55,0),m=mat('emetal',.32,.85),g=mat('eglow',.4,0),w=mat('ewet',.06,0))
def paint(o,h,m='b',dirt=.16):
    me=o.data; n=len(me.vertices); p=np.empty(n*3,np.float32); me.vertices.foreach_get('co',p); p=p.reshape(-1,3); k=1-dirt*np.array([max(0,noise.noise(V(q)*5)+.35*noise.noise(V(q)*21)) for q in p])*1.6; c=lin(h)[None]*np.clip(k,.3,1)[:,None]; a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.column_stack([c,np.ones(n)]).astype(np.float32).ravel()); me.materials.clear(); me.materials.append(MT[m]); return o
def box(s,at,h,m='b',bev=.012,rot=None): bpy.ops.mesh.primitive_cube_add(size=1); o=C.object; o.data.transform(M.Translation(V(at))@(rot or M())@M.Diagonal((*s,1))); b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(s)*.3); b.segments=2; act(o); bpy.ops.object.modifier_apply(modifier='b'); return paint(o,h,m)
def lathe(pr,h,m='b',n=20,at=(0,0,0),rot=None): v=[(r*math.cos(k*math.tau/n),r*math.sin(k*math.tau/n),z) for r,z in pr for k in range(n)]; f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)]; me=bpy.data.meshes.new('l'); me.from_pydata(v,[],f); o=bpy.data.objects.new('l',me); C.collection.objects.link(o); me.transform(M.Translation(V(at))@(rot or M())); return paint(o,h,m)
def words(t,size,at,h,m='g'): bpy.ops.object.text_add(); o=C.object; o.data.body=t; o.data.align_x='CENTER'; o.data.align_y='CENTER'; o.data.size=size; o.data.extrude=.008; o.data.offset=.008; act(o); bpy.ops.object.convert(target='MESH'); o=C.object; o.data.transform(M.Translation(V(at))@M.Rotation(math.pi/2,4,'X')); return paint(o,h,m,0)
def shut(name,L):
    act(*L); (len(L)>1) and bpy.ops.object.join(); o=C.object; o.name=o.data.name=name
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    act(o); bpy.ops.object.shade_smooth_by_angle(angle=.6); [o.modifiers.clear()] if o.modifiers else 0; keep.append(o); print(name,sum(len(p.vertices)-2 for p in o.data.polygons),flush=True)
FY=M.Rotation(math.pi/2,4,'X')          # a turned thing that points at you
# the exit. Its back is at y=0, you come from -y. 1.3 wide, 2.2 high
L=[box((.17,.26,2.36),(s*.735,-.11,1.18),'5b6166','m') for s in(-1,1)]+[box((1.64,.26,.17),(0,-.11,2.30),'5b6166','m'),box((1.64,.30,.03),(0,-.12,.015),'2b2d30','m')]
for s in(-1,1):
    for k in range(9): L.append(box((.10,.012,.14),(s*.735,-.243,.16+k*.25),'d8a51c' if k%2 else '191817','b',.004,M.Rotation(s*.5,4,'Y')))
    for k in range(4): L.append(lathe([(0,0),(.022,0),(.022,.012),(.012,.022),(0,.024)],'8f9498','m',8,(s*.66,-.24,.28+k*.6),FY))
L+=[box((.86,.14,.30),(0,-.20,2.56),'1c2420','b',.02),words('EXIT',.27,(0,-.275,2.56),'6dff9a')]
L+=[box((1.28,.03,2.2),(0,-.01,1.10),'020202','b',.001)]
# fuse box on its right
L+=[box((.52,.14,.66),(1.16,-.07,1.28),'3f5a52','m',.02),box((.44,.02,.50),(1.16,-.145,1.24),'15191a','b',.006),box((.54,.18,.03),(1.16,-.09,1.625),'2c3f39','m')]
for k in range(5): z=1.44-k*.10; L+=[box((.028,.05,.05),(1.16+s*.145-.03,-.165,z),'b98a3c','m',.006) for s in(-1,1)]
L+=[lathe([(.0,0),(.014,0),(.014,.5),(0,.5)],'2a2d2e','m',8,(1.02+k*.07,-.05,1.60)) for k in range(4)]+[lathe([(0,0),(.012,0),(.012,.24),(0,.24)],'a02a1e','b',8,(.84,-.06,1.1+k*.14),M.Rotation(math.pi/2,4,'Y')) for k in range(2)]
shut('exitframe',L)
L=[box((1.28,.07,2.2),(0,0,1.10),'7a3b2c','m',.01)]+[box((1.10,.05,.10),(0,-.05,.25+k*.42),'8a4a38','m',.02) for k in range(5)]+[box((.10,.05,1.9),(s*.50,-.05,1.1),'6a3325','m',.02) for s in(-1,1)]
L+=[lathe([(.17,-.015),(.20,0),(.17,.015),(.14,0),(.17,-.015)],'b9bcc0','m',28,(0,-.17,1.16),FY),lathe([(0,0),(.05,0),(.05,.10),(0,.11)],'8f9498','m',14,(0,-.06,1.16),FY)]+[box((.36,.02,.03),(0,-.17,1.16),'b9bcc0','m',.006,M.Rotation(k*math.pi/3,4,'Y')) for k in range(3)]
shut('exitdoor',L)
# a big old glass fuse
L=[lathe([(0,z),(.050,z),(.054,z+.006),(.054,z+.050),(.046,z+.056),(0,z+.056)],'d2a24a','m',20) for z in(-.14,.084)]+[lathe([(.043,-.086),(.046,0),(.043,.086)],'9fe8ff','g',20),lathe([(0,-.17),(.02,-.17),(.02,-.13)],'d2a24a','m',10),lathe([(.02,.13),(.02,.17),(0,.17)],'d2a24a','m',10)]
L+=[box((.010,.10,.03),(0,0,-.112),'2a1a10','b',.002)]
shut('fuse',L)
shut('bulb',[lathe([(0,0),(.028,0),(.028,.012),(0,.012)],'8f9498','m',14,(0,0,0),FY),lathe([(.020,.012),(.021,.022),(.014,.034),(0,.038)],'ffffff','g',14,(0,0,0),FY)])
# a battery as fat as a fist
L=[lathe([(0,-.11),(.060,-.11),(.064,-.105),(.064,.055)],'20242a','b',22),lathe([(.0645,.055),(.0645,.098),(.058,.105),(0,.105)],'e0a92a','m',22),lathe([(.022,.105),(.022,.125),(0,.127)],'c9ccd0','m',12),words('+',.10,(0,-.066,.0),'ffe07a')]
shut('battery',L)
# a torch: the beam leaves along -y
L=[lathe([(0,-.15),(.026,-.15),(.030,-.145),(.030,.05),(.034,.07),(.050,.11),(.052,.155),(.046,.157)],'b3261c','b',22,(0,0,0),FY),lathe([(.046,.157),(.044,.150),(.02,.120),(0,.118)],'d8dde2','m',22,(0,0,0),FY),lathe([(.0455,.151),(0,.152)],'fff2c8','g',22,(0,0,0),FY),lathe([(.053,.140),(.055,.148),(.053,.156)],'8f9498','m',22,(0,0,0),FY),box((.018,.045,.012),(0,-.02,.034),'191817','b',.004)]+[lathe([(.0305,-.13+k*.022),(.0325,-.124+k*.022),(.0305,-.118+k*.022)],'7d1710','b',22,(0,0,0),FY) for k in range(5)]
shut('torch',L)
# black water with two eyes in it
n=40; v=[(0,0,.05)]; f=[]
for j,(r,z) in enumerate(((.30,.052),(.58,.046),(.80,.034),(.93,.018),(1.0,-.01))):
    for k in range(n): a=k*math.tau/n; w=1+.13*math.sin(a*3+1)+.07*math.sin(a*7)+.05*math.sin(a*11+2); v.append((r*w*math.cos(a)*.95,r*w*math.sin(a)*.95,z+.006*math.sin(a*5+j*2)))
f+=[(0,1+k,1+(k+1)%n) for k in range(n)]+[(1+j*n+k,1+(j+1)*n+k,1+(j+1)*n+(k+1)%n,1+j*n+(k+1)%n) for j in range(4) for k in range(n)]
me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); o=bpy.data.objects.new('p',me); C.collection.objects.link(o); L=[paint(o,'0a1311','w',0)]
for s in(-1,1): L+=[lathe([(0,-.04),(.05,-.02),(.062,.02),(.05,.052),(.025,.068),(0,.072)],'e6fbff','g',16,(s*.13,-.62,.03)),lathe([(0,0),(.013,0),(.010,.006),(0,.008)],'020304','b',10,(s*.13,-.672,.072),M.Rotation(.9,4,'X'))]
L+=[lathe([(0,0),(r,.0),(r*.8,r*.6),(0,r*.8)],'16241f','w',12,(x,y,.04)) for x,y,r in((.3,.2,.07),(-.4,.1,.05),(.1,.45,.04),(-.2,-.25,.035),(.55,-.2,.045))]
for a_,c in((2.,'2c4a1e'),(3.6,'51631f'),(5.4,'2c4a1e')): L.append(box((.30,.035,.012),(.62*math.cos(a_),.62*math.sin(a_),.05),c,'b',.005,M.Rotation(a_+.9,4,'Z')))
shut('puddle',L)
act(*keep); bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_vertex_color='ACTIVE')
