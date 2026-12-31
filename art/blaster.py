"""The black gun from the drawing. Its slide, trigger and hammer are separate pieces, so they can move.
usage: python blaster.py assets/blaster.glb      three.js: the barrel points along -Z, up is +Y, the hand holds it at 0"""
import bpy, bmesh, sys, math, os
from mathutils import Vector as V, Matrix as M
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; MT={}
for n,c,r,m in(('steel',(.030,.030,.036),.32,.7),('rubber',(.018,.017,.021),.75,0),('edge',(.10,.10,.115),.28,.8),('brass',(.75,.46,.13),.25,.9),('hole',(.002,.002,.002),1,0)):
    q=MT[n]=bpy.data.materials.new('gun_'+n); q.use_nodes=True; b=next(x for x in q.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
P={}
def add(p,o,m): o.data.materials.clear(); o.data.materials.append(MT[m]); P.setdefault(p,[]).append(o); return o
def slab(p,pts,w,m,bev=.003):                           # a side view (forward, up) with a width
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((-w/2,-y,z)) for y,z in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f])['geom']; [setattr(v.co,'x',w/2) for v in e if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new(p); bm.to_mesh(me); o=bpy.data.objects.new(p,me); C.collection.objects.link(o); C.view_layer.objects.active=o; o.select_set(True); d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=2; d.limit_method='ANGLE'; bpy.ops.object.modifier_apply(modifier='b'); o.select_set(False); return add(p,o,m)
def tube(p,a,b,r,m,n=20): d=V(b)-V(a); bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length,location=(V(a)+V(b))/2,rotation=d.to_track_quat('Z','Y').to_euler()); o=C.object; bpy.ops.object.transform_apply(); o.select_set(False); return add(p,o,m)
R=lambda y0,y1,z0,z1:[(y0,z0),(y1,z0),(y1,z1),(y0,z1)]
slab('body',[(-.030,.035),(.155,.035),(.155,.058),(-.045,.058),(-.050,.046)],.034,'steel'); slab('body',[(-.028,.040),(.030,.040),(.012,-.085),(-.046,-.085)],.036,'rubber',.006)                       # frame, grip
for k in range(6): slab('body',[(-.030-.0030*k,.012-.015*k),(.021-.0022*k,.012-.015*k),(.020-.0022*k,.006-.015*k),(-.031-.0030*k,.006-.015*k)],.0395,'edge',.001)
slab('body',R(.028,.082,-.006,.000),.012,'steel',.002); slab('body',R(.076,.083,-.004,.038),.012,'steel',.002); slab('body',R(.095,.150,.022,.036),.022,'steel',.002); slab('body',[(.014,-.083),(.018,-.094),(-.052,-.094),(-.048,-.083)],.038,'steel',.002)
slab('slide',R(-.050,.170,.058,.100),.036,'steel',.004); [slab('slide',R(-.042+.009*k,-.038+.009*k,.064,.095),.0385,'edge',.0008) for k in range(5)]; slab('slide',R(.155,.162,.099,.108),.005,'edge',.001); [slab('slide',R(-.044,-.036,.099,.108),.022,'edge',.001)]; slab('slide',R(.060,.092,.080,.1015),.026,'hole',.001)
tube('slide',(0,-.168,.082),(0,-.178,.082),.0125,'edge'); tube('slide',(0,-.1775,.082),(0,-.1790,.082),.0085,'hole')
slab('trigger',[(.040,.038),(.050,.038),(.047,.022),(.052,.008),(.046,.006),(.040,.022)],.008,'edge',.0015); slab('hammer',[(-.050,.060),(-.040,.060),(-.052,.088),(-.064,.086),(-.060,.078)],.010,'edge',.0015)
tube('shell',(0,0,0),(0,-.020,0),.0055,'brass',10)
for n,L in P.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=L[0]; len(L)>1 and bpy.ops.object.join(); o=C.object; o.name=n
    if n in('trigger','hammer'): C.scene.cursor.location=(0,-.045,.036) if n=='trigger' else (0,.047,.060); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.shade_auto_smooth(angle=.6) if hasattr(bpy.ops.object,'shade_auto_smooth') else 0
for o in C.scene.objects: t=M.Rotation(math.pi,4,'Z'); o.data.transform(t); o.location=t@o.location      # forwards is -Z in the game
bpy.ops.export_scene.gltf(filepath=os.path.abspath(sys.argv[1]),export_format='GLB',export_yup=True,export_apply=True,export_texcoords=False); print('gun',sum(len(o.data.polygons) for o in C.scene.objects if o.type=='MESH'),os.path.getsize(sys.argv[1]))
