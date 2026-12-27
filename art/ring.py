"""The Stitch Fight: a sunken ring in the cellar of the toy factory. Stands full of toys around it, a hatch in the middle of the floor, two slots for the saws, a fist behind every wall, and the referee's balcony with four levers.
usage: python ring.py TEXDIR OUTDIR SAMPLES"""
import kit, plush as sculpt; from kit import *
kit.SEG=1; random.seed(31); HH=8.0; setup(HH,[(-12,12,-12,12)],0,[(0,.2,'dark',.02)]); W=6.0; Q=2.0; T3=lambda *a:M.Translation(a); S_=M()
# ---- the cellar around it
for q in((-12.4,-12,-12.4,12.4),(12,12.4,-12.4,12.4),(-12.4,12.4,12,12.4),(-12.4,12.4,-12.4,-12)): wall(*q,0,HH,'brick')
sheet((-12,12,-12,12),HH,'ceil',True)
# ---- the mat: canvas on boards, with a hatch two metres each way
for q in((-W,W,Q,W),(-W,W,-W,-Q),(-W,-Q,-Q,Q),(Q,W,-Q,Q)): slab(*q,-3.4,0)
for x0,x1,y0,y1 in((-W,-3.42,-W,W),(3.42,W,-W,W),(-3.18,3.18,Q+.12,W),(-3.18,3.18,-W,-Q-.12),(-3.18,-Q-.12,-Q-.12,Q+.12),(Q+.12,3.18,-Q-.12,Q+.12)): sheet((x0,x1,y0,y1),0,'cream')
for s in(-1,1):                                    # slots the saws run in
    x=s*3.3; sheet((x-.12,x+.12,-W,W),-.10,'dark'); [box(x+k*.12-.02,x+k*.12+.02,-5.7,5.7,-.02,.012,'metal',.004) for k in(-1,1)]; [box(x-.13,x+.13,*sorted((k*5.7,k*5.95)),0,.02,'hazard',.004) for k in(-1,1)]
for q in((-Q-.12,Q+.12,Q,Q+.12),(-Q-.12,Q+.12,-Q-.12,-Q),(-Q-.12,-Q,-Q,Q),(Q,Q+.12,-Q,Q)): box(*q,-.02,.014,'hazard',.004)
for a in range(0,360,3):                           # one long row of stitches around the mat
    if a%6==0: c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); k=4.75/max(abs(c),abs(s)); p=place(c*k,s*k,math.radians(a)); box(-.10,.10,-.012,.012,0,.012,'red2',0,p)
def splat(x,y,s,z=.005):
    bm=bmesh.new(); n=22; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.2*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.2*random.random()),z)) for a in range(n)]); finish(bm,'blood')
for x,y,s in((-4.4,3.9,.5),(-1.2,-4.1,.6),(2.6,-3.2,.35),(4.7,-4.6,.45),(1.0,3.3,.4),(-4.9,-1.4,.3),(4.5,1.8,.35)): splat(x,y,s)
# under the hatch: a shaft with two rollers full of teeth at the bottom
for q in((-Q-.3,-Q,-Q,Q),(Q,Q+.3,-Q,Q),(-Q-.3,Q+.3,Q,Q+.3),(-Q-.3,Q+.3,-Q-.3,-Q)): box(*q,-3.4,-.03,'metal',.01)
sheet((-Q,Q,-Q,Q),-3.4,'dark'); point(0,0,-2.7,50,(1,.12,.05),.3); [box(*sorted((s*1.98,s*1.92)),-1.6,1.6,-2.3,-2.22,'glowred',0) for s in(-1,1)]
# ---- the walls of the pit: planks, padding, posts and ropes
def side(p,gap):
    box(-W,W,-.30,0,-.05,2.4,'wood',.01,p); pcol(p,-W-.3,W+.3,-.6,0,0,HH)
    for k in range(8):
        x=-W+.75+k*1.5
        if abs(x-gap)<.8: continue
        box(x-.68,x+.68,-.02,.10,.30,1.30,('red2','navy')[k%2],.06,p); [blob(p@V((x+u,.11,z)),(.03,.015,.03),'yellow2',0,1) for u in(-.5,.5) for z in(.45,1.15)]
    box(-W,W,-.36,.06,2.34,2.44,'yellow2',.02,p); [box(gap+s*.62-.06,gap+s*.62+.06,-.02,.06,.40,1.62,'hazard',.01,p) for s in(-1,1)]; [box(gap-.68,gap+.68,-.02,.06,z,z+.10,'hazard',.01,p) for z in(.38,1.58)]; box(gap-.56,gap+.56,-.01,.012,.46,1.60,'dark',0,p)
G=[(place(0,-W,0),0),(place(W,0,R),3.6),(place(0,W,math.pi),0),(place(-W,0,-R),3.6)]          # the wall's local +y points into the ring
for i,(p,gap) in enumerate(G): side(p,gap); anchor(f'glove{i}',p@T3(gap,0,1.02)@M.Rotation(math.pi,4,'Z'))
for x in(-W,W):
    for y in(-W,W):
        p=place(x*1.0,y*1.0); lathe([(.20,0),(.20,3.5),(.24,3.55),(.24,3.7),(.10,3.82)],'metal',p,16); blob(p@V((0,0,3.95)),(.17,.17,.17),'red2',0,2)
for z,c in((2.75,'red2'),(3.08,'white'),(3.41,'navy')):
    for a,b in(((-W,-W),(W,-W)),((W,-W),(W,W)),((W,W),(-W,W)),((-W,W),(-W,-W))): tube([(a[0]+(b[0]-a[0])*t/6,a[1]+(b[1]-a[1])*t/6,z-.07*math.sin(math.pi*t/6)) for t in range(7)],.028,c,6)
# things to climb: stacked crates in two corners, a shelf on each side wall
crate(5.1,5.1,1.2,.06); crate(5.35,5.3,.9,.5,1.2); crate(4.3,5.45,.7,.2); crate(-5.1,-5.1,1.2,-.08); crate(-5.35,-5.3,.9,-.4,1.2); crate(-4.3,-5.45,.7,-.3)
for s in(-1,1):
    x0,x1=sorted((s*W,s*4.75)); y0,y1=(-1.9,.9); box(x0,x1,y0,y1,1.42,1.52,'wood',.012); slab(x0,x1,y0,y1,1.36,1.52); [tube([(s*W,y,.75),(s*4.95,y,1.42)],.035,'metal',8) for y in(y0+.3,y1-.3)]; [box(x0,x1,y-.03,y+.03,1.36,1.44,'metal',.006) for y in(y0+.3,y1-.3)]
barrel(-5.2,5.2,'red'); barrel(-4.45,5.35,'blue'); barrel(5.2,-5.2,'blue')
# ---- the stands: three steps on three sides
for k in range(3):
    a,b=W+.6+k*1.5,W+.6+(k+1)*1.5; z=2.0+k*.62; [box(*sorted((s*a,s*min(12,b+.05))),-12,12,0,z,'wood',.015) for s in(-1,1)]; box(-W-.6,W+.6,*sorted((-a,-min(12,b+.05))),0,z,'wood',.015)
    [box(*sorted((s*a,s*(a+.05))),-12,12,z-.10,z+.01,'yellow2',.006) for s in(-1,1)]; box(-W-.6,W+.6,-a-.05,-a,z-.10,z+.01,'yellow2',.006)
    n=9
    for s in(-1,1):
        for j in range(n): anchor(f'fan{len([q for q in anchors if q.startswith("fan")])}',place(s*(a+.62),-9.6+j*2.15+random.uniform(-.45,.45),-s*R+random.uniform(-.2,.2),z)@M.Scale(random.uniform(.85,1.2),4))
    for j in range(6): anchor(f'fan{len([q for q in anchors if q.startswith("fan")])}',place(-5.3+j*2.1+random.uniform(-.4,.4),-(a+.62),math.pi+random.uniform(-.2,.2),z)@M.Scale(random.uniform(.85,1.2),4))
box(-W-.6,W+.6,W+.3,12,0,2.0,'brick',.015)
# ---- the referee's balcony
BZ=3.0; box(-4.4,4.4,W+.32,10.6,BZ-.22,BZ,'wood',.02); [box(x-.14,x+.14,W+.5,W+.78,2.0,BZ-.2,'metal',.02) for x in(-4.1,-1.4,1.4,4.1)]
for z in(BZ+.12,BZ+.95): pipe((-4.35,W+.42,z),(4.35,W+.42,z),.03,'yellow2')
for k in range(24): x=-4.3+k*8.6/23; pipe((x,W+.42,BZ),(x,W+.42,BZ+.95),.014,'metal')
for s in(-1,1): box(*sorted((s*4.4,s*4.62)),W+.3,10.6,0,6.4,'red2',.02); [tube([(s*(4.5-.12*k),W+.36,6.4),(s*(4.42-.10*k),W+.40,5.0),(s*(4.52-.04*k),W+.36,3.1)],lambda t:.10-.03*math.sin(3.1*t),'velvet',8) for k in range(5)]
box(-4.7,4.7,W+.2,W+.55,6.0,7.0,'red2',.04); box(-4.8,4.8,W+.14,W+.6,6.95,7.12,'yellow2',.03); anchor('title',place(0,W+.185,0,6.50)); [blob((-4.5+k*.6,W+.17,z),(.055,.05,.055),'glowwarm',0,1) for k in range(16) for z in(6.10,6.90)]
box(-2.3,2.3,11.9,12,4.1,5.7,'dark',.02); anchor('board',place(0,11.88,0,4.9)); anchor('ref',place(0,W+2.0,0,BZ))
for i,x in enumerate((-2.55,-.85,.85,2.55)):
    p=place(x,W+1.0,0,BZ); box(-.34,.34,-.22,.24,0,.80,'metal',.02,p); box(-.28,.28,-.235,-.20,.12,.68,('red2','navy','yellow2','dark')[i],.01,p); box(-.06,.06,-.18,.20,.80,.83,'dark',.004,p); anchor(f'lev{i}',p@T3(0,0,.80)); anchor(f'tag{i}',p@T3(0,-.242,.40))
lathe([(.55,0),(.57,.04),(.42,.14),(.36,.50),(.24,.72),(.05,.80)],'yellow2',place(3.75,W+2.4,0,4.4),24); pipe((3.75,W+2.4,5.2),(3.75,W+2.4,HH),.03); blob((3.75,W+2.4,4.36),(.10,.10,.12),'dark',0,2)
# posters, pipes, lamps
for y in(-7,0,6.5): pipe((-11.8,y,7.3),(11.8,y,7.3),.09); pipe((-11.8,y+.4,7.5),(11.8,y+.4,7.5),.05,'red')
for x,y in((-2.6,-2.6),(2.6,-2.6),(-2.6,2.6),(2.6,2.6)):
    pipe((x,y,HH),(x,y,6.2),.02,'dark'); lathe([(.05,.34),(.12,.30),(.40,.02),(.42,0)],'red2',place(x,y,0,5.9),20); blob((x,y,5.94),(.12,.12,.10),'glowlamp',0,2); point(x,y,5.6,260,(1,.86,.66),.25)
point(0,8.6,6.0,150,(1,.35,.22),.3); point(-9.5,-4,6.4,120,(.35,.5,1),.4); point(9.5,-4,6.4,120,(1,.35,.7),.4); point(0,-9.5,6.4,110,(1,.6,.3),.4); point(-9.5,5,6.4,90,(.35,.5,1),.4); point(9.5,5,6.4,90,(1,.35,.7),.4)
# ---- moving parts
def leaf(): box(0,Q,-Q,Q,-.09,0,'cream',.012); [box(.05,Q-.05,y-.05,y+.05,-.15,-.09,'metal',.01) for y in(-1.5,0,1.5)]; box(Q-.12,Q,-Q,Q,-.005,.008,'hazard',0); [box(0,.3,y-.07,y+.07,0,.012,'metal',.004) for y in(-1.5,0,1.5)]
def saw():                                         # stands on edge; turns around x
    p=M.Rotation(R,4,'Y'); lathe([(.08,-.012),(.50,-.012),(.50,.012),(.08,.012)],'metal',p,40); lathe([(.10,-.05),(.16,-.045),(.16,.045),(.10,.05)],'red2',p,20)
    for k in range(20):
        a=k*math.tau/20; bm=bmesh.new(); v=[bm.verts.new((x,r*math.cos(b),r*math.sin(b))) for x in(-.012,.012) for r,b in((.485,a-.14),(.485,a+.14),(.62,a+.13))]; [bm.faces.new([v[i] for i in f]) for f in((0,1,2),(5,4,3),(0,2,5,3),(1,4,5,2),(0,3,4,1))]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'metal')
def glove():                                       # a boxing glove, knuckles towards -y
    blob((0,-.34,.03),(.40,.34,.36),'red2',.05,3,3); blob((0,-.44,-.12),(.37,.27,.24),'red2',.05,3,5); tube([(.30,.02,-.05),(.44,-.20,.05),(.36,-.46,.20),(.16,-.58,.26)],lambda t:.13-.03*t,'red2',12); lathe([(.27,0),(.30,.03),(.30,.24),(.26,.27)],'white',T3(0,.28,0)@M.Rotation(R,4,'X'),24); [box(-.10,.10,-.02,.02,.30,.33,'dark',.004,T3(0,.06+k*.07,0)) for k in range(3)]
def spring(): tube([(.17*math.cos(k*.7),k/90.,.17*math.sin(k*.7)) for k in range(91)],.022,'metal',5)          # one metre long along y
def lever(): tube([(0,0,0),(0,0,.62)],.030,'metal',12); lathe([(.07,-.08),(.085,0),(.07,.08)],'dark',M.Rotation(R,4,'Y'),16); blob((0,0,.70),(.11,.11,.11),'red2',0,3)
def mallet():                                      # a toy hammer, far too big. The handle starts at 0 and goes up
    lathe([(.028,0),(.032,.02),(.026,.10),(.024,.74)],'yellow2',S_,14); p=T3(0,0,.80)@M.Rotation(R,4,'Y'); lathe([(.10,-.20),(.135,-.19),(.135,-.13),(.105,-.12),(.105,.12),(.135,.13),(.135,.19),(.10,.20)],'red2',p,24); lathe([(.107,-.03),(.112,-.02),(.112,.02),(.107,.03)],'yellow2',p,24); splat(.0,0,.05,.905)
def bat():
    lathe([(.034,0),(.036,.015),(.020,.03),(.020,.22),(.030,.45),(.043,.72),(.040,.84),(.02,.87)],'wood',S_,16); lathe([(.024,.04),(.0245,.05),(.0245,.20),(.024,.21)],'red2',S_,12)
    for k in range(9): a=k*2.4; z=.52+.034*k; d=V((math.cos(a),math.sin(a),0)); tube([V((0,0,z))+d*.03,V((0,0,z+.012))+d*.088],lambda t:.006-.003*t,'metal',6)
def wrench(): tube([(0,0,0),(0,0,.60)],.026,'metal',10); box(-.075,.045,-.028,.028,.58,.70,'metal',.012); box(-.075,-.030,-.028,.028,.70,.80,'metal',.010); box(.035,.095,-.026,.026,.62,.76,'metal',.010); lathe([(.030,.02),(.031,.03),(.031,.20),(.030,.21)],'red2',S_,12)
def fan():                                         # somebody in the stands
    blob((0,0,.22),(.17,.14,.22),'plush',.06,2,1); blob((0,-.02,.54),(.19,.17,.17),'plush',.06,2,2); [blob((s*.17,.02,.66),(.07,.03,.07),'plush',0,1) for s in(-1,1)]; [blob((s*.075,-.18,.57),(.040,.022,.045),'white',0,1) for s in(-1,1)]; [blob((s*.075,-.20,.57),(.018,.01,.02),'dark',0,1) for s in(-1,1)]; [tube([(s*.14,0,.34),(s*.27,-.03,.50),(s*.29,-.06,.72)],lambda t:.055-.012*t,'plush',6) for s in(-1,1)]; blob((0,-.17,.45),(.06,.02,.022),'dark',0,1)
def belt():                                        # the champion's belt, in the shape of a waist; eyes at 0, facing -y
    n=30; r=(.205,.190); f=lambda a,k,z:V((r[0]*k*math.sin(a),.012-r[1]*k*math.cos(a),z)); bm=bmesh.new(); L=[[bm.verts.new(f(i*math.tau/n,k,z)) for i in range(n)] for k,z in((1,-.665),(1.05,-.665),(1.05,-.575),(1,-.575))]
    for A,B in zip(L,L[1:]+L[:1]): [bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i])) for i in range(n)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'red2',None,0,True); p=T3(0,-.190,-.620)@M.Rotation(R,4,'X')@M.Scale(1,4); lathe([(.105,0),(.110,.010),(.100,.022),(.075,.020),(.070,.030),(.02,.034)],'yellow2',p,28); [lathe([(.040,0),(.043,.008),(.03,.016)],'yellow2',M.Translation(f(s*.85,1.05,-.62))@M.Rotation(s*.85,4,'Z')@M.Rotation(R,4,'X'),16) for s in(-1,1)]; blob((0,-.228,-.62),(.028,.014,.028),'red2',0,2)
def hatch():                                       # the way down, in the factory yard. You come at it from -y
    box(-1.5,1.5,.0,.22,0,.55,'brick',.02); [box(*sorted((s*1.28,s*1.5)),.2,2.9,0,.75,'brick',.02) for s in(-1,1)]; box(-1.5,1.5,2.7,2.92,0,2.7,'brick',.02); sheet((-1.28,1.28,.2,2.7),.03,'dark'); box(-.95,.95,-.02,.24,.0,.56,'dark',.01)
    for k in range(5): box(-1.28,1.28,.25+k*.45,.72+k*.45,.0,.42-.08*k,'stone',.01)
    [box(-.62,.62,-.02,.03,-1.0,1.0,'metal',.012,T3(s*2.02,1.45,.62)@M.Rotation(s*.45,4,'Y')@M.Rotation(R,4,'X')) for s in(-1,1)]
    [box(*sorted((s*1.36,s*1.50)),2.74,2.88,2.7,3.6,'metal',.01) for s in(-1,1)]; box(-1.9,1.9,2.70,2.94,3.0,4.1,'red2',.03); [blob((-1.75+k*.35,2.68,z),(.05,.04,.05),'glowwarm',0,1) for k in range(11) for z in(3.08,4.02)]; box(-1.28,1.28,2.66,2.71,.1,2.66,'glowred',0)
for n,f in(('trapleaf',leaf),('sawblade',saw),('boxglove',glove),('boxspring',spring),('ringlever',lever),('mallet',mallet),('bat',bat),('wrench',wrench),('ringfan',fan),('champbelt',belt),('ringhatch',hatch)): solo(n,f)
export('ring')
