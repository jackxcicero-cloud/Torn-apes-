"""The Night Train: five cars in a row, each one a different place. Sleeper, seats, dining car, baggage, engine. Forward is +Y.
usage: python train.py TEXDIR OUTDIR SAMPLES"""
import kit; from kit import *
kit.SEG=1
random.seed(31); HH=2.9; W2=2.0; CARS=[(-26,-16),(-15.6,-5.6),(-5.2,4.8),(5.2,15.2),(15.6,26)]; DW,DH=.62,2.45
setup(HH,[(-W2,W2,a,b) for a,b in CARS]+[(-DW,DW,CARS[i][1],CARS[i+1][0]) for i in range(4)],0,[(0,.12,'dark',.02)])
LOOK=[('oak','butter'),('green','cream'),('red2','butter'),('metal','dark'),('dark','metal')]; T=.16
def side(s,a,b,lo,hi,wins,z0=1.02,z1=2.02):
    """one long wall with window holes in it. Nobody climbs out of them"""
    X=sorted((s*W2,s*(W2+T))); cur=a
    for w0,w1 in wins+[(b,b)]:
        if w0-cur>.02: wall(*X,cur,w0,0,z0,lo); wall(*X,cur,w0,z0,HH,hi)
        if w1>w0:
            wall(*X,w0,w1,0,z0,lo); wall(*X,w0,w1,z1,HH,hi); col(*X,w0,w1,z0,z1); t=sorted((s*(W2-.03),s*(W2+T+.02)))
            for q in((w0-.05,w0+.01,z0-.05,z1+.05),(w1-.01,w1+.05,z0-.05,z1+.05),(w0-.05,w1+.05,z0-.05,z0+.01),(w0-.05,w1+.05,z1-.01,z1+.05),(w0,w1,(z0+z1)/2+.16,(z0+z1)/2+.185)): box(*t,*q,'oak' if lo!='metal' and lo!='dark' else 'metal',.008)
        cur=w1
def warm(x,y,power,c=(1,.66,.34),z=None):
    z=z or HH; lathe([(.10,0),(.10,-.02),(.03,-.05)],'yellow',place(x,y,0,z),14); lathe([(.05,-.05),(.115,-.09),(.12,-.17),(.06,-.215)],'glowwarm',place(x,y,0,z),14); lathe([(.122,-.155),(.128,-.165),(.122,-.175)],'yellow',place(x,y,0,z),14); point(x,y,z-.42,power,c,.12)
floors('floor','ceil',{(-W2,-26):'rug',(-W2,-15.6):'walk',(-W2,-5.2):'check',(-W2,5.2):'plank',(-W2,15.6):'metal'})
for i,(a,b) in enumerate(CARS):                      # the ends of the cars, with a doorway in each but the last
    lo,hi=LOOK[i]
    for k,(p,q) in enumerate(((a-.2 if i else a-.16,a),(b,b+.2 if i<4 else b+.16))):
        if (i==0 and k==0) or (i==4 and k==1): wall(-W2-T,W2+T,p,q,0,HH,lo); continue
        for u,v in((-W2-T,-DW),(DW,W2+T)): wall(u,v,p,q,0,1.02,lo); wall(u,v,p,q,1.02,HH,hi)
        wall(-DW,DW,p,q,DH,HH,hi); y=a if k==0 else b; t=sorted((y,y+(.05 if k==0 else -.05)))
        for u,v in((-DW-.10,-DW),(DW,DW+.10)): box(u,v,*t,0,DH+.10,'oak' if i<3 else 'metal',.008)
        box(-DW-.10,DW+.10,*t,DH,DH+.10,'oak' if i<3 else 'metal',.008)
    if i<4: box(-DW,DW,b,b+.4,.0,.012,'metal',.002); anchor(f'door{i}',place(0,b+.2)); anchor(f'plate{i}',place(0,b-.06,0,2.64))
# 0. the sleeper: four bunks on each side, behind curtains
a,b=CARS[0]
for s in(1,-1):
    BK=[(-24.5+2.05*k,-24.5+2.05*(k+1)) for k in range(4)]; side(s,a,b,*LOOK[0],[(p+.45,q-.45) for p,q in BK],.98,1.40)
    for k,(p,q) in enumerate(BK):
        X=lambda u,v:sorted((s*u,s*v)); box(*X(1.08,W2),p-.03,p+.03,0,HH,'oak',.01); col(*X(1.08,W2),p-.03,p+.03,0,HH)
        for z in(.42,1.62):
            box(*X(1.08,1.13),p,q,z-.16,z+.06,'oak',.012); box(*X(1.12,W2),p+.03,q-.03,z-.13,z-.03,'oak',.004); box(*X(1.14,W2-.02),p+.05,q-.05,z-.03,z+.09,'quilt',.03); box(*X(1.22,W2-.08),q-.50,q-.09,z+.08,z+.20,'cream',.05); slab(*X(1.08,W2),p,q,z-.16,z+.09)
        blob((s*1.55,(p+q)/2-.25,1.76),(.24,.52,.10),'quilt',.1,2,k+9*(s>0)); box(*X(1.12,1.15),p+.03,p+.06,.5,1.5,'yellow',.006); box(*X(1.12,1.15),p+.30,p+.33,.5,1.5,'yellow',.006); [box(*X(1.12,1.15),p+.04,p+.32,z,z+.025,'yellow',.004) for z in(.72,.98,1.24)]
        n=k*2+(s<0); anchor(f'bunk{n}',place(s*1.055,(p+q)/2,-s*R)); anchor(f'in{n}',place(s*1.42,p+.72,0,.56)); anchor(f'num{n}',place(s*1.065,p+.02,-s*R,2.62)); box(*X(1.045,1.065),p,q,2.40,2.425,'yellow',.004)
    p=BK[-1][1]; box(*sorted((s*1.08,s*W2)),p-.03,p+.03,0,HH,'oak',.01); col(*sorted((s*1.08,s*W2)),p-.03,p+.03,0,HH)
for y in(-25.2,-21.4,-17.6): warm(0,y,20)
anchor('w0',place(1.45,-25.4,.2,.0)); anchor('w1',place(-1.45,-25.3,-.3,.0)); picture(0,a+.02,1.62,0,.9,.6,'pic1')
# 1. the seats
a,b=CARS[1]; WS=[(a+.75+2.35*k,a+2.25+2.35*k) for k in range(4)]
for s in(1,-1): side(s,a,b,*LOOK[1],WS)
def bench(x,y,r):
    p=place(x,y,r); b=bx(p); b(-.60,.60,-.26,.24,.30,.46,m='green',b=.05); b(-.60,.60,.17,.31,.42,1.16,m='green',b=.05); b(-.62,.62,.15,.33,1.14,1.20,m='oak',b=.02); b(-.62,.62,.28,.34,.10,1.16,m='oak',b=.01); b(-.60,.60,-.22,.26,.10,.30,m='dark',b=.01)
    for s in(-1,1): b(*sorted((s*.60,s*.66)),-.28,.34,.0,.62,m='oak',b=.012); b(*sorted((s*.585,s*.675)),-.30,.20,.62,.67,m='yellow',b=.012)
    pcol(p,-.66,.66,-.28,.34,0,1.18)
n=0
for k in range(6):
    y=a+1.15+1.5*k
    for s in(1,-1): bench(s*1.33,y,R*2); anchor(f'seat{n}',place(s*1.38,y+.02,0,.46)); n+=1
for s in(1,-1):                                       # luggage racks
    X=sorted((s*1.42,s*W2)); [box(*sorted((s*(1.44+.13*i),s*(1.455+.13*i))),a+.3,b-.3,2.20,2.215,'yellow',0) for i in range(5)]; box(*sorted((s*1.42,s*1.45)),a+.3,b-.3,2.18,2.28,'yellow',.008)
    for k in range(5): y=a+.9+2.0*k; box(*X,y-.015,y+.015,2.16,2.20,'yellow',.005)
    for y,l,m in((a+1.7,.62,'sofa'),(a+4.1,.75,'blue'),(a+5.6,.5,'navy'),(a+7.9,.7,'sofa')): z=2.225; box(*sorted((s*1.50,s*1.93)),y,y+l,z,z+.30,m,.03); [box(*sorted((s*1.49,s*1.94)),y+l*q,y+l*q+.04,z-.002,z+.305,'dark',.004) for q in(.2,.72)]
for y in(-13.4,-10.6,-7.8): warm(0,y,20,(1,.80,.52))
anchor('w2',place(-.62,-14.6,.3,.0)); anchor('w3',place(.62,-9.6,.4,.0)); anchor('w4',place(1.72,-5.95,R,.62))
box(1.62,1.9,-5.78,-5.60,.50,.56,'metal',.01); box(1.6,1.92,-5.66,-5.60,.50,1.32,'red2',.012)
# 2. the dining car
a,b=CARS[2]; WS=[(a+.85+2.35*k,a+2.35+2.35*k) for k in range(4)]
for s in(1,-1): side(s,a,b,*LOOK[2],WS)
def seat(x,y,r):
    p=place(x,y,r); b=bx(p); b(-.52,.52,-.24,.22,.28,.47,m='red',b=.05); b(-.52,.52,.14,.26,.44,1.06,m='red',b=.05); b(-.54,.54,.22,.30,.0,1.10,m='oak',b=.02); b(-.52,.52,-.20,.24,.0,.28,m='oak',b=.008); pcol(p,-.54,.54,-.24,.30,0,1.08)
for k in range(4):
    y=a+1.60+2.35*k
    for s in(1,-1):
        if k==3 and s<0: continue
        x=s*1.42; seat(x,y-.78,R*2); seat(x,y+.78,0); p=place(x,y); q=bx(p); q(-.55,.55,-.36,.36,.70,.745,m='white',b=.012); [q(-.56,.56,*sorted((t*.35,t*.365)),.50,.74,m='white',b=.004) for t in(1,-1)]; lathe([(.20,0),(.18,.03),(.04,.07),(.035,.66),(.12,.70)],'yellow',p,16); pcol(p,-.55,.55,-.36,.36,.52,.75)
        for t in(1,-1): lathe([(.05,.745),(.115,.752),(.125,.765),(.10,.760)],'white',place(x-s*.05,y+t*.20),18); box(x+.16,x+.175,y+t*.20-.08,y+t*.20+.08,.746,.752,'metal',0); box(x-.19,x-.175,y+t*.20-.08,y+t*.20+.08,.746,.752,'metal',0)
        if (k+s)%2: lathe([(.05,.746),(.045,.76),(.012,.78),(.012,.86),(.045,.90),(.05,.96),(.046,.962)],'white',place(x+s*.28,y),12)
        else: blob((x-s*.05,y+.2,.79),(.07,.055,.030),'flesh',.25,2,k); lathe([(.09,.7470),(.02,.7485)],'blood',place(x,y-.02),14)
        lathe([(.055,.746),(.05,.76),(.018,.77),(.018,.86),(.06,.88),(.085,.98),(.05,1.03)],'glowwarm',place(x+s*.42,y),12)
q=bx(place(-1.42,a+8.65)); q(-.56,.56,-.95,.95,0,.94,m='oak',b=.012); q(-.58,.60,-.98,.98,.94,.99,m='stone',b=.012); pcol(place(-1.42,a+8.65),-.58,.60,-.98,.98,0,.99)          # the bar
for i in range(9): x,y=-1.85+.02*(i%2),a+7.95+.17*i; lathe([(.038,.99),(.040,1.14),(.015,1.20),(.014,1.26),(.018,1.265)],('green','oak','red','honey')[i%4],place(x,y),10)
lathe([(.13,.99),(.13,1.17),(.10,1.21),(.03,1.23)],'metal',place(-1.2,a+9.2),16)
for y in(-3.4,-.2,3.0): warm(0,y,20,(1,.62,.32))
anchor('w5',place(-1.10,a+8.35,.4,.995)); anchor('w6',place(1.10,a+3.95,1.2,.752)); anchor('w7',place(-1.0,a+8.8,.2,.992)); anchor('chain',place(0,b-.06,0,1.15))
# 3. the baggage car. Most of it is addressed to the copy room
a,b=CARS[3]
side(1,a,b,*LOOK[3],[(a+.9,a+1.9),(b-1.9,b-.9)],1.35,1.95); side(-1,a,b,*LOOK[3],[(a+4.0,a+5.0),(b-1.6,b-.6)],1.35,1.95)
for s in(1,-1):
    for k in range(6): y=a+.12+1.95*k; box(*sorted((s*(W2-.05),s*W2)),y-.04,y+.04,0,HH,'dark',.01)
for x,y,sz,r,z in((1.42,a+2.9,1.0,.05,0),(1.45,a+2.9,.8,-.12,1.0),(1.4,a+4.05,.95,-.04,0),(-1.45,a+2.2,.95,.06,0),(-1.42,a+1.1,1.0,-.03,0),(-1.44,a+1.15,.75,.2,1.0),(.62,a+5.6,.95,.10,0),(1.5,a+5.6,.9,0,0),(1.45,a+5.65,.7,.2,.92),(-1.45,a+7.3,1.0,.05,0),(-.55,a+7.3,.85,-.12,0),(-1.42,a+7.35,.75,.25,1.0)): crate(x,y,sz,r,z)
for x,y,z,p,q,h,r in((1.55,a+7.2,0,.6,.5,.42,.1),(1.5,a+7.2,.42,.5,.45,.36,-.2),(1.6,a+7.9,0,.55,.5,.45,.0),(-1.6,a+3.3,0,.6,.5,.40,.2)): carton(x,y,z,p,q,h,r); pcol(place(x,y,r,z),-p/2,p/2,-q/2,q/2,0,h)
# a row of coffin-sized boxes with a window in each, and somebody in it
for i in range(3):
    p=place(-W2+.34,a+4.0+.72*i+.36,R); q=bx(p); q(-.34,.34,.26,.32,0,2.1,m='plank',b=.01); [q(*sorted((s*.30,s*.35)),-.28,.32,0,2.1,m='plank',b=.01) for s in(1,-1)]; q(-.35,.35,-.28,.32,2.08,2.14,m='plank',b=.01); q(-.35,.35,-.30,-.26,0,.80,m='plank',b=.01); q(-.35,.35,-.30,-.26,1.75,2.1,m='plank',b=.01); q(-.32,.32,-.24,.28,0,.05,m='shag',b=.004); pcol(p,-.36,.36,-.31,.33,0,2.14); anchor(f'box{i}',p@M.Translation((0,.05,.05)))
for y in(6.8,10.2,13.6): lamp(0,y,34,R,.8)
anchor('w8',place(.95,a+.55,.2,.0)); anchor('w9',place(-1.0,a+9.2,-.3,.0)); anchor('w10',place(-1.72,b-.35,-R,.62)); box(-1.9,-1.62,b-.18,b,.50,.56,'metal',.01); box(-1.92,-1.6,b-.06,b,.50,1.32,'red2',.012)
for n,x,y,r in(('l_a',W2-.02,a+8.9,-R),('l_b',-W2+.02,a+.42,R)): p=place(x,y,r); q=bx(p); q(-.16,.16,-.05,.02,.90,1.45,m='hazard',b=.012); q(-.12,.12,-.075,-.045,.96,1.39,m='dark',b=.01); anchor(n,p@M.Translation((0,-.09,1.17))); anchor('s'+n,p@M.Translation((0,-.055,1.62)))
q=bx(place(1.55,a+.32)); q(-.32,.32,-.2,.2,0,.62,m='oak',b=.012); pcol(place(1.55,a+.32),-.32,.32,-.2,.2,0,.62); anchor('player',place(1.55,a+.32,.25,.622))
# 4. the engine: coal on both sides, and the fire at the end
a,b=CARS[4]
for s in(1,-1):
    side(s,a,b,*LOOK[4],[(b-3.1,b-1.5)],1.05,2.05); X=sorted((s*.98,s*1.05)); box(*X,a+.35,a+5.4,0,1.05,'metal',.01); [box(*sorted((s*.96,s*1.07)),y-.04,y+.04,0,1.12,'dark',.01) for y in(a+.4,a+2.0,a+3.7,a+5.36)]; box(*sorted((s*.98,s*W2)),a+5.34,a+5.42,0,1.05,'metal',.01); col(*sorted((s*.98,s*W2)),a+.3,a+5.42,0,1.05)
    for k in range(46): y=a+.5+random.random()*4.7; x=s*(1.16+.72*random.random()); z=.92+.34*(abs(x)-1.0)+random.uniform(-.06,.10); r=random.uniform(.10,.20); blob((x,y,z),(r,r*1.1,r*.85),'road',.45,1,k+99*(s>0))
F=b-.62; q=bx(place(0,F)); lathe([(1.18,0),(1.24,.03),(1.24,.10),(1.20,.14)],'dark',place(0,F-.02,0,1.42)@M.Rotation(R,4,'X'),40); lathe([(1.22,0),(1.22,.6)],'metal',place(0,b,0,1.42)@M.Rotation(R,4,'X'),40)
for k in range(24): t=k*math.tau/24; lathe([(.030,0),(.030,.022),(.012,.034)],'metal',place(1.12*math.cos(t),F-.155,0,1.42+1.12*math.sin(t))@M.Rotation(R,4,'X'),8)
col(-1.26,1.26,F-.16,b,0,HH); box(-W2,W2,F+.05,b,0,HH,'dark',.004); col(-W2,W2,F+.05,b,0,HH)
G=F-.17                                                # the firebox mouth
box(-.42,-.34,G-.05,G+.06,.42,1.14,'metal',.012); box(.34,.42,G-.05,G+.06,.42,1.14,'metal',.012); box(-.42,.42,G-.05,G+.06,1.10,1.18,'metal',.012); box(-.42,.42,G-.05,G+.06,.38,.46,'metal',.012); box(-.36,.36,G-.012,G-.002,.44,1.12,'glowfire',0); anchor('fire',place(0,G-.04,0,.46)); box(-.60,.60,G-.42,G+.1,.30,.34,'metal',.01)
for x,z,r in((-.62,1.85,.15),(0,2.10,.19),(.60,1.88,.14),(-.72,1.40,.10),(.75,1.42,.10)): p=place(x,G+.02,0,z)@M.Rotation(R,4,'X'); lathe([(r,0),(r*1.08,.02),(r*1.08,.055),(r*.94,.06)],'yellow',p,20); lathe([(r*.94,.050),(.004,.052)],'white',p,20); box(-.008,.008,-.01,r*.75,.056,.060,'red2',0,p@M.Rotation(1.1*x+2.0,4,'Z'))
for x0,x1,z0,z1 in((-.62,-1.0,1.70,.5),(.60,1.02,1.74,.45),(0,.0,2.26,2.72),(-.9,-1.3,1.9,2.6),(.9,1.35,1.95,2.62)): pipe((x0,G+.0,z0),(x0,G-.07,z0),.028,'yellow'); pipe((x0,G-.07,z0),(x1,G-.07,z1),.028,'yellow')
for x,z in((-.98,1.18),(.98,1.12)): p=place(x,G-.10,0,z)@M.Rotation(R,4,'X'); lathe([(.11,0),(.13,.012),(.11,.024),(.095,.012),(.11,0)],'red2',p,20); [box(-.105,.105,-.010,.010,.006,.018,'red2',0,p@M.Rotation(t,4,'Z')) for t in(0,R)]
for n,x,y,r in(('l_fire',-W2+.02,b-1.25,R),('l_brake',W2-.02,b-1.25,-R)): p=place(x,y,r); q=bx(p); q(-.18,.18,-.05,.02,.80,1.45,m='hazard' if n=='l_fire' else 'red2',b=.012); q(-.12,.12,-.075,-.045,.88,1.37,m='dark',b=.01); anchor(n,p@M.Translation((0,-.09,1.12))); anchor('s'+n,p@M.Translation((0,-.055,1.64)))
point(0,G-.35,.85,34,(1,.36,.08),.25); point(0,b-3.2,2.6,20,(1,.62,.32),.12); warm(0,b-3.2,1); lamp(0,a+2.6,22,R,.8)
anchor('w11',place(.55,a+5.75,.15,.0)); anchor('w12',place(-.75,b-3.9,-.2,.0))
# ---- moving parts
def door():                                            # slides sideways into the wall
    box(-DW-.03,DW+.03,-.030,.030,0,DH+.02,'oak',.012)
    for f in(-1,1):
        Y=sorted((f*.028,f*.046)); [box(x0,x1,*Y,z0,z1,'oak',.012) for x0,x1,z0,z1 in((-DW,-DW+.11,0,DH),(DW-.11,DW,0,DH),(-DW,DW,0,.18),(-DW,DW,.98,1.10),(-DW,DW,DH-.14,DH))]; box(-.36,.36,*sorted((f*.030,f*.040)),1.30,2.12,'glass2',.004); box(.40,.50,*sorted((f*.03,f*.055)),1.08,1.30,'yellow',.008); box(.43,.47,*sorted((f*.05,f*.10)),1.14,1.25,'yellow',.012)
def curtain():                                         # hangs from the rod, front = -Y, gathers towards +X
    bm=bmesh.new(); n=44; V_=[[bm.verts.new((-1.0+2.0*i/n,.026*math.sin(i*1.35)+.010*math.sin(i*.6+z),2.40-1.98*z+.02*math.sin(i*.7)*(z>.9))) for i in range(n+1)] for z in(0,.03,.35,.7,1)]
    for A,B in zip(V_,V_[1:]): [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(n)]
    kit.finish(bm,'velvet',None,0,True); [lathe([(.022,-.006),(.026,0),(.022,.006)],'yellow',place(-.95+.19*i,0,0,2.412)@M.Rotation(R,4,'Y'),10) for i in range(11)]
def case():                                            # stands on its feet, handle up
    box(-.30,.30,-.10,.10,.02,.44,'sofa',.03); [box(x-.022,x+.022,-.108,.108,.012,.448,'dark',.004) for x in(-.17,.17)]
    for x in(-.28,.28):
        for z in(.05,.41): box(x-.035,x+.035,-.106,.106,z-.035,z+.035,'yellow',.012)
    [box(x-.03,x+.03,-.118,-.100,.36,.42,'yellow',.006) for x in(-.09,.09)]; tube([V((-.09,0,.44)),V((-.08,0,.50)),V((0,0,.515)),V((.08,0,.50)),V((.09,0,.44))],.014,'dark',8); box(.20,.24,-.112,-.108,.12,.26,'cream',.002)
def ext():
    lathe([(.070,0),(.078,.012),(.078,.40),(.060,.45),(.028,.475),(.028,.51)],'red2',place(0,0),18); lathe([(.079,.12),(.080,.125),(.080,.30),(.079,.305)],'cream',place(0,0),18); box(-.02,.02,-.13,.05,.52,.545,'dark',.006); box(-.016,.016,-.12,.04,.565,.585,'dark',.006,M.Rotation(.12,4,'X')); lathe([(.030,.505),(.030,.53)],'yellow',place(0,0),10); tube([V((0,.03,.52)),V((.03,.10,.50)),V((.04,.115,.35)),V((.035,.10,.16))],.012,'dark',8); lathe([(.014,0),(.026,.09)],'dark',place(.035,.10,0,.07),10)
def pan():
    lathe([(.004,.004),(.135,.0),(.165,.045),(.172,.045),(.142,-.008),(.004,-.008)],'dark',place(0,0,0,.01),24); box(-.014,.014,.16,.46,.035,.055,'dark',.008); lathe([(.012,0),(.02,.005),(.02,.010),(.012,.015)],'dark',place(0,.455,0,.037),10)
def bottle(): lathe([(.038,0),(.042,.01),(.042,.17),(.016,.24),(.015,.30),(.020,.302),(.020,.315)],'green',place(0,0),14); lathe([(.0425,.05),(.0435,.055),(.0435,.135),(.0425,.14)],'cream',place(0,0),14)
def shovel():
    lathe([(.016,.22),(.018,.6),(.016,1.02)],'wood',place(0,0),10); box(-.07,.07,-.013,.013,1.05,1.075,'wood',.008); [box(*sorted((s*.055,s*.075)),-.012,.012,1.0,1.07,'metal',.004) for s in(1,-1)]; box(-.02,.02,-.012,.012,.98,1.02,'metal',.004); lathe([(.021,.18),(.023,.34),(.018,.36)],'metal',place(0,0),10)
    bm=bmesh.new(); g=[[bm.verts.new(((-.13+.065*i)*(1-.10*(j/4)**3),.02-.030*math.cos((i-2)*.8),.24-.085*j-.02*math.cos((i-2)*.75)*(j==3))) for i in range(5)] for j in range(4)]
    for A,B in zip(g,g[1:]): [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(4)]
    kit.finish(bm,'metal',None,0,True).modifiers.new('s','SOLIDIFY').thickness=.008
def key(): lathe([(.040,-.006),(.056,-.006),(.056,.006),(.040,.006),(.040,-.006)],'yellow',place(0,0,0,.10)@M.Rotation(R,4,'X'),18); lathe([(.010,-.10),(.010,.05)],'yellow',place(0,0),10); box(.004,.048,-.006,.006,-.095,-.070,'yellow',.002); box(.004,.036,-.006,.006,-.060,-.040,'yellow',.002)
def ticket():
    box(-.075,.075,-.042,.042,0,.004,'butter',0); box(-.066,.066,-.034,.034,.0035,.005,'cream',0); [box(-.05,.02,y,y+.005,.0045,.0058,'dark',0) for y in(.016,.004,-.008)]; box(.032,.054,-.022,.022,.0045,.0058,'red2',0)
def lever(): lathe([(.030,-.07),(.034,-.06),(.034,.06),(.030,.07)],'metal',M.Rotation(R,4,'Y'),14); tube([V((0,-.02,0)),V((0,-.20,0)),V((0,-.34,0))],.015,'metal',10); lathe([(.024,0),(.029,.02),(.029,.11),(.020,.13)],'red2',M.Translation((0,-.32,0))@M.Rotation(R,4,'X'),14)
def chain():                                           # across the door, with a lock in the middle. Front = -Y
    for s in(1,-1):
        for k in range(13): t=k/12; x=-.70+1.40*t; z=s*(.42-.84*t); p=place(x,-.04-.03*math.sin(t*math.pi),0,z)@M.Rotation(-s*.54,4,'Y')@M.Rotation(R*(k%2),4,'X'); lathe([(.026,-.007),(.042,-.007),(.042,.007),(.026,.007),(.026,-.007)],'metal',p@M.Diagonal((1.7,1,1,1)),12)
    box(-.075,.075,-.125,-.065,-.10,.05,'yellow',.014); tube([V((-.045,-.095,.05)),V((-.045,-.095,.12)),V((0,-.095,.15)),V((.045,-.095,.12)),V((.045,-.095,.05))],.012,'metal',8); box(-.010,.010,-.128,-.124,-.05,-.005,'dark',.002)
def fdoor():                                           # the firebox door, hinge at x=0
    box(0,.66,-.035,.0,0,.62,'metal',.02); [box(.02,.60,-.05,-.03,z,z+.05,'dark',.008) for z in(.10,.46)]; lathe([(.018,0),(.024,.03),(.018,.05)],'yellow',place(.58,-.035,0,.31)@M.Rotation(R,4,'X'),10)
def tapeplayer():
    box(-.17,.17,-.11,.11,0,.07,'dark',.014); box(-.16,.16,-.02,.10,.068,.078,'metal',.004); [box(-.13+.05*i,-.09+.05*i,-.095,-.050,.066,.085,'white' if i else 'red2',.004) for i in range(5)]; box(-.065,.065,.0,.080,.076,.090,'cream',.004); [lathe([(.010,.090),(.016,.0905),(.016,.092),(.010,.092)],'dark',place(x,.045),12) for x in(-.03,.03)]; box(.09,.15,.0,.08,.077,.080,'dark',.002)
def pine():
    lathe([(.16,0),(.10,1.2)],'bark',place(0,0),7)
    for k in range(5): z=.9+1.15*k; r=1.7*(1-k/5.6); lathe([(r,z),(r*.62,z+.55),(.05,z+1.75)],'moss',place(0,0,k*.7),9)
def pole(): lathe([(.13,0),(.09,7.0)],'bark',place(0,0),8); box(-1.0,1.0,-.05,.05,6.2,6.34,'bark',.01); [lathe([(.05,0),(.06,.05),(.03,.14)],'white',place(x,0,0,6.34),8) for x in(-.85,-.4,.4,.85)]
def school():                                          # the night school, from the train. Front = -Y
    box(-9,9,0,7,0,6.2,'brick',.02); box(-2.2,2.2,-.8,0,0,7.6,'brick',.02); box(-9.3,9.3,-.3,7.3,6.2,6.6,'stone',.03); box(-2.5,2.5,-1.1,.2,7.6,8.0,'stone',.03); box(-.9,.9,-.86,-.78,0,2.5,'dark',.02)
    for x in(-7.6,-5.8,-4.0,4.0,5.8,7.6):
        for z in(1.2,3.9): box(x-.62,x+.62,-.05,.05,z,z+1.5,'stone',.02); box(x-.52,x+.52,-.08,-.04,z+.1,z+1.4,'glowwarm' if (x,z) in((4.0,3.9),(5.8,3.9)) else 'dark',0); box(x-.02,x+.02,-.10,-.06,z+.1,z+1.4,'stone',0)
    lathe([(.75,0),(.75,.08)],'white',place(0,-.80,0,6.3)@M.Rotation(R,4,'X'),20); box(-.03,.03,-.95,-.88,6.3,6.85,'dark',0); box(0,.38,-.95,-.88,6.28,6.34,'dark',0)
def sign(): [lathe([(.05,0),(.05,2.6)],'metal',place(x,0),8) for x in(-.9,.9)]; box(-1.25,1.25,-.05,0,1.5,2.7,'cream',.02); box(-1.2,1.2,-.058,-.045,1.55,2.65,'dark',.01)
def front():                                           # on the street: a platform, and the last car waiting. Front = -Y
    box(-3.6,3.6,-1.15,.1,0,.16,'stone',.02); box(-3.6,3.6,-1.16,-1.04,.155,.17,'yellow',.004)
    for u,v in((-3.4,-.72),(.72,3.4)): box(u,v,0,.18,.16,1.25,'navy',.02); box(u,v,0,.18,2.15,3.05,'navy',.02)
    box(-.72,.72,0,.18,2.65,3.05,'navy',.02); box(-3.45,3.45,-.03,0,1.22,1.30,'yellow',.008); box(-3.45,3.45,-.03,0,.40,.45,'yellow',.008)
    for s in(1,-1):
        for x0,x1 in((.72,1.0),(1.9,2.1),(3.0,3.4)): box(*sorted((s*x0,s*x1)),0,.18,1.25,2.15,'navy',.02)
        for x0,x1 in((1.0,1.9),(2.1,3.0)): box(*sorted((s*x0,s*x1)),.10,.12,1.25,2.15,'glowwarm',0); [box(*sorted((s*(x0-.03),s*(x1+.03))),-.03,.02,z,z+.05,'yellow',.008) for z in(1.23,2.12)]; box(*sorted((s*(x0+.12),s*(x0+.52))),.06,.10,1.25,1.72,'dark',.10); lathe([(.10,0),(.15,.08),(.15,.2),(.08,.28)],'dark',place(s*(x0+.32),.075,0,1.70)@M.Diagonal((1,.16,1,1)),12)
        box(*sorted((s*.62,s*.74)),-.05,.2,.16,2.7,'yellow',.012); lathe([(.06,0),(.10,.05),(.10,.22),(.04,.28)],'glowwarm',place(s*1.0,-.12,0,2.42),12)
    box(-3.5,3.5,-.10,2.4,3.05,3.22,'dark',.05); box(-3.3,3.3,.2,2.2,3.2,3.42,'dark',.09); box(-3.4,-.7,.18,2.3,.16,3.05,'navy',.01); box(.7,3.4,.18,2.3,.16,3.05,'navy',.01); box(-.72,.72,1.5,1.6,.16,3.05,'velvet',.01)
    for x in(-2.7,-1.9,1.9,2.7): lathe([(.10,0),(.40,.02),(.42,.05),(.42,.10),(.36,.11)],'metal',place(x,.02,0,.05)@M.Rotation(R,4,'X'),20)
    q=place(4.55,-.2); b=bx(q); b(-.75,.75,-.55,.55,0,1.05,m='oak',b=.02); b(-.82,.82,-.68,.6,1.03,1.10,m='oak',b=.02); [b(*sorted((s*.67,s*.75)),-.55,.55,1.1,2.4,m='oak',b=.02) for s in(1,-1)]; b(-.75,.75,.47,.55,1.1,2.4,m='velvet',b=.01); b(-.92,.92,-.75,.70,2.4,2.52,m='navy',b=.03); [b(x-.012,x+.012,-.52,-.50,1.10,2.4,m='yellow',b=0) for x in(-.55,-.33,-.11,.11,.33,.55)]; lathe([(.05,2.40),(.10,2.34),(.10,2.24),(.05,2.20)],'glowwarm',q,12)
for n,f in(('traindoor',door),('curtain',curtain),('case',case),('ext',ext),('pan',pan),('bottle',bottle),('shovel',shovel),('trainkey',key),('ticket',ticket),('trainlever',lever),('chain',chain),('firedoor',fdoor),('tapeplayer',tapeplayer),('pine',pine),('pole',pole),('schoolfar',school),('kmsign',sign),('trainfront',front)): solo(n,f)
export('train')
