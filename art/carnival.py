"""Broken Carnival: a small fairground after dark. usage: python carnival.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(31); HH=12; setup(HH,[(-9,9,-8,8)],1,[]); W=(1,.72,.42)
def ground(x0,x1,y0,y1,n): bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=n,y_segments=n,size=.5); bm.transform(M.Translation(((x0+x1)/2,(y0+y1)/2,0))@M.Diagonal((x1-x0,y1-y0,1,1))); return finish(bm,'mud')
ground(-9.6,9.6,-13,8.6,1); q=len(objs); [ground(*a,1) for a in((-34,-9.6,-34,40),(9.6,34,-34,40),(-9.6,9.6,8.6,40),(-9.6,9.6,-34,-13))]; far(q); col(-34,34,-34,34,-1,0)
def bulb(p,m='glowwarm',r=.035): bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r); bm.transform(M.Translation(p)); finish(bm,m,None,0,True)
def string(a,b,sag,n,m='glowwarm'):                  # a sagging wire of bulbs, some dead
    a,b=V(a),V(b); f=lambda t:a.lerp(b,t)-V((0,0,sag*4*t*(1-t))); tube([f(i/14) for i in range(15)],.008,'dark',5)
    for i in range(1,n): bulb(f(i/n)-V((0,0,.05)),'dark' if random.random()<.22 else m)
def board(p,x0,x1,y0,y1,z0,z1,m='wood'): u=random.uniform(0,3); box(z0+u,z1+u,y0,y1,-x1,-x0,m,0,p@M.Rotation(-R,4,'Y')@M.Translation((-u,0,0)))      # upright plank, grain running up
# fence of mismatched boards, with the way out in the south
def fence(x0,y0,x1,y1,seed):
    d=V((x1-x0,y1-y0,0)); L=d.length; u=0; r=math.atan2(d.y,d.x)
    while u<L-.05:
        w=min(random.uniform(.18,.27),L-u); p=place(x0+d.x*(u+w/2)/L,y0+d.y*(u+w/2)/L,r+random.uniform(-.02,.02)); h=random.uniform(2.35,2.75); board(p@M.Rotation(random.uniform(-.02,.02),4,'Y'),-w/2+.008,w/2-.008,-.02,.02,0,h,random.choice(['wood','wood','bark'])); u+=w
    p=place(x0,y0,r); [box(0,L,.02,.08,z,z+.10,'wood',.006,p) for z in(.5,1.9)]
fence(-9,-8,-1.75,-8,1); fence(1.75,-8,9,-8,1); fence(9,-8,9,8,1); fence(9,8,-9,8,1); fence(-9,8,-9,-8,1)
for a in((-9.4,-1.4,-8.3,-7.9,0,4),(1.4,9.4,-8.3,-7.9,0,4),(8.9,9.3,-8.3,8.3,0,4),(-9.3,8.9,7.9,8.3,0,4),(-9.3,-8.9,-8.3,8.3,0,4)): col(*a)
# the gate: striped towers, a sign, a clown mouth of bulbs
for s in(-1,1):
    lathe([(.36,0),(.36,.25),(.30,.30),(.30,3.1),(.38,3.2),(.38,3.35)],'tentr',place(s*1.72,-8.1),18); lathe([(.42,3.35),(.02,4.3)],'tentp',place(s*1.72,-8.1),18); bulb((s*1.72,-8.1,4.36),'glowred',.08); [bulb((s*1.72+.34*math.cos(a),-8.1+.34*math.sin(a),3.28)) for a in[k*math.tau/8 for k in range(8)]]
B=bx(place(0,-8.1,math.pi)); B(-1.6,1.6,-.10,.10,3.0,3.95,m='tentr',b=.02); B(-1.5,1.5,-.13,.13,3.08,3.87,m='dark',b=.01); anchor('exit',place(0,-7.955,math.pi,3.47)); [bulb((x,-7.94,z)) for x in[i*.2-1.5 for i in range(16)] for z in(3.05,3.90)]
def leaf(): [box(.02+i*.215,.10+i*.215,-.03,.03,.08,2.55+.12*math.sin(i*.6+.4),'metal',.008) for i in range(6)]; [box(0,1.28,-.045,.045,z,z+.09,'dark',.01) for z in(.25,1.4,2.3)]; blob((.72,-.05,1.82),(.20,.06,.22),'red2',.05,2)
solo('gateleaf',leaf); anchor('gateL',place(-1.36,-8.1)); anchor('gateR',place(1.36,-8.1))
p=place(2.45,-7.1,math.pi*.9); B=bx(p); B(-.26,.26,-.2,.2,0,.95,m='red2',b=.03); B(-.21,.21,-.225,-.19,.55,.88,m='dark',b=.01); B(-.12,.12,-.24,-.21,.68,.71,m='metal',b=.004); B(-.30,.30,-.22,.22,.95,1.02,m='yellow2',b=.02); lathe([(.10,1.02),(.11,1.1),(.03,1.22)],'glowwarm',p,12); pcol(p,-.26,.26,-.2,.2,0,1.0); anchor('slot',p@M.Translation((0,-.26,.70))); point(2.45,-6.6,1.5,16,W,.1)
# game booths (front = -Y, counters at ape height)
def booth(x,y,r,cloth,n,color,power):
    p=place(x,y,r); B=bx(p); [B(*sorted((s*2.2,s*2.06)),*sorted((yy,yy+.14)),0,2.7,b=.01) for s in(-1,1) for yy in(-1.05,1.0)]
    for i in range(20): board(p,-2.1+i*.21,-2.1+i*.21+.205,1.05,1.09,0,2.9)
    for s in(-1,1): [board(p@M.Translation((s*2.12,0,0))@M.Rotation(R,4,'Z'),-.93+i*.215,-.93+i*.215+.21,-.02,.02,0,2.38+.065*i) for i in range(9)]
    B(-2.2,2.2,-1.05,-.60,.44,.50,b=.012); B(-2.1,2.1,-.99,-.95,0,.44,m=cloth,b=0); [B(-2.2+i*.4,-2.2+i*.4+.38,-1.07,-1.05,.26+.05*(i%2),.45,m=cloth,b=.004) for i in range(11)]
    for i in range(12):                              # striped awning with a scalloped edge
        a=-2.4+i*.4; bm=bmesh.new(); vs=[bm.verts.new(p@V(c)) for c in((a,-1.65,2.30),(a+.4,-1.65,2.30),(a+.4,1.15,3.15),(a,1.15,3.15))]; bm.faces.new(vs); finish(bm,cloth); bm=bmesh.new(); k=7; t=[bm.verts.new(p@V((a+.4*j/k,-1.655,2.31))) for j in range(k+1)]; u=[bm.verts.new(p@V((a+.4*j/k,-1.67,2.20-.13*math.sin(math.pi*j/k)))) for j in range(k+1)]
        [bm.faces.new((u[j],u[j+1],t[j+1],t[j])) for j in range(k)]; finish(bm,cloth)
    B(-1.6,1.6,-1.78,-1.70,2.42,3.12,m='dark',b=.02); B(-1.68,1.68,-1.74,-1.66,2.34,3.20,m='yellow2',b=.02); anchor(f'sign{n}',p@M.Translation((0,-1.80,2.77))); [bulb(p@V((a,-1.80,z))) for a in[i*.21-1.575 for i in range(16)] for z in(2.38,3.16)]; [bulb(p@V((a,-1.80,z))) for a in(-1.64,1.64) for z in(2.6,2.77,2.95)]
    pcol(p,-2.2,2.2,-1.05,-.60,0,.50); pcol(p,-2.2,2.2,1.0,1.12,0,3); [pcol(p,*sorted((s*2.2,s*2.06)),-1.05,1.1,0,2.7) for s in(-1,1)]; anchor(f'booth{n}',p); q=p@V((0,-.2,2.35)); point(q.x,q.y,q.z,power,color,.12); q=p@V((0,-2.4,2.2)); point(q.x,q.y,q.z,power*.6,W,.2); return p,B
def plush(p,x,y,z,s,m,face=True):                      # stuffed toy apes, prizes nobody wins
    q=lambda a,b,c:p@V((x+a*s,y+b*s,z+c*s)); f=lambda c,r,mm,k=.06,sub=2:blob(q(*c),[v*s for v in((r[0],r[1],r[2]) if abs(p[0][0])>.5 else (r[1],r[0],r[2]))],mm,k,sub)
    f((0,0,.16),(.15,.12,.17),m); f((0,0,.42),(.13,.12,.125),m); f((0,-.09,.375),(.078,.06,.058),'cream'); [f((t*.135,0,.43),(.045,.03,.05),m) for t in(-1,1)]; [f((t*.05,-.118,.465),(.026,.018,.028),'dark',0,1) for t in(-1,1)]; [f((t*.17,-.05,.16),(.05,.055,.12),m) for t in(-1,1)]; [f((t*.10,-.14,.05),(.055,.10,.05),m) for t in(-1,1)]
PL=['plush','red2','blue2','moss','yellow2','navy']
p,B=booth(-7.55,.6,R,'tentr',0,(1,.62,.35),70)         # KNOCK THEM DOWN
B(-1.0,1.0,.42,.80,.72,.78,b=.012); [B(*sorted((s*.92,s*.80)),.5,.72,0,.72) for s in(-1,1)]; B(-1.0,1.0,.41,.425,.55,.74,m='tentr',b=0); pcol(p,-1.0,1.0,.42,.80,.55,.78); anchor('dolls',p@M.Translation((0,.60,.78)))
for z in(1.35,1.95): B(-2.0,2.0,.80,1.05,z,z+.035); [plush(p,-1.7+i*.57,.90,z+.035,random.uniform(.85,1.0),PL[(i+int(z*7))%6]) for i in range(7)]
p,B=booth(0,6.7,0,'tentg',1,(.62,1,.75),70)            # BOP THE CLOWNS
B(-.62,.62,-1.05,-.02,.10,.47,m='tentg',b=.01); T0=.50; pcol(p,-.62,.62,-.65,-.02,0,.50)
HO=[(x,y) for y in(-.86,-.56,-.26) for x in(-.38,0,.38)]
B(-.64,.64,-.62,0,.46,.50,m='yellow2',b=.01)
for i,(hx,hy) in enumerate(HO): lathe([(.118,0),(.142,.004),(.142,.020),(.118,.024)],'red2',p@M.Translation((hx,hy,T0)),20); lathe([(.116,.024),(.116,.027),(.001,.027)],'dark',p@M.Translation((hx,hy,T0)),20); anchor(f'hole{i}',p@M.Translation((hx,hy,T0+.008)))
B(-1.9,1.9,.72,1.05,.95,1.0); B(-1.9,1.9,.72,1.05,1.75,1.79); [anchor(f'prize{i}',p@M.Translation((-1.45+i*1.45,.86,1.0))) for i in range(3)]; [plush(p,-1.7+i*.68,.88,1.79,1.0,PL[(i*2+1)%6]) for i in range(6)]
for x in(-.72,.72):                                   # sad stitched heads already on the prize shelf
    c=p@V((x,.86,1.17)); blob(c,(.13,.13,.15),'plush',.05,3,x); blob(c+V((0,-.10,-.04)),(.085,.06,.06),'cream',.05,2); [blob(c+V((s*.14,0,.02)),(.05,.03,.05),'plush',.05,2) for s in(-1,1)]; [box(-.032,.032,-.004,.004,-.006,.006,'dark',0,M.Translation(c+V((s*.05,-.127,.03)))@M.Rotation(a,4,'Y')) for s in(-1,1) for a in(.8,-.8)]; tube([c+V((-.05,-.158,-.05)),c+V((0,-.166,-.035)),c+V((.05,-.158,-.05))],.004,'dark',5); lathe([(.10,-.17),(.12,-.16),(.09,-.13)],'blood',M.Translation(c),14)
p,B=booth(7.55,.6,-R,'tentp',2,(.85,.55,1),70)         # FIND THE EYE
B(-.95,.95,-1.02,-.62,.50,.508,m='navy',b=0); anchor('cups',p@M.Translation((0,-.82,.508)))
for i in range(3):
    x=-1.2+i*1.2; B(x-.36,x+.36,1.0,1.05,1.15,2.15,m='wood',b=.01); B(x-.31,x+.31,.985,1.0,1.2,2.1,m=['pic1','tentp','pic2'][i],b=0)
for i in range(8): x=-1.75+i*.5; lathe([(.055,0),(.075,.02),(.075,.17),(.055,.19),(.055,.21)],'glass2',p@M.Translation((x,.86,.78)),12); blob(p@V((x,.86,.86)),(.045,.045,.045),'cream',0,2); blob(p@V((x,.815,.865)),(.02,.02,.02),'dark',0,1)
B(-2.05,2.05,.70,1.02,.74,.78)
# the carousel, stopped a long time ago
lathe([(2.45,0),(2.45,.05),(2.35,.08),(2.35,.24),(2.42,.27),(2.42,.32),(.05,.32)],'tentr',place(0,0),40); lathe([(.55,.32),(.55,.55),(.42,.62),(.42,2.5),(.6,2.7),(.6,2.8)],'tentg',place(0,0),20); lathe([(2.65,2.72),(2.65,2.98),(1.4,3.45),(.25,3.95),(.12,4.0),(.12,4.35),(.02,4.4)],'tentr',place(0,0),40); lathe([(2.6,2.74),(.4,2.86)],'plank',place(0,0),40)
[bulb((2.68*math.cos(a),2.68*math.sin(a),2.85),'dark' if k%5==2 else 'glowwarm') for k in range(26) for a in[k*math.tau/26]]
for k in range(8):
    a=k*math.tau/8+.2; X,Y=1.75*math.cos(a),1.75*math.sin(a); z=.95+.22*math.sin(k*2.3); fall=k==5; m=['cream','plush','blue2','cream','moss','cream','red2','navy'][k]; lathe([(.022,.32),(.022,2.8)],'yellow2',place(X,Y),10)
    if fall: X,Y,z=2.0*math.cos(a),2.0*math.sin(a),.50
    u=V((-math.sin(a),math.cos(a),0)); o=V((math.cos(a),math.sin(a),0)); up=V((0,0,1)) if not fall else o; o2=o if not fall else V((0,0,1)); c=V((X,Y,z)); P=lambda f,s,h:c+u*f+o2*s+up*h
    tube([P(-.36,0,.0),P(-.28,0,.03),P(-.05,0,-.02),P(.18,0,.0),P(.30,0,.05)],lambda t:.045+.115*math.sin(math.pi*min(1,t*.9+.08))**.6,m,12); tube([P(.20,0,.05),P(.33,0,.24),P(.38,0,.40)],lambda t:.10-.03*t,m,10); tube([P(.32,0,.42),P(.42,0,.40),P(.56,0,.30)],lambda t:.072-.022*t,m,10); [tube([P(.36,s*.04,.46),P(.36,s*.05,.55)],lambda t:.022*(1-.8*t),m,6) for s in(-1,1)]; tube([P(.18,0,.18),P(.27,0,.36),P(.32,0,.50)],.030,'dark',6); tube([P(-.36,0,.05),P(-.48,0,.0),P(-.50,0,-.22)],lambda t:.035-.02*t,'dark',7)
    for f,b in((.24,.18),(-.26,-.12)): [tube([P(f,s*.07,-.05),P(f+b,s*.08,-.22),P(f+b*.4,s*.08,-.40)],lambda t:.042-.018*t,m,7) for s in(-1,1)]
    tube([P(-.10,-.10,.10),P(-.02,0,.165),P(.08,.10,.10)],.035,'red2',7)
for a,b in((2.4,1.0),(1.0,2.4),(1.8,1.8)): col(-a,a,-b,b,0,3)
# clutter, lights, a dead ferris wheel and the big top behind the fence
crate(-5.6,-6.6,.7,.3); crate(-6.4,-6.9,.6,-.2); crate(-5.9,-6.7,.45,.5,.7); barrel(6.9,-6.3,'red2'); barrel(7.5,-5.7,'blue2'); barrel(-7.6,5.6,'green'); crate(6.6,6.2,.8,.2); crate(7.5,6.9,.6,.7)
for x,y in((-4.6,-4.9),(4.6,-4.9),(-4.6,4.9),(4.6,4.9)): lathe([(.09,0),(.09,.1),(.05,.14),(.045,3.7)],'dark',place(x,y),10); bulb((x,y,3.78),'glowwarm',.12); point(x,y,3.6,34,W,.1); col(x-.08,x+.08,y-.08,y+.08,0,3.7)
P4=[(-4.6,-4.9,3.6),(4.6,-4.9,3.6),(4.6,4.9,3.6),(-4.6,4.9,3.6)]
for i in range(4): string(P4[i],P4[(i+1)%4],.55,20)
for q4,m in zip(P4,('glowred','glowwarm','glowwarm','glowred')): string(q4,(0,0,4.3),.5,14,m)
def stain(x,y,s): bm=bmesh.new(); n=24; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.2*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.2*random.random()),.006)) for a in range(n)]); finish(bm,'blood')
for q_ in((-5.6,.3,.35),(.4,4.4,.4),(5.5,1.1,.3),(3.2,-3.4,.5),(-2.9,-6.4,.25)): stain(*q_)
for i in range(26): x,y=random.uniform(-8.4,8.4),random.uniform(-7.4,7.4); abs(x)+abs(y)>3.6 and box(-.05,.05,-.03,.03,.002,.006,random.choice(['white','yellow2','red2','cream']),0,place(x,y,random.random()*6))
n0=len(objs)
def wheel(x,y,R_,z):
    c=V((x,y,z)); [tube([c+V((R_*rr*math.cos(a),yy,R_*rr*math.sin(a))) for a in[k*math.tau/36 for k in range(37)]],.07,'metal',5) for rr in(1,.86) for yy in(-.5,.5)]
    for k in range(12): a=k*math.tau/12+.1; e=c+V((R_*math.cos(a),0,R_*math.sin(a))); [tube([c+V((0,yy,0)),e+V((0,yy,0))],.05,'metal',5) for yy in(-.5,.5)]; tube([e+V((0,-.5,0)),e+V((0,.5,0))],.05,'dark',5); lathe([(.35,-1.25),(.6,-1.1),(.6,-.6),(.55,-.6)],['red2','yellow2','blue2','moss'][k%4],M.Translation(e),10); lathe([(.7,-.05),(.05,.25)],['red2','yellow2','blue2','moss'][k%4],M.Translation(e),10); k%2 and bulb(e+V((0,-.62,0)),'glowred',.14)
    [tube([c+V((0,yy,0)),V((x+s*3.4,y+yy*3,0))],.14,'dark',7) for yy in(-.7,.7) for s in(-1,1)]
wheel(-8,20,7,8.4)
lathe([(6.5,0),(6.5,3.0),(6.9,3.05),(3.2,5.6),(.4,8.6),(.1,8.7),(.1,10)],'tentr',place(11,19),40)
for x,y,s in((-14,6,1),(-13,-5,1.2),(14.5,5,1.1),(13.5,-7,1),(4,14,.9),(-6,-17,1.1),(7,-18,1.2)):
    tube([(x,y,-.2),(x+.1,y,1.6*s),(x-.15,y+.1,3.2*s),(x+.2,y,5.2*s)],lambda t:.26*(1-.75*t),'bark',8)
    for k in range(6): a=k*2.4; z=(1.8+k*.5)*s; tube([(x,y,z),(x+math.cos(a)*.7*s,y+math.sin(a)*.7*s,z+.5),(x+math.cos(a)*1.4*s,y+math.sin(a)*1.4*s,z+.7),(x+math.cos(a)*1.9*s,y+math.sin(a)*1.9*s,z+1.3)],lambda t:.08*(1-.85*t),'bark',5)
far(n0)
l=bpy.data.lights.new('moon','SUN'); l.energy=1.6; l.color=(.45,.6,1); l.angle=.02; o=bpy.data.objects.new('moon',l); o.matrix_world=V((-.5,.45,.7)).to_track_quat('Z','Y').to_matrix().to_4x4(); sc.collection.objects.link(o)
w=bpy.data.worlds.new('sky'); sc.world=w; w.use_nodes=True; b_=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b_.inputs[0].default_value=(.25,.35,.7,1); b_.inputs[1].default_value=.42; point(-8,14,3,300,(1,.2,.1),.5); point(9,11,2,260,(1,.6,.3),.5); point(0,0,2.45,40,W,.3); point(0,-6.4,3.2,40,W,.2); point(0,-10.5,2.6,30,(.5,.65,1),.3)
for l in bpy.data.lights: l.energy*=1 if l.type=='SUN' else 2.3
# loose parts for the games
def doll(): lathe([(.062,-.13),(.088,-.12),(.098,-.05),(.080,.02),(.055,.05)],'tentr',M(),18); blob((0,0,.095),(.070,.068,.066),'cream',.03,3); blob((0,-.072,.088),(.017,.017,.017),'red2',0,2); [blob((s*.027,-.058,.116),(.012,.009,.015),'dark',0,1) for s in(-1,1)]; [blob((s*.070,0,.120),(.030,.030,.032),'red2',.3,2,s) for s in(-1,1)]; tube([(-.034,-.058,.070),(0,-.068,.056),(.034,-.058,.070)],.0055,'dark',5)
solo('doll',doll)
solo('ball',lambda:(blob((0,0,0),(.052,.052,.052),'red2',0,3),[tube([(.0535*math.cos(a)*(1 if k else .0),.0535*math.cos(a)*(0 if k else 1),.0535*math.sin(a)) for a in[i*math.tau/20 for i in range(21)]],.004,'cream',5) for k in(0,1)]))
solo('cup',lambda:(lathe([(.098,0),(.104,.004),(.104,.018),(.096,.022),(.072,.185),(.066,.192),(.01,.192)],'tentp',M(),26),lathe([(.092,.022),(.095,.045),(.092,.05)],'yellow2',M(),26)))
def bop(kind):
    f='cream' if kind else 'plush'; lathe([(.075,-.16),(.085,-.10),(.070,-.03)],'tentg' if kind else 'moss',M(),16); blob((0,0,.055),(.098,.092,.100),f,.03,3); blob((0,-.070,.028),(.066,.045,.044),'cream',.03,3); [blob((s*.036,-.083,.082),(.021,.014,.024),'white',0,2) for s in(-1,1)]; [blob((s*.036,-.096,.080),(.010,.007,.012),'dark',0,1) for s in(-1,1)]
    if kind: blob((0,-.120,.050),(.024,.024,.024),'red2',0,2); [blob((s*.105,.005,.085),(.045,.040,.045),'red2',.35,3,s) for s in(-1,1)]; tube([(-.052,-.098,.030),(-.025,-.113,.012),(0,-.117,.006),(.025,-.113,.012),(.052,-.098,.030)],.011,'red2',7); tube([(-.040,-.106,.025),(0,-.124,.009),(.040,-.106,.025)],.005,'dark',5)
    else: [blob((s*.104,0,.065),(.036,.022,.038),'plush',.03,2) for s in(-1,1)]; tube([(-.028,-.108,.012),(0,-.116,.018),(.028,-.108,.012)],.005,'dark',5); [blob((s*.036,-.098,.108),(.018,.006,.005),'dark',0,1) for s in(-1,1)]
solo('bopclown',lambda:bop(1)); solo('bopape',lambda:bop(0))
export('carnival')
