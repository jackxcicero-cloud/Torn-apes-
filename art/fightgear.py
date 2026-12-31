"""What people have in Fight Back: a double-barrel shotgun that breaks open, boxes of ammo, and legs (jeans and sneakers) that go under any grub.
usage: python fightgear.py assets/fightgear.glb [picture.png]      three.js: the barrels point along -Z, up is +Y, the hand holds it at 0. Legs hang down from 0, toes along +Z"""
import bpy, bmesh, sys, math, os
from mathutils import Vector as V, Matrix as M, noise
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context; MT={}
for n,c,r,m in(('steel',(.055,.055,.065),.34,.85),('edge',(.20,.20,.22),.30,.9),('walnut',(.16,.060,.022),.42,0),('walnut2',(.085,.032,.014),.55,0),('brass',(.75,.46,.13),.28,.9),('hole',(.002,.002,.002),1,0),('shellred',(.42,.02,.02),.45,0),('card',(.30,.17,.07),.85,0),('cardred',(.32,.03,.03),.7,0),('label',(.62,.52,.34),.8,0),('denim',(.050,.095,.20),.9,0),('denim2',(.028,.055,.125),.9,0),('stitch',(.55,.33,.10),.8,0),('canvas',(.45,.03,.03),.75,0),('sole',(.72,.69,.62),.6,0),('lace',(.80,.78,.72),.8,0),('raw',(.30,.010,.012),.22,0),('bonew',(.70,.62,.48),.5,0)):
    q=MT[n]=bpy.data.materials.new('gear_'+n); q.use_nodes=True; b=next(x for x in q.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
P={}
def add(p,o,m): o.data.materials.clear(); o.data.materials.append(MT[m]); P.setdefault(p,[]).append(o); return o
def slab(p,pts,w,m,bev=.003,x=0):
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x-w/2,-y,z)) for y,z in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f])['geom']; [setattr(v.co,'x',x+w/2) for v in e if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new(p); bm.to_mesh(me); o=bpy.data.objects.new(p,me); C.collection.objects.link(o); C.view_layer.objects.active=o; o.select_set(True); d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=2; d.limit_method='ANGLE'; bpy.ops.object.modifier_apply(modifier='b'); o.select_set(False); return add(p,o,m)
def tube(p,a,b,r,m,n=20,r2=None): d=V(b)-V(a); bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(V(a)+V(b))/2,rotation=d.to_track_quat('Z','Y').to_euler()); o=C.object; bpy.ops.object.transform_apply(); o.select_set(False); return add(p,o,m)
def loft(p,rings,m,n=16,wr=0,cap=True):                # rings: centre x,y,z and half sizes x,y. wr: folds
    bm=bmesh.new(); L=[]
    for k,(x,y,z,a,b) in enumerate(rings): L.append([bm.verts.new(V((x+a*math.cos(t),y+b*math.sin(t),z))*1+V((math.cos(t),math.sin(t),0))*wr*noise.noise(V((math.cos(t)*1.7,math.sin(t)*1.7,z*34)))) for t in[j*math.tau/n for j in range(n)]])
    for A,B in zip(L,L[1:]): [bm.faces.new((A[j],A[(j+1)%n],B[(j+1)%n],B[j])) for j in range(n)]
    if cap: bm.faces.new(L[0][::-1]); bm.faces.new(L[-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new(p); bm.to_mesh(me); o=bpy.data.objects.new(p,me); C.collection.objects.link(o); return add(p,o,m)
R=lambda y0,y1,z0,z1:[(y0,z0),(y1,z0),(y1,z1),(y0,z1)]
# ---- shotgun. here forwards is -Y until the end
slab('shotgun',[(-.030,.046),(.090,.030),(.100,.060),(.060,.098),(-.030,.092),(-.060,.070)],.046,'steel',.005); slab('shotgun',[(-.010,.050),(.072,.040),(.078,.060),(-.012,.078)],.0485,'edge',.002)
slab('shotgun',[(-.026,.066),(.012,.044),(.004,.004),(-.012,-.038),(-.034,-.078),(-.070,-.092),(-.074,-.060),(-.060,-.010),(-.060,.050)],.036,'walnut',.010); slab('shotgun',[(-.050,.060),(-.058,.000),(-.072,-.040),(-.100,-.050),(-.330,-.105),(-.345,.030),(-.300,.038),(-.100,.034)],.040,'walnut',.011); slab('shotgun',[(-.330,-.107),(-.352,-.107),(-.366,.030),(-.345,.032)],.043,'walnut2',.005)
for k in range(5): slab('shotgun',[(.000-.008*k,.030-.018*k),(.004-.008*k,.024-.018*k),(-.044-.006*k,.012-.018*k),(-.046-.006*k,.018-.018*k)],.0372,'walnut2',.0008)
slab('shotgun',R(.016,.076,-.008,-.002),.012,'steel',.002); slab('shotgun',R(.070,.076,-.006,.040),.012,'steel',.002); slab('shotgun',[(.030,.040),(.038,.040),(.034,.020),(.040,.006),(.034,.004),(.027,.022)],.008,'edge',.0015); slab('shotgun',[(.050,.040),(.058,.040),(.054,.020),(.060,.006),(.054,.004),(.047,.022)],.008,'edge',.0015)
for s in(-1,1): slab('shotgun',[(-.050,.084),(-.036,.088),(-.044,.112),(-.062,.118),(-.060,.106)],.010,'edge',.002,s*.013)
slab('shotgun',[(-.02,.098),(.01,.100),(.004,.106),(-.03,.106)],.012,'edge',.002)
for s in(-1,1): tube('barrels',(s*.0145,-.066,.086),(s*.0145,-.560,.086),.0142,'steel',18,.0128); tube('barrels',(s*.0145,-.5595,.086),(s*.0145,-.5608,.086),.0098,'hole',14); tube('barrels',(s*.0145,-.0655,.086),(s*.0145,-.0645,.086),.0112,'hole',14); tube('barrels',(s*.0145,-.5450,.086),(s*.0145,-.5600,.086),.0139,'edge',18)
slab('barrels',R(.066,.550,.095,.100),.007,'steel',.001); tube('barrels',(0,-.545,.100),(0,-.545,.106),.003,'brass',8); slab('barrels',[(.100,.052),(.330,.058),(.345,.072),(.340,.086),(.100,.086)],.050,'walnut',.010); [slab('barrels',[(.130+.026*k,.054),(.136+.026*k,.054),(.156+.026*k,.080),(.150+.026*k,.080)],.0512,'walnut2',.0008) for k in range(7)]; slab('barrels',R(.064,.100,.054,.086),.044,'steel',.003)
def shell(p,x,y,z,ax):
    d=V(ax); a=V((x,y,z)); tube(p,a,a+d*.012,.0106,'brass',12); tube(p,a+d*.012,a+d*.052,.0098,'shellred',12); tube(p,a-d*.001,a,.0118,'brass',12)
shell('shell',0,0,0,(0,-1,0)); tube('round',(0,0,0),(0,-.018,0),.0056,'brass',10); tube('round',(0,-.018,0),(0,-.026,0),.0052,'edge',10,.002)
slab('shellbox',R(-.055,.055,0,.058),.115,'cardred',.003); slab('shellbox',R(-.0556,.0556,.014,.044),.1156,'label',.001); [shell('shellbox',-.040+.0265*i,-.036+.024*j,.046,(0,0,1)) for i in range(4) for j in range(4) if (i*7+j*3)%5]
slab('ammobox',R(-.038,.038,0,.044),.095,'card',.003); slab('ammobox',R(-.0386,.0386,.010,.034),.0956,'label',.001); [(tube('ammobox',(-.036+.0145*i,-.026+.0145*j,.040),(-.036+.0145*i,-.026+.0145*j,.054),.0056,'brass',8),tube('ammobox',(-.036+.0145*i,-.026+.0145*j,.054),(-.036+.0145*i,-.026+.0145*j,.062),.0052,'edge',8,.002)) for i in range(6) for j in range(4) if (i*5+j*3)%7]
# ---- legs. forwards is -Y as well: they are turned together with everything else, and then around once more
loft('hips',[(0,0,-.150,.088,.080),(0,0,-.125,.140,.112),(0,0,-.07,.172,.136),(0,0,-.01,.178,.142),(0,0,.045,.172,.138),(0,0,.050,.150,.120)],'denim',22,.006); loft('hips',[(0,0,.020,.181,.145),(0,0,.050,.176,.141)],'walnut2',22,0); slab('hips',R(.136,.150,.020,.050),.040,'brass',.003)
for s in(-1,1): slab('hips',R(-.142,-.128,-.085,-.030),.075,'denim2',.006,s*.075)
loft('thigh',[(0,0,.050,.060,.062),(0,0,.030,.092,.092),(0,0,-.03,.104,.104),(0,0,-.12,.100,.100),(0,-.004,-.22,.090,.090),(0,-.006,-.32,.084,.084),(0,-.006,-.385,.078,.080),(0,-.004,-.415,.050,.052)],'denim',18,.010)
loft('shin',[(0,-.004,.045,.050,.052),(0,-.006,.018,.078,.080),(0,0,-.05,.084,.085),(0,.004,-.14,.080,.082),(0,.004,-.22,.080,.084),(0,.004,-.262,.088,.092)],'denim',18,.012); loft('shin',[(0,.004,-.225,.090,.094),(0,.004,-.262,.093,.097),(0,.004,-.268,.076,.080)],'denim2',18,.005); loft('shin',[(0,.006,-.25,.058,.060),(0,.006,-.315,.056,.060)],'sole',14,0)
loft('shoe',[(0,-.045,-.070,.074,.140),(0,-.045,-.048,.078,.146),(0,-.045,-.040,.074,.142)],'sole',22,0); loft('shoe',[(0,-.045,-.044,.070,.136),(0,-.042,-.015,.069,.130),(0,-.024,.018,.063,.104),(0,.002,.045,.058,.074),(0,.010,.066,.060,.066),(0,.010,.070,.050,.056)],'canvas',22,.002); loft('shoe',[(0,-.115,-.046,.068,.068),(0,-.112,-.020,.058,.060),(0,-.106,-.006,.036,.040)],'sole',18,0)
for k in range(4): tube('shoe',(-.032,-.050-.018*k,.040-.0125*k),(.032,-.056-.018*k,.040-.0125*k),.0048,'lace',6)
for s in(-1,1): tube('shoe',(0,-.044,.050),(s*.030,-.052,.066),.0042,'lace',6); tube('shoe',(0,-.044,.050),(s*.036,-.070,.040),.0036,'lace',6)
loft('stump',[(0,0,.05,.07,.07),(0,0,.0,.078,.078),(0,0,-.035,.070,.070),(0,0,-.055,.038,.040),(0,0,-.052,.02,.02)],'raw',14,.022); tube('stump',(0,0,-.03),(.008,.004,-.098),.021,'bonew',10,.017)
for n,L in P.items():
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=L[0]; len(L)>1 and bpy.ops.object.join(); o=C.object; o.name=n
    if n=='barrels': C.scene.cursor.location=(0,-.078,.058); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    bpy.ops.object.shade_auto_smooth(angle=1.0 if n in('hips','thigh','shin','shoe','stump') else .6)
LEGS=('hips','thigh','shin','shoe','stump')
for o in C.scene.objects:
    if o.name not in LEGS: t=M.Rotation(math.pi,4,'Z'); o.data.transform(t); o.location=t@o.location
bpy.ops.export_scene.gltf(filepath=os.path.abspath(sys.argv[1]),export_format='GLB',export_yup=True,export_apply=True,export_texcoords=False); print('gear',{o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in C.scene.objects},os.path.getsize(sys.argv[1]))
if len(sys.argv)>2:
    at=dict(shotgun=(0,.2,1.0),barrels=(0,.2,1.0),shell=(0,.55,.95),round=(0,.62,.95),shellbox=(0,.95,.9),ammobox=(0,1.15,.9),hips=(0,-.75,1.35),thigh=(0,-.86,1.24),shin=(0,-.86,.86),shoe=(0,-.86,.53),stump=(0,-.64,1.24))
    for o in list(C.scene.objects): o.location=V(o.location)+V(at[o.name])
    w=C.scene.world=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.25,.27,.30,1)
    for p,e in(((3,-2,3),160),((3,3,2),60)): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=1.5; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(V((0,.1,.9))-V(p)).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.lens=50; o=bpy.data.objects.new('c',c); o.location=(3.1,-1.1,1.55); o.rotation_euler=(V((0,.12,.92))-o.location).to_track_quat('-Z','Y').to_euler(); C.collection.objects.link(o); C.scene.camera=o; C.scene.render.engine='CYCLES'; C.scene.cycles.samples=24; C.scene.render.resolution_x,C.scene.render.resolution_y=1200,640; C.scene.render.filepath=os.path.abspath(sys.argv[2]); bpy.ops.render.render(write_still=True)
