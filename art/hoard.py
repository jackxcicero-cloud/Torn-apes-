"""The things the Taxidermist collects and the Butler's silver, few triangles, colours on the corners. usage: python hoard.py OUT.glb"""
import bpy,json,math,random,sys,numpy as np
from mathutils import Vector as V, Matrix as M
OUT=sys.argv[1]; random.seed(11); bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; bpy.ops.import_scene.gltf(filepath='assets/animals.glb'); P={o.name:o for o in C.scene.objects if o.type=='MESH'}; J=json.load(open('assets/animals.json')); keep=[]
g=lambda p:V((p[0],-p[2],p[1])); lin=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
def act(*o): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in o]; C.view_layer.objects.active=o[0]
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def vcol(o,fn):          # fn(points, normals, old colours) -> rgb
    n=len(o.data.vertices); p=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',p); q=np.empty(n*3,np.float32); o.data.vertices.foreach_get('normal',q); p=p.reshape(-1,3); q=q.reshape(-1,3); old=None
    if o.data.color_attributes:
        a=o.data.color_attributes[0]; m=len(a.data); c=np.empty(m*4,np.float32); a.data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3]
        if a.domain=='CORNER': l=np.empty(m,np.int32); o.data.loops.foreach_get('vertex_index',l); s=np.zeros((n,3)); k=np.zeros(n); np.add.at(s,l,c); np.add.at(k,l,1); c=s/np.maximum(k,1)[:,None]
        old=c
    c=np.clip(fn(p,q,old),0,1)
    while o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes[0])
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.column_stack([c,np.ones(n)]).astype(np.float32).ravel()); o.data.color_attributes.active_color=a
def part(n,m): o=P[n].copy(); o.data=P[n].data.copy(); C.collection.objects.link(o); o.parent=None; o.matrix_world=M(); o.data.transform(m); return o
def paint(o,h,r=.06): c=lin(h); vcol(o,lambda p,q,old:c*(1+r*np.sin(p[:,:1]*31+p[:,2:]*17))*(.72+.28*np.clip(q[:,2:]*.5+.5,0,1))); return o
def box(s,at,h): bpy.ops.mesh.primitive_cube_add(size=1); o=C.object; o.data.transform(M.Translation(V(at))@M.Diagonal((*s,1))); b=o.modifiers.new('b','BEVEL'); b.width=min(s)*.18; b.segments=1; act(o); bpy.ops.object.modifier_apply(modifier='b'); return paint(o,h)
def lathe(pr,h,n=20,at=(0,0,0)): v=[(r*math.cos(k*math.tau/n),r*math.sin(k*math.tau/n),z) for r,z in pr for k in range(n)]; f=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)]; me=bpy.data.meshes.new('l'); me.from_pydata(v,[],f); o=bpy.data.objects.new('l',me); C.collection.objects.link(o); me.transform(M.Translation(V(at))); return paint(o,h,.03)
def shut(name,L,most,mat):
    act(*L); (len(L)>1) and bpy.ops.object.join(); o=C.object; o.name=o.data.name=name
    if tris(o)>most: d=o.modifiers.new('d','DECIMATE'); d.ratio=most/tris(o); bpy.ops.object.modifier_apply(modifier='d')
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.materials.clear(); o.data.materials.append(mat); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); keep.append(o); print(name,tris(o),flush=True)
def mat(n,r,m): q=bpy.data.materials.new(n); q.use_nodes=True; b=next(k for k in q.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; a=q.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; q.node_tree.links.new(a.outputs[0],b.inputs['Base Color']); return q
fur,silver,china=mat('hoard',.85,0),mat('silver',.22,.9),mat('china',.25,0)
def old(o,dust=.35):          # faded, dusty on top, dark underneath
    vcol(o,lambda p,q,c:(lambda d,l:(d*(1-l)+lin('a79a86')*l)*(.45+.55*np.clip(q[:,2:]*.6+.6,0,1)))((c if c is not None else np.full((len(p),3),.3))*.75+.02,dust*np.clip(q[:,2:],0,1))); return o
def eyes(k,m):
    L=[]
    return L
def beast(k,W,stand=True,head=0):
    j=J[k]; L0=P[k+'_body'].matrix_world.to_3x3().to_4x4(); L=[part(k+'_body',W@L0)]; h=W@M.Translation(g(j['neck']))@M.Rotation(head,4,'Z'); L.append(part(k+'_head',h@L0))
    if k+'_jaw' in P: L.append(part(k+'_jaw',h@M.Translation(g(j['jaw']))@M.Rotation(.5,4,'X')@L0))
    for l in j['legs']:
        if k+'_'+l[3] in P: L.append(part(k+'_'+l[3],W@M.Translation(g(l))@M.Rotation(random.uniform(-.12,.12),4,'X')@L0))
    [old(o) for o in L]; return L
for i,(k,z) in enumerate((('bear',.85),('wolf',.9),('tiger',.8),('ostrich',.62),('panther',.8))): shut(f'stuffed{i}',beast(k,M.Translation((0,0,.07))@M.Scale(z,4),True,(.5,-.4,.3,.2,-.6)[i])+[box((.62*z,1.75*z,.07),(0,0,.035),'3a2212')],1500,fur)
for i,k in enumerate(('wolf','bear','lion','tiger','croc')):          # heads on shields; the wall is at y=0, they look towards -Y
    z=.62 if k=='croc' else .72; L0=P[k+'_head'].matrix_world.to_3x3().to_4x4(); W=M.Translation((0,-.07,0))@M.Scale(z,4); L=[part(k+'_head',W@L0),part(k+'_jaw',W@M.Translation(g(J[k]['jaw']))@M.Rotation(.5,4,'X')@L0)]; [old(o,.25) for o in L]
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.25,depth=.05,location=(0,-.025,-.02),rotation=(math.pi/2,0,0)); s=C.object; bpy.ops.object.transform_apply(); s.data.transform(M.Diagonal((.85,1,1.2,1))); shut(f'trophy{i}',L+[paint(s,'3a2212')],1100,fur)
for q in range(2):          # a heap of them, thrown on top of each other
    L=[]; ks=['wolf','cheetah','panther','tiger','bear','lion','frog','turtle','croc','grizzly']
    for i in range(30):
        a=random.uniform(0,math.tau); r=1.35*math.sqrt(random.random()); hh=1.35*(1-(r/1.6)**2); z=random.uniform(.42,.66); e=M.Rotation(random.uniform(0,6.3),4,'Z')@M.Rotation(random.uniform(-1,1),4,'X')@M.Rotation(random.choice((0,1.5,-1.5,2.8))+random.uniform(-.3,.3),4,'Y'); b=beast(ks[(i+q*3)%10],M.Translation(V((math.sin(a)*r,math.cos(a)*r,max(.15,hh*random.uniform(.55,1.)))))@e@M.Scale(z,4)@M.Translation((0,0,-.55)),False,random.uniform(-.5,.5)); act(*b); bpy.ops.object.join(); o=C.object; d=o.modifiers.new('d','DECIMATE'); d.ratio=300/tris(o); bpy.ops.object.modifier_apply(modifier='d'); o.data.transform(M()); 
        for v in o.data.vertices: v.co.z=max(v.co.z,.0)
        L.append(o)
    for o in L: vcol(o,lambda p,n,c:c*np.clip(.35+.65*(np.linalg.norm(p*np.array([.62,.62,.75]),axis=1)),.3,1.05)[:,None])
    shut(f'pile{q}',L,6000,fur)
wood='4a2a14'
L=[box((2.4,1.0,.07),(0,0,.80),wood)]+[box((.09,.09,.78),(x*1.05,y*.36,.39),wood) for x in(-1,1) for y in(-1,1)]+[box((2.44,.46,.02),(0,0,.842),'7a0f12'),box((.5,.02,.30),(1.21,0,.70),'7a0f12')]
for x,y,r in((-1.55,0,1.57),(1.62,0,-1.57),(-.5,.86,0),(.6,.84,0),(.1,-.88,3.14)): R=M.Translation((x,y,0))@M.Rotation(r,4,'Z'); c=[box((.44,.44,.05),(0,0,.45),wood),box((.44,.05,.62),(0,.20,.80),wood)]+[box((.05,.05,.44),(i*.18,j*.18,.22),wood) for i in(-1,1) for j in(-1,1)]; [o.data.transform(R) for o in c]; L+=c
shut('table',L,1600,fur)
shut('platter',[lathe([(0.001,.012),(.27,.012),(.30,.022),(.36,.040),(.365,.046),(.30,.030),(.27,.004),(0.001,.0)],'c9cdd2',28)],900,silver)
shut('dome',[lathe([(.335,0),(.345,.01),(.335,.03),(.325,.12),(.28,.22),(.19,.30),(.08,.335),(.02,.345),(.018,.37),(.035,.385),(.04,.405),(.025,.425),(0.001,.43)],'c9cdd2',28)],900,silver)
shut('bell',[lathe([(.060,-.075),(.064,-.070),(.050,-.045),(.040,-.015),(.030,.008),(.010,.016),(.010,.03),(.013,.05),(.010,.08),(.016,.095),(.012,.112),(0.001,.115)],'d8b04a',18),lathe([(0.001,-.085),(.012,-.078),(.012,-.068),(.004,-.06),(.004,.0)],'3a3028',8)],700,silver)
shut('plate',[lathe([(0.001,.006),(.065,.006),(.085,.016),(.125,.026),(.127,.030),(.085,.021),(.06,.0),(0.001,.0)],'e8e4da',20)],500,china)
cup=lathe([(0.001,.004),(.022,.004),(.034,.02),(.040,.05),(.043,.075),(.040,.074),(.036,.05),(.030,.022),(0.001,.012)],'e8e4da',16); h=[(.040+.026*math.sin(t),0,.042+.024*math.cos(t)) for t in np.linspace(0,math.pi,8)]; cv=bpy.data.curves.new('h','CURVE'); cv.dimensions='3D'; cv.bevel_depth=.0045; cv.bevel_resolution=1; s=cv.splines.new('POLY'); s.points.add(7); [setattr(s.points[i],'co',(*p,1)) for i,p in enumerate(h)]; o=bpy.data.objects.new('h',cv); C.collection.objects.link(o); act(o); bpy.ops.object.convert(target='MESH'); shut('cup',[cup,paint(C.object,'e8e4da')],500,china)
bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=9,radius=.036); shut('glass',[paint(C.object,'1a0e06',0)],300,china); bpy.data.objects['glass'].data.materials[0]=mat('glass',.05,0)
shut('stand',[lathe([(0.001,.06),(.27,.06),(.29,.05),(.31,.02),(.31,0),(0.001,0)],'3a2212',24)],300,fur)
act(*keep); bpy.ops.export_scene.gltf(filepath=OUT,export_format='GLB',use_selection=True,export_yup=True)
