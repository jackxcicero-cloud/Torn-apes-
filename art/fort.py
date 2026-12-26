"""What turns the play place into a blanket fort: a hanging blanket, a cushion wall, pillows, the dart blaster and a dart. usage: python fort.py OUTDIR
The blanket and the cushion wall fit exactly where a net and a foam panel go: 2.8 wide, 2.28 high, centred, facing Y."""
import bpy,bmesh,sys,math,random
from mathutils import Vector as V, Matrix as M
OUT=sys.argv[1]; W,H=1.4,1.14; rnd=random.Random(3); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def done(bm,name,mats):
    bm.normal_update(); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); print(name,sum(len(p.vertices)-2 for p in me.polygons)); return o
def paint(bm,f,k=.36,o=(0,0)):
    u=bm.loops.layers.uv.verify()
    for l in f.loops: c=l.vert.co; l[u].uv=(c.x*k+o[0],c.z*k+o[1])
# blanket: pegged along the top, folds deeper lower down, a hem that is not quite straight
bm=bmesh.new(); a,b=12,4; S=[]
for s in(-1,1):
    g=[[bm.verts.new((-W+2*W*i/a,(.010+.050*(k/b))*math.sin(i/a*2*W*7.5+k*.25)+.018*(k/b)*math.sin(i*2.1)+s*.012,(H-.06*abs(math.sin(i/a*math.pi*3)))*(1-k/b)+(-H+.012+.02*math.sin(i*1.3))*(k/b))) for k in range(b+1)] for i in range(a+1)]; S.append(g)
    for i in range(a):
        for k in range(b): q=(g[i][k],g[i][k+1],g[i+1][k+1],g[i+1][k]); paint(bm,bm.faces.new(q if s<0 else q[::-1]))
for i in range(a):
    for k in(0,b): paint(bm,bm.faces.new((S[0][i][k],S[0][i+1][k],S[1][i+1][k],S[1][i][k])))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); done(bm,'blanket',['cloth'])
# one pillow: fat in the middle, pinched corners, a seam all round
def pillow(bm,w,h,t,xf,n=6,mi=0,uo=(0,0)):
    u=bm.loops.layers.uv.verify(); G=[]
    for q in(-1,1): G.append([[bm.verts.new(xf@V((w*(i/n-.5)*(1-.10*math.sin(math.pi*k/n)),q*t*.5*max(0,math.sin(math.pi*i/n)*math.sin(math.pi*k/n))**.45,h*(k/n-.5)*(1-.10*math.sin(math.pi*i/n))))) if q<0 or 0<i<n and 0<k<n else G[0][i][k] for k in range(n+1)] for i in range(n+1)])
    for q,g in zip((-1,1),G):
        for i in range(n):
            for k in range(n):
                c=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]; c=c if q<0 else c[::-1]; f=bm.faces.new([g[x][y] for x,y in c]); f.material_index=mi
                for l,(x,y) in zip(f.loops,c): l[u].uv=(x/n*.5+uo[0],y/n*.5+uo[1])
# cushion wall: six big sofa cushions
bm=bmesh.new()
for i in range(3):
    for k in range(2): pillow(bm,.955,1.18,.22,M.Translation((-W+.467+i*.933,0,-H+.57+k*1.14)),4,0,(i*.25,k*.5))
done(bm,'cushion',['cloth'])
bm=bmesh.new(); pillow(bm,.34,.22,.13,M.Identity(4),4); done(bm,'pillow',['cloth'])
# a corridor stuffed shut
bm=bmesh.new(); k=0
for r in range(6):
    n=4 if r%2 else 5
    for i in range(n): k+=1; x=(i-(n-1)/2)*.60; pillow(bm,.74+rnd.random()*.1,.50,.50,M.Translation((x+rnd.uniform(-.04,.04),rnd.uniform(-.07,.07),-H+.22+r*.375))@M.Rotation(rnd.uniform(-.22,.22),4,'Y')@M.Rotation(rnd.uniform(-.3,.3),4,'Z'),4,k%4)
done(bm,'stuffed',['case0','case1','case2','case3'])
# blaster: chunky toy, points along -Y, held at the origin
bm=bmesh.new()
def block(x,y0,y1,z0,z1,mi,bev=.008):
    q=bmesh.ops.create_cube(bm,size=1)['verts']; [setattr(v,'co',V((v.co.x*x*2,(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))) for v in q]; e={e for v in q for e in v.link_edges}; r=bmesh.ops.bevel(bm,geom=list(e),offset=bev,segments=2,affect='EDGES'); [setattr(f,'material_index',mi) for f in {f for v in q if v.is_valid for f in v.link_faces}|set(r['faces'])]
def pipe(p0,p1,r0,r1,mi,n=14):
    p0,p1=V(p0),V(p1); q=(p1-p0).to_track_quat('Z','Y'); A=[[bm.verts.new(p+q@V((r*math.cos(t*math.tau/n),r*math.sin(t*math.tau/n),0))) for t in range(n)] for p,r in((p0,r0),(p1,r1))]
    for t in range(n): bm.faces.new((A[0][t],A[0][(t+1)%n],A[1][(t+1)%n],A[1][t])).material_index=mi
    bm.faces.new(A[0][::-1]).material_index=mi; bm.faces.new(A[1]).material_index=mi
block(.024,-.02,.035,-.09,.045,1,.010); block(.032,-.20,.07,.035,.105,0,.014); block(.026,-.16,.03,.10,.125,2,.006); pipe((0,-.19,.070),(0,-.32,.070),.021,.021,1); pipe((0,-.32,.070),(0,-.350,.070),.027,.024,2); pipe((0,-.349,.070),(0,-.3505,.070),.014,.014,3)
pipe((0,-.155,.020),(0,-.085,.020),.043,.043,2,16)
for t in range(6): c,s=.028*math.cos(t*math.tau/6),.028*math.sin(t*math.tau/6); pipe((c,-.157,.020+s),(c,-.16,.020+s),.009,.009,4,8)
block(.007,-.050,-.040,-.022,.032,2,.003); block(.030,.065,.085,.04,.10,1,.006); block(.004,.05,.062,.125,.142,1,.001); block(.004,-.17,-.158,.125,.145,4,.001)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); done(bm,'blaster',['toyblue','toygrey','toyorange','toydark','toytip'])
bm=bmesh.new(); pipe((0,.045,0),(0,-.022,0),.0085,.0085,0,8); pipe((0,-.022,0),(0,-.040,0),.011,.009,1,8); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); done(bm,'dart',['toyblue','toytip'])
bpy.ops.export_scene.gltf(filepath=OUT+'/fort.glb',export_format='GLB',export_yup=True)
