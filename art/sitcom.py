"""Channel 1, The Sitcom: a bright living room set, and the dark seats that watch it. usage: python sitcom.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(52); SX,BK=5.0,3.6; HH=6.5; WH=3.1
setup(HH,[(-SX,SX,-3.9,BK),(-6.6,6.6,-13.2,-3.9)],1,[(0,.16,'white',.03),(1.0,1.07,'white',.03)])
def pap(x0,x1,y0,y1,z0=0): (wall(x0,x1,y0,y1,z0,1.0,'white') if z0<1 else None); wall(x0,x1,y0,y1,max(1.0,z0),WH,'atomic')
pap(-SX,-4.35,BK,BK+.12); pap(-3.25,SX,BK,BK+.12); pap(-4.35,-3.25,BK,BK+.12,2.75); pap(-SX-.12,-SX,-3.2,BK+.12); pap(SX,SX+.12,-3.2,BK+.12)
for a in((-SX-.4,-SX-.12,-3.9,BK+.4),(SX+.12,SX+.4,-3.9,BK+.4),(-SX,SX,BK+.9,BK+1.2),(-6.9,-6.6,-13.5,-3.9),(6.6,6.9,-13.5,-3.9),(-6.9,6.9,-13.5,-13.2),(-6.9,-SX-.4,-3.95,-3.8),(SX+.4,6.9,-3.95,-3.8)): col(*a,0,HH)
rect=lambda m,a,b,c,d,z,up=1:(lambda bm:(bm.faces.new([bm.verts.new(q) for q in[(a,c,z),(b,c,z),(b,d,z),(a,d,z)][::up]]),finish(bm,m)))(bmesh.new())
rect('oak',-SX,SX,-3.9,BK+.9,0); rect('dark',-6.6,6.6,-13.2,-3.9,0); rect('dark',-7,7,-13.4,5,HH,-1); box(-7,7,-13.4,-13.2,0,HH,'dark',0); [box(*sorted((s*6.6,s*6.8)),-13.4,5,0,HH,'dark',0) for s in(-1,1)]; box(-7,7,4.6,4.8,0,HH,'dark',0)
for s in(-1,1): box(*sorted((s*5.0,s*6.6)),-3.95,-3.8,0,HH,'velvet',0); box(*sorted((s*(SX+.0),s*(SX+.16))),-3.25,BK+.14,WH,WH+.06,'wood',0)
box(-6.6,6.6,-4.0,-3.8,3.9,HH,'velvet',0); box(-SX,SX,BK-.02,BK+.16,WH,WH+.06,'wood',0)
# the set
p=place(-3.8,BK,0); [box(*sorted((s*.55,s*.68)),-.06,.16,0,2.75,'white',.01,p) for s in(-1,1)]; box(-.75,.75,-.07,.16,2.75,2.9,'white',.01,p); box(-1.2,1.2,.75,.9,0,3.2,'dark',0,p); anchor('door',place(-3.8,BK+.45))
def leaf(): box(0,1.08,-.03,.03,.01,2.73,'teal',.01); [box(x,x+.36,-.045,.045,a,b,'teal',.012) for x in(.12,.60) for a,b in((.25,1.1),(1.35,2.5))]; [lathe([(.012,0),(.03,.05),(.006,.08)],'yellow',M.Translation((.98,s*.03,1.15))@M.Rotation(-s*R,4,'X'),14) for s in(-1,1)]
solo('setdoor',leaf); anchor('setdoor',place(-4.34,BK+.05))
ALIAS['sofa']='red2'; sofa(0,.9,0,w=2.7); sofa(-2.9,.1,.9,w=1.35); ALIAS.pop('sofa'); rug(-.2,-.6,4.4,3.0,'shag'); table(-.2,-.75,0,1.2,.55,.34,'honey'); anchor('sofa',place(0,.85,0,.5))
table(3.2,1.2,0,1.5,1.5,.52,'honey'); box(-.80,.80,-.80,.80,.565,.575,'white',.0,place(3.2,1.2)); [box(*q,.36,.575,'white',0,place(3.2,1.2)) for q in((-.80,.80,-.81,-.80),(-.80,.80,.80,.81),(-.81,-.80,-.8,.8),(.80,.81,-.8,.8))]; anchor('turkey',place(3.2,1.2,0,.575))
for i,(dx,dy,r) in enumerate(((0,1.12,0),(1.12,0,-R),(-1.12,.1,R))): chair(3.2+dx,1.2+dy,r,'honey'); anchor(f'seat{i}',place(3.2+dx,1.2+dy,r))
for dx,dy in((0,-.55),(0,.58),(.58,0),(-.58,0)): lathe([(.03,0),(.115,.006),(.13,.018),(.11,.012)],'white',place(3.2+dx,1.2+dy,0,.575),22); [box(dx+s*.17-.008,dx+s*.17+.008,dy-.09,dy+.09,.577,.582,'metal',0,place(3.2,1.2)) for s in(-1,1)]
def turkey():
    lathe([(.05,0),(.30,.01),(.33,.03),(.30,.025)],'metal',M.Diagonal((1.05,.85,1,1)),32); blob((0,0,.155),(.225,.175,.135),'crust',.05,4,2); blob((0,-.07,.20),(.15,.11,.09),'crust',.05,3,4)
    for s in(-1,1): tube([(s*.13,.03,.13),(s*.24,-.03,.17),(s*.27,-.13,.15)],lambda t:.085-.050*t,'crust',14); tube([(s*.268,-.12,.152),(s*.275,-.19,.146)],.017,'white',10); blob((s*.275,-.195,.145),(.026,.017,.020),'white',.1,2); tube([(s*.17,.10,.19),(s*.24,.05,.16),(s*.19,-.02,.13)],lambda t:.038-.012*t,'crust',10)
    lathe([(.070,0),(.078,.008),(.060,.012),(.004,.006)],'dark',M.Translation((0,-.182,.150))@M.Rotation(R,4,'X'),18); [blob((.27*math.cos(a),.20*math.sin(a),.035),(.05,.035,.02),'leaf',.4,2,a) for a in[i*.63 for i in range(10)]]
solo('turkey',turkey)
box(-1.35,1.35,BK-.09,BK,1.15,2.45,'white',.015,place(.4,0)); rect_=box(-1.22,1.22,BK-.10,BK-.085,1.27,2.33,'sky',0,place(.4,0)); [box(x-.02,x+.02,BK-.12,BK-.08,1.27,2.33,'white',.004,place(.4,0)) for x in(-.41,.41)]; box(-1.22,1.22,BK-.12,BK-.08,1.78,1.82,'white',.004,place(.4,0)); [box(*sorted((s*1.62,s*1.2)),BK-.16,BK-.10,1.0,2.6,'velvet',.02,place(.4,0)) for s in(-1,1)]
picture(-1.9,BK-.0,1.9,0,.8,.6,'pic1'); picture(3.4,BK,1.95,0,.9,.7,'pic2'); picture(-SX,1.2,1.9,R,.7,.9,'pic2'); picture(SX,-1.2,1.9,-R,.8,.6,'pic1'); floorlamp(-1.9,2.6,1.6,30); floorlamp(4.5,-2.4,1.6,30)
p=place(-4.68,-1.3,R); B=bx(p); B(-.8,.8,-.25,.25,.12,.62,m='honey',b=.02); [B(-.78+i*.4,-.40+i*.4,-.265,-.25,.16,.58,m='wood',b=.01) for i in range(4)]; pcol(p,-.8,.8,-.25,.25,0,.62); lathe([(.07,0),(.11,.10),(.05,.22),(.07,.26)],'teal',place(-4.7,-1.6,0,.62),20); [tube([(-4.7,-1.6,.85),(-4.7+math.cos(a)*.1,-1.6+math.sin(a)*.1,1.1)],.006,'leaf',5) for a in range(5)]; [blob((-4.7+math.cos(a)*.1,-1.6+math.sin(a)*.1,1.12),(.05,.05,.04),['red2','yellow2'][a%2],.2,2,a) for a in range(5)]
lathe([(.16,0),(.18,.02),(.18,.05),(.0,.06)][:-1],'dark',place(-4.7,-.9,0,.62),20)
# studio: lights, cameras, the board that tells you what to do
pipe((-6,-3.3,4.7),(6,-3.3,4.7),.03,'dark'); pipe((-6,.4,5.2),(6,.4,5.2),.03,'dark')
for x,y,z in((-4,-3.3,4.7),(-1.6,-3.3,4.7),(1.6,-3.3,4.7),(4,-3.3,4.7),(-3,.4,5.2),(0,.4,5.2),(3,.4,5.2)):
    d=(V((x*.6,.9 if y<0 else 1.6,.5))-V((x,y,z-.35))).normalized(); q=M.Translation((x,y,z-.32))@d.to_track_quat('Z','Y').to_matrix().to_4x4(); lathe([(.08,-.2),(.13,-.15),(.14,.12),(.17,.2)],'dark',q,18); lathe([(.13,.13),(.02,.14)],'glowwarm',q,18); box(x-.015,x+.015,y-.015,y+.015,z-.3,z,'dark',0)
    l=bpy.data.lights.new('s','SPOT'); l.energy=330; l.spot_size=1.35; l.spot_blend=.7; l.color=(1,.86,.66); l.shadow_soft_size=.12; o=bpy.data.objects.new('s',l); o.matrix_world=q@M.Translation((0,0,.25))@M.Rotation(math.pi,4,'X'); sc.collection.objects.link(o)
B=bx(place(0,-3.7,math.pi,2.32)); B(-1.35,1.35,-.08,.10,-.38,.42,m='dark',b=.02); B(-1.42,1.42,-.05,.12,-.44,.48,m='yellow',b=.02); anchor('order',place(0,-3.615,math.pi,2.34)); [pipe((s*1.1,-3.7,2.8),(s*1.1,-3.7,5),.012,'dark') for s in(-1,1)]
for s in(-1,1):
    p=place(s*3.6,-4.7,math.pi+s*.45); B=bx(p); B(-.2,.2,-.35,.4,.95,1.4,m='metal',b=.03); B(-.13,.13,-.32,.32,1.4,1.62,m='dark',b=.05); lathe([(.10,0),(.11,.22),(.13,.26)],'dark',p@M.Translation((0,-.33,1.17))@M.Rotation(R,4,'X'),18); lathe([(.10,.2),(.01,.21)],'glass2',p@M.Translation((0,-.36,1.17))@M.Rotation(R,4,'X'),18); lathe([(.28,0),(.28,.08),(.06,.14),(.05,.95)],'dark',p,18); lathe([(.022,1.62),(.02,1.66)],'glowred',p@M.Translation((0,-.2,0)),10); pcol(p,-.25,.25,-.35,.4,0,1.6)
# seats on steps, an aisle up the middle, and the way out at the top
for k in range(5):
    y1,y0=-5.7-k*1.35,-5.7-(k+1)*1.35; z=.26*(k+1); [box(*sorted((s*.85,s*6.6)),y0,y1,0,z,'dark',0) for s in(-1,1)]; [col(*sorted((s*.85,s*6.6)),y0,y1,0,z) for s in(-1,1)]
    for j in range(2): yy=y1-j*.675; box(-.85,.85,yy-.675,yy,0,z-.13+.13*j,'red2',.0); col(-.85,.85,yy-.675,yy,0,z-.13+.13*j); box(-.85,.85,yy-.03,yy,z-.14+.13*j,z-.128+.13*j,'yellow2',0)
    for s in(-1,1):
        for i in range(7):
            x=s*(1.3+i*.75); p=place(x,y1-.72,math.pi,z); B=bx(p); B(-.27,.27,-.22,.22,.18,.30,m='velvet',b=.04); B(-.27,.27,.20,.30,.18,.86,m='velvet',b=.04); [B(*sorted((t*.33,t*.27)),-.22,.28,0,.48,m='wood',b=.01) for t in(-1,1)]; anchor(f'fan{k*14+i+(7 if s>0 else 0)}',place(x,y1-.70,math.pi,z+.30))
        col(*sorted((s*.95,s*6.6)),y1-1.05,y1-.45,z,z+.85)
box(-6.6,6.6,-13.2,-12.45,0,1.3,'dark',0); col(-6.6,6.6,-13.2,-12.45,0,1.3); p=place(0,-13.12,math.pi,1.3); B=bx(p)
for q in((-1.35,-1.05,0,2.1),(1.05,1.35,0,2.1),(-1.35,1.35,1.95,2.25),(-1.35,1.35,-.0,.16)): B(q[0],q[1],-.12,.05,q[2],q[3],m='honey',b=.03)
anchor('exit',p@M.Translation((0,-.02,1.05)))
def fan(): blob((0,0,.22),(.17,.13,.25),'navy',.05,3,1); [tube([(s*.15,0,.36),(s*.20,-.10,.18),(s*.08,-.22,.12)],.045,'navy',8) for s in(-1,1)]; tube([(0,0,.42),(0,-.01,.52)],.045,'cream',8)
def fanhead(): blob((0,0,.12),(.115,.125,.145),'cream',.03,3,2); [blob((s*.043,-.108,.135),(.026,.016,.030),'dark',0,2) for s in(-1,1)]; tube([(-.070,-.092,.075),(-.035,-.114,.045),(0,-.119,.038),(.035,-.114,.045),(.070,-.092,.075)],.009,'dark',6)
solo('fan',fan); solo('fanhead',fanhead)
point(0,-12.3,2.6,24,(.5,.7,1),.3); [point(x,-8.6,4.2,95,(.55,.6,.9),.6) for x in(-3.5,3.5)]
export('sitcom')
