"""The glitching house across the street: one room, every wall covered. Built where the house stands in lobby.py. usage: python den.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(44); X0,X1,Y0,Y1=-3.4,3.4,-36.4,-29.62; HH=2.9
setup(HH,[(X0,X1,Y0,Y1)],1,[(0,.12,'wood',.025)]); ALIAS.update(cream='grime')
for w in((X0-.1,X0,Y0-.1,Y1+.1),(X1,X1+.1,Y0-.1,Y1+.1),(X0,X1,Y0-.1,Y0),(X0,-.5,Y1,Y1+.03),(.5,X1,Y1,Y1+.03),(-.5,.5,Y1,Y1+.03,2.2)): wall(*w,m='schw')
floors('plank','ceil'); col(X0,X1,Y0,Y1,HH,HH+.1); box(-.5,.5,Y1,Y1+.13,-.01,.004,'plank',0)
def door():
    box(0,.985,-.025,.025,.02,2.18,'blue2',.008)
    for a,b in((.2,.95),(1.15,2.0)): [box(x,x+.34,s*.030-.006,s*.030+.006,a,b,'blue2',.01) for x in(.11,.54) for s in(-1,1)]
    for s in(-1,1): lathe([(.028,0),(.012,.014),(.012,.04),(.030,.055),(.026,.08),(.006,.085)],'yellow',M.Translation((.90,s*.025,1.02))@M.Rotation(-s*R,4,'X'),16)
solo('tdoor',door); anchor('tdoor',place(-.5,-29.56))
# walls: (corner, along, facing, length)
WALLS=[(V((X0,Y0,0)),V((1,0,0)),math.pi,6.8),(V((X1,Y0,0)),V((0,1,0)),-R,6.78),(V((X0,Y0,0)),V((0,1,0)),R,6.78),(V((.62,Y1,0)),V((1,0,0)),0,2.78),(V((X0,Y1,0)),V((1,0,0)),0,2.78)]
def on(w,u,z,out=0): o,d,r,_=w; return M.Translation(o+d*u+V((0,0,z)))@M.Rotation(r,4,'Z')@M.Translation((0,-out,0))
pins=[]; n_=0
for wi,w in enumerate(WALLS):
    L=w[3]; k=round(L/1.7)
    for i in range(k):                               # cork boards edge to edge
        a,b=.05+i*(L-.1)/k,.05+(i+1)*(L-.1)/k-.04; p=on(w,(a+b)/2,1.35); h=(b-a)/2; box(-h,h,-.02,0,-.98,1.12,'corkb',0,p); [box(*q,'wood',.004,p) for q in((-h,h,-.035,0,-1.02,-.97),(-h,h,-.035,0,1.10,1.15),(-h,-h+.04,-.035,0,-1.0,1.13),(h-.04,h,-.035,0,-1.0,1.13))]
    m=int(L*8); 
    for i in range(m):                               # paper, notes and photographs, each with a pin
        u=.2+(i+.5)*(L-.4)/m+random.uniform(-.12,.12); z=.52+1.78*((i*.618)%1); q=on(w,u,z,.024+.0012*(i%5))@M.Rotation(random.uniform(-.16,.16),4,'Y'); anchor(f'note{n_}',q); n_+=1
        if random.random()<.62: c=on(w,u,z+.055,.036); pins.append((wi,c.to_translation(),u,z)); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.011); bm.transform(c); finish(bm,random.choice(['red2','red2','yellow2','blue2']),None,0,True)
def string(a,b,sag): tube([a.lerp(b,t/8)-V((0,0,sag*4*(t/8)*(1-t/8))) for t in range(9)],.0032,'red2',5)
for wi in range(5):                                  # red string, everything leads to everything
    P=[p for p in pins if p[0]==wi]
    for i,p in enumerate(P):
        near=sorted(P,key=lambda q:abs(math.hypot(q[2]-p[2],q[3]-p[3])-random.uniform(.5,1.3))); [string(p[1],q[1],.012) for q in near[:2] if q is not p]
# the television, hollow so there is somewhere for him to be
TV=place(0,-33.2,math.pi); B=bx(TV); W_,D_=.72,.80
for q in((-W_,-.53,0,D_,.36,1.20),(.53,W_,0,D_,.36,1.20),(-W_,W_,0,D_,1.20,1.36),(-W_,W_,0,D_,.10,.36)): B(*q,m='honey',b=.02)
B(-W_,W_,D_-.03,D_,.1,1.36,m='dark',b=0); B(-.535,.535,.02,D_-.03,.352,.36,m='dark',b=0); B(-.535,.535,.02,D_-.03,1.19,1.198,m='dark',b=0); [B(*sorted((s*.535,s*.527)),.02,D_-.03,.36,1.20,m='dark',b=0) for s in(-1,1)]
for q in((-.56,.56,1.17,1.24),(-.56,.56,.32,.39)): B(q[0],q[1],-.035,.03,q[2],q[3],m='dark',b=.02)
for s in(-1,1): B(*sorted((s*.56,s*.49)),-.034,.029,.385,1.175,m='dark',b=.01); lathe([(.03,0),(.022,.10)],'wood',TV@M.Translation((s*.6,.1,0)),10); lathe([(.03,0),(.022,.10)],'wood',TV@M.Translation((s*.6,.7,0)),10)
for k in range(2): lathe([(.045,0),(.045,.02),(.032,.03),(.030,.05)],'yellow',TV@M.Translation((.63,0,1.0-.16*k))@M.Rotation(R,4,'X'),20)
[B(.585,.675,-.008,.004,.45+i*.03,.46+i*.03,m='dark',b=0) for i in range(9)]; pcol(TV,-W_,W_,0,D_,0,1.36); anchor('tv',TV@M.Translation((0,.0,.78)))
for s in(-1,1): tube([(0,-33.5,1.36),(s*.30,-33.5,1.85),(s*.42,-33.45,2.12)],.006,'metal',6)
for i,p in enumerate(sorted(pins,key=lambda p:-p[3])[:16]): string(p[1],V((random.uniform(-.3,.3),-33.45+random.uniform(-.1,.1),1.37)),.05)
# a heap of dead sets, still on
def small(x,y,r,z,s,k):
    p=place(x,y,r,z); B=bx(p); B(-.30*s,.30*s,0,.42*s,0,.48*s,m=['cream','dark','honey'][k%3],b=.03); B(-.25*s,.18*s,-.012,.01,.07*s,.42*s,m='dark',b=.012); pcol(p,-.3*s,.3*s,0,.42*s,0,.48*s); anchor(f'mini{k}',p@M.Translation((-.035*s,-.0145,.245*s))@M.Diagonal((s,1,s,1)))
for k,q in enumerate(((-2.6,-35.6,2.6,0,1.25),(-1.8,-35.95,3.0,0,1.1),(-2.45,-35.75,2.8,.60,1.0),(-1.75,-35.9,3.3,.53,.8),(2.75,-31.0,-1.9,0,1.1),(2.9,-31.75,-1.5,0,.9),(2.85,-31.05,-1.75,.53,.9))): small(*q,k)
def wire(a,b,s=0): tube([V(a).lerp(V(b),t/7)+V((.18*math.sin(t*1.7+s),.18*math.cos(t*2.1+s),0))*math.sin(math.pi*t/7) for t in range(8)],.012,'dark',6)
for i,a in enumerate(((-2.4,-35.2,.015),(-1.8,-35.5,.015),(2.4,-31.2,.015),(2.5,-31.9,.015),(3.2,-33.5,.015))): wire(a,(random.uniform(-.4,.4),-34.0,.015),i)
# desk, mattress, rubbish
table(-2.7,-31.6,R,1.3,.62,.55); [box(-.11,.11,-.15,.15,0,.004,'white',0,place(-2.7+random.uniform(-.2,.2),-31.6+random.uniform(-.5,.5),random.uniform(0,3),.602+i*.002)) for i in range(9)]
lathe([(.08,0),(.08,.02),(.015,.03),(.015,.26)],'dark',place(-2.9,-31.2,0,.60),16); lathe([(.10,.24),(.05,.36)],'glowwarm',place(-2.9,-31.2,0,.60),18); point(-2.75,-31.25,.98,9,(1,.62,.3),.06)
box(-.45,.45,-.95,.95,.0,.16,'quilt',.05,place(-2.75,-33.5,.05)); pcol(place(-2.75,-33.5),-.45,.45,-.95,.95,0,.16); [lathe([(.033,0),(.033,.11),(.028,.115)],m,place(x,y,0),12) for x,y,m in((-1.5,-31.0,'red2'),(-1.6,-31.2,'teal'),(1.4,-35.7,'red2'),(1.6,-30.6,'blue2'),(-1.9,-32.3,'yellow2'))]
[box(-.10,.10,-.14,.14,0,.003,random.choice(['white','butter','paper']),0,place(random.uniform(-2.2,2.6),random.uniform(-35.8,-30.2),random.uniform(0,6),.001+i*.0004)) for i in range(26)]
# where he gave up
anchor('corpse',place(2.55,-34.9,-R)); blob((2.75,-34.9,.004),(.62,.75,.006),'blood',.12,3,3); blob((2.1,-34.55,.004),(.22,.16,.005),'blood',.2,3,5); lathe([(.010,0),(.010,.20),(.002,.235)],'metal',M.Translation((2.02,-34.6,.012))@M.Rotation(R,4,'Y'),8)
lathe([(.002,2.62),(.012,2.64),(.012,HH)],'dark',place(.2,-34.9),8); lathe([(.012,2.54),(.040,2.58),(.030,2.64)],'glowwarm',place(.2,-34.9),14); point(.2,-34.9,2.45,20,(1,.66,.36),.05); point(0,-32.7,.85,26,(.55,.75,1),.25); [point(*q,(.5,.8,1),.15) for q in((-2.2,-35.1,.6,6),(2.3,-31.4,.6,6))]
export('den')
