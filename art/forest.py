"""The woods behind the neighborhood, and the graveyard on the other side. usage: python forest.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(31); HH=14; setup(HH,[(-16,16,-2,74)],0)
PATH=lambda y:2.6*math.sin(y*.13)*min(1,max(0,(46-y)/10))*min(1,y/6)           # where the trail runs
def ground(m,a,b,c,d,s=4,z=0,bump=0):
    nx,ny=round((b-a)/s),round((d-c)/s); bm=bmesh.new(); g=[[bm.verts.new((a+(b-a)*i/nx,c+(d-c)*j/ny,z)) for j in range(ny+1)] for i in range(nx+1)]
    [bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1])) for i in range(nx) for j in range(ny)]; finish(bm,m)
ground('grass',-16,16,-2,74); bm=bmesh.new(); P=[]
for k in range(57): y=-2+k*1.0; w=.95+.2*math.sin(k*1.7); P.append((bm.verts.new((PATH(y)-w,y,.012)),bm.verts.new((PATH(y)+w,y,.012))))
[bm.faces.new((p[0],p[1],q[1],q[0])) for p,q in zip(P,P[1:])]; finish(bm,'mud')
def pine(x,y,s,lit=True):
    tube([(x,y,-.1),(x+random.uniform(-.1,.1),y,3*s),(x+random.uniform(-.2,.2),y,8.5*s)],lambda t:.24*s*(1-.85*t),'bark',8)
    for k in range(5): z=(2.6+k*1.25)*s; r=(1.9-.32*k)*s; bm=bmesh.new(); n=11; top=bm.verts.new((x,y,z+1.9*s)); ring=[bm.verts.new((x+r*(1.15 if i%2 else .72)*math.cos(i*math.tau/n+k),y+r*(1.15 if i%2 else .72)*math.sin(i*math.tau/n+k),z-(.35 if i%2 else 0)*s+random.uniform(-.1,.1))) for i in range(n)]; mid=bm.verts.new((x,y,z+.35*s)); [bm.faces.new((ring[i],ring[(i+1)%n],top)) for i in range(n)]; [bm.faces.new((ring[(i+1)%n],ring[i],mid)) for i in range(n)]; finish(bm,'leaf')
def dead(x,y,s):
    r0=random.random()*6; tube([(x,y,-.1),(x+.1*s,y,1.6*s),(x-.15*s,y+.1,3.2*s),(x+.1,y,5.2*s)],lambda t:.21*s*(1-.8*t),'bark',9)
    for k in range(6): a=r0+k*2.3; z=(1.7+k*.5)*s; L=(1.5-.12*k)*s; c,q=math.cos(a),math.sin(a); tube([(x,y,z),(x+c*L*.5,y+q*L*.5,z+.35*s),(x+c*L,y+q*L,z+.25*s+.3*(k%2))],lambda t:.065*s*(1-.85*t),'bark',6); tube([(x+c*L*.5,y+q*L*.5,z+.35*s),(x+c*L*.7-q*.4,y+q*L*.7+c*.4,z+.8*s)],lambda t:.03*s*(1-.8*t),'bark',5)
T=[]; tries=0
while len(T)<98 and tries<9000:
    tries+=1; x,y=random.uniform(-15,15),random.uniform(-1.5,49)
    if abs(x-PATH(y))<1.75+.5*random.random() or any((x-a)**2+(y-b)**2<2.7 for a,b in T): continue
    T.append((x,y)); near=abs(x-PATH(y))<6; s=random.uniform(.8,1.25); (dead if near and random.random()<.55 else pine)(x,y,s); r=.24*s; col(x-r,x+r,y-r,y+r,0,6)
for x in range(-15,16,2): pine(x+random.random(),-1.9 if abs(x)>2 else -1.95,1.1) if abs(x)>2 else None; pine(x+random.random(),73.6,1.2)
for y in range(50,74,2): [pine(s*(14.6+random.random()),y,1.15) for s in(-1,1)]
for i in range(26): y=random.uniform(1,48); x=PATH(y)+random.choice((-1,1))*random.uniform(1.5,3); random.random()<.5 and blob((x,y,.1),(random.uniform(.2,.5),random.uniform(.2,.5),.22),'moss',.3,2,i) or blob((x,y,.12),(.4,.35,.3),'leaf',.35,2,i)
tube([(PATH(21)-3.4,20.6,.22),(PATH(21),21,.3),(PATH(21)+2.8,21.6,.24)],.2,'bark',10); col(PATH(21)-3.4,PATH(21)+2.8,20.8,21.4,0,.42)      # fallen trunk to climb over
for q in((-16.3,-16,-2,74),(16,16.3,-2,74),(-16,16,73,73.3),(-16,-1.8,-2,-1.7),(1.8,16,-2,-1.7),(-16,16,-3.4,-3.1)): col(*q,0,HH)
# the graveyard
G0,G1,GX=51,70,11
def fence(x0,y0,x1,y1):
    L=math.hypot(x1-x0,y1-y0); p=place(x0,y0,math.atan2(y1-y0,x1-x0)); n=round(L/.22); [box(0,L,-.015,.015,z,z+.04,'dark',0,p) for z in(.25,1.35)]
    for i in range(n): u=(i+.5)*L/n; box(u-.011,u+.011,-.011,.011,.03,1.6,'dark',0,p); lathe([(.024,1.6),(.001,1.72)],'dark',p@M.Translation((u,0,0)),4)
    k=0
    while k<=L+.01: box(k-.14,k+.14,-.14,.14,0,1.8,'stone',.02,p); box(k-.18,k+.18,-.18,.18,1.8,1.9,'stone',.02,p); k+=L/max(1,round(L/3.6))
    pcol(p,0,L,-.08,.08,0,9)
fence(-GX,G0,-1.3,G0); fence(1.3,G0,GX,G0); fence(-GX,G0,-GX,G1); fence(GX,G0,GX,G1); fence(-GX,G1,GX,G1)
for s in(-1,1): q=place(s*1.25,G0,.9 if s<0 else math.pi-1.3); [box(u-.012,u+.012,-.012,.012,.08,1.7+.25*math.sin(u*2.6),'dark',0,q) for u in[.08+k*.14 for k in range(8)]]; [box(0,1.1,-.014,.014,z,z+.05,'dark',0,q) for z in(.2,1.3)]
pipe((-1.3,G0,2.7),(1.3,G0,2.7),.03,'dark'); [box(*sorted((s*1.27,s*1.33)),G0-.03,G0+.03,0,2.7,'dark',.005) for s in(-1,1)]; anchor('gate',place(0,G0-.02,0,2.95))
def stone(x,y,k,t):
    p=place(x,y,random.uniform(-.12,.12))@M.Rotation(t,4,'X')@M.Rotation(random.uniform(-.08,.08),4,'Y'); B=bx(p)
    if k==0:
        bm=bmesh.new(); pts=[(-.32,0),(.32,0),(.32,.7)]+[(.32*math.cos(a),.7+.26*math.sin(a)) for a in[math.pi*i/9 for i in range(1,9)]]+[(-.32,.7)]; F=[bm.verts.new((a,-.07,b)) for a,b in pts]; K=[bm.verts.new((a,.07,b)) for a,b in pts]; bm.faces.new(F); bm.faces.new(K[::-1]); [bm.faces.new((F[(i+1)%len(pts)],F[i],K[i],K[(i+1)%len(pts)])) for i in range(len(pts))]; finish(bm,'stone',p)
    elif k==1: B(-.08,.08,-.07,.07,0,1.25,m='stone',b=.015); B(-.36,.36,-.065,.065,.72,.88,m='stone',b=.015)
    else: B(-.36,.36,-.09,.09,0,.55,m='stone',b=.03); B(-.42,.42,-.14,.14,0,.12,m='stone',b=.02)
    blob((x,y-1.1,-.03),(.42,.95,.14),'mud',.2,2,x); col(x-.34,x+.34,y-.12,y+.12,0,1)
S=[]
for r,y in enumerate((54.4,57.4,60.4,63.4)):
    for c,x in enumerate((-8.8,-6.4,-4,4,6.4,8.8)):
        if (r,c)==(2,1): continue
        S.append((x+random.uniform(-.25,.25),y+random.uniform(-.2,.2)))
for i,(x,y) in enumerate(S): stone(x,y,(0,0,1,2)[i%4],random.uniform(-.14,.14)); anchor(f'stone{i}',place(x,y-.10,0,.62))
# the open grave
gx,gy=-6.4,59.3
for a in((-.62,-.5,-1.15,1.15),(.5,.62,-1.15,1.15),(-.62,.62,-1.25,-1.13),(-.62,.62,1.13,1.25)): box(gx+a[0],gx+a[1],gy+a[2],gy+a[3],.0,.07,'mud',.03)
box(gx-.5,gx+.5,gy-1.13,gy+1.13,.013,.016,'dark',0); anchor('grave',place(gx,gy,0,.02)); blob((gx+1.35,gy,.1),(.5,1.1,.5),'mud',.3,3,7); tube([(gx+1.2,gy+.5,.4),(gx+1.5,gy+.3,1.5)],.018,'wood',8); box(-.1,.1,-.02,.02,-.28,0,'metal',.01,M.Translation((gx+1.2,gy+.5,.45))@M.Rotation(-.2,4,'Y')); col(gx+.95,gx+1.8,gy-1,gy+1,0,.45); stone(gx,gy+1.45,0,-.05); anchor('mine',place(gx,gy+1.36,0,.62))
# the crypt
p=place(0,68.2); B=bx(p); B(-2.1,2.1,-1.6,1.6,0,.25,m='stone',b=.03); B(-1.9,1.9,-1.3,1.5,.25,2.7,m='stone',b=.02); B(-2.2,2.2,-1.7,1.6,2.7,2.95,m='stone',b=.04); B(-.65,.65,-1.36,-1.25,.25,2.1,m='dark',b=.01); [lathe([(.17,.25),(.13,.35),(.12,2.55),(.18,2.7)],'stone',p@M.Translation((s*1.6,-1.5,0)),14) for s in(-1,1)]; bm=bmesh.new(); v=[bm.verts.new(q) for q in((-2.2,-1.7,2.95),(2.2,-1.7,2.95),(0,-1.7,3.9),(-2.2,1.6,2.95),(2.2,1.6,2.95),(0,1.6,3.9))]; [bm.faces.new([v[i] for i in f]) for f in((0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5))]; finish(bm,'stone',p); pcol(p,-2.1,2.1,-1.7,1.6,0,4)
dead(8.9,66.6,1.15); dead(-9.3,67.4,1); col(8.7,9.1,66.4,66.8,0,5); col(-9.5,-9.1,67.2,67.6,0,5)
for x,y in((-1.9,G0-.6),(1.9,G0-.6),(-2.9,66.2),(2.9,66.2),(gx-1.1,gy+1.1)): lathe([(.09,0),(.09,.03),(.07,.05),(.07,.22),(.09,.25),(.03,.32)],'dark',place(x,y),8); lathe([(.05,.06),(.055,.2)],'glowwarm',place(x,y),8); point(x,y,.42,30,(1,.55,.22),.05)
[point(PATH(y)+s*.9,y,2.6,34,(.42,.58,.95),.6) for y,s in((2,1),(10,-1),(18,1),(27,-1),(36,1),(44,-1))]; point(0,60,6,160,(.42,.56,.95),1.5)
l=bpy.data.lights.new('m','SUN'); l.energy=.10; l.color=(.5,.62,1); l.angle=.1; o=bpy.data.objects.new('m',l); o.rotation_euler=(.55,.4,0); sc.collection.objects.link(o); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.018,.032,1)
def far_pine():                                          # one cheap tree, copied all around the neighborhood
    lathe([(.22,0),(.10,5)],'bark',M(),6)
    for k in range(4): z=1.7+k*1.7; r=2.0-.42*k; bm=bmesh.new(); n=9; top=bm.verts.new((0,0,z+2.5)); ring=[bm.verts.new((r*(1.12 if i%2 else .76)*math.cos(i*math.tau/n+k),r*(1.12 if i%2 else .76)*math.sin(i*math.tau/n+k),z-(.3 if i%2 else 0))) for i in range(n)]; [bm.faces.new((ring[i],ring[(i+1)%n],top)) for i in range(n)]; finish(bm,'leaf')
solo('farpine',far_pine)
export('forest')
