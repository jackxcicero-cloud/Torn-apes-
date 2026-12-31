"""The Backrooms: one big yellow floor that does not make sense. Wall holes only a grub (or a monster on all fours) fits through, a tall hall with high ledges, a dark unfinished part and a red room.
usage: LM=3072 python backrooms.py TEXDIR OUTDIR SAMPLES"""
import kit; from kit import *
kit.SEG,kit.TINY=1,.005; random.seed(12); HH=3.7; TALL=7.2; L=30.0; SKIRT='butter'
WM='wallp'; F='carp'
HALL=(-12,6,-27,-9)                                  # the tall hall
DARK=(12,30,12,30); RED=(-30,-18,-30,-18)
setup(HH,[(-L,L,-L,L)],0)
inside=lambda q,x,y:q[0]<=x<=q[1] and q[2]<=y<=q[3]
def W(x0,x1,y0,y1,z0=0,z1=HH,m=None):
    cx,cy=(x0+x1)/2,(y0+y1)/2; m=m or('stone' if inside(DARK,cx,cy) else WM); box(x0,x1,y0,y1,z0,z1,m,.012 if z1-z0>1 else .006); col(x0,x1,y0,y1,z0,z1)
    if m==WM and z0<.05:
        t=.018; box(x0-t,x1+t,y0-t,y1+t,0,.13,SKIRT,.005)
T_=.14
def run(axis,at,a,b,gaps=()):                         # a wall along an axis. gaps: (position, kind) door, wide, crawl, low window, boards
    p=a; wh=dict(door=(1.6,3.05),wide=(3.4,3.15),crawl=(1.10,1.08),boards=(1.9,2.9)); tall=at_tall(axis,at,a,b); top=TALL if tall else HH
    def seg(u,v,z0=0,z1=top): 
        if v-u>.02: W(*((u,v,at-T_,at+T_) if axis=='x' else (at-T_,at+T_,u,v)),z0,z1)
    for c,k in sorted(gaps):
        w,h_=wh[k]; seg(p,c-w/2); seg(c-w/2,c+w/2,h_,top); q=place(c,at) if axis=='x' else place(at,c,R)
        if k=='crawl':                                # broken through by hand: crumbs of wall around the edge
            for i in range(11): a_=math.pi*i/10; r=random.uniform(.05,.11); blob(q@V((math.cos(a_)*.56,random.choice((-1,1))*.10,min(1.06,math.sin(a_)*1.10))),(r,.07,r*.8),'white',.3,1,i+c)
            for i in range(9): blob(q@V((random.uniform(-.8,.8),random.choice((-1,1))*random.uniform(.3,.8),.02)),(random.uniform(.04,.10),random.uniform(.04,.09),.022),'white',.3,1,i*3+c)
        elif k=='boards':
            for z,t in((.95,.06),(1.42,-.10),(1.86,.05),(2.32,-.05)): box(-1.10,1.10,-.21,-.165,-.10,.10,'plank',.006,q@M.Translation((0,0,z))@M.Rotation(t,4,'Y'))
            box(-1.35,1.35,-.26,-.215,-.10,.10,'plank',.006,q@M.Translation((0,0,1.65))@M.Rotation(.72,4,'Y')); pcol(q,-.95,.95,-.26,-.12,.86,2.7)          # low enough to crawl under
        else:
            for s in(-1,1): box(*sorted((s*w/2,s*(w/2-.05))),-.17,.17,0,h_,'plank',.006,q)
            box(-w/2,w/2,-.17,.17,h_-.05,h_,'plank',.006,q)
        p=c+w/2
    seg(p,b)
def at_tall(axis,at,a,b):
    x0,x1,y0,y1=HALL; return (axis=='x' and at in(y0,y1) and a>=x0 and b<=x1) or (axis=='y' and at in(x0,x1) and a>=y0 and b<=y1)
# ---- outside walls
for q in((-L-.3,L+.3,L,L+.3),(-L-.3,L+.3,-L-.3,-L),(-L-.3,-L,-L,L),(L,L+.3,-L,L)): W(*q)
# ---- the maze, room by room
run('x',-9,-12,6,[(-8,'wide'),(2.5,'crawl')]); run('x',-27,-12,6,[(-3,'crawl')]); run('y',-12,-27,-9,[(-22,'crawl'),(-14,'door')]); run('y',6,-27,-9,[(-23,'door'),(-12.5,'boards')])
run('x',-18,-30,-18,[(-27,'crawl'),(-21,'wide')]); run('y',-18,-30,-18,[(-24,'boards')])
run('x',12,12,30,[(15,'door'),(26,'crawl')]); run('y',12,12,30,[(16,'crawl'),(26.5,'wide')])
run('x',21,14.5,27.5,[(19,'door'),(24.5,'crawl')]); run('y',21,15,21,[(18,'crawl')]); run('y',18,23.5,30,[(26.5,'door')])
run('x',6,-27,-9,[(-24,'crawl'),(-16,'wide')]); run('y',-9,-4,14,[(1,'door'),(10.5,'crawl')]); run('y',-26.6,6,20,[(15,'crawl')]); run('x',21,-26.6,-6,[(-20,'boards'),(-12,'door')])
run('y',-6,17,30,[(25.5,'crawl')]); run('x',14,-9,3,[(-3,'crawl')]); run('y',3,5,21,[(17.5,'wide'),(8,'crawl')]); run('x',21,0,9,[(5.5,'crawl')])
run('x',0,-24,-12,[(-18,'crawl')]); run('y',-18,-11,0,[(-6,'door')]); run('x',-11,-27,-15,[(-24,'crawl')]); run('y',-24,-8,3,[(-3,'crawl')])
run('x',-3,-3,15,[(1,'door'),(10,'crawl')]); run('y',9,-18,3,[(-7,'wide'),(-15,'crawl')]); run('x',3,6,24,[(12,'crawl'),(20,'wide')]); run('y',15,-9,3,[(-5.5,'crawl')]); run('y',21,-15,6,[(-11,'door'),(0,'crawl')])
run('x',-15,12,27,[(17,'door'),(24,'crawl')]); run('y',15,-27,-15,[(-21,'crawl')]); run('x',-22,15,27,[(18.5,'boards'),(24.5,'door')]); run('y',26,-9,9,[(4,'crawl')]); run('x',-9,21,30,[(27.5,'door')]); run('x',8,15,24,[(18,'crawl')])
for x,y in((-6,-3),(-3,3),(0,8.5),(-15,3),(24,18),(12,-12),(12,6.5),(-15,24.5),(-22,26),(-2,25),(12,-24.5),(-15,-23),(-24,-14.5),(18,-6),(6,27),(24,-18.5),(-21,-5)): W(x-.45,x+.45,y-.45,y+.45)
# ---- floor and ceiling
for q in minus((-L,L,-L,L),(DARK,RED)): sheet(q,0,F)
sheet(DARK,0,'stone'); sheet(RED,0,F)
def ceiling(q,z,m='tile'): sheet(q,z,m,True)
for q in minus((-L,L,-L,L),(HALL,DARK)): ceiling(q,HH)
ceiling(HALL,TALL); ceiling(DARK,HH,'dark'); a,b,c,d=HALL
# ---- square lamps between the tiles; some are dead, one part has its own light
k=0
for x in range(-27,30,6):
    for y in range(-27,30,6):
        if inside(DARK,x,y) or inside(RED,x,y): continue
        z=TALL if inside(HALL,x,y) else HH; on=(x*7+y*5)%11>1; k+=1; box(x-.62,x+.62,y-.62,y+.62,z-.05,z,'white',.01); box(x-.54,x+.54,y-.54,y+.54,z-.062,z-.048,'glowlamp' if on else 'dark',0)
        if on: l=bpy.data.lights.new('l','AREA'); l.size=1.05; l.energy=95 if z==HH else 330; l.color=(1,.90,.62); o=bpy.data.objects.new('l',l); o.location=(x,y,z-.08); sc.collection.objects.link(o)
for x,y in((15.5,16),(20,25.5),(26,17),(26,26.5)): pipe((x,y,HH),(x,y,3.0),.012,'dark'); blob((x,y,2.95),(.06,.06,.085),'glowwarm',0,2); point(x,y,2.8,34,(1,.74,.42),.08)
for x,y in((-26,-26),(-21.5,-21.5),(-26.5,-21)): box(x-.62,x+.62,y-.62,y+.62,HH-.05,HH,'dark',.01); box(x-.54,x+.54,y-.54,y+.54,HH-.062,HH-.048,'glowred',0); point(x,y,HH-.4,95,(1,.05,.025),.4)
for x in range(-28,-18,3): tube([(x,-29.8,HH),(x+.3,-28,HH-.6),(x-.2,-26,HH-.35),(x+.4,-24,HH)],.02,'dark',5)
# ---- unfinished part: bare studs and pipes
for x in(13.5,15,16.5,22.5,24,25.5): box(x-.04,x+.04,29.6,29.9,0,HH,'plank',.004)
for y in(14,16.5,19,23,25.5,28): box(12.2,12.32,y-.04,y+.04,0,HH,'plank',.004) if abs(y-16)>1 and abs(y-26.5)>2 else 0
for x in(16,22,28): pipe((x,12.3,3.35),(x,29.8,3.35),.08)
# ---- tall hall: ledges nobody can walk up to. Crates and shelves to jump from
def ledge(x0,x1,y0,y1,z,m=WM): box(x0,x1,y0,y1,z-.3,z,m,.01); slab(x0,x1,y0,y1,z-.3,z); sheet((x0,x1,y0,y1),z+.004,F)
ledge(a+.14,a+3.0,-26.86,-17,3.6); ledge(b-3.0,b-.14,-24.5,-10.5,4.6); ledge(-6,.5,-26.86,-24.2,4.1); ledge(-7,-1,-19.5,-16.5,3.0)
for x,y in((-6.6,-19.1),(-1.4,-19.1),(-6.6,-16.9),(-1.4,-16.9)): W(x-.2,x+.2,y-.2,y+.2,0,2.7)
crate(-8.2,-21.5,1.2,.1); crate(-8.1,-21.4,1.0,-.2,1.2); crate(-8.7,-24.8,1.1,.3); crate(.7,-19.8,1.2,.2); crate(1.7,-18.9,1.2,-.1); crate(1.6,-18.9,1.1,.15,1.2)
# more high spots, for grubs who can climb: shelves over the rooms
def loft(x,y,w,d,z=2.35): box(x-w/2,x+w/2,y-d/2,y+d/2,z-.10,z,'plank',.012); slab(x-w/2,x+w/2,y-d/2,y+d/2,z-.10,z); [W(x+s*(w/2-.08)-.06,x+s*(w/2-.08)+.06,y+t*(d/2-.08)-.06,y+t*(d/2-.08)+.06,0,z-.1,'plank') for s in(-1,1) for t in(-1,1)]
loft(-28.6,1.5,2.4,3.4); crate(-26.7,.6,1.1,.2); loft(28.4,-27.2,2.8,2.6); crate(26.3,-27.4,1.1,-.1); loft(28.5,10.2,2.6,2.6); crate(26.6,10.6,1.1,.2); loft(-28.4,28.3,2.8,2.8); crate(-26.4,28.6,1.1,.1); loft(-10.6,16.8,2.4,3.0); crate(-12.6,17.2,1.1,.1); loft(10.6,18.6,2.4,2.8); crate(8.6,18.4,1.1,-.2)
# ---- things people left behind
for x,y,r in((-5,-6.3,0),(-20.5,2.5,2.2),(16.8,.3,1.2),(-10.2,27.6,3.0),(22.2,-25.8,.3),(1.2,17,1.6),(-28,-8.2,1.6)): sofa(x,y,r); pcol(place(x,y,r),-1.05,1.05,-.42,.42,0,.75)
for x,y,r in((-3.2,-5.4,.4),(10.6,-10.4,2.1),(-25,10.5,.9),(24.8,-12,2.6),(7.4,12.4,1.),(-19.5,26.8,.2),(-14.5,-7.5,2.)): chair(x,y,r)
for x,y,r in((-11,9.2,.1),(18.2,5.2,0),(-21.5,-8.2,1.5),(11.6,-19,1.6)): table(x,y,r,1.5,.8,.72); pcol(place(x,y,r),-.75,.75,-.4,.4,.6,.74)
for x,y in((28.6,-1),(28.6,.4),(-29,14.5),(-29,16),(4.4,29.3),(3,29.3)): locker(x,y,0 if y>29 else(R if x<0 else -R))
for i in range(95):                                  # ceiling tiles that came down, and paper
    x,y=random.uniform(-29,29),random.uniform(-29,29); s=random.uniform(.10,.24); bm=bmesh.new(); n=random.choice((4,4,5)); p=place(x,y,random.uniform(0,6),.006+.0004*i%.01); vs=[bm.verts.new((s*math.cos(j*math.tau/n+.3)*random.uniform(.8,1.1),s*math.sin(j*math.tau/n+.3)*random.uniform(.7,1.3),0)) for j in range(n)]; bm.faces.new(vs); finish(bm,'paper' if i%3 else 'white',p)
for i in range(16):                                  # cables across the floor
    x,y=random.uniform(-27,27),random.uniform(-27,27); a_=random.uniform(0,6); P=[(x,y,.015)]
    for j in range(7): a_+=random.uniform(-.5,.5); P.append((max(-29.5,min(29.5,P[-1][0]+.7*math.cos(a_))),max(-29.5,min(29.5,P[-1][1]+.7*math.sin(a_))),.015))
    tube(P,.012,'dark',4)
for x,y,z in((-15,9.5,1.6),(9.2,1,1.5),(-9.2,5,1.6),(21.2,-13.4,1.6),(3.2,11,1.5)): p=place(x,y,R,z) if abs(x)>-1 else 0; box(-.32,.32,-.09,.09,-.42,.42,'metal',.01,p); box(-.27,.27,-.105,.105,-.37,.37,'metal',.006,p)
def splat(x,y,s,z=.008):
    bm=bmesh.new(); n=22; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(j*math.tau/n)*(1+.35*math.sin(j*1.9+q)+.2*random.random()),y+s*math.sin(j*math.tau/n)*(1+.3*math.cos(j*1.3+q)+.2*random.random()),z)) for j in range(n)]); finish(bm,'blood')
for x,y,s in((-24,-24,.9),(-20.5,-27,.6),(-27,-28,.5),(17,22.8,.5),(-3,-13,.7),(24.6,1.6,.45)): splat(x,y,s)
export('backrooms'); f=f'{OUT}/backrooms{"" if SPP else "_plan"}.json'; q=json.load(open(f))
if not SPP:
    q['pts']=[[x,y,0] for x in np.arange(-28.5,29,2.5).tolist() for y in np.arange(-28.5,29,2.5).tolist()]
    json.dump(q,open(f,'w'))
