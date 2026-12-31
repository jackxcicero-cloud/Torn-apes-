"""Pieces that come off a grub: arms, head, ears, eyes and both halves, closed with modeled flesh. usage: python torn.py ape.glb gore.glb OUTDIR [toon|sock|hippo|pygmy|bolt|bones|gloop|tank]"""
import bpy, sys, math, bmesh, random
from mathutils import Vector as V, Matrix as M
SRC,GORE,OUT=sys.argv[1:4]; KIND=sys.argv[4] if len(sys.argv)>4 else ''; EARX={'toon':.172,'sock':.176,'bolt':.133,'gloop':.30,'marshal':.168}.get(KIND,.138)          # where the ears start
random.seed(3); bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GORE); gore={o.name:o for o in bpy.context.scene.objects if o.type=='MESH'}
bpy.ops.import_scene.gltf(filepath=SRC); sc=bpy.context.scene
ar=next(o for o in sc.objects if o.type=='ARMATURE'); ob=[o for o in sc.objects if o.type=='MESH' and o.find_armature()]; bpy.context.view_layer.update()
def turn(n,axis,a):
    b=ar.pose.bones[n]; m=b.matrix.copy(); p=m.to_translation(); b.matrix=M.Translation(p)@M.Rotation(a,4,axis)@M.Translation(-p)@m; bpy.context.view_layer.update()
def grab():                                         # the posed body as one mesh (Blender axes: x left, -y front, z up)
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); mats=[]
    for o in ob:
        e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e); me.transform(o.matrix_world); base=len(mats); mats+=list(me.materials)
        for p in me.polygons: p.material_index+=base
        bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=1e-5); return bm,mats
flesh=bpy.data.materials.new('flesh'); done=[]
def cut(b,co,no,mats,cap=True):                      # keeps the side the normal points at; the cut is a ragged, sunken cap
    r=bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=-V(no),clear_outer=True); ed=[g for g in r['geom_cut'] if isinstance(g,bmesh.types.BMEdge)]
    if not cap or not ed: return
    if flesh not in mats: mats.append(flesh)
    uv=b.loops.layers.uv.active; n=V(no).normalized(); u=n.orthogonal().normalized(); w=n.cross(u); rc=[v.co.copy() for v in {v for e in ed for v in e.verts}]; near=lambda c:any((c-q).length<1e-5 for q in rc)
    f=[g for g in bmesh.ops.triangle_fill(b,edges=ed,use_beauty=True)['geom'] if isinstance(g,bmesh.types.BMFace)]
    es=list({e for q in f for e in q.edges if not near(e.verts[0].co) or not near(e.verts[1].co) or (e.verts[0].co-e.verts[1].co).length>.02})
    if es: bmesh.ops.subdivide_edges(b,edges=es,cuts=2,use_grid_fill=True)
    fs={q for q in b.faces if q.is_valid and all(abs((v.co-V(co)).dot(n))<1e-4 for v in q.verts)}
    for q in fs:
        q.material_index=mats.index(flesh); q.smooth=True
        for l in q.loops: d=l.vert.co-V(co); l[uv].uv=(d.dot(u)*2.4,d.dot(w)*2.4)
    for v in {v for q in fs for v in q.verts}: v.co+=n*(-random.uniform(0,.014) if near(v.co) else random.uniform(.004,.02))
def out(name,b,mats,origin,extra=(),ratio=.5):
    b.transform(M.Translation(-V(origin))); me=bpy.data.meshes.new(name); b.to_mesh(me); me.validate(); [me.materials.append(m) for m in mats]; o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    if ratio<1: m=o.modifiers.new('d','DECIMATE'); m.ratio=ratio
    bpy.ops.object.convert(target='MESH')
    parts=[o]
    for g,xf in extra: q=gore[g].copy(); q.data=q.data.copy(); q.parent=None; q.matrix_world=M.Translation(-V(origin))@xf; sc.collection.objects.link(q); parts.append(q)
    if len(parts)>1:
        bpy.context.view_layer.update(); [p.select_set(True) for p in parts]; bpy.context.view_layer.objects.active=o; bpy.ops.object.join()
    o.name=name; done.append(o); bb=[V(c) for c in o.bound_box]; print(name,len(o.data.polygons),[m.name for m in o.data.materials],[round(min(c[i] for c in bb),3) for i in range(3)],[round(max(c[i] for c in bb),3) for i in range(3)])
place=lambda p,rot=M(),s=1: M.Translation(p)@rot@M.Scale(s,4)
sh={S:(ar.matrix_world@ar.pose.bones['upper'+S].matrix).to_translation() for S in'LR'}; print('shoulder',sh['L'])
keep=lambda b,f: bmesh.ops.delete(b,geom=[v for v in b.verts if not f(v.co)],context='VERTS')
# arms, bent a little so they do not lie there like planks
for s,S in((1,'L'),(-1,'R')):
    turn('fore'+S,V((0,0,1)),-s*.55)
    for k in range(4): turn(f'f{k}a{S}',V((0,1,0)),s*random.uniform(.3,.9))
bm,mats=grab()
for s,S in((1,'L'),(-1,'R')):
    b=bm.copy(); m=list(mats); x=sh[S].x+s*.035; keep(b,lambda c:c.x*s>x*s-.03); cut(b,(x,0,0),(s,0,0),m)
    out('arm'+S,b,m,(sh[S].x+s*.28,sh[S].y,sh[S].z),[('bone0',place((x-s*.035,sh[S].y,sh[S].z),M.Rotation(s*math.pi/2,4,'Y'),.8)),('stump',place((x+s*.012,sh[S].y,sh[S].z),M.Rotation(math.pi if s>0 else 0,4,'Z'),1.0))],.5)
bm.free(); 
# the head, cut at the neck, mouth open
turn('jaw',V((1,0,0)),.6); bm,mats=grab(); b=bm.copy(); m=list(mats); keep(b,lambda c:abs(c.x)<.23); cut(b,(0,0,-.115),(0,0,1),m); out('head',b,m,(0,0,.05),[],.55)
# ears and eyes
for s,S in((1,'L'),(-1,'R')):
    b=bm.copy(); m=list(mats); H=KIND in('hippo','pygmy'); G=KIND=='gloop'; H or G or KIND!='bones' or keep(b,lambda c:False); keep(b,(lambda c:c.x*s>.10 and c.z>.150 and c.y>.01) if H else (lambda c:c.x*s>.06 and c.z>.125) if G else lambda c:c.x*s>.1 and -.1<c.z<.12); cut(b,(0,0,.162) if H else (0,0,.150) if G else (s*EARX,0,0),(0,0,1) if H or G else (s,0,0),m); O=(s*.14,.053,.180) if H else (s*.12,-.008,.215) if G else (s*.165,.03,.02); out('ear'+S,b,m,O,[('bone1',place(O,M.Rotation(.7,4,'Y'),1.1))] if KIND=='bones' else [],1)
    if 'eyeball' in gore: q=gore['eyeball'].copy(); q.data=q.data.copy(); q.name='eye'+S; sc.collection.objects.link(q); done.append(q); continue
    b=bm.copy(); m=list(mats); idx=[i for i,q in enumerate(m) if q.name.split('.')[0] in('eye','pupil','claw','iris')]; bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index not in idx],context='FACES'); keep(b,lambda c:c.x*s>0)
    c=tuple(sum((v.co for v in b.verts),V())/len(b.verts)) if H else (s*.058,-.108,.022); out('eye'+S,b,m,c,[('gut',place((c[0],c[1]+.03+k*.036,c[2]-.004*k),M.Rotation(math.pi/2,4,'Z'),.8)) for k in range(3)] if 'gut' in gore else [],.6)
bm.free()
# torn down the middle
for s,S in((1,'L'),(-1,'R')): turn('upper'+S,V((0,1,0)),s*1.0)
turn('head',V((1,0,0)),-.3); bm,mats=grab(); arm=lambda c,s:c.x*s>.18 and c.z<-.14                    # arms come separately: they may be gone already
for s,S in((1,'L'),(-1,'R')): b=bm.copy(); keep(b,lambda c:arm(c,s) or (c.x*s>.15 and c.z<-.2)); out('hang'+S,b,list(mats),(0,0,0),[],.45)
def noarms(b): bmesh.ops.delete(b,geom=[v for v in b.verts if arm(v.co,1) or arm(v.co,-1)],context='VERTS')
for s,S in((1,'L'),(-1,'R')):
    b=bm.copy(); m=list(mats); noarms(b); cut(b,(0,0,0),(s,0,0),m)
    g=[V(c) for c in gore['inside'].bound_box]; mid=(V([min(c[i] for c in g) for i in range(3)])+V([max(c[i] for c in g) for i in range(3)]))/2
    ex=[('inside',M.Scale(s,4,V((1,0,0)))),('inside',M.Translation((s*.004,.03,.03))@M.Scale(s,4,V((1,0,0)))@M.Diagonal((.6,.82,.5,1))@M.Translation(-mid))]+[('gut',place((s*.015,-.02+.02*k,-.52-.034*k),M.Rotation(math.pi/2,4,'Y'),1.1)) for k in range(4)]
    out('half'+S,b,m,(s*.08,0,-.26),ex,.5)
b=bm.copy(); noarms(b); keep(b,lambda c:c.z<-.15); out('trunk',b,list(mats),(0,0,-.4),[('neck',place((0,.035,-.185),M.Rotation(math.pi/2-.1,4,'Y')@M.Rotation(0,4,'X'),.98))],.5)
bpy.ops.object.select_all(action='DESELECT')
for o in done: o.select_set(True)
for m in bpy.data.materials:
    if m.use_nodes:
        for t in[t for t in m.node_tree.nodes if t.type=='TEX_IMAGE']: m.node_tree.nodes.remove(t)
bpy.ops.export_scene.gltf(filepath=OUT+f"/torn{'_'+KIND if KIND else ''}.glb",export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_skins=False)
