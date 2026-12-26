"""The faceless body torn in two, for the moment somebody climbs out of it. usage: python halves.py faceless.glb OUTDIR"""
import bpy, sys, math, bmesh
from mathutils import Vector as V, Matrix as M, Quaternion
SRC,OUT=sys.argv[1:3]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC); sc=bpy.context.scene
ar=next(o for o in sc.objects if o.type=='ARMATURE'); ob=[o for o in sc.objects if o.type=='MESH' and o.parent==ar or o.type=='MESH' and o.find_armature()]; bpy.context.view_layer.update()
def turn(n,axis,a):
    b=ar.pose.bones[n]; m=b.matrix.copy(); p=m.to_translation(); b.matrix=M.Translation(p)@M.Rotation(a,4,axis)@M.Translation(-p)@m; bpy.context.view_layer.update()
for s,S in((1,'L'),(-1,'R')): turn('upper'+S,V((0,1,0)),s*1.12); turn('fore'+S,V((0,1,0)),s*.16)
turn('head',V((1,0,0)),-.35); turn('jaw',V((1,0,0)),.95)
dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); mats=[]
for o in ob:
    e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); base=len(mats); mats+=list(me.materials); [setattr(p,'material_index',p.material_index+base) for p in me.polygons]; bm.from_mesh(me)
bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5); fl=bpy.data.materials.new('flesh'); bo=bpy.data.materials.new('bone'); mats+=[fl,bo]; F=len(mats)-2
for s,n in((1,'halfL'),(-1,'halfR')):
    b=bm.copy(); r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,0),plane_no=(-s,0,0),clear_outer=True); ed=[g for g in r['geom_cut'] if isinstance(g,bmesh.types.BMEdge)]
    uv=b.loops.layers.uv.active
    for f in bmesh.ops.triangle_fill(b,edges=ed,use_beauty=True)['geom']:
        if isinstance(f,bmesh.types.BMFace):
            f.material_index=F
            for l in f.loops: l[uv].uv=(l.vert.co.y*2,l.vert.co.z*2)
    def lump(c,r,m,seed):
        q=bmesh.ops.create_icosphere(b,subdivisions=2,radius=1,matrix=M.Translation(c)@M.Diagonal((*r,1)),calc_uvs=True)
        fs={f for v in q['verts'] for f in v.link_faces}
        for f in fs: f.material_index=m; f.smooth=True
    for k in range(6): z=-.26-k*.055; [lump((s*.012,.07+.085*math.cos(a)-.03,z-.03*abs(math.sin(a))),(.013,.024,.010),F+1,k) for a in[i*.36 for i in range(9)]]      # ribs
    for k in range(13): lump((s*.004,.115,-.17-k*.043),(.018,.024,.016),F+1,k)
    for k in range(26): a=k*1.1; lump((s*(.012+.01*math.sin(k*3)),-.01+.075*math.sin(a),-.52-.006*k+.03*math.cos(a)),(.026,.032,.026),F,k)      # what used to be inside
    for k in range(14): lump((s*(.02+.012*math.sin(k)),-.04+.02*math.sin(k*1.3),-.66-k*.030),(.018,.018,.022),F,k)
    me=bpy.data.meshes.new(n); b.to_mesh(me); me.validate(); [me.materials.append(m) for m in mats]; o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); print(n,len(me.polygons))
for m in mats:
    if m.name.startswith(('ape','flesh')):
        for t in[t for t in m.node_tree.nodes if t.type=='TEX_IMAGE'] if m.use_nodes else []: m.node_tree.nodes.remove(t)
bpy.ops.object.select_all(action='DESELECT')
for n in('halfL','halfR'): bpy.data.objects[n].select_set(True)
bpy.ops.export_scene.gltf(filepath=OUT+'/halves.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
