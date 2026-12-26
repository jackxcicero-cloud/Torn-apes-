"""The warehouse: twelve rooms for Be the Monster, and the locked room it wakes up in. usage: LM=3072 python room.py TEXDIR OUTDIR SAMPLES"""
from kit import *
import kit
kit.SEG,kit.TINY=1,.005
random.seed(4)
ROOM=[(-6,6,-7,7),(-2,2,7.3,15),(2.3,6,11,13.4),(6.3,13,-5,15),          # hall, corridor, closet, racks
 (-8,24,15.3,31),(-20,-8.3,15.3,31),                                       # loading bay, container yard
 (-20,-6.3,-7,3),(-20,-16.6,3.3,15),(-16.3,-6.3,3.3,15),(-6,-2.3,7.3,15),  # boilers, back tunnel, locker rooms, store
 (13.3,24,-5,8),(13.3,24,8.3,15),                                          # freezer, workshop
 (-2,2,-16,-11.5)]                                                         # where the monster waits
DOOR=[(-1.4,1.4,7,7.3),(6,6.3,-2,.6),(2,2.3,11,13.4),(6,6.3,11,13.4),(-1.4,1.4,15,15.3),(8.4,11.2,15,15.3),(-8.3,-8,19,22.4),(-8.3,-8,26.6,29.4),
 (-6.3,-6,-3.4,-.8),(-19.6,-17,3,3.3),(-19.6,-17,15,15.3),(-16.6,-16.3,8,10.4),(-6.3,-6,4.3,6.4),(-6.3,-6,11.4,13.4),(-2.3,-2,8.6,10.6),
 (13,13.3,-.4,2.2),(13,13.3,10,12.6),(17,19.6,8,8.3),(17,19.6,15,15.3)]
BAY=(-8,24,15.3,31); Z1,TOP=4.5,8.4
UP=[BAY,(-6,6,-7,7),(-2,2,7.3,15),(6.3,13,-5,15),(13.3,24,-5,15)]          # upstairs: offices, landing, archive, break room
UDOOR=[(-1.4,1.4,7,7.3),(-1.4,1.4,15,15.3),(8.4,11.2,15,15.3),(6,6.3,-2,.6),(13,13.3,2,4.6),(17,19.6,15,15.3)]
HOLES=[(-4,3.2,-7,-5),(7.2,8.8,9.4,11.2),(20.3,22.5,0,2)]                    # the stairs, and two holes to drop through
WALK=[(-8,24,15.3,17.5),(-8,24,28.8,31),(-8,-5.8,17.5,28.8),(21.8,24,17.5,28.8),(7,9,17.5,28.8),(19.6,21.8,26.2,28.8),(-5.8,-3.6,17.5,19.8)]
setup(4.2,ROOM+DOOR,len(ROOM)); walls(ROOM,DOOR,0,4.2,2.9); setup(4.2,ROOM+DOOR,len(ROOM))
for q in ROOM+DOOR:
    sheet(q,0,'floor')
    if q==BAY or min(q[1]-q[0],q[3]-q[2])<.4: continue
    for p in minus(q,HOLES): sheet(p,4.2,'ceil',True); slab(*p,4.2,4.5)
walls(UP,UDOOR,Z1,TOP,Z1+2.9)
for q in UP+UDOOR:
    if min(q[1]-q[0],q[3]-q[2])>.4: sheet(q,TOP,'ceil',True)
    if q!=BAY: [(sheet(p,Z1,'floor'),slab(*p,4.2,Z1)) for p in minus(q,HOLES)]
for a,b,c,d in WALK: box(a,b,c,d,4.3,Z1,'metal',0); slab(a,b,c,d,4.3,Z1)
box(-8,24,15.28,15.32,4.2,4.5,'dark',0)
for a,b,c,d in HOLES[1:]: [box(*q,4.18,4.52,'hazard',0) for q in((a-.05,a,c,d),(b,b+.05,c,d),(a,b,c-.05,c),(a,b,d,d+.05))]
[box(*q,4.18,4.5,'dark',0) for q in((-4.02,-4,-7,-5),(3.2,3.22,-7,-5),(-4,3.2,-5,-4.98))]
stairs('x',-7,-5,3.2,-4,0,Z1); rail(-4,-5,3.2,-5,Z1); rail(3.2,-7,3.2,-5,Z1); stairs('y',19.6,21.8,19,26.2,0,Z1); stairs('y',-5.8,-3.6,27,19.8,0,Z1)
for q in((-3.6,17.5,7,17.5),(9,17.5,21.8,17.5),(-5.8,28.8,7,28.8),(9,28.8,19.6,28.8),(7,17.5,7,28.8),(9,17.5,9,28.8),(19.6,26.2,19.6,28.8),(-3.6,17.5,-3.6,19.8),(21.8,17.5,21.8,26.2),(-5.8,19.8,-5.8,28.8)): rail(*q,Z1)
for D_,z in((DOOR,0),(UDOOR,Z1)):
    with up(z):
        for a,b,c,d in D_:
            navd.append(((a+b)/2,(c+d)/2,z))
            if b-a<.4: frame('x',(a+b)/2,c,d)
            else: frame('y',(c+d)/2,a,b)
navr+=[(*q,0) for q in ROOM[:-1]]+[(*q,Z1) for q in UP[1:]+WALK]
cr=['red','blue','yellow','green']
# ---- hall
locker(-3.4,6.65,0); pallet(4.9,-3.4,R,3); crate(5.2,5.9,1.1,.05); crate(4.1,6.2,.8,-.3); forklift(3.6,.6,.5)
crate(-2.6,2.4,1.2,.3); crate(-2.6,2.4,.8,.7,1.2); barrel(1.2,-3.6,'green')
# ---- corridor, closet, store
locker(1.65,9,-R); locker(-1.65,13.2,R); barrel(3,12.9,'yellow'); crate(5.2,11.7,.9,.2); rack(-5.4,9.4,R); crate(-3,14.2,1,.1); crate(-5.2,14.3,1.1,-.1); barrel(-3,7.9,'red')
# ---- racks
for y in(-3,3,6,9): rack(12.45,y,R)
for y in(-2.6,4.4,7.4): rack(9.3,y,R)
crate(7.1,14.3,1,0); barrel(12.4,14.4,'red')
# ---- loading bay: two trailers to run through and under, stacks to hide behind
def trailer(x,y,m):                                   # open at both ends
    box(x-1.25,x+1.25,y-3.4,y+3.4,.02,.16,'metal',.01); col(x-1.25,x+1.25,y-3.4,y+3.4,0,.16)
    for s in(-1,1): box(*sorted((x+s*1.3,x+s*1.2)),y-3.4,y+3.4,.1,2.75,m,.02); col(*sorted((x+s*1.3,x+s*1.2)),y-3.4,y+3.4,0,2.8)
    for s in(-1,1):
        for k in range(8): box(*sorted((x+s*1.3,x+s*1.35)),y-3.2+k*.9,y-3.1+k*.9,.15,2.7,m,.01)
    box(x-1.3,x+1.3,y-3.4,y+3.4,2.75,2.85,m,.02); col(x-1.3,x+1.3,y-3.4,y+3.4,2.75,2.85)
trailer(3,25.5,'vanw'); trailer(16.5,25.8,'blue'); trailer(-14.5,20.2,'red'); trailer(-14.2,27.2,'green'); trailer(-18.3,23.8,'yellow')
for x,y,s in((-3.4,29.6,1.3),(-2.3,29.8,1),(-6.3,17,1.2),(9.4,28.8,1.4),(10.9,29.2,1.1),(9.5,22.6,1.3),(10.7,22.9,.9),(22.6,29.4,1.4),(21.2,29.8,1),(21.8,17,1.3),(13,18.4,1.1),(-1.6,20,1.2),(12.4,21,1.3)): crate(x,y,s,random.uniform(-.2,.2)); random.random()<.5 and crate(x,y,s*.65,.3,s)
rack(6.6,30.35,0); rack(13.4,30.35,0); rack(23.4,22.5,R); forklift(7.2,19.6,2.2); forklift(12.9,28.2,-.6)
for x,y in((-7.2,24.6),(-7.4,25.3),(0,30.2),(.7,30.4),(23.2,26),(12.6,24.2),(-9.2,16.2),(-9.1,30.2),(-19.4,30.3)): barrel(x,y,random.choice(cr))
for x,y,n in((-1.4,24.2,5),(5.9,24,3),(13.2,26.6,4),(-11,24,4)): pallet(x,y,random.uniform(-.2,.2),n); pcol(place(x,y),-.6,.6,-.5,.5,0,n*.15) if n>3 else None
# ---- boilers
def boiler(x,y,m='metal'):
    lathe([(0,0),(1.05,0),(1.1,.1),(1.1,2.3),(.9,2.75),(.35,2.95),(.3,3.0),(.3,4.2)],m,place(x,y),32); col(x-.95,x+.95,y-.95,y+.95,0,4.2)
    for z in(.5,1.3,2.1): lathe([(1.1,z-.05),(1.16,z-.04),(1.16,z+.04),(1.1,z+.05)],'dark',place(x,y),32)
    box(-.3,.3,-1.2,-1.0,.5,1.1,'dark',.03,place(x,y)); box(-.22,.22,-1.23,-1.18,.58,1.02,'glowred',.01,place(x,y))
for x,y in((-17.4,-4.6),(-14.2,-4.6),(-11,-4.6),(-15.8,.6),(-9.6,.9)): boiler(x,y,random.choice(['metal','red','green']))
for y,z,r,m in((-6.6,3.6,.13,'red'),(-6.2,3.3,.08,'metal'),(2.5,3.7,.11,'blue')): pipe((-20,y,z),(-6.3,y,z),r,m)
crate(-7.3,-6.1,1.1,.2); barrel(-19.3,2.3,'yellow'); barrel(-12.6,2.2,'red'); barrel(-12.6,-1.6,'blue',True)
# ---- back tunnel and locker rooms: rows to crawl between
for z in(3.6,3.3): pipe((-19.7,3.3,z),(-19.7,15,z),.08,'metal' if z>3.5 else 'red')
barrel(-17,13.9,'green'); crate(-19.3,8.6,.9,.1)
for y in(5.6,8.6,11.6):
    for k in range(5): x=-14.6+k*.86+(1.8 if y==8.6 else 0); locker(x,y,0); locker(x,y+.72,math.pi)
for y in(7.35,10.35): box(-13,-9.4,y-.2,y+.2,.36,.42,'wood',.02); [box(x-.05,x+.05,y-.15,y+.15,0,.36,'dark',.01) for x in(-12.7,-9.7)]; col(-13,-9.4,y-.2,y+.2,.3,.42)
crate(-7.2,14.2,1,.1); barrel(-15.6,14.3,'blue')
# ---- freezer: hanging meat to push past, frosty walls of boxes
for x in(15,17.4,19.8,22.2):
    pipe((x,-4.6,3.75),(x,7.4,3.75),.035)
    for k in range(5):
        y=-3.6+k*2.5+(.9 if int(x)%2 else 0)
        if y<7: blob((x,y,2.05),(.27,.22,.72),'flesh',seed=int(x*10+k)); pipe((x,y,2.7),(x,y,3.75),.012,'dark')
for x,y,s in((22.9,-3.9,1.3),(21.4,-4.2,1),(14.1,7.2,1.1),(23.2,6.9,1.2),(14.2,-4.2,1.2)): crate(x,y,s,.1)
# ---- workshop
for x,y in((15.4,13.9),(21.6,13.9)):
    table(x,y,0,2.6,.9,.95,'wood'); col(x-1.3,x+1.3,y-.45,y+.45,.85,.96)
rack(23.4,10.6,R); barrel(14,9,'red'); crate(14.2,14.2,.9,.2); locker(20.6,8.66,math.pi); forklift(20.2,11.4,1.5)
# ---- the room it wakes up in
def smear(x,y,z,s,wall=False):
    bm=bmesh.new(); n=30; q=random.random()*9; bm.faces.new([bm.verts.new((x+r*math.cos(t),-11.512,z+r*1.3*math.sin(t)) if wall else (x+r*math.cos(t),y+r*math.sin(t),.006)) for t,r in((k*math.tau/n,s*(.6+.25*math.sin(k*1.7+q)+.3*random.random())) for k in range(n))]); finish(bm,'blood')
for q in((-1.15,0,1.2,.3),(1.2,0,1.75,.22),(1.05,0,.8,.16),(-.75,0,.7,.1)): smear(*q,True)
smear(.3,-14.3,0,.7); smear(1.2,-12.6,0,.35); smear(-1.2,-13,0,.25)
box(-1.9,.2,-15.95,-15.1,.32,.42,'metal',.02); box(-1.85,.15,-15.9,-15.15,.42,.56,'cream',.04); col(-1.9,.2,-15.95,-15.1,0,.56)
box(-.345,.345,-11.53,-11.5,1.225,2.135,'cream',0); anchor('note',M.Translation((0,-11.54,1.68))@M.Rotation(R,4,'X')); anchor('wake',place(0,-13.6)); blob((1.4,-15.2,.1),(.3,.22,.14),'flesh',seed=3)
# ---- upstairs
with up(Z1):
    for x,y,q in((-3.6,3.6,0),(.2,3.6,0),(3.8,3.6,0),(-3.6,-.6,0),(.2,-.6,0)): table(x,y,q,1.8,.8,.75,'wood'); col(x-.9,x+.9,y-.4,y+.4,.6,.76); chair(x,y+.75,math.pi,'wood'); carton(x+.5,y,.76,.4,.3,.3,.2)
    locker(-5.65,5.9,R); locker(5.65,4.6,-R); locker(5.65,5.9,-R); crate(-5.2,-3.8,1,.1); crate(4.9,-4.1,1.1,-.2); barrel(-1.6,8,'blue'); crate(1.3,13.9,.9,.2)
    for y in(-3.4,.2,7.4,13): rack(12.45,y,R)
    for y in(-2.8,3.4,6.6): rack(9.4,y,R)
    crate(7,14.2,1,.1); crate(7,-4.2,1.1,.1)
    for x,y in((16.4,-1.6),(16.4,6.4),(20.6,8.6)): table(x,y,0,2.4,1,.75,'wood'); col(x-1.2,x+1.2,y-.5,y+.5,.6,.76); [chair(x+u,y+v,0 if v<0 else math.pi,'wood') for u in(-.6,.6) for v in(-.85,.85)]
    for y in(-4,-2.7,12.8): locker(23.66,y,-R)
    crate(14,12.6,1.2,.1); crate(14.1,-4.1,1.1,-.1); crate(22.9,6,1.2,.2); barrel(15.3,14.4,'yellow'); barrel(23.4,14.3,'red')
    for x,y in((-7.3,30.3),(23.3,16),(3,30.4),(14.5,30.4)): crate(x,y,.95,.1)
# ---- lights
for x,y,p,r in((-2.8,-2.6,75,0),(2.8,3.6,75,R),(0,9.2,20,R),(0,13.4,14,R),(4.2,12.2,20,0),(10.9,-2.6,48,0),(10.9,5.6,40,R),(10.9,12.2,48,R),(-4,20,85,0),(3,20,80,0),(11,20.4,85,0),(20,19.4,75,0),(-4,27,75,0),(9,26,80,0),(20.5,27.5,75,R),
 (-11,18.4,60,0),(-16.4,23.8,40,R),(-10.4,27.6,60,R),(-17.6,-1.8,55,0),(-12.4,-1.6,55,0),(-8,-3.6,35,R),(-18.3,6,14,R),(-18.3,12.4,22,R),(-14,4.5,34,0),(-8.4,7.2,34,0),(-14,10.4,34,0),(-8.2,13.2,34,0),(-4,11,14,R),(16.2,-1.5,60,R),(21,1.8,60,R),(16.6,5.8,45,0),(16.2,11.6,50,0),(21.6,12.6,50,0)): 
    if BAY[0]<x<BAY[1] and y>15.3: kit.H=TOP; lamp(x,y,p*2.2,r); kit.H=4.2
    else: lamp(x,y,p,r)
kit.H=TOP
for x,y,p,r in((-3,2,70,0),(3,2.4,60,0),(0,-3.4,45,0),(0,11,30,R),(8,-1.4,45,R),(10.9,4.8,45,R),(9.4,12.6,45,0),(17,1.6,60,R),(17.4,10.4,60,0),(21.6,4.6,50,R),(-6.8,24,30,R)): lamp(x,y,p,r)
for x,y,p,r in((3,16.4,22,0),(16,30,22,0),(-1,30,22,0),(22.9,22,22,R)): kit.H=4.3; lamp(x,y,p,r)
kit.H=4.2
for q in((0,15,2.6,0,-1,30),(6.3,7,2.7,1,0,40),(-6.3,-6,2.7,-1,0,45),(24,20,2.7,-1,0,60),(-20,18,2.7,1,0,50),(-20,9,2.7,1,0,40),(24,-2,2.7,-1,0,45),(0,-16,2.9,0,1,30)): alarm(*q)
point(0,-13.2,3.6,16,(1,.55,.35),.1)
export('warehouse')
