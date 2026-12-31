"""What the test room can be turned into: a climbing wall, fire, ice, water, electricity. Uses the sculpting tools from parasite.py.
usage: python enclose.py OUTDIR      Blender space is the room itself: x -7..7, y 2..14 (the window is at y=2), floor at z=0."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'parasite.py')).read().split('# ---------- six bodies')[0]; exec(src)
import random; random.seed(5)
def rock(c,r,m,tris=500,rough=.05,h=None):            # a boulder: a lumpy ball with flat cuts
    h=h or max(r)/16; f=F(tuple(c[i]-r[i]*1.25 for i in range(3)),tuple(c[i]+r[i]*1.25 for i in range(3)),h); f.add(f.ell(c,r),.02)
    for k in range(9):
        a,e=random.random()*tau,random.uniform(-.4,1.3); n=np.array((C(a)*C(e),S(a)*C(e),S(e))); d=random.uniform(.70,.86); s=(f.X-c[0])/r[0]*n[0]+(f.Y-c[1])/r[1]*n[1]+(f.Z-c[2])/r[2]*n[2]; f.f=np.maximum(f.f,(s-d)*min(r))
    f.lumps(rough*max(r),max(r)*.16); f.f=np.maximum(f.f,-f.Z-.02); return f.done('r',m,tris)
def crystal(b,t,r,m,seg=6): return spike(b,t,r,m,seg,n=3)
def tube(P,r,m,seg=10):
    bm=bmesh.new(); R=[]
    for i,p in enumerate(P):
        d=(Vector(P[min(i+1,len(P)-1)])-Vector(P[max(i-1,0)])).normalized(); q=d.to_track_quat('Z','Y'); rr=r[i] if isinstance(r,list) else r; R.append([bm.verts.new(Vector(p)+q@Vector((rr*C(j*tau/seg),rr*S(j*tau/seg),0))) for j in range(seg)])
    [bm.faces.new((A[j],A[(j+1)%seg],B[(j+1)%seg],B[j])) for A,B in zip(R,R[1:]) for j in range(seg)]; bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o); return flat(o,m)
def lathe(P,m,at=(0,0,0),seg=28):
    bm=bmesh.new(); R=[[bm.verts.new((at[0]+r*C(j*tau/seg),at[1]+r*S(j*tau/seg),at[2]+z)) for j in range(seg)] for r,z in P]; [bm.faces.new((A[j],A[(j+1)%seg],B[(j+1)%seg],B[j])) for A,B in zip(R,R[1:]) for j in range(seg)]; bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); me=bpy.data.meshes.new('l'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('l',me); sc.collection.objects.link(o); return flat(o,m)
free=lambda x,y,p=.4: not(x>4.9 and y<4.4) and not(1.9-p<x<4.5+p and 8.3-p<y<10.9+p)
# ---------- 1: the climbing wall on the right, with holds, and boulders to get over
f=F((5.7,4.4,-.1),(7.2,13.2,5.5),.055); q=.5*np.sin(f.Y*1.3+f.Z*.6)+.35*np.sin(f.Z*1.9-f.Y*.8)+.2*np.sin(f.Y*3.1+f.Z*2.3); f.f=np.minimum(f.f,(6.52-.16*q-.10*np.clip(1.2-f.Z,0,2))-f.X); f.f=np.maximum(f.f,np.maximum(np.maximum(4.7-f.Y,f.Y-12.9),f.Z-5.2-.15*np.sin(f.Y*2))); f.f=np.maximum(f.f,f.X-7.05); f.lumps(.035,.13); L=[f.done('w','rock',5200)]
for i in range(46):
    y,z=random.uniform(5.0,12.6),random.uniform(.35,4.95); qq=.5*S(y*1.3+z*.6)+.35*S(z*1.9-y*.8)+.2*S(y*3.1+z*2.3); x=6.52-.16*qq-.10*max(0,1.2-z)-.03; L.append(rock((x,y,z),(.10,random.uniform(.08,.17),random.uniform(.07,.12)),'hold%d'%(i%3),60,.02,.02))
L+=[rock((-3.6,10.4,.35),(.95,.8,.75),'rock',800),rock((-4.7,9.6,.2),(.5,.55,.42),'rock',420),rock((.2,12.3,.3),(.9,.6,.62),'rock',700),rock((-.7,5.4,.15),(.42,.4,.34),'rock',350)]; join('env1',L)
# ---------- 2: fire. Black crust with glowing cracks, and burners
f=F((-6.95,2.2,-.12),(6.95,13.9,.16),.05); g=rng.random((60,2))*np.array((13.9,11.7))+np.array((-6.95,2.2)); d1=np.full(f.X.shape,99.,np.float32); d2=d1.copy()
for p in g: d=np.hypot(f.X-p[0],f.Y-p[1]); d2=np.minimum(d2,np.maximum(d,d1)); d1=np.minimum(d1,d)
edge=d2-d1; f.f=np.maximum(f.Z-.055-.03*np.sin(g.sum()+f.X*2)*np.cos(f.Y*2),.075-edge*.5); f.f=np.maximum(f.f,-.1-f.Z); hole=np.maximum(np.abs(f.X-3.2)-1.25,np.abs(f.Y-9.6)-1.25); f.f=np.maximum(f.f,-hole); f.lumps(.008,.06); L=[f.done('c','crust',9000)]
bm=bmesh.new(); xs=[-6.95,1.95,4.45,6.95]; ys=[2.2,8.35,10.85,13.9]
for i in range(3):
    for j in range(3):
        if i==1 and j==1: continue
        bm.faces.new([bm.verts.new((x,y,.018)) for x,y in((xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1]))])
me=bpy.data.meshes.new('lava'); bm.to_mesh(me); o=bpy.data.objects.new('lava',me); sc.collection.objects.link(o); L.append(flat(o,'lava')); L+=[rock((x,y,.1),(r,r*.9,r*.8),'crust',260) for x,y,r in((-5.9,12.8,.8),(-6.2,4.2,.5),(5.9,12.9,.75),(-1.5,12.9,.5))]
for x,y in((-4.4,5.2),(-2.6,9.2),(1.2,6.0),(4.9,6.6)): L.append(lathe([(.30,.0),(.34,.10),(.28,.22),(.33,.30),(.33,.36),(.25,.36),(.23,.26)],'iron',(x,y,.02))); L.append(lathe([(.02,.27),(.22,.27),(.12,.30)],'lava',(x,y,.02),16))
join('env2',L)
# ---------- 3: ice
f=F((-6.95,2.2,-.08),(6.95,13.9,.14),.06); f.f=np.minimum(f.f,f.Z-.03-.012*np.sin(f.X*1.7)*np.sin(f.Y*1.4)); f.f=np.maximum(f.f,-.06-f.Z); f.f=np.maximum(f.f,-np.maximum(np.abs(f.X-3.2)-1.2,np.abs(f.Y-9.6)-1.2)); L=[f.done('i','ice',2600)]
for x,y,s in((-5.7,12.5,1.5),(-5.9,5.0,1.0),(5.9,12.8,1.3),(-1.2,12.9,1.1),(-3.4,8.8,.7),(6.2,7.2,.9)):
    for k in range(7): a=k*2.4; r=s*.16*k**.5; L.append(crystal((x+r*C(a),y+r*S(a),-.05),(x+r*C(a)*2.6,y+r*S(a)*2.6,s*random.uniform(.55,1.2)*(1-.06*k)),s*random.uniform(.11,.19),'ice'))
L+=[rock((x,y,.05),(r*1.2,r,r*.55),'snow',300,.03) for x,y,r in((-4.8,11.4,.7),(4.8,11.9,.6),(-6.1,6.1,.6),(.1,12.6,.6))]
for i in range(26): x,y=random.uniform(-6.6,6.6),random.choice((random.uniform(12.4,13.8),random.uniform(2.3,2.9))); L.append(crystal((x,y,6.2),(x,y,6.2-random.uniform(.4,1.4)),random.uniform(.05,.12),'ice'))
join('env3',L)
# ---------- 4: water: weed, coral and stones under it (the water itself is one sheet called env4b)
L=[rock((x,y,.05),(r,r*.9,r*.7),'moss',300) for x,y,r in((-5.4,12.2,.9),(-6.0,5.0,.6),(5.8,12.6,.8),(-1.6,12.6,.55),(-3.2,7.4,.45))]
for i in range(60):
    x,y=random.uniform(-6.5,6.5),random.uniform(3,13.5)
    if not free(x,y) or (abs(x)<2.2 and y<11): continue
    h=random.uniform(.5,1.3); w=random.uniform(.03,.05); L.append(tube([(x+.10*S(k*1.3+i)*k/3,y+.09*C(k*1.1+i)*k/3,h*k/6) for k in range(7)],[w*(1-k/7.5) for k in range(7)],'weed',6))
for x,y in((-4.6,11.2),(4.9,12.0),(-5.8,6.2)):
    for k in range(9): a=k*2.4; b=(x+.18*C(a),y+.18*S(a)); L.append(tube([(b[0]+.16*C(a)*j/4,b[1]+.16*S(a)*j/4,.62*j/4*(.6+.4*S(k*3))) for j in range(5)],[.055,.05,.045,.05,.06],'coral',8))
join('env4',L); bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=40,y_segments=34,size=1); me=bpy.data.meshes.new('w'); bm.to_mesh(me); o=bpy.data.objects.new('w',me); o.scale=(6.95,5.85,1); o.location=(0,8.05,0); sc.collection.objects.link(o); join('env4b',[flat(o,'water')])
# ---------- 5: electricity: four big coils and plates on the floor
L=[]
for x,y in((-5.4,11.6),(-5.4,4.6),(5.4,12.2),(5.6,6.6)):
    L+=[lathe([(.62,0),(.62,.10),(.50,.16),(.42,.40),(.16,.42)],'iron',(x,y,0)),lathe([(.15,.40),(.15,2.1),(.10,2.14)],'dark',(x,y,0),18),tube([(x+.19*C(k*tau/14),y+.19*S(k*tau/14),.5+k*.0072) for k in range(14*15)],.017,'copper',5),tube([(x+.52*C(k*tau/14*2),y+.52*S(k*tau/14*2),.30+k*.012) for k in range(26)],.03,'copper',6)]
    bpy.ops.mesh.primitive_torus_add(major_radius=.40,minor_radius=.15,major_segments=36,minor_segments=14,location=(x,y,2.28)); L.append(flat(bpy.context.object,'steel')); L.append(ball((x,y,2.55),.15,'steel',sub=(20,12)))
for x,y in((-2.6,5.6),(-2.6,9.6),(.4,7.6),(.2,11.6)):
    o=lathe([(.75,.0),(.75,.03),(.68,.045)],'steel',(x,y,.004),8); L.append(o); L+=[ball((x+.55*C(a),y+.55*S(a),.05),.045,'copper',sub=(10,6)) for a in[k*tau/8+tau/16 for k in range(8)]]
join('env5',L)
# ---------- small versions for the cells down the corridor (7 x 5.6 metres, middle at the origin)
join('cell1',[rock((x,y,.2),(r,r*.9,r*z),'rock',360) for x,y,r,z in((2.2,1.5,.95,1.5),(1.2,1.9,.7,1.0),(2.9,.4,.6,.9),(-2.4,1.7,.7,.8),(-2.9,-1.0,.4,.7))]+[rock((1.55+.5*S(i*2.4),.75+.3*C(i*1.7),.35+.16*i),(.08,.07,.06),'hold%d'%(i%3),50,.02,.02) for i in range(7)])
f=F((-3.6,-2.8,-.1),(3.6,2.8,.14),.05); g=rng.random((22,2))*np.array((7.2,5.6))+np.array((-3.6,-2.8)); d1=np.full(f.X.shape,99.,np.float32); d2=d1.copy()
for p in g: d=np.hypot(f.X-p[0],f.Y-p[1]); d2=np.minimum(d2,np.maximum(d,d1)); d1=np.minimum(d1,d)
f.f=np.maximum(np.maximum(f.Z-.055,.075-(d2-d1)*.5),-.09-f.Z); f.lumps(.008,.06); bm=bmesh.new(); bm.faces.new([bm.verts.new((x,y,.018)) for x,y in((-3.6,-2.8),(3.6,-2.8),(3.6,2.8),(-3.6,2.8))]); me=bpy.data.meshes.new('lv'); bm.to_mesh(me); o=bpy.data.objects.new('lv',me); sc.collection.objects.link(o)
join('cell2',[f.done('c','crust',2600),flat(o,'lava')]+[lathe([(.30,.0),(.34,.10),(.28,.22),(.33,.36),(.25,.36),(.23,.26)],'iron',(x,y,.02),18) for x,y in((-2.6,1.7),(2.7,1.5))]+[lathe([(.02,.27),(.22,.27),(.12,.30)],'lava',(x,y,.02),12) for x,y in((-2.6,1.7),(2.7,1.5))])
L=[]
for x,y,s in((-2.6,1.8,1.0),(2.5,1.9,1.25),(.2,2.3,.7),(3.0,-1.2,.5)):
    for k in range(6): a=k*2.4; r=s*.16*k**.5; L.append(crystal((x+r*C(a),y+r*S(a),-.05),(x+r*C(a)*2.4,y+r*S(a)*2.4,s*random.uniform(.6,1.2)),s*random.uniform(.11,.18),'ice'))
join('cell3',L+[rock((x,y,.03),(r*1.2,r,r*.5),'snow',240,.03) for x,y,r in((-1.6,2.0,.6),(1.5,2.1,.5),(-3.0,.2,.5))])
L=[tube([(x+.10*S(k*1.3+i)*k/3,y+.09*C(k*1.1+i)*k/3,h*k/6) for k in range(7)],[.04*(1-k/7.5) for k in range(7)],'weed',6) for i,(x,y,h) in enumerate([(random.uniform(-3.3,3.3),random.uniform(1.0,2.6),random.uniform(.5,1.1)) for _ in range(16)])]
bm=bmesh.new(); bm.faces.new([bm.verts.new((x,y,.34)) for x,y in((-3.75,-2.95),(3.75,-2.95),(3.75,2.95),(-3.75,2.95))]); me=bpy.data.meshes.new('w2'); bm.to_mesh(me); o=bpy.data.objects.new('w2',me); sc.collection.objects.link(o); join('cell4',L+[rock((-2.4,1.8,.05),(.6,.5,.4),'moss',240),rock((2.6,1.6,.05),(.5,.5,.4),'moss',240)]); join('cell4w',[flat(o,'water')])
L=[]
for x,y in((-2.6,1.7),(2.6,1.7)): L+=[lathe([(.42,0),(.42,.08),(.30,.28),(.12,.30)],'iron',(x,y,0),20),lathe([(.10,.28),(.10,1.5),(.07,1.53)],'dark',(x,y,0),14),tube([(x+.13*C(k*tau/12),y+.13*S(k*tau/12),.36+k*.0095) for k in range(12*10)],.015,'copper',5),ball((x,y,1.72),.24,'steel',sub=(20,12))]
join('cell5',L)
# ---------- the injector: a pistol with a parasite in a glass jar on top and three needles. Points along -Y like the other guns
def ax(o,y=0,z=0,x=0): o.data.transform(Matrix.Rotation(math.pi/2,4,'X')); o.data.transform(Matrix.Translation((x,y,z))); return o
L=[ax(lathe([(.030,-.16),(.036,-.15),(.036,.10),(.044,.11),(.044,.15),(.026,.18),(.020,.26)],'steel',seg=22),0,.02),ax(lathe([(.050,-.115),(.056,-.108),(.056,-.085),(.050,-.08)],'copper',seg=22),0,.105),ax(lathe([(.050,.08),(.056,.085),(.056,.108),(.050,.115)],'copper',seg=22),0,.105)]
L+=[ax(lathe([(.007,.25),(.007,.30),(.0035,.31),(.0015,.44)],'steel',seg=8),0,.02+.013*C(k*tau/3),.013*S(k*tau/3)) for k in range(3)]+[ax(lathe([(.030,.200),(.034,.206),(.030,.212)],'copper',seg=18),-.0,.02),ax(lathe([(.029,.225),(.032,.230),(.029,.235)],'copper',seg=18),-.0,.02)]
L+=[tube([(0,.055+.012*k,-.005-.026*k) for k in range(7)],[.024+.003*S(k*.9) for k in range(7)],'dark',12),tube([(0,.0+.030*C(a),-.040+.026*S(a)) for a in[math.pi*(k/9+1) for k in range(10)]],.0045,'steel',6),tube([(0,-.012,-.018),(0,-.020,-.036),(0,-.010,-.052)],.005,'copper',6)]
L+=[tube([(.03+.02*S(k*.5),.13-.012*k*.9,.02+.085*S(k*math.pi/11)) for k in range(12)],.008,'copper',8),lathe([(.024,0),(.026,.004),(.026,.012),(.022,.014)],'steel',(-.0,.13,.055),18)]
join('injector',L); join('injectorglass',[ax(lathe([(.048,-.10),(.050,-.09),(.050,.09),(.048,.10)],'ice',seg=24),0,.105)])
L=[]
for s in(-1,1): L+=[tube([(s*.10,0,0),(s*.10,0,.14),(s*.10,-.02,.17)],.010,'dark',8),tube([(s*.10,-.05,.185),(s*.10,-.02,.165),(s*.10,.03,.185)],.009,'dark',8)]
join('injstand',L)
# ---------- the panel you choose them on, and a pen for the bubbles
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.03,0)); o=bpy.context.object; o.scale=(1.16,.06,1.02); act(o); bpy.ops.object.transform_apply(scale=True); m=o.modifiers.new('b','BEVEL'); m.width=.018; m.segments=3; bpy.ops.object.modifier_apply(modifier='b'); L=[flat(o,'iron')]+[ball((sx*.545,-.004,sz*.475),.017,'copper',sub=(10,6)) for sx in(-1,1) for sz in(-1,1)]; join('envboard',L)
print('tris',sum(len(p.vertices)-2 for o in keep for p in o.data.polygons)); [sc.collection.objects.unlink(o) for o in list(sc.collection.objects) if o not in keep]
os.makedirs(OUT,exist_ok=True); [o.select_set(True) for o in keep]; bpy.ops.export_scene.gltf(filepath=OUT+'/enclose.glb',export_format='GLB',export_yup=True,export_apply=True,export_materials='EXPORT',export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_animations=False)
