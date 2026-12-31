"""What the skins' powers look like: a puffy heart, a shock ring, a puff of steam. usage: python charms.py OUTDIR"""
import bpy, bmesh, sys, math
from mathutils import Vector as V, noise
OUT=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,c,r,e=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); k=[((int(c[i:i+2],16)/255)**2.2) for i in(0,2,4)]+[1]; b.inputs['Base Color'].default_value=k; b.inputs['Roughness'].default_value=r; b.inputs['Emission Color'].default_value=k; b.inputs['Emission Strength'].default_value=e; return m
def out(n,b,m):
    for f in b.faces: f.smooth=True
    me=bpy.data.meshes.new(n); b.to_mesh(me); me.materials.append(m); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); print(n,len(me.polygons))
b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=28,v_segments=16,radius=1)          # heart: a ball pushed into shape
for v in b.verts:
    x,y,z=v.co; a=math.atan2(x,z); r=math.hypot(x,z); hx=16*math.sin(a)**3/17; hz=(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17; v.co=V((hx*r,y*.42*(1-.25*r),hz*r))*.035
bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); out('heart',b,mat('heart','ff4f86',.18,.35))
b=bmesh.new(); n=64; prof=[(.93,0),(.975,.030),(1.0,.052),(1.012,.030),(1.0,0),(.97,-.012)]; R=[]          # ring: a curling wave of air
for i in range(n): a=i/n*math.tau; k=1+.012*math.sin(a*9); R.append([b.verts.new((r*k*math.cos(a),r*k*math.sin(a),z*(1+.35*math.sin(a*7)))) for r,z in prof])
for i in range(n):
    for j in range(len(prof)): q=(j+1)%len(prof); b.faces.new((R[i][j],R[(i+1)%n][j],R[(i+1)%n][q],R[i][q]))
bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); out('ring',b,mat('ring','dff3ff',.3,.6))
b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=3,radius=1)          # puff: a lumpy little cloud
for v in b.verts: v.co*=.06*(1+.45*abs(noise.noise(v.co*1.9+V((3,1,7))))*1.6)
out('puff',b,mat('puff','f1ece4',.9,.25))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT+'/charms.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
