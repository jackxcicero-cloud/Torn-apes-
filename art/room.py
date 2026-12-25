"""Builds the warehouse in Blender, bakes its lighting, exports GLB + lightmap + colliders.
usage: python room.py TEXDIR OUTDIR SAMPLES"""
import bpy, bmesh, sys, json, math, random
from mathutils import Vector as V, Matrix as M
TEX,OUT,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]); random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
SCALE=dict(wall=3,floor=2,ceil=3,metal=1.6,dark=1.2,blue=1.4,yellow=1.4,red=1.4,green=1.4,hazard=.8,wood=.55,card=1)
mats={}
def mat(n):
    if n in mats: return mats[n]
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    if n.startswith('glow'):
        c=(1,.03,.015,1) if n=='glowred' else (.8,.92,1,1)
        b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=1
    else:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{TEX}/{n}.jpg'); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='uv'
        nt.links.new(u.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
    return m
objs=[]; cols=[]
def finish(bm,m,xf=None,bev=0,smooth=False):
    if xf: bm.transform(xf)
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=2,profile=.6,affect='EDGES')
    bm.normal_update(); uv=bm.loops.layers.uv.new('uv'); s=SCALE.get(m,1)
    inv=xf.inverted() if xf else M()
    for f in bm.faces:
        f.smooth=smooth or bev>0; n=(inv.to_3x3()@f.normal); a=[abs(q) for q in n]
        for l in f.loops:
            p=inv@l.vert.co if xf else l.vert.co
            c=(p.x,p.y) if a[2]>=max(a[:2]) else ((p.y,p.z) if a[0]>a[1] else (p.x,p.z))
            l[uv].uv=(c[0]/s,c[1]/s)
    me=bpy.data.meshes.new(m); bm.to_mesh(me); bm.free(); me.materials.append(mat(m))
    o=bpy.data.objects.new(m,me); sc.collection.objects.link(o); objs.append(o)
    if bev:
        w=o.modifiers.new('n','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.006,xf=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    bm.transform(M.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@M.Diagonal((x1-x0,y1-y0,z1-z0,1)))
    return finish(bm,m,xf,bev)
def col(x0,x1,y0,y1,z0,z1): cols.append([x0,x1,y0,y1,z0,z1])
def lathe(prof,m,xf,seg=28):
    bm=bmesh.new(); rings=[[bm.verts.new((r*math.cos(a*math.tau/seg),r*math.sin(a*math.tau/seg),z)) for a in range(seg)] for r,z in prof]
    for A,B in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    o=finish(bm,m,xf,0,True); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.7; return o
# ---- shell -------------------------------------------------------------
H=4.2
ROOMS=[(-6,6,-7,7),(-2,2,7.3,15),(2.3,6,11,13.4),(6.3,13,-5,15),(-1.4,1.4,7,7.3),(6,6.3,-2,.6),(2,2.3,11,13.4),(6,6.3,11,13.4)]
inside=lambda p:any(a-1e-4<p.x<b+1e-4 and c-1e-4<p.y<d+1e-4 for a,b,c,d in ROOMS)
def wall(x0,x1,y0,y1,z0=0,z1=H):
    col(x0,x1,y0,y1,z0,z1); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    bm.transform(M.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@M.Diagonal((x1-x0,y1-y0,z1-z0,1))); bm.normal_update(); kill=[]
    for f in bm.faces:
        pts=[f.calc_center_median().lerp(v.co,t)+f.normal*.05 for v in f.verts for t in (0,.5,.95)]
        if f.normal.z>.5 or (f.normal.z<-.5 and z0==0) or not any(map(inside,pts)): kill.append(f)
    bmesh.ops.delete(bm,geom=kill,context='FACES'); finish(bm,'wall')
    if z0==0:                                   # skirting, only where the room can see it
        for nx,ny in ((1,0),(-1,0),(0,1),(0,-1)):
            for a,b,c,d in ROOMS[:4]:
                if nx: X=x1 if nx>0 else x0; ok=abs((a if nx>0 else b)-X)<.01; lo,hi=max(c,y0),min(d,y1)
                else: X=y1 if ny>0 else y0; ok=abs((c if ny>0 else d)-X)<.01; lo,hi=max(a,x0),min(b,x1)
                if ok and hi-lo>.1:
                    t=sorted((X-.01,X+.025*(nx or ny)))
                    box(*( (t[0],t[1],lo,hi) if nx else (lo,hi,t[0],t[1]) ),0,.14,'dark',.004)
for w in [(-6.3,-6,-7.3,7.3),(-6.3,6.3,-7.3,-7),(-6.3,-1.4,7,7.3),(1.4,6.3,7,7.3),(-1.4,1.4,7,7.3,2.9),(6,6.3,-7,-2),(6,6.3,.6,7),(6,6.3,-2,.6,2.9),
 (-2.3,-2,7.3,15.3),(2,2.3,7.3,11),(2,2.3,13.4,15.3),(2,2.3,11,13.4,2.9),(-2,2,15,15.3),(2.3,6,10.7,11),(2.3,6,13.4,13.7),
 (6,6.3,7.3,11),(6,6.3,13.4,15.3),(6,6.3,11,13.4,2.9),(6.3,13.3,-5.3,-5),(6.3,13.3,15,15.3),(13,13.3,-5,15)]: wall(*w)
for a,b,c,d in ROOMS:
    for z,m in ((0,'floor'),(H,'ceil')):
        if z and (b-a<.4 or d-c<.4): continue
        bm=bmesh.new(); vs=[bm.verts.new(p) for p in ((a,c,z),(b,c,z),(b,d,z),(a,d,z))]; bm.faces.new(vs if not z else vs[::-1]); finish(bm,m)
# door frames with hazard tape
def frame(axis,at,lo,hi):
    for s in (-1,1):
        e=at+s*.15
        def b(u0,u1,z0,z1,m,t=.05):
            q=sorted((e-s*.02,e+s*t)); box(*((u0,u1,*q) if axis=='y' else (*q,u0,u1)),z0,z1,m,.008)
        b(lo-.14,lo,0,2.9,'metal'); b(hi,hi+.14,0,2.9,'metal'); b(lo-.14,hi+.14,2.9,3.2,'hazard',.07)
frame('y',7.15,-1.4,1.4); frame('x',6.15,-2,.6); frame('x',2.15,11,13.4); frame('x',6.15,11,13.4)
# ---- props -------------------------------------------------------------
def place(x,y,r=0,z=0): return M.Translation((x,y,z))@M.Rotation(r,4,'Z')
def pcol(xf,x0,x1,y0,y1,z0,z1):
    c=[xf@V((x,y,z)) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; col(*[f(p[i] for p in c) for i in range(3) for f in(min,max)])
def locker(x,y,r):                                # double-door steel cabinet, front = -Y
    p=place(x,y,r); B=lambda *a,m='metal',b=.008:box(*a,m,b,p)
    B(-.6,.6,-.26,.28,.08,2.1); B(-.56,.56,-.22,.24,0,.09,m='dark'); B(-.63,.63,-.3,.3,2.1,2.15)
    for s in(-1,1):
        q=sorted((s*.012,s*.585)); B(*q,-.285,-.25,.12,2.07); q=sorted((s*.07,s*.53))
        B(*q,-.293,-.28,.2,1.1); B(*q,-.293,-.28,1.2,1.72)
        for k in range(5): B(*sorted((s*.14,s*.46)),-.30,-.28,1.78+k*.05,1.80+k*.05,m='dark',b=.003)
        B(*sorted((s*.035,s*.06)),-.33,-.28,1.0,1.3,m='dark',b=.006)
    pcol(p,-.6,.6,-.3,.3,0,2.15)
def barrel(x,y,m,tip=False):
    pr=[(.0,0),(.285,0),(.295,.02),(.28,.04),(.28,.27),(.297,.29),(.297,.31),(.28,.33),(.28,.57),(.297,.59),(.297,.61),(.28,.63),(.28,.86),(.295,.88),(.29,.9),(.27,.9),(.265,.875),(.01,.875)][1:]
    xf=place(x,y,random.random()*6)
    if tip: xf=M.Translation((x,y,.295))@M.Rotation(.7,4,'Z')@M.Rotation(math.pi/2,4,'X')
    lathe(pr,m,xf); lathe([(.04,.87),(.04,.895),(.03,.9)],'dark',xf@M.Translation((.17,0,0)),12)
    if tip: col(x-.45,x+.45,y-.45,y+.45,0,.59)
    else: col(x-.27,x+.27,y-.27,y+.27,0,.9)
def pallet(x,y,r,n=1):
    for k in range(n):
        p=place(x,y,r+random.uniform(-.06,.06),k*.145)
        for i in range(7): box(-.6,.6,-.5+i*.15,-.4+i*.15,.115,.14,'wood',.004,p)
        for yy in(-.45,0,.45): box(-.6,.6,yy-.045,yy+.045,.02,.115,'wood',.004,p)
        for i in(-.5,0,.5): box(i-.05,i+.05,-.5,.5,0,.022,'wood',.003,p)
    pcol(place(x,y,r),-.6,.6,-.5,.5,0,n*.145)
def crate(x,y,s,r,z=0):
    p=place(x,y,r,z); h=s/2; t=.03*s+.02; w=.13*s; box(-h+t,h-t,-h+t,h-t,.02,s-t,'wood',.004,p)
    for a in(-1,1):
        for b in(-1,1): box(*sorted((a*h,a*(h-w))),*sorted((b*h,b*(h-w))),0,s,'wood',.006,p)
        for z0 in(0,s-w):
            box(-h+w,h-w,*sorted((a*h,a*(h-t))),z0,z0+w,'wood',.005,p); box(*sorted((a*h,a*(h-t))),-h+w,h-w,z0,z0+w,'wood',.005,p)
    pcol(p,-h,h,-h,h,0,s)
def carton(x,y,z,a,b,c,r): box(-a/2,a/2,-b/2,b/2,0,c,'card',.006,place(x,y,r,z)); 
def rack(x,y,r,L=2.6):
    p=place(x,y,r)
    for a in(-L/2,L/2):
        for b in(-.4,.4): box(a-.035,a+.035,b-.035,b+.035,0,2.7,'blue',.005,p)
        for k in range(3): box(a-.015,a+.015,-.4,.4,.3+k*.85,.35+k*.85,'blue',.004,p)
    for z in(.35,1.2,2.05):
        for b in(-.42,.42): box(-L/2,L/2,b-.02,b+.02,z-.1,z,'yellow',.005,p)
        box(-L/2+.03,L/2-.03,-.4,.4,z-.01,z+.025,'wood',.004,p); u=-L/2+.4
        while u<L/2-.3:
            w=random.uniform(.3,.55); q=p@V((u,random.uniform(-.06,.06),0))
            if random.random()<.78: carton(q.x,q.y,z+.025,w,random.uniform(.4,.6),random.uniform(.25,.5),r+random.uniform(-.12,.12))
            u+=w+.12
    pcol(p,-L/2,L/2,-.45,.45,0,2.7)
def pipe(a,b,r,m='metal'):
    a,b=V(a),V(b); d=b-a; xf=M.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); L=d.length
    lathe([(r,0),(r,L)],m,xf,18); k=.6
    while k<L: lathe([(r,k-.04),(r*1.35,k-.04),(r*1.35,k+.04),(r,k+.04)],'dark',xf,18); k+=2.4
def forklift(x,y,r):
    p=place(x,y,r); B=lambda *a,m='yellow',b=.03:box(*a,m,b,p)
    B(-.5,.5,-.35,1.15,.3,.75,b=.05); B(-.5,.5,.55,1.2,.7,1.12,b=.09); B(-.27,.27,.2,.65,.75,.9,m='dark',b=.05); B(-.27,.27,.6,.72,.85,1.35,m='dark',b=.05)
    for a in(-.44,.44):
        B(a-.03,a+.03,-.32,-.26,.7,2.1,m='dark',b=.01); B(a-.03,a+.03,.85,.91,1.05,2.1,m='dark',b=.01)
        B(a*.7-.045,a*.7+.045,-.52,-.42,.08,2.3,m='dark',b=.01)
        B(a*.55-.055,a*.55+.055,-1.65,-.55,.07,.11,m='dark',b=.01); B(a*.55-.055,a*.55+.055,-.6,-.55,.07,.65,m='dark',b=.01)
    B(-.48,.48,-.32,.92,2.08,2.14,m='dark',b=.02)
    for z in(.25,.55,1.3,2.2): B(-.36,.36,-.55,-.47,z,z+.08,m='dark',b=.01)
    lathe([(.17,-.015),(.19,0),(.17,.015)],'dark',p@M.Translation((0,.05,1.1))@M.Rotation(.6,4,'X'),20); pipe(p@V((0,-.08,.7)),p@V((0,.05,1.1)),.02,'dark')
    for a in(-.46,.46):
        for yy,rr in((-.12,.27),(.88,.23)): lathe([(rr-.05,-.1),(rr,-.07),(rr,.07),(rr-.05,.1),(rr*.5,.1),(rr*.45,.06)],'dark',p@M.Translation((a,yy,rr))@M.Rotation(math.pi/2*(1 if a>0 else -1),4,'Y'),24)
    pcol(p,-.55,.55,-.6,1.2,0,2.1); pcol(p,-.35,.35,-1.6,-.6,0,.15)
R=math.pi/2
locker(-5.65,4.6,-R*-1); locker(-5.65,5.85,R); locker(-3.4,6.65,0); locker(1.65,9,-R); locker(-1.65,13.6,R)
for x,y,m in((-5.5,-6.5,'blue'),(-4.85,-6.55,'yellow'),(-4.2,-6.45,'red'),(-5.55,-5.85,'green'),(-3.55,-6.55,'blue'),(12.5,14.4,'red'),(11.85,14.5,'blue'),(3,13,'yellow')): barrel(x,y,m)
barrel(-4.3,-5.2,'red',True); pallet(-2.2,-6.3,0,5); pallet(-.8,-6.25,.1,2); pallet(4.9,-3.4,R,3)
crate(5.2,5.9,1.1,.05); crate(4.1,6.2,.8,-.3); crate(5.25,5.95,.7,.35,1.1); crate(-5.3,-1,1,.1); crate(-5.35,.15,.75,-.15); crate(7,14.3,1,0)
carton(-.8,-6.2,.29,.6,.5,.45,.2); carton(12.3,-4.3,0,.7,.6,.5,.4); carton(12.4,-4.35,.5,.45,.45,.35,.1)
forklift(3.6,.6,.5)
for y in(-3,0,3,6,9): rack(12.45,y,R)
for y in(3.2,6.2): rack(9.3,y,R)
for z,x in((3.75,-5.8),(3.5,-5.8)): pipe((x,-7,z),(x,7,z),.09 if z>3.6 else .06,'metal' if z>3.6 else 'red')
pipe((1.8,7.3,3.8),(1.8,15,3.8),.08); pipe((1.75,7.3,3.55),(1.75,15,3.55),.05,'blue'); pipe((6.45,-5,3.8),(6.45,15,3.8),.1)
def vent(x,z,y,s):
    box(x-.45,x+.45,*sorted((y,y+s*.04)),z,z+.45,'dark',.008)
    for k in range(6): box(x-.4,x+.4,*sorted((y+s*.03,y+s*.06)),z+.05+k*.065,z+.075+k*.065,'metal',.003)
vent(3.6,3.3,7,-1); vent(-3,3.3,-7,1)
# ---- lights ------------------------------------------------------------
def lamp(x,y,power,rot=0,w=1.3):
    p=place(x,y,rot,H); box(-w/2,w/2,-.2,.2,-.09,0,'dark',.012,p)
    for s in(-.09,.09): box(-w/2+.05,w/2-.05,s-.05,s+.05,-.1,-.088,'glow',0,p)
    if power:
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=.35; l.energy=power; l.color=(.78,.9,1)
        o=bpy.data.objects.new('l',l); o.matrix_world=p@M.Translation((0,0,-.12)); sc.collection.objects.link(o)
lamp(-2.8,-2.6,75); lamp(2.8,3.6,75,R); lamp(0,8.6,16,R); lamp(4.2,12.2,22); lamp(10.9,-2.6,48); lamp(10.9,11.5,48,R)
def alarm(x,y,z,nx,ny,power):
    t=.06; box(*sorted((x-(.13 if ny else 0),x+(.13 if ny else nx*t))),*sorted((y-(.13 if nx else 0),y+(.13 if nx else ny*t))),z-.13,z+.13,'glowred',.01)
    l=bpy.data.lights.new('r','POINT'); l.energy=power; l.color=(1,.05,.03); l.shadow_soft_size=.12; o=bpy.data.objects.new('r',l); o.location=(x+nx*.25,y+ny*.25,z); sc.collection.objects.link(o)
alarm(0,15,2.6,0,-1,70); alarm(6.3,4,2.7,1,0,40); alarm(-6,-3.4,2.7,1,0,14)
# ---- join, lightmap UVs, bake -------------------------------------------
bpy.ops.object.select_all(action='DESELECT')
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); ob=bpy.context.object; ob.name='warehouse'
me=ob.data; me.uv_layers.new(name='light'); me.uv_layers.active=me.uv_layers['light']
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0006,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
print('tris',sum(len(p.vertices)-2 for p in me.polygons),flush=True)
SZ=4096 if SPP>64 else 2048; im=bpy.data.images.new('lm',SZ,SZ,float_buffer=True)
for m in me.materials:
    n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; u=m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map='light'; m.node_tree.links.new(u.outputs[0],n.inputs[0]); m.node_tree.nodes.active=n
sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; sc.render.bake.margin=4
bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4)
import numpy as np, cv2
a=np.empty(SZ*SZ*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(SZ,SZ,4)[::-1,:,:3].copy()
print('light pct',np.percentile(a[a.sum(2)>0],[5,50,95,99]))
a=np.log1p(np.minimum(a,8)*8); 
for _ in range(2): a=cv2.bilateralFilter(a,7,.35,2.2)
a=np.expm1(a)/8; a=cv2.resize(a,(2048,2048),interpolation=cv2.INTER_AREA) if SZ>2048 else a
MAX=2.0; s=np.clip(a/MAX,0,1); s=np.where(s<.0031308,s*12.92,1.055*s**(1/2.4)-.055)
a=(s[...,::-1]*255).astype(np.float32); m=cv2.medianBlur((a+.5).astype(np.uint8),5).astype(np.float32)   # remove render speckles
w=np.clip((np.abs(a-m).max(2)-5)/8,0,1)[...,None]; a=a*(1-w)+m*w
for _ in range(2): a=cv2.bilateralFilter(a,9,14,3)
cv2.imwrite(f'{OUT}/warehouse_light.jpg',(a+.5).astype(np.uint8),[1,93])
for m in me.materials:                       # export plain named materials; the game attaches textures
    for n in [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']: m.node_tree.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/warehouse.glb',export_format='GLB',use_selection=True,export_yup=True)
json.dump([[round(v,3) for v in c] for c in cols],open(f'{OUT}/colliders.json','w'))
