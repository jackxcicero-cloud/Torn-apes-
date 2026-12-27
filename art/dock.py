"""The fishing dock: a pier on a black lake, ten hand reels, a bait shack and one boat. usage: python dock.py TEXDIR OUTDIR SAMPLES"""
import kit, plush as sc_; from kit import *
kit.SEG=1; kit.TINY=.004
random.seed(19); HH=14; setup(HH,[(-14,14,-18,20)],0); T3=lambda *a:M.Translation(a); WZ=-.55
def ground(m,a,b,c,d,nx,ny,f):
    bm=bmesh.new(); g=[[bm.verts.new((x:=a+(b-a)*i/nx,y:=c+(d-c)*j/ny,f(x,y))) for j in range(ny+1)] for i in range(nx+1)]; [bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1])) for i in range(nx) for j in range(ny)]; return finish(bm,m,None,0,True)
bank=lambda x,y:(0 if y<-6.6 else -.0-1.35*((y+6.6)/4.2)**1.2)+(.05*math.sin(x*1.7+y)+.04*math.sin(y*2.3))*(1 if abs(x)>1.8 else 0)-.012
ground('mud',-16,16,-9.5,-2.2,32,12,bank); ground('grass',-16,16,-22,-9.5,14,6,lambda x,y:-.012+max(0,abs(x)-11)*.10)
# ---- the pier. Every board is its own, and no two agree
def planks(x0,x1,y0,y1,along='x'):
    n=round((y1-y0 if along=='x' else x1-x0)/.235)
    for k in range(n):
        if along=='x': a=y0+(y1-y0)*k/n; box(x0+random.uniform(-.05,.05),x1+random.uniform(-.05,.05),a+.008,a+(y1-y0)/n-.008,-.055,random.uniform(-.012,.004),'drift',.007,T3(0,0,0)@M.Rotation(random.uniform(-.004,.004),4,'Y'))
        else: a=x0+(x1-x0)*k/n; box(a+.008,a+(x1-x0)/n-.008,y0+random.uniform(-.05,.05),y1+random.uniform(-.05,.05),-.055,random.uniform(-.012,.004),'drift',.007)
planks(-1.5,1.5,-6.8,14); planks(-6.5,6.5,14,18,'y'); planks(1.55,6,-.2,2.2,'y'); planks(-6,-1.55,5.8,8.2,'y')
for x in(-1.35,1.35): box(x-.07,x+.07,-6.8,14,-.20,-.056,'wood',.004)
for y in(14.15,17.85): box(-6.5,6.5,y-.07,y+.07,-.20,-.056,'wood',.004)
for q in((1.5,6,-.05),(1.5,6,2.05),(-6,-1.5,5.95),(-6,-1.5,8.05)): box(q[0],q[1],q[2]-.07,q[2]+.07,-.20,-.056,'wood',.004)
def pile(x,y,h=.0,r=.095):
    tube([(x+random.uniform(-.04,.04),y,-1.9),(x,y,h-.3),(x+random.uniform(-.03,.03),y+random.uniform(-.03,.03),h)],lambda t:r*(1.12-.14*t),'drift',10); lathe([(r*1.13,-.62),(r*1.2,-.5),(r*1.08,-.30)],'moss',T3(x,y,0),10)
    if h>.3: lathe([(r*.99,h-.26),(r*1.22,h-.24),(r*1.22,h-.15),(r*.99,h-.13)],'card',T3(x,y,0),10); col(x-r,x+r,y-r,y+r,0,h)
for k,y in enumerate((-4,-1.2,3.2,5.6,9.4,12.2)): [pile(s*1.62,y,.62+.12*((k+s)%3) if (k+(s>0))%2 else 0) for s in(-1,1)]
for x in(-6.5,-3.9,0,3.9,6.5): pile(x,18.05,.72 if abs(x)>6 or x==0 else 0); pile(x,13.9,0)
for x,y in((6.05,-.2),(6.05,2.2),(-6.05,5.8),(-6.05,8.2)): pile(x,y,.70)
# ---- lanterns on crooked posts
LAN=[(1.42,-6.2),(-1.42,.8),(1.42,8.0),(-1.42,12.6),(6.3,16.0),(-1.6,17.85),(5.85,1.0)]
for k,(x,y) in enumerate(LAN):
    s=1 if x>0 else -1; tube([(x,y,-.8),(x+.02*s,y,1.2),(x-.02*s,y,2.25)],lambda t:.060-.018*t,'drift',9); tube([(x-.02*s,y,2.15),(x-.26*s,y,2.30),(x-.42*s,y,2.24)],.020,'dark',7); anchor(f'lan{k}',T3(x-.42*s,y,2.20)); col(x-.07,x+.07,y-.07,y+.07,0,2.2); point(x-.42*s,y,1.92,46,(1,.60,.26),.10)
# ---- ten hand reels
ST=[(-5.0,17.55,0),(5.0,17.55,0),(-3.1,17.55,0),(2.6,17.55,0),(5.55,1.35,-R),(3.6,-.0-.0+1.95,0),(-5.55,7.0,R),(-3.4,6.05,math.pi),(1.30,10.6,-R),(-1.30,3.4+.8,R)]          # x, y, turn. Local +Y looks out over the water
for i,(x,y,r) in enumerate(ST):
    p=place(x,y,r); B=bx(p)
    for s in(-1,1): tube([p@V((s*.17,-.16,0)),p@V((s*.17,0,.80)),p@V((s*.17,.02,.93))],.026,'wood',8); tube([p@V((s*.17,.18,0)),p@V((s*.17,0,.78))],.022,'wood',8); lathe([(.045,-.018),(.045,.018)],'metal',p@T3(s*.17,0,.80)@M.Rotation(R,4,'Y'),12)
    B(-.24,.24,-.20,.22,0,.05,m='wood'); B(-.19,.19,.06,.10,.30,.36,m='wood'); anchor(f'st{i}',p@T3(0,0,.80)); pcol(p,-.18,.18,-.05,.12,0,.62)
# ---- the bait shack
p=place(-6.6,-12.2,.10); B=bx(p); far0=len(objs)
def wallb(x0,x1,y,z0,z1,f=1):                      # upright boards with gaps
    n=round((x1-x0)/.21); [box(x0+(x1-x0)*k/n+.004,x0+(x1-x0)*(k+1)/n-.004,y-.02,y+.02,z0+random.uniform(-.03,.02)*(z0>0),z1+random.uniform(-.02,.03),'drift',.004,p) for k in range(n)]
wallb(-2.1,2.1,-1.6,0,2.5); wallb(-2.1,-1.35,1.6,0,2.5); wallb(1.35,2.1,1.6,0,2.5); wallb(-1.35,1.35,1.6,0,.95); wallb(-1.35,1.35,1.6,2.15,2.5)
for s in(-1,1): q=p; p=p@M.Rotation(R,4,'Z'); wallb(-1.6,.55 if s>0 else 1.6,-s*2.1,0,2.5) ; p=q
box(-1.5,1.5,1.5,1.95,.95,1.02,'wood',.012,p); B(-2.2,2.2,-1.7,1.7,-.02,.03,m='drift'); [box(-2.6,2.6,-1.15,1.15,-.03,.03,'metal',.004,p@T3(0,s*1.0,2.78)@M.Rotation(-s*.30,4,'X')) for s in(-1,1)]; box(-2.1,2.1,-.05,.05,2.5,2.95,'wood',.01,p)
for q in((-2.12,2.12,-1.64,-1.56,0,2.5),(-2.12,-1.35,1.56,1.64,0,2.5),(1.35,2.12,1.56,1.64,0,2.5),(-1.5,1.5,1.5,1.95,0,1.02),(2.06,2.14,-1.6,1.6,0,2.5),(-2.14,-2.06,-1.6,-.55,0,2.5)): pcol(p,*q)
[B(-1.9,1.9,-1.55,-1.25,z,z+.04,m='wood') for z in(.7,1.2,1.7)]
for k in range(17): x=-1.75+.22*k; z=(.74,1.24,1.74)[k%3]; lathe([(.06,0),(.065,.02),(.065,.15),(.045,.17),(.05,.18),(.05,.20)],random.choice(('glass2','frost','yellow2','red2')),p@T3(x,-1.40,z),12)
lathe([(.13,0),(.17,.28),(.175,.29),(.16,.27),(.12,.04)],'metal',p@T3(.9,1.70,1.02),18); [tube([p@V((.9+.10*math.cos(k),1.70+.10*math.sin(k*2),1.26)),p@V((.9+.06*math.cos(k+1),1.70+.07*math.sin(k),1.33)),p@V((.9+.17*math.cos(k*2),1.70+.17*math.sin(k*3),1.24))],.012,'flesh',6) for k in range(9)]
point(*(p@V((0,.3,2.2))),40,(1,.62,.28),.12); anchor('bait',p@T3(0,2.17,2.62)); box(-.95,.95,2.06,2.14,2.40,2.84,'wood',.012,p); [pipe(p@V((s*.8,2.1,2.8)),p@V((s*.8,1.6,2.9)),.015,'dark') for s in(-1,1)]; anchor('rule',p@T3(-1.72,1.66,1.55)@M.Rotation(0,4,'Z')); box(-2.05,-1.39,1.62,1.65,1.15,1.95,'wood',.01,p)
# ---- the catch board and the crate where it all goes
p=place(3.3,-7.9,math.pi-.45); B=bx(p); [tube([p@V((s*.95,0,-.2)),p@V((s*.95,0,2.15))],.055,'drift',9) for s in(-1,1)]; B(-1.05,1.05,-.05,.05,.95,2.05,m='wood',b=.015); anchor('board',p@T3(0,-.056,1.5)); pcol(p,-1.05,1.05,-.08,.08,0,2.1); point(*(p@V((0,-1.1,2.3))),16,(1,.66,.32),.1)
p=place(1.6,-9.0,.2); [box(*q,'drift',.01,p) for q in((-.75,.75,-.5,-.45,0,.42),(-.75,.75,.45,.5,0,.42),(-.75,-.70,-.5,.5,0,.42),(.70,.75,-.5,.5,0,.42),(-.72,.72,-.47,.47,.02,.05))]; pcol(p,-.75,.75,-.5,.5,0,.40); anchor('pile',p@T3(0,0,.10))
# ---- clutter
barrel(-3.4,-9.2,'blue'); barrel(-3.9,-8.6,'red'); crate(-8.9,-9.8,.75,.3); crate(-8.8,-9.8,.5,.6,.75); crate(5.9,16.9,.5,.2) if 0 else None; crate(5.6,-11.0,.8,.15); crate(6.4,-10.7,.6,.5)
def coil(x,y,z=0,r=.22):
    for k in range(5): pts=[(x+(r-.012*k)*math.cos(a*math.tau/14),y+(r-.012*k)*math.sin(a*math.tau/14),z+.02+.032*k) for a in range(15)]; tube(pts,.018,'card',6)
coil(1.05,13.5); coil(-1.0,-2.6); coil(5.7,.4,0,.18); coil(-2.0,14.6)
for x,y in((-1.1,9.6),(5.9,14.6),(-2.1,8.0)): lathe([(.11,0),(.15,.26),(.155,.27),(.14,.25),(.10,.03)],'metal',place(x,y),16)
p=place(8.6,-9.4,-.5); [tube([p@V((s*1.1,0,-.2)),p@V((s*1.1,0,2.0))],.05,'drift',8) for s in(-1,1)]; tube([p@V((-1.2,0,1.9)),p@V((1.2,0,1.9))],.035,'drift',8); pcol(p,-1.15,1.15,-.06,.06,0,2)          # the drying rack
FQ=[]
def fishy(P): q=sc_.ell(P,(0,0,0),(.075,.036,.20)); q=sc_.U(q,sc_.ell(P,(0,0,-.225),(.075,.010,.060)),.04); q=sc_.U(q,sc_.ell(P,(.070,0,.01),(.045,.008,.075)),.02); return sc_.D(q,sc_.ell(P,(-.012,0,.205),(.028,.05,.018)),.008)          # nose up
def fishm(n): return sc_.mesh(fishy,(-.13,-.07,-.32),(.15,.07,.24),n,.007)
FM=fishm(420)
for k in range(6):
    q=p@T3(-.9+.36*k,0,1.52-.03*(k%2))@M.Rotation(.5*k,4,'Z')@M.Scale(1.15,4); sc_.put(kit,FM,'scale',q); pipe(q@V((0,0,.2)),p@V((-.9+.36*k,0,1.9)),.005,'dark'); [sc_.ball(kit,q,(-.030,s*.028,.150),(.013,.008,.013),'white',8,5) for s in(-1,1)]
n0=len(objs)
for i in range(150):                               # reeds
    x=random.uniform(-15,15); y=random.uniform(-6.6,-3.4)
    if abs(x)<2.1: continue
    z=bank(x,y); hh=random.uniform(.9,1.7); a=random.random()*6; l=random.uniform(.05,.35); tube([(x,y,z-.1),(x+l*.3*math.cos(a),y+l*.3*math.sin(a),z+hh*.6),(x+l*math.cos(a),y+l*math.sin(a),z+hh)],lambda t:.012*(1-.8*t),'grass' if i%3 else 'moss',4)
    if i%4==0: lathe([(.004,0),(.024,.03),(.024,.17),(.004,.20)],'choc',T3(x+l*math.cos(a),y+l*math.sin(a),z+hh-.12),7)
for i in range(16): x=random.choice((-1,1))*random.uniform(2.3,15); blob((x,random.uniform(-7.4,-5.2),-.1),(random.uniform(.25,.7),random.uniform(.25,.6),random.uniform(.18,.38)),'stone',.3,2,i)
def pine(x,y,s,z0=0):
    tube([(x,y,z0-.3),(x,y,z0+3*s),(x+random.uniform(-.2,.2),y,z0+8.5*s)],lambda t:.24*s*(1-.85*t),'bark',7)
    for k in range(5):
        z=z0+(1.9+k*1.3)*s; r=(2.0-.33*k)*s; bm=bmesh.new(); n=13; top=bm.verts.new((x,y,z+1.9*s)); ring=[bm.verts.new((x+r*(1.2 if i%2 else .66)*math.cos(i*math.tau/n+k),y+r*(1.2 if i%2 else .66)*math.sin(i*math.tau/n+k),z-(.45 if i%2 else 0)*s+random.uniform(-.12,.12))) for i in range(n)]; mid=bm.verts.new((x,y,z+.35*s)); [bm.faces.new((ring[i],ring[(i+1)%n],top)) for i in range(n)]; [bm.faces.new((ring[(i+1)%n],ring[i],mid)) for i in range(n)]; finish(bm,'leaf')
def dead(x,y,s,z0=0):
    r0=random.random()*6; tube([(x,y,z0-.3),(x+.1*s,y,z0+1.6*s),(x-.15*s,y+.1,z0+3.2*s),(x+.1,y,z0+5.2*s)],lambda t:.21*s*(1-.8*t),'bark',9)
    for k in range(6): a=r0+k*2.3; z=z0+(1.7+k*.5)*s; L=(1.5-.12*k)*s; c,q=math.cos(a),math.sin(a); tube([(x,y,z),(x+c*L*.5,y+q*L*.5,z+.35*s),(x+c*L,y+q*L,z+.25*s+.3*(k%2))],lambda t:.065*s*(1-.85*t),'bark',6)
for k in range(21): x=-15+1.5*k; pine(x+random.uniform(-.4,.4),-17.2+random.uniform(-1.6,.6)+.045*(abs(x)-8)*(abs(x)>8),random.uniform(.9,1.3))
for x,y in((-13.6,-9.8),(-12.9,-13.4),(13.3,-10.4),(12.6,-13.8),(-14.6,-7.2),(14.4,-7.0)): pine(x,y,random.uniform(.9,1.2))
dead(10.6,-6.9,1.15); dead(-10.9,-7.2,1.0); dead(-9.6,3.5,.75,-1.4); dead(10.8,8.6,.9,-1.6); col(10.4,10.8,-7.1,-6.7,0,5); col(-11.1,-10.7,-7.4,-7.0,0,5)
for k in range(46): a=k*math.tau/46; x,y=52*math.cos(a),6+48*math.sin(a); (y>-14) and pine(x+random.uniform(-2,2),y,random.uniform(1.3,2.3),-1)          # the far shore
far(n0)
for q in((-14.3,-13.8,-20,-2.4),(13.8,14.3,-20,-2.4),(-14,14,-16.4,-15.9)): col(*q,0,HH)
[point(x,y,5.5,120,(.40,.55,.92),1.2) for x,y in((0,16),(-8,2),(8,6),(0,-10))]; l=bpy.data.lights.new('m','SUN'); l.energy=.16; l.color=(.5,.62,1); l.angle=.08; o=bpy.data.objects.new('m',l); o.rotation_euler=(-.75,.35,0); sc.collection.objects.link(o); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.017,.026,1)
anchor('skiff',place(-8.0,16.0)); anchor('big',T3(0,-6.9,2.65)); [tube([(s*1.55,-6.95,-.3),(s*1.55,-6.95,3.2)],.075,'drift',9) for s in(-1,1)]; box(-1.75,1.75,-7.02,-6.88,2.25,3.05,'drift',.02); [col(*sorted((s*1.48,s*1.62)),-7.02,-6.88,0,3) for s in(-1,1)]
# ---- moving parts
def drum(): lathe([(.13,-.13),(.13,-.115),(.075,-.105),(.075,.105),(.13,.115),(.13,.13)],'wood',M.Rotation(R,4,'Y'),20); lathe([(.105,-.10),(.110,0),(.105,.10)],'card',M.Rotation(R,4,'Y'),18); tube([(-.22,0,0),(.27,0,0)],.016,'metal',9); box(.255,.275,-.022,.022,-.02,.19,'metal',.005); tube([(.265,0,.17),(.40,0,.17)],lambda t:.024+.006*math.sin(t*3.1),'red2',11); lathe([(.028,0),(.030,.012),(.018,.02)],'metal',T3(.40,0,.17)@M.Rotation(R,4,'Y'),11)
def frod(): tube([(0,0,0),(0,.65,.55),(0,1.30,.98),(0,1.95,1.22)],lambda t:.026-.017*t,'oak',9); [lathe([(.016,-.006),(.024,0),(.016,.006)],'metal',T3(0,a,b)@M.Rotation(R*.6,4,'X'),9) for a,b in((.65,.57),(1.3,1.0),(1.95,1.235))]; lathe([(.040,-.10),(.034,-.05),(.018,-.02),(.004,-.01)],'yellow2',T3(0,1.72,1.12),12); blob((0,1.72,1.015),(.012,.012,.012),'dark',0,1)
def bobber(): lathe([(.004,-.10),(.055,-.045),(.075,0)],'white',M(),16); lathe([(.075,0),(.055,.045),(.012,.075),(.010,.15),(.002,.155)],'red2',M(),16)
def dlantern():                                    # hangs from its top
    lathe([(.004,0),(.014,-.01),(.014,-.04),(.055,-.07),(.090,-.10),(.090,-.115)],'dark',M(),14); lathe([(.062,-.115),(.074,-.17),(.074,-.25),(.060,-.30)],'glowlamp',M(),14); lathe([(.085,-.30),(.092,-.315),(.092,-.35),(.05,-.36)],'dark',M(),14); [tube([(.088*math.cos(a),.088*math.sin(a),-.11),(.094*math.cos(a),.094*math.sin(a),-.21),(.088*math.cos(a),.088*math.sin(a),-.31)],.006,'dark',5) for a in(0,R,2*R,3*R)]
def loft(rings,m):
    bm=bmesh.new(); g=[[bm.verts.new(q) for q in r] for r in rings]; [bm.faces.new((a[i],a[i+1],b[i+1],b[i])) for a,b in zip(g,g[1:]) for i in range(len(a)-1)]; return finish(bm,m,None,0,True)
def skiff():                                       # bow towards +Y. The floor is level with the pier
    P=[]; I=[]
    for k in range(15):
        t=k/14; y=-2.3+4.7*t; w=1.0*(1-max(0,(t-.45)/.55)**2.4)*(.90+.10*min(1,t*4))+.012; top=.34+.26*max(0,(t-.4)/.6)**2; bot=-.62+.40*max(0,(t-.55)/.45)**2
        ring=lambda s,d:[(s*w*q,y,bot+d+(top-bot-d)*z) for q,z in((.0,.0),(.45,.05),(.78,.28),(.94,.62),(1,1))]; P.append([(-a+.0,b,c) for a,b,c in ring(1,0)[::-1]]+ring(1,0)[1:]); u=max(.01,w-.05); I.append([(-u*q,y,bot+.05+(top-bot-.05)*z) for q,z in((1,1),(.93,.62),(.76,.30),(.44,.10),(0,.05))]+[(u*q,y,bot+.05+(top-bot-.05)*z) for q,z in((.44,.10),(.76,.30),(.93,.62),(1,1))])
    loft(P,'green'); loft([r[::-1] for r in I],'drift'); [tube([P[k][e] for k in range(15)],.034,'wood',8) for e in(0,-1)]; e0=P[0]; bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in e0[::-1]]); finish(bm,'green'); bm=bmesh.new(); bm.faces.new([bm.verts.new((a,b+.05,c)) for a,b,c in I[0]]); finish(bm,'drift'); box(-.93,.93,-2.34,-2.26,.28,.38,'wood',.01)
    [box(-.95,.95,y,y+.30,-.06,.0,'drift',.008) for y in(-1.9,-.3,.95)]; box(-.80,.80,-2.2,1.3,-.14,-.10,'drift',.0)
    box(-.17,.17,-2.62,-2.26,.10,.30,'metal',.02); [sc_.put(kit,sc_.mesh(lambda P:sc_.U(sc_.ell(P,(0,0,0),(.19,.26,.21)),sc_.ell(P,(0,-.06,.10),(.15,.20,.15)),.06),(-.26,-.34,-.28),(.26,.34,.32),700,.02),'blue2',T3(0,-2.48,.52))]; tube([(0,-2.52,.30),(0,-2.56,-.95)],.07,'dark',10); tube([(0,-2.30,.42),(0,-1.75,.60)],.026,'dark',9); lathe([(.05,0),(.055,.02),(.05,.04)],'dark',T3(0,-2.235,.56)@M.Rotation(-R,4,'X'),14)
def cordgrip(): tube([(-.075,0,0),(.075,0,0)],lambda t:.020+.005*math.sin(t*3.1),'red2',10); lathe([(.014,0),(.010,-.03)],'dark',M.Rotation(R,4,'X'),8)
# ---- what comes up on the line. Each hangs from its top
def c_fish(): sc_.put(kit,fishm(1300),'scale',T3(0,0,-.30)@M.Scale(1.35,4)); [sc_.ball(kit,T3(0,0,-.30)@M.Scale(1.35,4),(-.030,s*.029,.150),(.015,.009,.015),'white',12,7) for s in(-1,1)]; [sc_.ball(kit,T3(0,0,-.30)@M.Scale(1.35,4),(-.030,s*.037,.150),(.008,.003,.008),'dark',10,6) for s in(-1,1)]
def c_can(): lathe([(.055,-.06),(.060,-.065),(.060,-.085),(.056,-.09),(.057,-.14),(.053,-.15),(.057,-.16),(.057,-.22),(.060,-.225),(.060,-.24),(.05,-.243)],'vanr',M(),18); lathe([(.0,.0),(.058,0),(.058,.004),(.0,.004)],'metal',T3(.03,0,-.035)@M.Rotation(.9,4,'Y'),16); blob((.03,.035,-.17),(.035,.02,.05),'moss',.3,2)
def c_boot():
    f=lambda P:sc_.D(sc_.U(sc_.cap(P,(0,.02,.12),(0,.03,-.12),.078,.068),sc_.U(sc_.cap(P,(0,.02,-.17),(0,-.13,-.185),.062,.056),sc_.ell(P,(0,-.17,-.18),(.062,.055,.048)),.03),.05),sc_.cap(P,(0,.02,.25),(0,.03,-.08),.063,.052),.008); sc_.put(kit,sc_.mesh(f,(-.12,-.27,-.27),(.12,.14,.24),1300,.008),'choc',T3(0,-.02,-.24)); box(-.066,.066,-.245,.085,-.49,-.462,'dark',.01); [tube([(-.035,-.085-.028*k,-.335-.020*k),(.035,-.085-.028*k,-.328-.020*k)],.0045,'cream',5) for k in range(4)]; blob((.05,.0,-.10),(.03,.05,.05),'moss',.4,2)
def c_cap(): sc_.put(kit,sc_.mesh(lambda P:sc_.D(np.maximum(sc_.ell(P,(0,0,0),(.125,.140,.115)),-(P[...,2]+.02)),sc_.ell(P,(0,0,-.012),(.113,.128,.104)),.004),(-.15,-.17,-.06),(.15,.17,.14),1100,.007),'red2',T3(0,0,-.13)); sc_.put(kit,sc_.mesh(lambda P:np.maximum(np.maximum(np.abs(P[...,2]+.10*P[...,1]*0+.9*P[...,0]**2)-.007,((P[...,0]/.115)**2+((P[...,1]+.10)/.155)**2-1)*.06),P[...,1]+.10),(-.13,-.28,-.05),(.13,-.08,.03),500,.007),'yellow2',T3(0,0,-.140)); lathe([(.0,0),(.040,0),(.040,.008),(.0,.008)],'yellow2',T3(0,-.127,-.085)@M.Rotation(R+.35,4,'X'),16); lathe([(.012,0),(.010,.010),(.0,.014)],'red2',T3(0,0,-.016),10); blob((-.07,-.05,-.06),(.04,.04,.03),'moss',.4,2)
def c_tape(): box(-.095,.095,-.013,.013,-.20,-.08,'dark',.004); box(-.055,.055,-.0145,-.0125,-.150,-.105,'cream',0); [lathe([(.016,-.0005),(.020,.001),(.008,.0015)],'white',T3(s*.040,-.0135,-.172)@M.Rotation(R,4,'X'),12) for s in(-1,1)]; tube([(.02,0,-.20),(.05,.01,-.27),(.01,-.02,-.33),(.045,0,-.42)],.004,'dark',5)
def c_hand():
    F=[((-.034,0,-.055),(-.046,-.012,-.120),(-.045,-.045,-.160)),((-.012,0,-.060),(-.015,-.014,-.135),(-.014,-.055,-.175)),((.012,0,-.058),(.016,-.013,-.130),(.018,-.052,-.168)),((.034,0,-.048),(.045,-.010,-.105),(.048,-.040,-.140)),((-.045,-.005,.01),(-.082,-.025,-.030),(-.088,-.045,-.070))]
    def f(P):
        q=sc_.U(sc_.ell(P,(0,0,-.01),(.054,.026,.062)),sc_.cap(P,(0,.004,.04),(0,.004,.17),.030,.036),.04)
        for a,b,c in F: q=sc_.U(q,sc_.U(sc_.cap(P,a,b,.0135,.0115),sc_.cap(P,b,c,.0115,.0085),.006),.012)
        return q
    sc_.put(kit,sc_.mesh(f,(-.12,-.09,-.21),(.09,.06,.18),1500,.006),'plushn',T3(0,0,-.19)@M.Scale(1.25,4)); lathe([(.040,.0),(.046,.012),(.030,.022)],'flesh',T3(0,.005,.012),12); lathe([(.012,0),(.014,.035),(.010,.04)],'white',T3(0,.005,.02),9)
def c_key(): lathe([(.030,-.008),(.050,-.008),(.050,.008),(.030,.008)],'yellow2',T3(0,0,-.05)@M.Rotation(R,4,'X'),20); tube([(0,0,-.10),(0,0,-.24)],.0095,'yellow2',9); [box(.0,.045,-.006,.006,z,z+.022,'yellow2',.002) for z in(-.24,-.205)]; tube([(0,0,-.005),(.05,0,-.08),(.07,0,-.17)],.004,'dark',5); lathe([(.004,.05),(.030,.035),(.042,0),(.030,-.035),(.004,-.05)],'red2',T3(.07,0,-.22),14)
def dockfront():                                   # what you see from the street: a pond, a short pier, a lantern
    bm=bmesh.new(); n=30; bm.faces.new([bm.verts.new((2.75*math.cos(a*math.tau/n)*(1+.05*math.sin(a*2.1)),2.3+2.5*math.sin(a*math.tau/n)*(1+.05*math.cos(a*1.7)),.012)) for a in range(n)]); finish(bm,'lake')
    for a in range(26): t=a*math.tau/26; x,y=2.82*math.cos(t),2.3+2.58*math.sin(t); (abs(x)>.95 or y>1) and blob((x,y,.03),(random.uniform(.16,.34),random.uniform(.16,.30),random.uniform(.10,.24)),'stone',.3,1,a)
    for k in range(14): box(-.72+random.uniform(-.04,.04),.72+random.uniform(-.04,.04),-.55+.24*k,-.33+.24*k,.10,.15+random.uniform(0,.015),'drift',.006)
    for x,y in((-.8,.1),(.8,.1),(-.8,2.7),(.8,2.7)): tube([(x,y,-.2),(x,y,.72)],.07,'drift',9)
    for s in(-1,1): tube([(s*1.05,-.62,-.1),(s*1.05,-.62,2.9)],.075,'drift',9)
    box(-1.5,1.5,-.70,-.55,2.25,2.88,'drift',.02); tube([(1.05,-.62,2.1),(1.35,-.70,2.2)],.018,'dark',6); lathe([(.085,2.08),(.02,2.17)],'dark',T3(1.35,-.70,0),12); lathe([(.062,1.87),(.074,1.96),(.062,2.08)],'glowlamp',T3(1.35,-.70,0),12); lathe([(.05,1.83),(.09,1.84),(.09,1.87)],'dark',T3(1.35,-.70,0),12)
    q=[0]*0
    for i in range(34): t=random.random()*math.tau; r=random.uniform(.93,1.06); x,y=2.7*r*math.cos(t),2.3+2.5*r*math.sin(t); (y>.5) and tube([(x,y,0),(x+random.uniform(-.2,.2),y+random.uniform(-.2,.2),random.uniform(.8,1.5))],lambda t:.013*(1-.8*t),'moss',4)
import numpy as np
for n,fn in(('drum',drum),('frod',frod),('bobber',bobber),('dlantern',dlantern),('skiff',skiff),('cordgrip',cordgrip),('c_fish',c_fish),('c_can',c_can),('c_boot',c_boot),('c_cap',c_cap),('c_tape',c_tape),('c_hand',c_hand),('c_key',c_key),('dockfront',dockfront)):
    if SPP: solo(n,fn)
export('dock')
