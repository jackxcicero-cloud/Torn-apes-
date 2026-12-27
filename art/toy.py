"""The toy factory: one big hall with a conveyor belt running round it through four machines, shelves of finished grubs in the middle, and a loading door that only opens when everything has stopped.
usage: python toy.py TEXDIR OUTDIR SAMPLES"""
import kit; from kit import *
kit.SEG=1
random.seed(77); HH=4.2; setup(HH,[(-11.5,11.5,-7.3,7.3)],0,[(0,.16,'dark',.02)]); DX0,DX1,DH=-8.8,-6.4,2.6
def W(a,b,c,d,z0=0,z1=HH,lo='green',hi='brick'):
    if z0<1.3: wall(a,b,c,d,z0,min(1.3,z1),lo)
    if z1>1.3: wall(a,b,c,d,max(1.3,z0),z1,hi)
for q in((-11.8,-11.5,-7.6,7.6),(11.5,11.8,-7.6,7.6),(-11.8,11.8,7.3,7.6),(-11.8,DX0,-7.6,-7.3),(DX1,11.8,-7.6,-7.3)): W(*q)
W(DX0,DX1,-7.6,-7.3,DH); floors('floor','ceil'); sheet((DX0,DX1,-7.6,-7.3),0,'floor')
# the way out: a loading dock, and the night
W(DX0-.3,DX0,-10.6,-7.6,0,3.0); W(DX1,DX1+.3,-10.6,-7.6,0,3.0); sheet((DX0,DX1,-10.6,-7.6),0,'walk'); sheet((DX0,DX1,-10.6,-7.6),3.0,'ceil',True); sheet((-14,-1,-20,-10.6),-.02,'road'); col(DX0,DX1,-10.7,-10.6,0,3); point(-7.6,-9.6,2.5,60,(.55,.75,1),.2)
for s in(DX0,DX1): box(s-.09,s+.09,-7.32,-7.18,0,DH+.1,'hazard',.01)
box(DX0-.1,DX1+.1,-7.32,-7.16,DH,DH+.25,'hazard',.01)
# ---- the belt: a ring, one low step up. The game makes it move
IX,OX,IY,OY,BZ=6.9,8.5,2.9,4.5,.22
for q in((-OX,OX,-OY,-IY),(-OX,OX,IY,OY),(-OX,-IX,-IY,IY),(IX,OX,-IY,IY)): box(*q,.02,BZ,'dark',0); slab(*q,0,BZ)
for q in((-OX-.09,OX+.09,-OY-.09,-OY),(-OX-.09,OX+.09,OY,OY+.09),(-OX-.09,-OX,-OY,OY),(OX,OX+.09,-OY,OY),(-IX,IX,-IY,-IY+.09),(-IX,IX,IY-.09,IY),(-IX,-IX+.09,-IY,IY),(IX-.09,IX,-IY,IY)): box(*q,0,BZ+.03,'yellow',.012)
def feet(xf,w,d,h,t=.13):                          # four posts outside the belt
    for s in(-1,1):
        for u in(-1,1): box(*sorted((s*w,s*(w-t))),*sorted((u*(.94+t),u*.94)),0,h,'metal',.012,xf); pcol(xf,*sorted((s*w,s*(w-t))),*sorted((u*(.94+t),u*.94)),0,h)
def sign(xf,z,w=1.5): anchor_=xf@M.Translation((0,-1.10,z)); box(-w/2-.05,w/2+.05,-1.09,-1.03,z-.20,z+.20,'dark',.012,xf); return anchor_
MAC={}
# 1. the stamper. local x runs along the belt
p=place(0,-3.7); feet(p,.98,0,3.2,.18); box(-1.0,1.0,-1.1,1.1,2.95,3.55,'red2',.04,p); box(-1.05,1.05,-1.15,1.15,3.5,3.62,'metal',.02,p); [lathe([(.16,0),(.16,.6)],'metal',p@M.Translation((x,y,3.6)),16) for x in(-.55,.55) for y in(-.6,.6)]; box(-.6,.6,-1.13,-1.09,3.0,3.45,'hazard',.004,p); anchor('stamp',p); anchor('s_stamp',sign(p,2.72)); [pipe(p@V((x,1.0,3.3)),p@V((x,1.0,4.2)),.06,'red') for x in(-.7,.7)]
# 2. the fitter: a gantry with an arm on each side
p=place(7.7,0,R); feet(p,.95,0,2.7,.14); box(-.98,.98,-1.08,1.08,2.6,2.95,'blue2',.03,p); anchor('fit',p); anchor('s_fit',sign(p,2.38)); [lathe([(.17,-.10),(.2,0),(.17,.10)],'metal',p@M.Translation((0,s*.90,2.55)),18) for s in(-1,1)]
[box(x-.24,x+.24,-.24,.24,2.95,3.5,'yellow2',.03,p) for x in(-.45,.45)]; tube([p@V((-.45,0,3.5)),p@V((-.3,.2,3.9)),p@V((.2,.4,4.0)),p@V((.4,1.0,4.2))],.05,'dark',8)
# 3. the paint booth
p=place(0,3.7,math.pi); 
for s in(-1,1): box(-1.15,1.15,*sorted((s*.95,s*1.07)),0,2.5,'white',.02,p); pcol(p,-1.15,1.15,*sorted((s*.95,s*1.07)),0,2.5)
box(-1.2,1.2,-1.1,1.1,2.45,2.62,'white',.03,p); anchor('paint',p); anchor('s_paint',sign(p,2.05))
for k in range(26):
    s=random.choice((-1,1)); x=random.uniform(-1.05,1.05); z=random.uniform(.4,2.3); c=random.choice(('red2','yellow2','blue2','green')); blob(p@V((x,s*.945,z)),(random.uniform(.05,.16),.008,random.uniform(.05,.14)),c,.4,2,k); random.random()<.6 and box(x-.015,x+.015,*sorted((s*.945,s*.938)),z-random.uniform(.2,.4),z,c,0,p)
for s in(-1,1): [tube([p@V((x,s*.94,1.9)),p@V((x,s*.80,1.85))],lambda t:.03+.03*t,'metal',10) for x in(-.6,0,.6)]
for k,c in enumerate(('red2','yellow2','blue2')): lathe([(.24,0),(.24,.62),(.06,.70),(.05,.76)],c,p@M.Translation((-.7+.7*k,0,2.62)),20)
# 4. the oven
p=place(-7.7,0,-R)
for s in(-1,1): box(-1.2,1.2,*sorted((s*.95,s*1.22)),0,2.2,'brick',.01,p); pcol(p,-1.2,1.2,*sorted((s*.95,s*1.22)),0,2.2)
box(-1.25,1.25,-1.26,1.26,2.2,2.7,'brick',.01,p); [box(q-.08,q+.08,-1.24,1.24,2.02,2.3,'metal',.012,p) for q in(-1.2,1.2)]; lathe([(.32,2.7),(.30,3.2),(.22,4.2)],'metal',p,20); anchor('oven',p); anchor('s_oven',sign(p,2.05)); [box(-1.0,1.0,*sorted((s*.945,s*.93)),.35,.42,'glowfire',0,p) for s in(-1,1)]; point(-7.7,0,1.3,22,(1,.35,.08),.3)
# levers
for n,x,y,r in(('l_stamp',2.7,-7.02,math.pi),('l_fit',11.22,1.9,-R),('l_paint',-2.5,2.45,0),('l_oven',-6.35,-1.7,R)):
    p=place(x,y,r); box(-.30,.30,-.18,.24,0,1.42,'metal',.02,p); box(-.24,.24,-.20,-.17,.72,1.36,'hazard',.004,p); [box(*sorted((s*.045,s*.10)),-.235,-.17,.82,1.28,'dark',.006,p) for s in(-1,1)]; box(-.26,.26,-.19,.10,1.42,1.80,'dark',.015,p); pcol(p,-.30,.30,-.18,.24,0,1.8); anchor(n,p@M.Translation((0,-.17,1.05))); anchor('p_'+n[2:],p@M.Translation((0,-.196,1.61)))
# ---- finished grubs. Somebody made a great many of the same few
def plush(p,s,c,m='cream',e='dark'):
    q=p@M.Scale(s,4); B=lambda c_,r,mm,sd=0:blob((0,0,0),r,mm,.05,2,sd) and None
    def b(c_,r,mm):
        u,v=(14,9) if max(r)>.16 and r[1]>.1 else (6,4) if max(r)<.05 else (9,6); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1); bm.transform(M.Translation(c_)@M.Diagonal((*r,1))); finish(bm,mm,q,0,True)
    b((0,0,.30),(.19,.15,.22),c); b((0,-.05,.28),(.13,.11,.15),m); b((0,-.02,.62),(.19,.17,.17),c); b((0,-.12,.57),(.12,.09,.09),m)
    for s_ in(-1,1): b((s_*.20,0,.64),(.06,.03,.07),m); b((s_*.23,-.06,.28),(.07,.08,.18),c); b((s_*.11,-.14,.07),(.08,.13,.07),c); b((s_*.07,-.165,.66),(.040,.02,.045),'white'); b((s_*.07,-.183,.66),(.018,.01,.022),e)
COL=('wood','red2','blue2','green','yellow2','crust')
def boxed(p,c):                         # a toy in its box, with a window
    B=lambda *a,m='card',b=0:box(*a,m,b,p); B(-.24,.24,.14,.17,0,.80,m='yellow2'); [B(*sorted((s*.24,s*.215)),-.20,.15,0,.80,m='red2') for s in(-1,1)]; B(-.24,.24,-.20,.17,-.0,.025,m='red2'); B(-.24,.24,-.20,.17,.78,.80,m='red2'); B(-.24,.24,-.21,-.195,.62+.10,.80,m='red2'); plush(p@M.Translation((0,.0,.03)),.86,c)
def shelf(x,y,w,rows=3):
    p=place(x,y); [box(*sorted((s*w/2,s*(w/2-.05))),*sorted((u*.36,u*.31)),0,2.5,'metal',.006,p) for s in(-1,1) for u in(-1,1)]; [box(-w/2,w/2,-.37,.37,z-.03,z,'metal',.006,p) for z in(.22,1.05,1.88)]; pcol(p,-w/2,w/2,-.37,.37,0,2.75); box(-w/2,w/2,-.012,.012,.2,2.5,'dark',0,p); n=int(w/.52)
    for z in(.22,1.05,1.88):
        for k in range(n):
            for s in(0,1):
                if random.random()<.42: continue
                q=p@M.Rotation(s*math.pi,4,'Z')@M.Translation((-w/2+.28+k*(w-.56)/(n-1),-.17,z)); t=random.random(); c=random.choice(COL)
                boxed(q,c) if t<.45 else plush(q@M.Rotation(random.uniform(-.25,.25),4,'Z'),1.0,c)
n0=len(objs); shelf(-2.3,0,4.0); shelf(3.0,0,3.6); far(n0)
# hanging on hooks above the belt, waiting
for k,(x,y) in enumerate(((-5.2,-3.7),(-3.2,-3.7),(3.2,-3.7),(5.2,-3.7),(-5,3.7),(-3,3.7),(3,3.7),(5,3.7),(7.7,-2.3),(-7.7,2.6))): pipe((x,y,2.66),(x,y,3.7),.012,'dark'); plush(place(x,y,k*1.3,1.95),1.0,COL[k%6])
for y in(-3.7,3.7): pipe((-6.9,y,3.7),(-1.1,y,3.7),.035); pipe((1.1,y,3.7),(6.9,y,3.7),.035)
# a bin of leftovers
def part(p,k,c,k_=0):
    if k==0: blob(p@V((0,0,0)),(.15,.14,.14),c,.05,3 if k_<14 else 2,1); [blob(p@V((s*.06,-.12,.03)),(.035,.03,.04),'white',0,2) for s in(-1,1)]
    else: tube([p@V((0,0,-.18)),p@V((.02,0,0)),p@V((0,.02,.18))],lambda t:.06-.02*t,c,7); blob(p@V((0,.02,.2)),(.06,.06,.07),'cream',.05,2,2)
for bx_,by_ in((9.9,-6.2),(-10.4,5.9)):
    p=place(bx_,by_); [box(*q,0,.85,'wood',.01,p) for q in((-.9,.9,-.6,-.55),(-.9,.9,.55,.6),(-.9,-.85,-.6,.6),(.85,.9,-.6,.6))]; pcol(p,-.9,.9,-.6,.6,0,.95)
    for k in range(20): part(p@M.Translation((random.uniform(-.7,.7),random.uniform(-.42,.42),.72+random.uniform(0,.2)))@M.Rotation(random.uniform(0,6),4,'Z')@M.Rotation(random.uniform(-1.5,1.5),4,'X'),k%2,COL[k%6],19-k)
def splat(x,y,s,z=.006):
    bm=bmesh.new(); n=24; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.2*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.2*random.random()),z)) for a in range(n)]); finish(bm,'blood')
splat(9.0,-6.6,.45); splat(.9,-5.0,.5); splat(-.4,-5.3,.3); splat(-5.4,.8,.4); splat(9.6,.4,.35); splat(-7.4,-6.4,.4)
# along the walls: a workbench, crates, barrels, gears, a very large head
p=place(-1.6,-6.85,math.pi); B=bx(p); B(-1.3,1.3,-.35,.35,.82,.9,m='wood',b=.015); [B(*sorted((s*1.2,s*1.08)),*sorted((u*.3,u*.2)),0,.82,m='wood') for s in(-1,1) for u in(-1,1)]; pcol(p,-1.3,1.3,-.35,.35,0,.9); [plush(p@M.Translation((-.9+k*.6,0,.9))@M.Rotation(.3*k,4,'Z'),.7,COL[k]) for k in(0,1,3)]; lathe([(.02,0),(.02,.3)],'metal',p@M.Translation((.3,0,.9)),8)
crate(6.0,-6.7,.8,.1); crate(6.9,-6.75,.65,.4); crate(6.15,-6.7,.55,.5,.8); barrel(10.9,-4.0,'blue'); barrel(10.95,-3.3,'red'); barrel(-11.0,-2.6,'red'); crate(-10.95,1.6,.75,.2); crate(5.0,6.75,.75,.15); crate(4.1,6.8,.6,.5); barrel(-3.8,6.8,'blue'); barrel(-3.1,6.85,'red'); locker(-6.2,6.95,0); locker(-5.1,6.95,0); rack(1.0,6.85,0,2.2)
def gear(x,y,z,r,s,m,w=.12):
    p=place(x,y,r,z); n=int(s*14); lathe([(s*.30,-w/2),(s*.86,-w/2),(s*.86,w/2),(s*.30,w/2)],m,p@M.Rotation(R,4,'X'),36)
    for k in range(n): a=k*math.tau/n; box(s*.82,s,-w/2,w/2,-.055,.055,m,.012,p@M.Rotation(a,4,'Y'))
    lathe([(.09,-.12),(.09,.12)],'dark',p@M.Rotation(R,4,'X'),16)
gear(-1.0,7.2,2.6,0,.95,'metal'); gear(.62,7.2,3.05,0,.70,'yellow2'); gear(-2.5,7.2,3.15,0,.62,'red2'); gear(11.4,-1.2,2.7,R,.9,'metal'); gear(11.4,.15,3.25,R,.55,'yellow2')
p=place(10.45,6.3,-.75); 
for c_,r_,m_ in(((0,0,.95),(1.0,.9,.92),'wood'),((0,-.62,.70),(.62,.48,.46),'cream'),((.98,.1,1.1),(.30,.16,.34),'cream'),((-.98,.1,1.1),(.30,.16,.34),'cream'),((.36,-.80,1.28),(.20,.12,.23),'white'),((-.36,-.80,1.28),(.20,.12,.23),'white'),((.36,-.90,1.26),(.08,.05,.10),'dark'),((-.36,-.90,1.26),(.08,.05,.10),'dark')): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4 if max(r_)>.4 else 3,radius=1); bm.transform(M.Translation(c_)@M.Diagonal((*r_,1))); finish(bm,m_,p,0,True)
pcol(p,-.72,.72,-.72,.72,0,1.8); box(-.45,.45,-1.10,-1.02,.52,.56,'dark',.01,p)
# light: hanging lamps, most of them warm, one gone red
for x,y,pw in((-8,-5.7,75),(-2.7,-5.6,85),(3.0,-5.6,85),(9,-5,70),(-4.6,1.9,60),(.3,1.9,60),(5,1.9,60),(-4.6,-1.9,60),(.3,-1.9,60),(5,-1.9,60),(-9.8,3.5,70),(-3.5,5.8,80),(3,5.8,80),(9.4,3.3,70)): lamp(x,y,pw,0,1.5)
alarm(-7.6,-7.28,3.2,0,1,18)
for y in(-1.8,1.8): pipe((-11.3,y,3.95),(11.3,y,3.95),.07); 
pipe((-11.3,6.9,3.7),(11.3,6.9,3.7),.05,'red')
anchor('board',place(-9.9,-7.225,math.pi,2.4)); box(-10.75,-9.05,-7.3,-7.24,1.9,2.9,'dark',.02); anchor('door',place((DX0+DX1)/2,-7.42))
# ---- moving parts
S_=M(); T3=lambda *a:M.Translation(a)
def head_(c='wood',s=1.,z=0): 
    for c_,r_,m_ in(((0,0,0),(.13,.12,.12),c),((0,-.09,-.035),(.08,.06,.06),'cream'),((.135,0,.02),(.04,.02,.045),'cream'),((-.135,0,.02),(.04,.02,.045),'cream'),((.048,-.115,.03),(.028,.016,.032),'white'),((-.048,-.115,.03),(.028,.016,.032),'white'),((.048,-.128,.03),(.012,.008,.015),'dark'),((-.048,-.128,.03),(.012,.008,.015),'dark')): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3 if max(r_)>.1 else 2,radius=1); bm.transform(T3(0,0,z)@M.Scale(s,4)@T3(*c_)@M.Diagonal((*r_,1))); finish(bm,m_,None,0,True)
def stamp():
    box(-.86,.86,-.86,.86,.0,.34,'metal',.03); box(-.80,.80,-.80,.80,-.05,.01,'dark',.01); lathe([(.20,.3),(.20,3.2)],'metal',S_,20); lathe([(.30,.3),(.30,.5),(.22,.56)],'red2',S_,20); [lathe([(.06,.3),(.06,3.2)],'yellow2',T3(x,y,0),12) for x in(-.6,.6) for y in(-.6,.6)]
    lathe([(.42,-.09),(.50,-.09),(.50,-.04)],'red2',S_,30); [lathe([(.02,-.09),(.09,-.09),(.09,-.04)],'red2',T3(s*.18,-.14,0),16) for s in(-1,1)]; box(-.24,.24,.16,.24,-.09,-.04,'red2',.01); [blob((x,y,-.06),(.16,.10,.03),'blood',.4,2,k) for k,(x,y) in enumerate(((.5,.4),(-.45,-.5),(-.1,.55)))]
def arm():                                         # hangs from the gantry; the claw holds a doll's arm
    lathe([(.10,-.10),(.11,0),(.10,.10)],'yellow2',M.Rotation(R,4,'Y'),16); tube([(0,0,0),(0,-.05,-.45),(0,-.02,-.80)],.055,'yellow2',10); lathe([(.08,-.09),(.085,0),(.08,.09)],'dark',T3(0,-.02,-.80)@M.Rotation(R,4,'Y'),16); tube([(0,-.02,-.80),(0,.10,-1.10)],.045,'yellow2',10); [tube([(s*.03,.10,-1.08),(s*.10,.13,-1.18),(s*.05,.17,-1.30)],lambda t:.022-.010*t,'metal',8) for s in(-1,1)]; tube([(0,.14,-1.14),(0,.17,-1.28),(.01,.20,-1.40)],lambda t:.05-.012*t,'wood',10); blob((.01,.205,-1.43),(.05,.05,.055),'cream',.05,2)
def lever(): tube([(0,0,0),(0,-.36,0)],.024,'metal',12); lathe([(.045,-.06),(.055,0),(.045,.06)],'dark',M.Rotation(R,4,'Y'),16); blob((0,-.40,0),(.075,.075,.075),'red2',0,3)
def slat(): box(-.76,.76,-.035,.035,0,.022,'metal',.006)
def windkey(): lathe([(.020,0),(.020,.16)],'yellow2',M.Rotation(-R,4,'X'),12); [lathe([(.045,-.014),(.085,-.014),(.085,.014),(.045,.014)],'yellow2',T3(s*.085,.20,0)@M.Rotation(R,4,'X'),20) for s in(-1,1)]; box(-.05,.05,.15,.21,-.03,.03,'yellow2',.01)
def dollhead(): head_('crust')
def dollarm(): tube([(0,0,-.16),(.01,-.02,0),(0,0,.14)],lambda t:.052-.014*t,'wood',12); blob((0,0,.17),(.05,.045,.055),'cream',.05,2); lathe([(.056,0),(.060,.02),(.056,.04)],'dark',T3(0,0,-.17),14)
def doll():                                        # half finished, no head yet
    for c_,r_,m_ in(((0,0,.24),(.17,.14,.20),'wood'),((0,-.05,.22),(.12,.10,.14),'cream'),((.12,-.14,.06),(.08,.14,.07),'wood'),((-.12,-.14,.06),(.08,.14,.07),'wood'),((.21,-.04,.22),(.06,.07,.16),'wood')): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3 if max(r_)>.1 else 2,radius=1); bm.transform(T3(*c_)@M.Diagonal((*r_,1))); finish(bm,m_,None,0,True)
    lathe([(.055,.40),(.055,.45),(.03,.46)],'flesh',S_,14); lathe([(.02,.46),(.02,.50)],'white',S_,8); blob((-.17,-.02,.33),(.045,.04,.05),'blood',.3,2)
def flame():
    for k in range(9):
        a=k*2.4; r=.05+.045*k; x,y=r*math.cos(a)*1.2,r*math.sin(a)*.6; h=.58-.036*k; w=.115-.004*k; pr=[(w*math.sin(math.pi*min(1,t*1.02)**.55)**.9*(1-.25*t)+.002,h*t) for t in[q/11 for q in range(12)]]
        for q,m in((1,'glowfire'),(.55,'glowwarm')): lathe([(u*q,v*q) for u,v in pr],m,M.Translation((x,y-.05*(q<1),0))@M.Rotation(.10*math.sin(a),4,'X'),12)
def bigdoor(): box(-1.2,1.2,-.05,.05,0,DH,'metal',.01); [box(-1.2,1.2,-.07,.07,z,z+.05,'metal',.008) for z in(.02,.65,1.3,1.95,2.53)]; [box(-1.18+k*.6,-.9+k*.6,.05,.056,.72,1.22,'hazard',.0) for k in range(4)]; box(-.3,.3,.05,.10,.35,.45,'dark',.01)
def front():                                       # the outside of the factory, for the street in the lobby. Door faces -Y
    box(-3.6,3.6,0,4.6,0,3.6,'brick',.02); box(-3.66,3.66,-.05,4.65,0,.5,'stone',.02); box(-3.7,3.7,-.08,4.68,3.5,3.72,'cream',.02)
    for k in range(3):                              # a saw-tooth roof
        x=-3.6+k*2.4; bm=bmesh.new(); v=[bm.verts.new(q) for q in((x,0,3.7),(x+2.4,0,3.7),(x,0,4.7),(x,4.6,3.7),(x+2.4,4.6,3.7),(x,4.6,4.7))]; [bm.faces.new([v[i] for i in f]) for f in((0,1,2),(3,5,4),(1,4,5,2),(0,2,5,3))]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'shingle'); box(x-.02,x+.0,.3,4.3,3.85,4.55,'glass2',0)
    for a in(-2.35,2.35):
        box(a-.75,a+.75,-.04,.02,1.0,2.5,'glass2',.01); [box(q-.03,q+.03,-.08,0,1.0,2.5,'white') for q in(a-.75,a-.25,a+.25,a+.75)]; [box(a-.8,a+.8,-.09,0,z-.03,z+.03,'white') for z in(1.0,1.75,2.5)]
    plush(place(-2.35,-.10,0,1.03),.95,'wood') if 0 else None
    box(-.75,.75,-.05,.02,0,2.25,'dark',0); [box(*sorted((s*.75,s*.86)),-.14,0,0,2.3,'red2',.01) for s in(-1,1)]; box(-.86,.86,-.14,0,2.25,2.4,'red2',.01)
    lathe([(.42,3.6),(.34,6.4),(.40,6.45),(.40,6.6),(.30,6.6)],'brick',place(2.6,3.4),20)
    for s in(-1,1):                                 # two painted soldiers on guard
        p=place(s*1.45,-.55); lathe([(.24,0),(.24,.10),(.20,.12)],'stone',p,20); lathe([(.15,.12),(.13,.55),(.17,.60),(.19,1.0),(.10,1.08)],'red2',p,20); lathe([(.10,1.08),(.12,1.12),(.12,1.38),(.09,1.42)],'cream',p,20); lathe([(.135,1.36),(.145,1.75),(.10,1.80)],'dark',p,20); [box(*sorted((t*.02,t*.07)),-.125,-.10,1.25,1.31,'dark',.004,p) for t in(-1,1)]; box(-.06,.06,-.125,-.10,1.13,1.19,'white',.003,p); [tube([p@V((t*.19,0,1.0)),p@V((t*.25,-.02,.75)),p@V((t*.23,-.08,.55))],.045,'red2',10) for t in(-1,1)]
for n,fn in(('stamper',stamp),('fitarm',arm),('toylever',lever),('slat',slat),('windkey',windkey),('dollhead',dollhead),('dollarm',dollarm),('grubdoll',doll),('ovenfire',flame),('bigdoor',bigdoor),('toyfront',front)): solo(n,fn)
export('toy')
