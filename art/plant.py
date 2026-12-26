"""Stitched: the Butcher's meat plant. usage: python plant.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(9); HH=3.5; D=2.5
import kit
kit.SEG,kit.TINY=1,.005
Z1,TOP=3.8,7.1; W_,C_,E_=(-11,-4.3,-8,8),(-4,4,-8,8),(4.3,11,-8,8); DOCK=(-6,6,9.9,16.5)
DR=[(s*4.15-.15,s*4.15+.15,a,a+2) for s in(-1,1) for a in(-5.7,3.7)]
HW,HE,HC=(-11,-9.5,-5.7,.5),(9.5,11,-.5,5.7),(-2,2,-3.4,3.4)      # stairs up, and the big hole over the belt
setup(HH,[W_,C_,E_,(-.55,.55,8.3,9.6),DOCK],3,[(0,.14,'dark',.02),(1.1,1.16,'red2',.012)])
for w in((-11.3,-11,-8.3,8.3),(11,11.3,-8.3,8.3),(-11.3,11.3,-8.3,-8),(-11.3,-.55,8,8.3),(.55,11.3,8,8.3),(-.85,-.55,8.3,9.9),(.55,.85,8.3,9.9),(-6.3,-.55,9.6,9.9),(.55,6.3,9.6,9.9),(-6.3,-6,9.6,16.8),(6,6.3,9.6,16.8),(-6.3,-1.7,16.5,16.8),(1.7,6.3,16.5,16.8)): wall(*w,m='white' if w[2]<8.2 else 'brick')
wall(-.55,.55,8,8.3,2.0,HH,m='white'); wall(-.55,.55,9.6,9.9,2.2,HH,m='brick'); wall(-1.7,1.7,16.5,16.8,2.6,HH,m='brick')
for s in(-1,1):
    x=sorted((s*4,s*4.3)); [wall(*x,a,b,m='white') for a,b in((-8,-5.7),(-3.7,3.7),(5.7,8))]; [wall(*x,a,a+2,D,HH,m='white') for a in(-5.7,3.7)]
    for a in(-5.7,3.7): [box(x[0]-.03,x[1]+.03,*sorted((e,e+t)),z,z+D,'metal',0) for e,t in((a,.06),(a+2,-.06)) for z in(0,Z1)]
for q in(W_,C_,E_,*DR,(-.55,.55,8,9.9),DOCK):
    sheet(q,0,'check' if q[3]<8.2 else 'floor')
    for p in minus(q,(HW,HE,HC)): sheet(p,HH,'ceil',True); slab(*p,HH,Z1)
walls([W_,C_,E_],DR,Z1,TOP,Z1+D,m='white')
for q in(W_,C_,E_,*DR): sheet(q,TOP,'ceil',True); [sheet(p,Z1,'floor') for p in minus(q,(HW,HE,HC))]
for a,b,c,d in(HW,HE,HC): [box(*q,HH,Z1,'dark',0) for q in((a-.02,a,c,d),(b,b+.02,c,d),(a,b,c-.02,c),(a,b,d,d+.02))]
stairs('y',-11,-9.5,-5.7,.5,0,Z1); rail(-9.5,-5.7,-9.5,.5,Z1); rail(-11,-5.7,-9.5,-5.7,Z1); stairs('y',9.5,11,5.7,-.5,0,Z1); rail(9.5,-.5,9.5,5.7,Z1); rail(9.5,5.7,11,5.7,Z1)
for q in((-2,-3.4,2,-3.4),(-2,3.4,2,3.4),(-2,-3.4,-2,3.4),(2,-3.4,2,3.4)): rail(*q,Z1)
navd+=[((a+b)/2,(c+d)/2,z) for a,b,c,d in DR for z in(0,Z1)]; navr+=[(*q,z) for q in(W_,C_,E_) for z in(0,Z1)]+[(*DOCK,0)]; navs.append([(0,7.2,0),(0,8.9,0),(0,10.6,0)])
def splat(x,y,s,z=.006):
    bm=bmesh.new(); n=26; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.25*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.25*random.random()),z)) for a in range(n)]); finish(bm,'blood')
def carcass(x,y):                                        # hanging sides of meat, tall enough to hide behind
    s=random.uniform(.9,1.1); tube([(x,y,HH-.55),(x,y,2.5)],.014,'metal',8); tube([(x,y,2.55),(x+.06,y,2.45),(x,y+.02,2.2)],.03,'cream',8); blob((x,y,1.75),(.23*s,.18,.55),'flesh',.16,3,x+y); blob((x+.03,y,1.05),(.30*s,.22,.62),'flesh',.2,3,y); [tube([(x-.2,y-.17,.9+k*.13),(x+.05,y-.25,.86+k*.13),(x+.24,y-.14,.92+k*.13)],.016,'cream',6) for k in range(5)]; splat(x,y,.3); col(x-.24,x+.24,y-.2,y+.2,.45,2.4)
for x in(-8.9,-6.3): box(x-.04,x+.04,-7.8,7.8,HH-.6,HH-.5,'metal',.005); [carcass(x+random.uniform(-.05,.05),y) for y in(-3,-1.75,-.5,.75,2,3.1)]
# conveyor and cutting tables
box(-.65,.65,-2.7,2.7,.5,.62,'dark',.02); [box(*sorted((s*.65,s*.72)),-2.75,2.75,.45,.72,'metal',.01) for s in(-1,1)]; [box(s*.6-.05,s*.6+.05,y-.05,y+.05,0,.5,'metal',.01) for s in(-1,1) for y in(-2.5,0,2.5)]; col(-.72,.72,-2.75,2.75,.40,.72); [col(s*.6-.05,s*.6+.05,y-.05,y+.05,0,.5) for s in(-1,1) for y in(-2.5,0,2.5)]
for y in(-1.9,-.7,1.6): blob((random.uniform(-.2,.2),y,.74),(.3,.4,.15),'flesh',.25,3,y)
splat(0,.6,.4,.625); splat(0,-4.6,.8); splat(-2.4,2,.4); splat(2.6,-1,.5); splat(7.5,4.5,.6); splat(7.6,-4,.5)
for x,y in((-3.4,0),(3.4,1.2)): table(x,y,R,1.9,.8,.6,'metal'); splat(x,y,.28,.655)
# sewing room: his machine, thread, a pile of arms that did not work out
p=place(7,1.1,0); B=bx(p); table(7,1.1,0,2.2,.9,.6,'wood'); B(-.8,.75,-.18,.18,.65,.78,m='dark',b=.02); B(.45,.75,-.13,.13,.78,1.25,m='dark',b=.05); B(-.7,.75,-.12,.12,1.2,1.42,m='dark',b=.05); B(-.72,-.5,-.1,.1,.98,1.25,m='dark',b=.03); lathe([(.008,.79),(.012,.99)],'metal',p@M.Translation((-.6,0,0)),8); lathe([(.05,0),(.05,.02),(.03,.03),(.03,.15),(.05,.16),(.05,.18)],'red2',p@M.Translation((.6,0,1.42)),14)
wall(4.3,8.6,-.15,.15,m='white')
for i,(x,y) in enumerate(((10.4,-6.8),(10.2,-7.2),(10.6,-6.4))): tube([(x-.3,y,.12+i*.12),(x,y+.1,.15+i*.12),(x+.35,y-.05,.13+i*.12)],lambda t:.06-.02*t,'flesh',12)
col(9.9,11,-7.5,-6.2,0,.4)
def spool(x,y,z,m,s=1): lathe([(.13*s,0),(.13*s,.03*s),(.08*s,.04*s),(.10*s,.17*s),(.08*s,.30*s),(.13*s,.31*s),(.13*s,.34*s)],m,place(x,y,0,z),18)
for x,y,z,m in((6.2,1.2,.65,'red2'),(7.9,.9,.65,'cream'),(5,7.4,0,'red2'),(5.4,7.5,0,'dark'),(8.9,3.4,0,'cream')): spool(x,y,z,m)
for x,y,r in((10.68,-6.0,-R),(-10.68,6.6,R),(3.0,-7.68,math.pi),(-3.0,-7.68,math.pi)): locker(x,y,r)
crate(-4.8,-7.4,.8,.1); crate(-4.8,7.4,.8,-.1); crate(4.9,-7.3,.8,.2); barrel(-3.5,7.5,'blue'); barrel(-2.8,7.55,'red'); barrel(3.4,7.4,'green'); carton(9,7.5,0,.6,.5,.4,.2); col(8.7,9.3,7.2,7.8,0,.4)
for x,y in((-3.6,5.0),(1.75,7.75)): vent(x,2.7,8,-1)
pipe((-3.7,-8,3.2),(-3.7,8,3.2),.09); pipe((3.7,-8,3.25),(3.7,8,3.25),.06,'red'); pipe((4.6,-8,3.2),(4.6,8,3.2),.08)
for i,(x,y,z) in enumerate(((-4.8,-7.4,.82),(4.9,-7.3,.82),(-3.4,.3,.67),(3.4,1.6,.67),(6.5,.85,.67),(9,7.5,.42),(-10.4,2.2,.03),(9,6.3,.03))): anchor(f'sc{i}',place(x,y,.6*i,z))
# the way out: a gap for one, then the loading dock, where his truck is waiting with the back open
for k in range(6): box(-.62+k*.21,-.52+k*.21,7.95,7.985,2.02,2.42,'yellow' if k%2 else 'dark',0)
for s in(-1,1): box(*sorted((s*.55,s*.68)),7.94,7.99,0,2.42,'yellow',0); pipe((s*.5,8.75,0),(s*.5,8.75,1.1),.03,'red2')
anchor('sign',place(0,7.93,0,2.72)); anchor('exit',place(0,9.88,math.pi,2.6)); anchor('out',place(0,16.44,0,2.95)); anchor('truck',place(0,18))
for s in(-1,1): box(*sorted((s*1.7,s*1.85)),16.4,16.5,0,2.6,'yellow',0); box(*sorted((s*1.45,s*1.55)),16.8,21.5,.45,2.7,'white',0); col(*sorted((s*1.45,s*1.75)),16.5,21.5,0,2.7); box(*sorted((s*1.55,s*1.62)),14.9,16.9,.45,2.7,'white',.01); box(*sorted((s*1.62,s*1.66)),15.1,16.7,1.2,1.3,'red2',0); col(*sorted((s*1.55,s*1.66)),14.9,16.6,.45,2.7)
box(-1.55,1.55,16.8,21.5,.35,.45,'plank',0); slab(-1.55,1.55,16.8,21.5,0,.45); box(-1.55,1.55,21.4,21.5,.45,2.7,'white',0); col(-1.6,1.6,21.4,21.7,0,2.7); box(-1.55,1.55,16.8,21.5,2.62,2.7,'white',0); col(-1.6,1.6,16.5,21.5,2.6,2.8)
stairs('y',-1.4,1.4,15.7,16.8,0,.45,'metal'); navs.pop(); navs.append([(0,14.9,0),(0,16.2,.2),(0,17.6,.45),(0,19,.45)])
box(-1.7,1.7,16.42,16.5,2.45,2.75,'metal',.01); crate(-.9,20.9,.7,.1,.45); crate(.8,20.8,.8,-.2,.45); point(0,18.6,2.2,60,(1,.75,.45),.2); point(0,14.4,2.9,70,(.35,1,.5),.4); point(0,9,2,16,(.4,1,.5),.2)
crate(-4.9,15.4,1.2,.1); crate(-3.6,15.7,.9,-.2); crate(4.8,15.3,1.3,-.1); barrel(5.3,11,'blue'); barrel(4.6,10.7,'red'); pallet(-4.7,11.2,.1,4); pcol(place(-4.7,11.2),-.6,.6,-.5,.5,0,.58); lamp(-3.6,13,45); lamp(3.6,13,45); alarm(-6,13,2.7,1,0,26)
# upstairs: the cold store, the packing floor over the belt, and his own room
with up(Z1):
    for x in(-7.9,-5.7): box(x-.04,x+.04,-7.8,7.8,HH-.75,HH-.65,'metal',0)
    for x,y in((-7.9,-4.6),(-7.9,-3),(-5.7,-3.8),(-7.9,3.2),(-5.7,2.2),(-7.9,5.2),(-5.7,6.2)): carcass(x,y)
    crate(-10.2,3,1,.1); crate(-10.3,6.9,1.1,-.1); crate(-5,-7.3,.9,.2); rack(-3.45,-.4,R); rack(3.45,1.2,R); table(-1.2,6.6,0,2,.9,.8,'metal'); col(-2.2,-.2,6.15,7.05,.6,.82); table(1.6,-6.8,0,2,.9,.8,'metal'); col(.6,2.6,-7.25,-6.35,.6,.82); barrel(3.4,7.4,'red'); barrel(-3.4,-7.4,'blue')
    box(5,7.2,6.2,7.8,.15,.4,'wood',.02); box(5.05,7.15,6.25,7.75,.4,.6,'cream',.05); box(5.1,5.6,6.4,7.6,.6,.72,'white',.05); col(5,7.2,6.2,7.8,0,.6); table(6.4,-4.6,0,2.2,1,.75,'wood'); col(5.3,7.5,-5.1,-4.1,.55,.76); chair(6.4,-5.5,0,'wood'); chair(6.4,-3.7,math.pi,'wood'); locker(8.4,-7.68,math.pi); locker(9.8,-7.68,math.pi); crate(10.3,7.3,1,.1); crate(8.2,2.2,.9,.4)
    blob((6.4,-4.6,.84),(.45,.25,.09),'flesh',.25,3,2); splat(6.4,-4.6,.5,.77); splat(7.6,-1,.6); splat(-6.8,1,.6); splat(0,-5,.5)
for i,(x,y,z) in enumerate(((-10.2,3,1.02),(-5,-7.3,.92),(-1.6,6.6,.83),(1.9,-6.8,.83),(7.1,-4.7,.8),(8.2,2.2,.92))): anchor(f'sc{i+8}',place(x,y,.6*i,z+Z1))
kit.H=TOP
for x,y,p,r in((-7.6,-4,40,0),(-7,4.6,40,0),(0,-5.6,40,0),(0,5.6,40,0),(6.6,-4,40,0),(6.8,4.4,34,0)): lamp(x,y,p,r)
kit.H=HH; alarm(-11,3,6.4,1,0,24); alarm(11,-4,6.4,-1,0,22)
lamp(0,-4.7,60); lamp(0,3.2,50); lamp(-7.6,-4.7,34); lamp(-7.6,4.7,34); lamp(-7.6,0,16,R); lamp(7,-4.7,50); lamp(7,3.8,50); lamp(9.9,0,18,R)
alarm(-1.75,8,2.9,0,-1,20); alarm(-11,0,2.6,1,0,26); alarm(11,-4.7,2.6,-1,0,18)
def knot():                                              # two arms made into one
    blob((0,0,0),(.17,.085,.08),'flesh',.22,3,4)
    for k in range(7): a=-.13+k*.043; tube([(a+.012*math.sin(t*2),(.088+.01*(k%2))*math.cos(t),(.084+.01*(k%2))*math.sin(t)) for t in[i*math.tau/14 for i in range(15)]],.0065,'dark',6); tube([(a-.02,-.095,.03),(a+.02,-.099,-.03)],.007,'dark',6)
solo('knot',knot)
def scissors():
    for s in(-1,1): X=M.Rotation(s*.17,4,'Z'); box(-.016,.016,0,.19,-.004+s*.004,.004+s*.004,'metal',.003,X); tube([(s*-.055+.04*math.cos(t),-.12+.052*math.sin(t),0) for t in[i*math.tau/14 for i in range(15)]],.010,'red2',8); tube([(0,0,0),(s*-.03,-.07,0)],.011,'red2',8)
    lathe([(.012,-.01),(.012,.01)],'dark',M(),10)
solo('scissors',scissors)
export('plant')
