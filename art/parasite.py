"""Pieces that every parasite is put together from, and the hippopotamus. The game picks pieces by their genes, so there are millions of parasites.
Each piece is sculpted (a distance field turned into a mesh), thinned out, and painted with its own shadows. usage: python parasite.py OUTDIR
Blender space: a parasite looks along -Y, legs run along +X, one unit long."""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Vector, Matrix
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter
OUT=sys.argv[1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; rng=np.random.default_rng(4); mats={}
def mat(n):
    if n not in mats: mats[n]=bpy.data.materials.new(n)
    return mats[n]
class F:                                              # a block of space to sculpt in
    def __init__(s,lo,hi,h):
        s.lo,s.h=np.array(lo,float),h; ax=[np.arange(lo[i],hi[i]+h,h,dtype=np.float32) for i in range(3)]; s.X,s.Y,s.Z=np.meshgrid(*ax,indexing='ij'); s.f=np.full(s.X.shape,9.,np.float32)
    def ell(s,c,r): x,y,z=s.X-c[0],s.Y-c[1],s.Z-c[2]; a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return a*(a-1)/b
    def cap(s,a,b,ra,rb): a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((s.X-a[0])*d[0]+(s.Y-a[1])*d[1]+(s.Z-a[2])*d[2])/(d@d),0,1); return np.sqrt((s.X-a[0]-t*d[0])**2+(s.Y-a[1]-t*d[1])**2+(s.Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
    def add(s,g,k=.05): q=np.maximum(k-np.abs(s.f-g),0)/k; s.f=np.minimum(s.f,g)-q*q*k/4; return s
    def cut(s,g,k=.03): a=-s.f; q=np.maximum(k-np.abs(a-g),0)/k; s.f=-(np.minimum(a,g)-q*q*k/4); return s
    def lumps(s,amt,size): n=gaussian_filter(rng.standard_normal(s.f.shape).astype(np.float32),size/s.h); s.f=s.f+n/n.std()*amt; return s
    def done(s,name,m,tris):
        f=np.pad(s.f,1,constant_values=1.); v,t,_,_=marching_cubes(f,0,spacing=(s.h,)*3); v=v+s.lo-s.h; g=gaussian_filter(s.f,.035/s.h)-gaussian_filter(s.f,.008/s.h)
        me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],t[:,::-1].tolist()); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(me)
        if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
        bm.to_mesh(me); bm.free(); act(o); d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,tris/len(me.polygons)); bpy.ops.object.modifier_apply(modifier='d'); me=o.data; me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); I=np.clip(((P-s.lo)/s.h).round().astype(int),0,np.array(s.f.shape)-1); c=g[I[:,0],I[:,1],I[:,2]]; c=c/(np.abs(c).std()+1e-6); shade=np.clip(.80+.20*c,.28,1.12)
        me.color_attributes.new('Color','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([shade]*3+[np.ones(len(P))]).astype(np.float32).ravel()); uv(me); me.materials.append(mat(m)); return o
def act(o,*more): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in(o,)+more]; bpy.context.view_layer.objects.active=o
def uv(me,s=.45):
    u=me.uv_layers.new(name='uv')
    for p in me.polygons:
        n=[abs(q) for q in p.normal]
        for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; u.data[li].uv=((c.x,c.y) if n[2]>=max(n[:2]) else (c.y,c.z) if n[0]>n[1] else (c.x,c.z))[0]/s,((c.x,c.y) if n[2]>=max(n[:2]) else (c.y,c.z) if n[0]>n[1] else (c.x,c.z))[1]/s
def flat(o,m,shade=1.):
    me=o.data; act(o); bpy.ops.object.transform_apply(); bpy.ops.object.shade_smooth(); me.color_attributes.new('Color','FLOAT_COLOR','POINT').data.foreach_set('color',[shade,shade,shade,1.]*len(me.vertices))
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    uv(me); me.materials.clear(); me.materials.append(mat(m)); return o
def ball(c,r,m,s=(1,1,1),sub=(14,9)): bpy.ops.mesh.primitive_uv_sphere_add(segments=sub[0],ring_count=sub[1],radius=r,location=c); o=bpy.context.object; o.scale=s; return flat(o,m)
def spike(a,b,r,m,seg=8,bend=(0,0,0),n=5):            # a curved tooth or thorn
    a,b,w=Vector(a),Vector(b),Vector(bend); bm=bmesh.new(); R=[]
    for i in range(n):
        t=i/n; p=a.lerp(b,t)+w*math.sin(t*math.pi/2)*t; d=(b-a+w*t).normalized(); q=d.to_track_quat('Z','Y'); R.append([bm.verts.new(p+q@Vector((r*(1-t)**.8*math.cos(j*math.tau/seg),r*(1-t)**.8*math.sin(j*math.tau/seg),0))) for j in range(seg)])
    tip=bm.verts.new(b+w); [bm.faces.new((A[j],A[(j+1)%seg],B[(j+1)%seg],B[j])) for A,B in zip(R,R[1:]) for j in range(seg)]; [bm.faces.new((R[-1][j],R[-1][(j+1)%seg],tip)) for j in range(seg)]; bm.faces.new(R[0][::-1]); me=bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('s',me); sc.collection.objects.link(o); return flat(o,m)
def join(name,L): act(*L); (bpy.ops.object.join() if len(L)>1 else 0); o=bpy.context.object; o.name=o.data.name=name; keep.append(o); return o
keep=[]; S=math.sin; C=math.cos; tau=math.tau
# ---------- six bodies. All about one unit long, middle at the origin
b=F((-.62,-.72,-.5),(.62,.72,.55),.016); b.add(b.ell((0,0,0),(.44,.50,.34)),.1); [b.add(b.ell((.30*S(i*2.4),.34*C(i*2.4),.14+.05*S(i)),(.15,.15,.13)),.07) for i in range(9)]; b.lumps(.006,.03); join('body0',[b.done('b','skin',2600)])          # a sack
b=F((-.55,-.80,-.42),(.55,.80,.48),.016); b.add(b.ell((0,-.30,.0),(.30,.34,.26)),.1).add(b.ell((0,.32,.05),(.40,.42,.34)),.06); [b.cut(b.cap((-.5,y,.42),(.5,y,.42),.05,.05),.05) for y in(.12,.30,.48,.64)]; b.add(b.cap((0,-.05,.22),(0,-.42,.20),.07,.05),.08).lumps(.004,.02); join('body1',[b.done('b','skin',2600)])          # a beetle
b=F((-.42,-1.05,-.42),(.42,1.05,.42),.017); [b.add(b.ell((.05*S(i*1.3),-.74+.25*i,.0+.03*C(i*2)),(.27-.018*abs(i-2),.19,.25-.016*abs(i-2))),.05) for i in range(7)]; b.lumps(.004,.02); join('body2',[b.done('b','skin',2600)])          # a worm
b=F((-.66,-.62,-.62),(.66,.62,.62),.017); b.add(b.ell((0,0,0),(.42,.40,.42)),.1); [b.add(b.cap((0,0,0),(.62*S(a_)*C(e),.55*C(a_)*C(e),.55*S(e)),.10,.035),.10) for a_,e in[(i*1.05,.5*S(i*2.1)) for i in range(6)]]
for i in range(16): t_,p_=i*2.399,math.acos(1-2*(i+.5)/16); b.cut(b.ell((.44*S(p_)*C(t_),.42*S(p_)*S(t_),.44*C(p_)),(.06,.06,.06)),.05)
b.lumps(.004,.02); join('body3',[b.done('b','skin',2800)])          # a virus with holes in it
b=F((-.62,-.66,-.40),(.62,.66,.66),.017); b.add(b.ell((0,.0,.06),(.46,.46,.40)),.1); [b.cut(b.cap((.0,-.62+.0*i,.34-.0*i),(0,.6,.42),.03,.03),.09)]
for i in range(15): u=i/14; [b.cut(b.cap((s*(.08+.34*u),-.42+.86*S(u*9)*.4,.44-.16*u),(s*(.14+.30*u),-.10+.86*C(u*7)*.45,.42-.12*u),.022,.022),.05) for s in(-1,1)]
b.lumps(.003,.02); join('body4',[b.done('b','skin',3000)])          # a brain
b=F((-.60,-.70,-.42),(.60,.70,.42),.017); b.add(b.ell((0,.05,.04),(.36,.55,.28)),.1); [b.add(b.cap((s*.10,-.46+.2*i,.06),(s*(.46-.05*abs(i-2)),-.36+.2*i,-.10),.055,.03),.05) for i in range(5) for s in(-1,1)]; [b.add(b.ell((0,-.48+.16*i,.27-.02*abs(i-3)),(.05,.055,.07)),.04) for i in range(7)]; b.lumps(.004,.02); join('body5',[b.done('b','skin',2800)])          # ribs on the outside
# ---------- five kinds of legs: upper and lower half, both along +X
def leg(i,up,lo): join(f'legA{i}',up); join(f'legB{i}',lo)
def fld(): return F((-.12,-.26,-.26),(1.14,.26,.26),.015)
a=fld(); a.add(a.cap((0,0,0),(1,0,0),.085,.055),.05).add(a.ell((.42,0,.03),(.26,.10,.10)),.06).add(a.ell((1,0,0),(.08,.08,.08)),.04); c=fld(); c.add(c.cap((0,0,0),(.80,0,.02),.062,.03),.05); leg(0,[a.done('a','skin',420)]+[spike((.2+.2*i,0,.07),(.27+.2*i,0,.20),.028,'claw',6) for i in range(4)],[c.done('c','skin',300),spike((.72,0,.02),(1.0,0,-.02),.045,'claw',8,(0,0,-.05))])          # insect
a=fld(); [a.add(a.ell((.05+.18*i,.02*S(i*2),.02*C(i*3)),(.12,.10,.10)),.06) for i in range(6)]; c=fld(); [c.add(c.ell((.03+.13*i,.02*S(i*2),0),(.10,.085-.009*i,.085-.009*i)),.05) for i in range(8)]; leg(1,[a.done('a','skin',420)],[c.done('c','skin',420)]+[ball((.12+.2*i,0,-.075+.012*i),.030-.004*i,'meat',(1,1,.5),(8,5)) for i in range(4)])          # tentacle
a=fld(); a.add(a.cap((0,0,0),(1,0,0),.05,.045),.03).add(a.ell((0,0,0),(.08,.08,.08)),.03).add(a.ell((1,0,0),(.085,.075,.075)),.03); c=fld(); c.add(c.cap((0,0,0),(.82,0,0),.045,.035),.03); [c.add(c.cap((.80,0,0),(1.02,.10*j,-.04),.030,.016),.02) for j in(-1,0,1)]; leg(2,[a.done('a','tooth',300)]+[ball((.5,0,0),.05,'meat',(6,.75,.75),(8,6))],[c.done('c','tooth',420)])          # bone
a=fld(); a.add(a.cap((0,0,0),(1,0,0),.10,.07),.05).add(a.ell((.4,0,.02),(.30,.13,.13)),.06); c=fld(); c.add(c.cap((0,0,0),(.74,0,0),.075,.05),.05).add(c.ell((.80,0,0),(.10,.09,.05)),.04)
for j in(-1.5,-.5,.5,1.5): c.add(c.cap((.84,.05*j,0),(1.04,.085*j,-.02),.024,.014),.02)
leg(3,[a.done('a','skin',420)],[c.done('c','skin',620)])          # arms with hands, which is worse
a=fld(); a.add(a.cap((0,0,0),(1,0,0),.07,.05),.04).add(a.ell((1,0,0),(.09,.09,.09)),.03); leg(4,[a.done('a','skin',360)],[spike((-.05,0,0),(1.02,0,-.04),.075,'claw',10,(0,0,-.10),8)]+[spike((.2+.16*i,0,-.05-.01*i),(.24+.16*i,0,-.15),.022,'tooth',6) for i in range(4)])          # blades
# ---------- eyes, looking along -Y, radius 1 (scaled in the game)
def lid(o,m,r=1.12):
    f=F((-1.5,-1.4,-1.5),(1.5,1.3,1.5),.06); f.add(f.ell((0,.25,0),(r,r,r)),.1).cut(f.ell((0,-.75,0),(.86,.95,.66)),.12).lumps(.012,.12); return f.done('l',m,360)
join('eye0',[lid(0,'skin'),ball((0,0,0),1.0,'eye',sub=(18,12)),ball((0,-.80,0),.42,'iris',(1,.55,1)),ball((0,-.98,0),.20,'pupil',(.45,.35,1.4))])
join('eye1',[ball((0,0,0),1.0,'iris',sub=(18,12)),ball((0,-.86,0),.34,'pupil',(1,.5,1)),ball((-.3,-.9,.38),.14,'eye',(1,.4,1),(8,6))])
join('eye2',[ball((.62*C(i*tau/6)*(i>0),-.1*(i>0)-.2*(i==0),.62*S(i*tau/6)*(i>0)),.40 if i else .55,'pupil' if i%2 else 'iris',sub=(10,7)) for i in range(7)])
join('eye3',[lid(0,'skin'),ball((0,0,0),1.0,'eye',sub=(18,12)),ball((0,-.80,0),.50,'pupil',(1,.5,1))])
# ---------- mouths, on the front, about one unit wide
def ring(n,r,z,l,k=.05,tw=0): return [spike((r*C(i*tau/n+tw),z,r*S(i*tau/n+tw)),(r*.45*C(i*tau/n+tw),z-l,r*.45*S(i*tau/n+tw)),k,'tooth',6) for i in range(n)]
def lips(rx,rz,k=.10): 
    f=F((-.75,-.35,-.75),(.75,.35,.75),.025); q=np.sqrt((f.X/rx)**2+(f.Z/rz)**2); f.f=np.sqrt(((q-1)*min(rx,rz))**2+(f.Y)**2)-k; f.lumps(.008,.05); return f.done('m','meat',620)
def gullet(rx,rz): return ball((0,.10,0),1,'pupil',(rx*1.02,.16,rz*1.02))
join('mouth0',[lips(.40,.40),gullet(.40,.40)]+ring(18,.36,-.02,.22,.045)+ring(13,.24,.02,.16,.035,.2))          # a round one, teeth all the way in
join('mouth1',[lips(.52,.20,.07),gullet(.52,.20)]+[spike((-.46+.92*i/11,-.05,.18*math.sqrt(max(0,1-((-.46+.92*i/11)/.55)**2))),(-.45+.90*i/11,-.10,.0),.034,'tooth',6) for i in range(12)]+[spike((-.42+.84*i/10,-.05,-.18*math.sqrt(max(0,1-((-.42+.84*i/10)/.55)**2))),(-.42+.84*i/10,-.10,-.01),.034,'tooth',6) for i in range(11)])          # a grin
join('mouth2',[gullet(.24,.26)]+[spike((s*.24,0,-.05),(s*.10,-.42,-.12),.085,'claw',10,(s*.16,0,0),8) for s in(-1,1)]+[spike((s*.12,0,-.12),(s*.03,-.22,-.18),.04,'claw',8) for s in(-1,1)]+ring(9,.20,-.02,.12,.035))          # jaws
f=F((-.8,-.55,-.8),(.8,.3,.8),.028)
for i in range(4): a_=i*tau/4+tau/8; f.add(f.cap((.14*C(a_),.05,.14*S(a_)),(.58*C(a_),-.24,.58*S(a_)),.13,.07),.05)
join('mouth3',[f.done('m','meat',900),gullet(.20,.20)]+[spike(((.18+.12*j)*C(i*tau/4+tau/8),-.10-.06*j,(.18+.12*j)*S(i*tau/4+tau/8)),((.12+.10*j)*C(i*tau/4+tau/8),-.28-.06*j,(.12+.10*j)*S(i*tau/4+tau/8)),.03,'tooth',6) for i in range(4) for j in range(4)])          # a flower
f=F((-.4,-.85,-.4),(.4,.3,.4),.024); [f.add(f.cap((0,-.10*i+.1,-.012*i*i*.4),(0,-.10*i-.02,-.012*(i+1)**2*.4),.15-.015*i,.135-.015*i),.03) for i in range(8)]; join('mouth4',[f.done('m','meat',600),spike((0,-.58,-.2),(0,-.86,-.34),.04,'tooth',8)])          # a needle
# ---------- things on the back
join('back0',[spike((.10*S(i*2.2),-.42+.14*i,-.04),(.16*S(i*2.2),-.36+.14*i,.30+.12*S(i*1.7+.5)),.065,'claw',8,(0,.10,0)) for i in range(7)])
f=F((-.6,-.7,-.4),(.6,.7,.45),.02); f.add(f.ell((0,.04,-.20),(.52,.62,.48)),.05).cut(f.ell((0,.04,-.30),(.50,.60,.46)),.02); [f.cut(f.cap((-.6,y,.36-.5*abs(y)),(.6,y,.36-.5*abs(y)),.03,.03),.05) for y in(-.35,-.1,.15,.4)]; join('back1',[f.done('m','claw',1500)])
f=F((-.55,-.6,-.2),(.55,.6,.45),.02); L=[(.33*S(i*2.4)*((i+1)/14)**.5,.42*C(i*2.4)*((i+1)/14)**.5,.12*S(i*1.9)*.4+.08,.06+.05*((i*7)%5)/5) for i in range(14)]; [f.add(f.ell((x,y,z),(r,r,r*1.1)),.03) for x,y,z,r in L]; join('back2',[f.done('m','meat',1500)]+[ball((x,y,z+r*.72),r*.55,'glow',(1,1,.8),(8,6)) for x,y,z,r in L[::2]])
f=F((-.5,-.5,-.1),(.5,.5,1.0),.026)
for i in range(6): a_=i*1.05; [f.add(f.cap((.12*C(a_)+.10*k*C(a_)*.5,.16*S(a_)+.10*k*S(a_)*.5,.13*k),(.12*C(a_)+.10*(k+1)*C(a_+.3)*.5,.16*S(a_)+.10*(k+1)*S(a_+.3)*.5,.13*(k+1)),.05-.006*k,.045-.006*k),.03) for k in range(6)]
join('back3',[f.done('m','meat',1300)])
join('back4',[spike((s*.10,-.35+.16*i,0),(s*(.34+.10*S(i)),-.25+.16*i,.42),.05,'glow',5) for i in range(5) for s in(-1,1)]+[ball((0,0,-.02),.34,'claw',(.8,1.3,.3))])          # crystals
# ---------- tails, from the origin along +Y
f=F((-.25,-.1,-.25),(.25,1.25,.75),.02); P=[(0,.16*i,.0+.018*i*i*.55) for i in range(8)]; [f.add(f.ell(P[i],(.12-.008*i,.11,.12-.008*i)),.035) for i in range(8)]; join('tail0',[f.done('m','skin',800),spike((0,1.08,.46),(0,.92,.74),.07,'claw',8,(0,-.10,0),6)])
f=F((-.3,-.1,-.3),(.3,1.2,.3),.02); [f.add(f.cap((.05*S(i*1.1),.13*i,.04*C(i)),(.05*S(i*1.1+1.1),.13*(i+1),.04*C(i+1)),.12-.012*i,.108-.012*i),.03) for i in range(8)]; join('tail1',[f.done('m','skin',600)])
f=F((-.45,-.1,-.3),(.45,1.2,.3),.022); [f.add(f.cap((s*.05,0,0),(s*(.12+.09*s2),.95+.1*s2,.06*s2),.07,.02),.03) for s in(-1,1) for s2 in(0,1,2)]; join('tail2',[f.done('m','meat',800)])
# ---------- the bulge that shows where it is under the skin
f=F((-.3,-.3,-.15),(.3,.3,.25),.018); f.add(f.ell((0,0,0),(.20,.24,.13)),.03); [f.add(f.cap((0,0,.09),(.26*C(i*1.05),.27*S(i*1.05),.0),.028,.015),.03) for i in range(6)]; join('bulge',[f.done('m','meat',700)])
# ---------- the hippopotamus. Two metres long, feet at z=0, looks along -Y
h=F((-.72,-1.75,-.02),(.72,1.25,1.55),.024); h.add(h.ell((0,.18,.80),(.60,.92,.52)),.1).add(h.ell((0,-.58,.88),(.46,.50,.44)),.15); [h.add(h.cap((s*.34,y,.60),(s*.36,y-.02,.10),.20,.155),.10) for s in(-1,1) for y in(-.42,.72)]
[h.add(h.ell((s*.36+.075*j,y-.14,.07),(.055,.075,.065)),.03) for s in(-1,1) for y in(-.42,.72) for j in(-1,0,1)]; h.f=np.maximum(h.f,.012-h.Z); h.add(h.cap((0,1.02,1.0),(0,1.18,.72),.055,.035),.06)
HD=(0,-1.02,1.06); h.add(h.ell((0,-.95,1.10),(.32,.36,.30)),.14).cut(h.ell((0,-1.52,.86),(.60,.70,.16)),.02); body=h.done('hb','hippo',7000)
q=F((-.62,-1.95,.62),(.62,-.70,1.66),.021); q.add(q.ell((0,-1.10,1.18),(.29,.34,.24)),.1).add(q.ell((0,-1.50,1.12),(.38,.32,.23)),.14); [q.add(q.ell((s*.20,-1.62,1.29),(.12,.13,.10)),.06).cut(q.ell((s*.20,-1.74,1.37),(.045,.05,.035)),.025).add(q.ell((s*.19,-1.02,1.38),(.085,.095,.085)),.05).add(q.ell((s*.24,-.84,1.42),(.055,.045,.075)),.03) for s in(-1,1)]; q.f=np.maximum(q.f,(1.02+.0*q.Y)-q.Z); head=q.done('hh','hippo',4200)
j=F((-.62,-1.90,.55),(.62,-.75,1.10),.022); j.add(j.ell((0,-1.40,.94),(.36,.40,.17)),.1).add(j.cap((-.18,-1.05,.98),(.18,-1.05,.98),.12,.12),.1); j.f=np.maximum(j.f,j.Z-1.0); jaw=j.done('hj','hippo',2200)
def tusk(x,y,z,up,r=.045): return spike((x,y,z),(x*1.04,y-.05,z+up),r,'htooth',10,(0,-.03,0),6)
join('hippo_body',[body]); join('hippo_head',[head,ball((0,-1.42,1.025),1,'hmouth',(.29,.32,.035))]+[ball((s*.235,-1.06,1.40),.044,'pupil') for s in(-1,1)]+[ball((s*.262,-1.085,1.415),.012,'eye',sub=(8,6)) for s in(-1,1)]+[tusk(s*.20,-1.62,1.02,-.11) for s in(-1,1)]+[tusk(s*.08,-1.70,1.02,-.08,.03) for s in(-1,1)])
join('hippo_jaw',[jaw,ball((0,-1.36,.995),1,'hmouth',(.29,.34,.045)),ball((0,-1.30,1.03),1,'hmouth',(.15,.26,.04))]+[tusk(s*.24,-1.66,.98,.24,.055) for s in(-1,1)]+[tusk(s*.08,-1.70,.98,.13,.035) for s in(-1,1)])
print('pieces',len(keep),'tris',sum(len(p.vertices)-2 for o in keep for p in o.data.polygons)); act(*keep); bpy.ops.export_scene.gltf(filepath=f'{OUT}/parasite.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
