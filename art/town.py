"""The four corners of the town, each its own piece: diner, lake, works, depot. usage: python town.py TEXDIR OUTDIR SAMPLES PART"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
PART=sys.argv[4]; random.seed(7); kit.SEG=1; kit.TINY=.004; setup(40,[(-140,140,-140,140)],0)
S0,S1,N0,N1=-25,-18.6,24.6,31                      # the two long streets
def patch(m,x0,x1,y0,y1,z,step=6,h=None,keep=None):
    bm=bmesh.new(); nx=max(1,round((x1-x0)/step)); ny=max(1,round((y1-y0)/step)); X=lambda i:x0+(x1-x0)*i/nx; Y=lambda j:y0+(y1-y0)*j/ny; g=[[bm.verts.new((X(i),Y(j),z+(h(X(i),Y(j)) if h else 0))) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny):
            if not keep or keep((X(i)+X(i+1))/2,(Y(j)+Y(j+1))/2): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    return finish(bm,m,None,0,bool(h))
def street(x0,x1,y0,y1,walk=1):
    n=len(objs); patch('road',x0,x1,y0,y1,.008); k=x0+1.5
    while k<x1-3: box(k,k+2.4,(y0+y1)/2-.1,(y0+y1)/2+.1,.008,.018,'butter',0); k+=5.6
    if walk: [patch('walk',max(x0,42.6) if x0>0 else x0,x1 if x0>0 else min(x1,-42.6),a,b,.03) for a,b in((y0-1.6,y0),(y1,y1+1.6))]
    far(n)
def loft(secs,m,xf=None,seg=20,e=4,caps=True):     # a smooth hull through rounded sections (y, half width, z0, z1)
    bm=bmesh.new(); rings=[]
    for y,w,a,b in secs:
        r=[]
        for i in range(seg):
            t=(i+.5)*math.tau/seg; c,s=math.cos(t),math.sin(t); f=lambda v:math.copysign(abs(v)**(2/e),v); r.append(bm.verts.new((w*f(c),y,(a+b)/2+(b-a)/2*f(s))))
        rings.append(r)
    for A,B in zip(rings,rings[1:]): [bm.faces.new((A[i],B[i],B[(i+1)%seg],A[(i+1)%seg])) for i in range(seg)]
    if caps: bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); o=finish(bm,m,xf,0,True); q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=.8; return o
def tyre(p,x,y,r,w=.11):
    q=p@M.Translation((x,y,r))@M.Rotation(R if x>0 else -R,4,'Y'); lathe([(r*.62,-w),(r*.95,-w),(r,-w*.7),(r,w*.7),(r*.95,w),(r*.64,w)],'dark',q,18); lathe([(r*.62,w*.3),(r*.5,w*.75),(r*.18,w*.8),(r*.14,w*1.05)],'metal',q,14)
def car(x,y,r,m,kind=0):                           # front = -Y
    p=place(x,y,r); L=2.1; wag=kind==1
    loft([(-2.12,.62,.42,.72),(-2.02,.80,.30,.86),(-1.3,.88,.25,.95),(-.6,.90,.24,1.0),(.8,.90,.24,1.0),(1.6,.88,.26,.98),(2.0,.80,.32,.92),(2.1,.64,.44,.80)],m,p)
    b=2.0 if wag else 1.45; loft([(-.95,.74,.92,.99),(-.35,.70,.92,1.44),(.2,.70,.92,1.50),(b-.65,.70,.92,1.48),(b,.74,.92,1.0)],'glass2',p,20,5); loft([(-.42,.60,1.42,1.47),(-.2,.70,1.42,1.53),(b-.75,.70,1.42,1.53),(b-.5,.60,1.42,1.48)],m,p,16,5)
    for s in(-1,1):
        for u in(-.42,.45,b-.62): box(*sorted((s*.655,s*.735)),u-.035,u+.035,.95,1.46,m,.01,p)
        for yy in(-1.32,1.32): tyre(p,s*.80,yy,.32)
        lathe([(.12,0),(.12,.03),(.09,.05)],'glowwarm',p@M.Translation((s*.55,-2.07,.66))@M.Rotation(R,4,'X'),14); box(*sorted((s*.42,s*.68)),2.06,2.11,.60,.72,'red2',.02,p); box(*sorted((s*.88,s*.93)),.02,.16,.80,.84,'metal',.01,p); box(*sorted((s*.78,s*.96)),-.62,-.50,1.0,1.12,m,.03,p)
    [box(-.82,.82,*q,.34,.46,'metal',.03,p) for q in((-2.20,-2.08),(2.07,2.18))]; box(-.34,.34,-2.13,-2.08,.52,.76,'dark',.02,p); box(-.2,.2,2.17,2.19,.48,.58,'white',.004,p); pcol(p,-.92,.92,-2.15,2.15,0,1.0); pcol(p,-.72,.72,-.6,b-.2,1.0,1.52)
def lorry(x,y,r,m,cm='cream'):                     # front = -Y
    p=place(x,y,r); loft([(-3.9,1.0,.45,1.5),(-3.75,1.12,.4,2.0),(-3.2,1.15,.4,2.55),(-2.5,1.15,.4,2.62),(-2.0,1.12,.4,2.55)],m,p,20,6); box(-.98,.98,-3.74,-3.50,1.55,2.3,'glass2',.05,p); [box(*sorted((s*1.10,s*1.17)),-3.2,-2.4,1.5,2.25,'glass2',.02,p) for s in(-1,1)]
    box(-1.25,1.25,-1.8,4.0,.75,3.3,cm,.05,p); [box(-1.27,1.27,-1.82,4.02,z,z+.08,m,.01,p) for z in(.72,3.24)]; box(-.5,.5,-1.7,3.9,.45,.75,'dark',.02,p); [box(*sorted((s*.02,s*1.15)),4.0,4.04,.9,3.1,'white',.02,p) for s in(-1,1)]
    for s in(-1,1): [tyre(p,s*1.0,yy,.46,.16) for yy in(-2.9,2.0,3.0)]; lathe([(.15,0),(.15,.04),(.1,.07)],'glowwarm',p@M.Translation((s*.72,-3.86,.85))@M.Rotation(R,4,'X'),14)
    box(-1.1,1.1,-4.02,-3.8,.42,.62,'metal',.03,p); pcol(p,-1.25,1.25,-3.95,4.05,0,3.3)
def tree(x,y,s=1,sd=0):
    col(x-.22*s,x+.22*s,y-.22*s,y+.22*s,0,3*s); tube([(x,y,-.1),(x+.1,y,1.4*s),(x,y+.1,2.8*s)],lambda t:(.24-.1*t)*s,'bark',8)
    for j in range(4): blob((x+math.cos(j*1.9+sd)*.9*s,y+math.sin(j*1.9+sd)*.9*s,(3.1+.45*j)*s),(1.35*s,1.35*s,1.0*s),'leaf',.3,2,sd+j)
def bush(x,y,s=.7,k=0): blob((x,y,s*.45),(s,s*.85,s*.75),'leaf',.22,2,k)
def post(x,y,h=5.2,arm=(1,0),m='dark'):            # a street light
    lathe([(.16,0),(.16,.12),(.09,.2),(.06,h)],m,place(x,y),12); ax,ay=arm; tube([(x,y,h-.1),(x+ax*.5,y+ay*.5,h+.25),(x+ax*1.2,y+ay*1.2,h+.25)],.04,m,8); lathe([(.20,h+.10),(.24,h+.14),(.12,h+.28)],m,place(x+ax*1.2,y+ay*1.2),14); lathe([(.15,h+.05),(.17,h+.11)],'glowwarm',place(x+ax*1.2,y+ay*1.2),14); col(x-.12,x+.12,y-.12,y+.12,0,h)
def bench(x,y,r):
    p=place(x,y,r); [box(-.9,.9,a,a+.10,.42,.46,'oak',.01,p) for a in(-.2,-.07,.06)]; [box(-.9,.9,.20,.24,z,z+.10,'oak',.01,p) for z in(.58,.74)]
    for s in(-.75,.75): tube([p@V((s,-.2,0)),p@V((s,-.2,.42)),p@V((s,.18,.42)),p@V((s,.24,.86))],.022,'dark',7); tube([p@V((s,.18,.42)),p@V((s,.22,0))],.022,'dark',7)
    pcol(p,-.9,.9,-.25,.25,0,.46); pcol(p,-.9,.9,.18,.28,.46,.86)
def bin_(x,y): lathe([(.24,0),(.28,.75),(.31,.78),(.31,.84),(.22,.92),(.12,.94)],'moss',place(x,y),18); col(x-.28,x+.28,y-.28,y+.28,0,.9)
def signpost(x,y,arms,name):                       # arms: (which way it points as an angle, height)
    lathe([(.14,0),(.14,.08),(.07,.12),(.06,3.0),(.09,3.05),(.02,3.16)],'oak',place(x,y),12); col(x-.1,x+.1,y-.1,y+.1,0,3)
    for i,(a,z) in enumerate(arms):
        p=place(x,y,a,z); bm=bmesh.new(); f=[(-.25,-.17),(1.45,-.17),(1.72,0),(1.45,.17),(-.25,.17)]; v=[[bm.verts.new((u,yy,w)) for u,w in f] for yy in(-.11,-.06)]; bm.faces.new(v[0]); bm.faces.new(v[1][::-1]); [bm.faces.new((v[0][k],v[1][k],v[1][(k+1)%5],v[0][(k+1)%5])) for k in range(5)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'plank',p); anchor(f'{name}{i}',p@M.Translation((.62,-.114,0))); q=place(x,y,a+math.pi,z); finish_back=anchor(f'{name}{i}b',p@M.Translation((.62,-.056,0))@M.Rotation(math.pi,4,'Z'))
def window(x,y,z,w,h,r=0,m='glass2',f='white',bars=2,sill=True):
    p=place(x,y,r,z); box(-w/2,w/2,-.03,.02,0,h,m,0,p); [box(*q,f,.012,p) for q in((-w/2-.08,-w/2,-.10,.02,-.08,h+.08),(w/2,w/2+.08,-.10,.02,-.08,h+.08),(-w/2,w/2,-.10,.02,h,h+.08))]; box(-w/2-.14,w/2+.14,-.18,.02,-.12,-.02,f,.012,p) if sill else 0
    [box(-w/2+w*k/bars-.025,-w/2+w*k/bars+.025,-.06,.0,0,h,f,0,p) for k in range(1,bars)]; box(-w/2,w/2,-.06,0,h*.62-.025,h*.62+.025,f,0,p)
def solid(x0,x1,y0,y1,z0,z1,m,b=.02): box(x0,x1,y0,y1,z0,z1,m,b); col(x0,x1,y0,y1,z0,z1)
def gable(x0,x1,y0,y1,z,h,o=.5,m='shingle',w=None):          # a roof along x
    c=(y0+y1)/2; L=math.hypot((y1-y0)/2+o,h*((y1-y0)/2+o)/((y1-y0)/2)); a=math.atan2(h,(y1-y0)/2)
    for s in(-1,1): box(x0-o,x1+o,*sorted((0,s*L)),0,.16,m,0,M.Translation((0,c,z+h))@M.Rotation(-s*a,4,'X'))
    if w: bm=bmesh.new(); v=[bm.verts.new(q) for q in((x0,y0,z),(x0,y1,z),(x0,c,z+h),(x1,y0,z),(x1,y1,z),(x1,c,z+h))]; bm.faces.new((v[0],v[2],v[1])); bm.faces.new((v[3],v[4],v[5])); finish(bm,w)
def burger(p,s):
    q=p@M.Scale(s,4); lathe([(.80,0),(.97,.05),(1.0,.22),(.92,.32)],'crust',q,30); lathe([(.92,.32),(1.08,.37),(1.09,.52),(.94,.58)],'choc',q,30); lathe([(.95,.57),(1.05,.60),(1.05,.63),(.95,.66)],'yellow2',q,8)
    bm=bmesh.new(); n=60; A=[[bm.verts.new((r*math.cos(i*math.tau/n),r*math.sin(i*math.tau/n),.66+.05*math.sin(i*1.7)*(r>.9)+dz)) for i in range(n)] for r,dz in((.5,.02),(1.0,.02),(1.16,-.03),(1.0,.06),(.5,.08))]; [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for a,b in zip(A,A[1:]) for i in range(n)]; finish(bm,'moss',q,0,True)
    lathe([(.96,.70),(1.03,.82),(.97,1.06),(.74,1.34),(.36,1.50),(.02,1.54)],'crust',q,34)
    for i in range(26): a,r=i*2.4,.86*math.sqrt((i+1)/27); z=1.54-.62*r*r; blob(q@V((r*math.cos(a)*.95,r*math.sin(a)*.95,z)),(.05*s,.035*s,.03*s),'white',0,1)
    for t in(-1,1): blob(q@V((t*.33,-.78,1.22)),(.17*s,.10*s,.20*s),'white',0,3); blob(q@V((t*.31,-.87,1.20)),(.075*s,.04*s,.095*s),'dark',0,3)
def parking(x0,x1,y0,y1,flip=False):
    n=round((x1-x0)/2.9)
    for i in range(n+1): x=x0+(x1-x0)*i/n; box(x-.05,x+.05,y0,y1,.012,.022,'white',0)
    y=y1 if not flip else y0; box(x0,x1,y-.05,y+.05,.012,.022,'white',0)
    for i in range(n): x=x0+(x1-x0)*(i+.5)/n; loft([(-.8,.07,0,.11),(.8,.07,0,.11)],'walk',place(x,(y1-.45) if not flip else y0+.45,R),8)
    return [x0+(x1-x0)*(i+.5)/n for i in range(n)]
def ground(x0,x1,y0,y1,**k): n=len(objs); patch('lawn',x0,x1,y0,y1,-.004,k.pop('step',6),**k); far(n)
def light():
    w=bpy.data.worlds.new('sky'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.55,.74,1,1); b.inputs[1].default_value=.8
    l=bpy.data.lights.new('sun','SUN'); l.energy=2.4; l.color=(1,.86,.66); l.angle=.02; o=bpy.data.objects.new('sun',l); o.matrix_world=V((.62,-.55,.62)).to_track_quat('Z','Y').to_matrix().to_4x4(); sc.collection.objects.link(o)

def diner():                                        # Grubbies: the restaurant, the drive-through, the parking lot
    street(41,132,S0,S1); street(41,132,N0,N1); patch('road',120,126.4,S1,N0,.006); patch('walk',118.4,120,S1+1.6,N0-1.6,.03)
    ground(60,134,S1+1.6,N0-1.6); ground(60,134,N1+1.6,50); ground(60,134,-26.7,S0-1.6)
    patch('road',64,114,-15.5,1.0,.004); [patch('road',a,b,S1-.2,-15.4,.036) for a,b in((68,74),(104,110))]; patch('walk',76,108,1.0,4.2,.05); slab(76,108,1.0,4.2,0,.05)
    A=parking(65,85.3,-6,-1.2); B=parking(91,111.3,-6,-1.2); [box(x-.09,x+.09,-14.5,-7.4+0*x,.010,.016,'white',0) for x in()]
    C_=parking(76.5,102.6,-15.4,-11,True)
    for x,y,r,m,k in((A[1],-3.6,math.pi,'blue2',0),(A[2],-3.6,0,'cream',1),(A[5],-3.5,math.pi,'red2',0),(B[1],-3.6,math.pi,'teal',1),(B[2],-3.5,0,'yellow2',0),(B[6],-3.6,math.pi,'navy',0),(C_[1],-13.2,0,'moss',1),(C_[6],-13.2,math.pi,'white',0)): car(x,y,r+random.uniform(-.04,.04),m,k)
    # the building: x 78..106, front at y 4.2
    X0,X1,Y0,Y1=78,106,4.2,22; solid(X0,90.6,Y0,Y1,0,4.6,'cream'); solid(93.4,X1,Y0,Y1,0,4.6,'cream'); box(90.6,93.4,5.4,Y1,0,4.6,'cream',0); col(90.6,93.4,5.5,Y1,0,4.6); box(90.6,93.4,Y0,5.4,2.9,4.6,'cream',0); col(90.6,93.4,Y0,5.4,2.9,4.6)
    [box(a,b,Y0-.06,Y0+.02,0,.95,'red2',.02) for a,b in((X0-.06,90.6),(93.4,X1+.06))]; [box(*sorted((x,x+s*.07)),Y0,Y1,0,.95,'red2',.02) for x,s in((X0,-1),(X1,1))]; box(X0,X1,Y1,Y1+.06,0,.95,'red2',.02)
    for x in(80.4,83.6,86.8,97.2,100.4,103.6): window(x,Y0,1.12,2.8,2.3,bars=3)
    for y in(8,12): window(X1,y,1.12,2.6,2.0,R,bars=3); window(X0,y,1.12,2.6,2.0,-R,bars=3)
    # a red roof with a yellow line that leans outwards
    for a,b,c,d in((X0-.7,X1+.7,Y0-.8,Y0+.5),(X0-.7,X1+.7,Y1-.5,Y1+.7),(X0-.7,X0+.5,Y0,Y1),(X1-.5,X1+.7,Y0,Y1)): box(a,b,c,d,4.55,5.7,'red2',.10); box(a-.04,b+.04,c-.04,d+.04,4.95,5.15,'yellow2',.03); col(a,b,c,d,4.55,5.7)
    box(X0+.4,X1-.4,Y0+.4,Y1-.4,4.6,4.75,'slate',0); [box(x-1,x+1,y-.8,y+.8,4.7,5.9,'metal',.06) for x,y in((84,16),(101,18))]; burger(place(92,8.2,0,4.7),2.7); box(88.6,95.4,Y0-1.05,Y0-.75,4.9,6.5,'yellow2',.08); box(88.75,95.25,Y0-1.12,Y0-.95,5.03,6.37,'red2',.05); anchor('name',place(92,Y0-1.13,0,5.7))
    # the way in: a striped awning, two doors left open on the dark
    box(90.6,93.4,5.38,5.44,0,2.9,'dark',0); [box(*sorted((92+s*1.4,92+s*1.28)),Y0-.05,5.4,0,2.9,'white',.02) for s in(-1,1)]; box(90.6,93.4,Y0-.05,5.4,2.78,2.9,'white',.02)
    for s in(-1,1): p=place(92+s*1.3,Y0+.1,-R*s*.9+(math.pi if s>0 else 0)); [box(a,b,-.03,.03,c,d,'white',.01,p) for a,b,c,d in((0,.1,.05,2.7),(1.1,1.2,.05,2.7),(0,1.2,.05,.25),(0,1.2,2.6,2.7),(0,1.2,1.1,1.2))]; box(.1,1.1,-.01,.01,.2,2.6,'glass2',0,p)
    for i in range(8): x=88.8+i*.8; bm=bmesh.new(); v=[bm.verts.new(q) for q in((x,Y0,3.7),(x+.8,Y0,3.7),(x+.8,Y0-1.7,3.1),(x,Y0-1.7,3.1),(x+.8,Y0-1.7,2.85),(x+.4,Y0-1.7,2.75),(x,Y0-1.7,2.85))]; bm.faces.new((v[0],v[3],v[2],v[1])); bm.faces.new((v[3],v[6],v[5],v[4],v[2])); finish(bm,('red2','white')[i%2])
    anchor('door',place(92,5.0)); anchor('hire',place(95.2,Y0-.13,0,1.9)); box(94.4,96.0,Y0-.12,Y0,1.4,2.4,'dark',.02)
    # the tall sign by the road
    [lathe([(.22,0),(.22,.3),(.15,.36),(.15,7.2)],'metal',place(x,-16.4),16) for x in(63.2,65.8)]; col(63,66,-16.6,-16.2,0,8); box(61.6,67.4,-16.7,-16.1,6.6,9.4,'yellow2',.12); box(61.8,67.2,-16.78,-16.02,6.8,9.2,'red2',.08); anchor('pole',place(64.5,-16.79,0,8.0)); anchor('poleb',place(64.5,-16.01,math.pi,8.0)); burger(place(64.5,-16.4,0,9.4),1.25); box(62.4,66.6,-16.6,-16.2,5.3,6.2,'white',.04); anchor('ad',place(64.5,-16.61,0,5.75)); anchor('adb',place(64.5,-16.19,math.pi,5.75))
    # drive-through down the right hand side
    patch('road',107.2,111.6,.8,27,.006); patch('road',72,111.6,23.2,27,.006); patch('road',72,76.4,.8,27,.006); [box(107.3,107.5,y,y+2.4,0,.16,'hazard',.02) for y in(6,10,14,18)]
    box(X1-.02,X1+.35,14.6,17.4,1.0,2.9,'white',.03); box(X1+.33,X1+.38,14.8,17.2,1.2,2.6,'dark',0); box(X1,X1+1.1,14.4,17.6,2.9,3.1,'red2',.04); p=place(113.0,20,-R); box(-1.3,1.3,-.14,.14,.7,2.7,'dark',.04,p); [box(x-.06,x+.06,-.06,.06,0,.7,'metal',.01,p) for x in(-.9,.9)]; anchor('menu',p@M.Translation((0,-.145,1.7))); pcol(p,-1.3,1.3,-.14,.14,0,2.7)
    for x in(80,83.4): p=place(x,24.0-1.0); q=bx(p); q(-1.3,1.3,-.6,.6,.12,1.3,m='moss',b=.04); q(-1.35,1.35,-.65,.65,1.28,1.4,m='dark',b=.03); [q(a-.05,a+.05,-.66,-.6,.15,1.25,m='moss',b=.01) for a in(-1,-.33,.33,1)]; pcol(p,-1.3,1.3,-.6,.6,0,1.4)
    for x,y in((80,2.6),(84,2.6),(100,2.6),(104,2.6)):       # tables under umbrellas
        lathe([(.30,.05),(.30,.09),(.05,.12),(.05,.76),(.62,.78),(.62,.83)],'white',place(x,y),20); lathe([(.025,.8),(.025,2.5)],'metal',place(x,y),8); col(x-.6,x+.6,y-.6,y+.6,0,.83); n=16
        for k in range(8): bm=bmesh.new(); a,b=k*math.tau/8,(k+1)*math.tau/8; bm.faces.new([bm.verts.new(q) for q in((x,y,2.62),(x+1.35*math.cos(a),y+1.35*math.sin(a),2.15),(x+1.35*math.cos(b),y+1.35*math.sin(b),2.15))]); bm.faces.new([bm.verts.new(q) for q in((x+1.35*math.cos(b),y+1.35*math.sin(b),2.15),(x+1.35*math.cos(a),y+1.35*math.sin(a),2.15),(x,y,2.6))]); finish(bm,('red2','white')[k%2])
        for k in range(3): a=k*2.09+.5; lathe([(.16,0),(.16,.03),(.03,.05),(.03,.44),(.19,.46),(.19,.50)],'red2',place(x+1.05*math.cos(a),y+1.05*math.sin(a)),14)
    [bush(x,Y0-.45,.45,x) for x in(79,82,85.2,88.4,98.8,102)]; bin_(89.4,3.4); bin_(94.9,3.4); [post(x,y,6.2,a) for x,y,a in((64.2,-8,(1,0)),(88.2,-8.6,(1,0)),(112.6,-8,(-1,0)),(74,-17.6,(0,-1)),(106,-17.6,(0,-1)),(48,-17.6,(0,-1)),(118,-17.6,(0,-1)))]
    for x0,x1,y0,y1 in((86.2,90.2,-6,-1.2),(63.6,64.6,-15,0),(112.2,113.2,-15,0)): solid(x0,x1,y0,y1,0,.16,'walk',.03); patch('lawn',x0+.2,x1-.2,y0+.2,y1-.2,.17,2)
    tree(88.2,-3.4,.8,1); [tree(x,y,s,x) for x,y,s in((62,8,1.2),(68,16,1.1),(116,12,1.1),(116,2,1.2),(66,35,1.2),(80,38,1.1),(96,36,1.3),(112,40,1.1),(130,10,1.1),(130,-6,1.2),(62,-29.5,1),(82,-29.3,1.1))]; [bench(x,-17.8,math.pi) for x in(80,96)]
    signpost(43.6,-17.0,[(0,2.7),(-.35,2.3)],'e'); signpost(2.6,-17.7,[(0,2.75),(-.12,2.4),(math.pi,2.05),(math.pi+.12,1.7)],'h')

def bed(x,y):                                      # how deep the lake is. dock.js has the same sum
    q=(((x-97)/33)**4+((y+80)/25)**4)**.25; k=min(1,max(0,(1-q)/.34)); return -2.6*k*k*(3-2*k)
def lake():                                         # the fishing dock: a lake, a boardwalk, a boathouse, a lighthouse
    patch('lawn',60,134,-108,-26.7,-.004,1.6,bed,lambda x,y:bed(x,y)>-.02); patch('mud',60,134,-108,-26.7,-.004,1.6,bed,lambda x,y:bed(x,y)<=-.02)
    patch('mud',88,104,-56.5,-26.4,.012,4); patch('road',70,88,-44,-30,.014); patch('road',86,92,-34,-26.4,.016); far(0); W=-.45
    P=parking(71,85.5,-43.6,-39,True); car(P[1],-41.2,0,'teal',1); car(P[3],-41.2,math.pi,'cream',0); lorry(78.5,-33.6,R,'blue2')
    # the boardwalk along the shore, and the long pier
    def deck(x0,x1,y0,y1,z,along='x'):
        n=round(((y1-y0) if along=='x' else (x1-x0))/.30)
        for k in range(n):
            a=k*.30; j=random.uniform(-.05,.05)
            box(*((x0+j,x1+j,y0+a+.01,y0+a+.28) if along=='x' else (x0+a+.01,x0+a+.28,y0+j,y1+j)),z-.06,z+random.uniform(0,.012),'drift',0)
        [box(*((q-.07,q+.07,y0,y1) if along=='x' else (x0,x1,q-.07,q+.07)),z-.24,z-.06,'drift',0) for q in(((x0+.3,(x0+x1)/2,x1-.3) if along=='x' else (y0+.3,(y0+y1)/2,y1-.3)))]; slab(x0,x1,y0,y1,z-.24,z)
    def pile(x,y,top=.95): tube([(x,y,-2.9),(x+.02,y,top)],.12,'drift',9); lathe([(.135,top-.18),(.135,top-.10)],'dark',place(x,y),9); col(x-.12,x+.12,y-.12,y+.12,-2.9,top)
    Z=.28; deck(76,118,-57.6,-54.8,Z,'y'); deck(95.4,98.6,-88,-57.6,Z); deck(90.5,103.5,-92.4,-88,Z); box(88.8,103,-54.8,-54.2,0,.14,'drift',.01); slab(88.8,103,-54.8,-54.2,0,.14)
    for y in range(-86,-57,4): [pile(97+s*1.72,y) for s in(-1,1)]
    for x in range(77,119,5): pile(x,-57.75,.32 if 94<x<100 else .95)
    for x in(90.4,94,100,103.6): pile(x,-92.5)
    for x in(90.4,103.6): pile(x,-88)
    def rope(a,b,sag=.22): a,b=V(a),V(b); tube([a.lerp(b,t/6)-V((0,0,sag*4*(t/6)*(1-t/6))) for t in range(7)],.018,'cream',5)
    for s in(-1,1): [rope((97+s*1.72,y,.86),(97+s*1.72,y+4,.86)) for y in range(-86,-59,4)]; col(97+s*1.78-.05,97+s*1.78+.05,-86,-58,.28,.9)
    [rope((a,-92.5,.86),(b,-92.5,.86)) for a,b in((90.4,94),(94,100),(100,103.6))]; col(90.4,103.6,-92.6,-92.4,.28,.95)
    # the arch where the fishing starts
    for s in(-1,1): tube([(97+s*1.3,-87.6,.2),(97+s*1.3,-87.6,3.5)],.10,'drift',9); col(97+s*1.3-.1,97+s*1.3+.1,-87.7,-87.5,0,3.5); lathe([(.09,2.50),(.11,2.62),(.09,2.78)],'glowwarm',place(97+s*1.3,-87.38),12); lathe([(.12,2.78),(.03,2.92)],'dark',place(97+s*1.3,-87.38),12)
    box(94.9,99.1,-87.72,-87.50,2.95,3.75,'drift',.03); anchor('name',place(97,-87.49,math.pi,3.35)); anchor('door',place(97,-89.4))
    # one over the land end as well
    for s in(-1,1): tube([(97+s*2.6,-53.6,0),(97+s*2.6,-53.6,4.4)],.14,'drift',10); col(97+s*2.6-.14,97+s*2.6+.14,-53.74,-53.46,0,4.4)
    box(93.6,100.4,-53.75,-53.45,3.4,4.5,'drift',.04); anchor('big',place(97,-53.44,math.pi,3.95)); anchor('bigb',place(97,-53.76,0,3.95))
    for a in(-1.4,-.5,.4,1.3): blob((97+a*1.3,-53.6,4.62),(.05,.05,.3),'drift',.1,1,a)
    # boathouse and bait shop
    x0,x1,y0,y1=76,86,-54.6,-47; solid(x0,x1,y0,y1,0,3.6,'sidb',0); [box(x-.09,x+.09,yy-.09,yy+.09,0,3.6,'white',.01) for x in(x0,x1) for yy in(y0,y1)]; gable(x0,x1,y0,y1,3.6,2.3,.6,'shingle','sidb'); box(79.0,83.0,y1-.02,y1+.05,0,2.7,'plank',.01); [tube([(a,y1+.06,.2),(b,y1+.06,2.5)],.05,'white',4) for a,b in((79.1,80.9),(80.9,79.1),(81.1,82.9),(82.9,81.1))]; window(77.4,y1,1.1,1.2,1.2,math.pi); window(84.6,y1,1.1,1.2,1.2,math.pi); window(86,-50.6,1.1,2.0,1.3,R); box(86,87.2,-51.9,-49.3,1.0,1.08,'oak',.02); [tube([(86.02,y,.6),(87.0,y,1.0)],.03,'dark',6) for y in(-51.6,-49.6)]; box(86,86.12,-52.3,-48.9,2.75,3.35,'cream',.02); anchor('bait',place(86.13,-50.6,R,3.05))
    for k,(m,a) in enumerate((('red2',.2),('white',1.5),('blue2',2.7))): blob((86.2,-53.6+k*.28,1.9-.1*k),(.10,.10,.20),m,.02,3); tube([(86.15,-53.6+k*.28,2.05-.1*k),(86.12,-53.55+k*.28,2.5)],.012,'cream',5)
    def buoy(p): 
        q=[p@V((.34*math.cos(t*math.tau/20),0,.34*math.sin(t*math.tau/20))) for t in range(21)]; tube(q,.085,'white',10); [tube([p@V((.34*math.cos(a+d),0,.34*math.sin(a+d))) for d in(-.22,0,.22)],.095,'red2',10) for a in(.8,2.37,3.94,5.5)]
    buoy(place(80.95,-46.9,0,3.3)); buoy(place(95.0,-53.6,0,1.5)); 
    def boat(x,y,r,m,z=W):                         # front = -Y
        p=place(x,y,r,z); secs=[(-2.1,.04,.30),(-1.7,.36,.12),(-1.0,.66,.02),(0,.78,0),(1.0,.74,.02),(1.7,.62,.06)]; n=12
        for off,mm in((0,m),(-.05,'drift')):
            bm=bmesh.new(); L=[[bm.verts.new((( w+off*(w>.1))*math.sin(t:=-R+math.pi*i/n),yy,(zz-off*.8)+(.52+.10*(yy/2)**2-zz+off*.8)*(1-math.cos(t)**1.0*1)-.12)) for i in range(n+1)] for yy,w,zz in secs]
            for A,B in zip(L,L[1:]): [bm.faces.new((A[i],A[i+1],B[i+1],B[i]) if not off else (A[i],B[i],B[i+1],A[i+1])) for i in range(n)]
            bm.faces.new(L[-1] if not off else L[-1][::-1]); finish(bm,mm,p,0,True)
        [box(-w,w,a,a+.26,.24,.28,'oak',.01,p) for a,w in((-.9,.56),(.2,.68),(1.2,.60))]; [tube([p@V((s*.3,-1.2,.32)),p@V((s*.45,1.3,.36))],.022,'oak',6) for s in(-1,1)]
    boat(93.8,-66,.1,'red2'); boat(100.3,-73,math.pi-.12,'white'); boat(93.7,-80,.05,'teal'); boat(83,-61.2,R-.2,'yellow2'); boat(109,-50.5,.9,'blue2',.12); rope((95.28,-66,.8),(94.0,-67.6,.0),.3); rope((98.72,-74,.8),(100.2,-71.4,.0),.3)
    # the lighthouse on the point
    q=place(125,-50); lathe([(3.4,0),(3.2,.5),(2.6,.6)],'stone',q,20); col(122,128,-53,-47,0,.55); prof=[(2.0,.55),(1.86,2.6),(1.72,4.6),(1.58,6.6),(1.44,8.6)]
    for i,(a,b) in enumerate(zip(prof,prof[1:])): lathe([a,b],('white','red2')[i%2],q,28)
    col(123.1,126.9,-51.9,-48.1,.5,8.6); lathe([(2.1,8.6),(2.15,8.72),(2.1,8.8)],'dark',q,28); lathe([(1.0,8.8),(1.0,10.4)],'glass2',q,12); lathe([(.35,8.9),(.5,9.4),(.35,10.1)],'glowwarm',q,14); lathe([(1.25,10.4),(1.2,10.5),(.35,11.4),(.10,11.5),(.05,12.3)],'red2',q,20)
    for k in range(14): a=k*math.tau/14; tube([(125+2.0*math.cos(a),-50+2.0*math.sin(a),8.8),(125+2.0*math.cos(a),-50+2.0*math.sin(a),9.6)],.025,'dark',5)
    tube([(125+2.0*math.cos(k*math.tau/28),-50+2.0*math.sin(k*math.tau/28),9.6) for k in range(29)],.03,'dark',6); box(123.4,124.4,-51.95,-51.7,.55,2.4,'oak',.03,None); [window(125+math.sin(a)*(r-.05),-50-math.cos(a)*(r-.05),z,.5,.8,a,bars=1) for a,z,r in((.5,3.2,1.84),(1.6,5.6,1.66),(-.5,7.2,1.54))]
    # clutter
    for x,y,s in((88.6,-49.4,.9),(88.4,-48.3,.7),(89.5,-49.0,.6),(112,-53.8,.8)): crate(x,y,s,random.random())
    for x,y,m in((87.8,-53.4,'blue2'),(88.6,-53.7,'moss'),(113.2,-53.7,'red2')): barrel(x,y,m)
    [post(x,y,4.2,a) for x,y,a in((90,-45,(1,0)),(104,-45,(-1,0)),(89,-31,(1,0)),(94,-59.2,(0,0)),(104.4,-54,(0,-1)),(116,-54,(0,-1)))][:0]
    for x,y in((90,-45),(104,-45),(90.2,-34),(104,-36),(76.6,-58.2+.9),(117.4,-57.3)): lathe([(.12,0),(.12,.1),(.05,.16),(.045,3.0),(.10,3.05)],'dark',place(x,y),10); lathe([(.13,3.05),(.17,3.2),(.13,3.45)],'glowwarm',place(x,y),10); lathe([(.20,3.45),(.05,3.65)],'dark',place(x,y),10); col(x-.08,x+.08,y-.08,y+.08,0,3.4)
    [bench(x,-50.6,0) for x in(106.5,111.5)][:2]; bin_(105,-53.4)
    for i in range(150):                           # reeds and stones where the water starts
        a=random.random()*math.tau; c,s=math.cos(a),math.sin(a); r=1/((abs(c)**4+abs(s)**4)**.25); k=random.uniform(.86,.97); x,y=97+33*r*c*k,-80+25*r*s*k
        if y>-60 and 74<x<120: continue
        if i%5==0: blob((x,y,bed(x,y)+.05),(random.uniform(.3,.8),random.uniform(.3,.7),random.uniform(.2,.5)),'stone',.3,2,i)
        else: [tube([(x+dx,y+dy,bed(x,y)),(x+dx*1.4,y+dy*1.4,bed(x,y)+random.uniform(1.0,1.7))],lambda t:.022*(1-.8*t),'moss',4) for dx,dy in((0,0),(.12,.1),(-.1,.14),(.05,-.15))]
    [tree(x,y,s,x) for x,y,s in((64,-34,1.2),(66,-47,1.1),(110,-34,1.2),(120,-38,1.1),(130,-32,1.2),(112,-44,1),(62,-60,1.2),(63,-84,1.1),(131,-66,1.2),(131,-92,1.1),(76,-106.2,1.1),(104,-106.4,1.1))]

def works():                                        # the toy factory and its yard
    street(-132,-41,S0,S1); ground(-134,-60,S1+1.6,N0-1.6); ground(-134,-60,-98,S0-1.6)
    X0,X1,Y1,Y0=-120,-74,-52,-86; H_=8.6; patch('road',-128,-66,-51.8,-30,.010,6); patch('road',-101,-93,-30.2,S0+.1,.034)
    # walls in bays: brick piers, tall windows
    solid(X0,-98.9,Y0,Y1,0,H_,'brick',0); solid(-95.1,X1,Y0,Y1,0,H_,'brick',0); box(-98.9,-95.1,Y0,Y1-1.6,0,H_,'brick',0); col(-98.9,-95.1,Y0,Y1-1.6,0,H_); box(-98.9,-95.1,Y1-1.6,Y1,4.2,H_,'brick',0); col(-98.9,-95.1,Y1-1.6,Y1,4.2,H_)
    box(-98.9,-95.1,Y1-1.65,Y1-1.55,0,4.2,'dark',0); [box(a,b,Y1,Y1+.14,0,.9,'stone',.02) for a,b in((X0-.14,-98.9),(-95.1,X1+.14))]; [box(*sorted((x,x+s*.14)),Y0,Y1,0,.9,'stone',.02) for x,s in((X0,-1),(X1,1))]; [box(X0-.2,X1+.2,Y1-.02,Y1+.24,z,z+.28,'cream',.03) for z in(4.7,H_-.1)]; [box(*sorted((x-s*.02,x+s*.24)),Y0,Y1,z,z+.28,'cream',.03) for x,s in((X0,-1),(X1,1)) for z in(4.7,H_-.1)]
    for x in list(range(-120,-99,5))+list(range(-94,-73,5)): box(x-.32,x+.32,Y1,Y1+.30,.0,H_+.5,'brick',.02)
    for x in list(range(-118,-101,5))+list(range(-92,-74,5)): xx=x+.5; window(xx,Y1,1.3,3.2,2.9,math.pi,bars=4); window(xx,Y1,5.6,3.2,2.3,math.pi,bars=4)
    for y in range(-83,-53,6): window(X1,y,1.3,3.4,2.9,R,bars=4); window(X1,y,5.6,3.4,2.3,R,bars=4); window(X0,y,5.6,3.4,2.3,-R,bars=4)
    n=6; w=(X1-X0)/n                              # the saw-tooth roof
    for k in range(n):
        x=X0+k*w; bm=bmesh.new(); v=[bm.verts.new(q) for q in((x,Y1,H_),(x+w,Y1,H_),(x,Y1,H_+3.2),(x,Y0,H_),(x+w,Y0,H_),(x,Y0,H_+3.2))]; bm.faces.new((v[0],v[2],v[1])); bm.faces.new((v[3],v[4],v[5])); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'brick'); bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in((x,Y1,H_+3.2),(x,Y0,H_+3.2),(x+w,Y0,H_),(x+w,Y1,H_))]); finish(bm,'shingle'); box(x-.03,x+.03,Y0+.5,Y1-.5,H_+.5,H_+2.8,'glass2',0); [box(x-.07,x+.05,y-.06,y+.06,H_,H_+3.2,'white',0) for y in range(-84,-52,4)]; box(x-.1,x+.12,Y0,Y1,H_+3.1,H_+3.3,'white',.02)
    for x,y,h in((-112,-80,22),(-105,-82,19),(-82,-80,24)): q=place(x,y); lathe([(1.7,H_-1),(1.25,h),(1.45,h+.2),(1.45,h+.9),(1.15,h+.95)],'brick',q,22); [lathe([(1.72-.45*(z-H_)/(h-H_)+.02,z),(1.72-.45*(z-H_)/(h-H_)+.02,z+.5)],'cream',q,22) for z in(h*.62,h*.84)]; anchor('smoke'+str(int(x)),place(x,y,0,h+1))
    # the big mouth of a door, a clown-coloured arch and two giant guards
    for s in(-1,1): box(*sorted((-97+s*1.9,-97+s*2.35)),Y1-.1,Y1+.30,0,4.4,'red2',.04)
    box(-99.5,-94.5,Y1-.1,Y1+.34,4.15,4.75,'red2',.05); box(-104,-90,Y1+.25,Y1+.5,H_-3.1,H_-.55,'red2',.08); box(-103.8,-90.2,Y1+.45,Y1+.55,H_-2.9,H_-.75,'yellow2',.05); box(-103.6,-90.4,Y1+.5,Y1+.60,H_-2.75,H_-.9,'red2',.04); anchor('name',place(-97,Y1+.61,math.pi,H_-1.82)); anchor('door',place(-97,Y1-.7)); box(-100.6,-93.4,Y1,Y1+3.2,0,.10,'stone',.03); slab(-100.6,-93.4,Y1,Y1+3.2,0,.10)
    box(-94.0,-92.2,Y1+.31,Y1+.36,1.7,2.7,'white',.02); anchor('tours',place(-93.1,Y1+.37,math.pi,2.2))
    for s in(-1,1):
        p=place(-97+s*4.3,Y1+2.3,math.pi)@M.Scale(2.35,4); p.translation.z=0; lathe([(.34,0),(.34,.16),(.28,.20)],'stone',p,26); [lathe([(.10,.20),(.09,.24),(.075,.72),(.10,.76)],'navy',p@M.Translation((t*.105,0,0)),18) for t in(-1,1)]; [blob(p@V((t*.11,-.05,.25)),(.24,.36,.12),'dark',.02,3) for t in(-1,1)]
        lathe([(.20,.72),(.21,.80),(.17,1.0),(.21,1.28),(.17,1.38),(.09,1.42)],'red2',p,26); lathe([(.175,.96),(.18,1.03)],'yellow',p,26); lathe([(.09,1.40),(.135,1.45),(.145,1.58),(.13,1.70)],'cream',p,24); lathe([(.150,1.64),(.155,1.68),(.175,2.02),(.14,2.10),(.02,2.12)],'dark',p,24); lathe([(.19,1.64),(.20,1.655),(.15,1.67)],'yellow',p@M.Translation((0,-.03,0)),20)
        for t in(-1,1): tube([p@V((t*.20,0,1.27)),p@V((t*.29,-.01,1.02)),p@V((t*.27,-.10,.80))],lambda q:.15-.03*q,'red2',12); blob(p@V((t*.265,-.12,.77)),(.15,.15,.16),'white',.02,3); lathe([(.10,1.26),(.11,1.31),(.05,1.34)],'yellow',p@M.Translation((t*.17,0,0)),16); blob(p@V((t*.055,-.137,1.60)),(.045,.03,.06),'dark',0,2); blob(p@V((t*.085,-.125,1.52)),(.07,.03,.06),'red2',0,2); [blob(p@V((t*.06,-.20+.012*k,1.24-k*.085)),(.04,.03,.04),'yellow',0,2) for k in range(4)]
        box(-.06,.06,-.150,-.125,1.455,1.50,'white',.004,p); tube([p@V((.27,-.17,.60)),p@V((.27,-.13,1.95))],.05,'oak',8); lathe([(.03,1.95),(.012,2.28)],'metal',p@M.Translation((.27,-.13,0)),10); col(-97+s*4.3-.75,-97+s*4.3+.75,Y1+1.6,Y1+3.0,0,4.8)
    # the wind-up key on the roof
    q=place(-97,Y1-6,0,H_+2.6); lathe([(.35,0),(.35,3.2)],'yellow',q,16); [tube([q@V((s*(1.25+1.0*math.cos(t*math.tau/16)),0,4.3+1.0*math.sin(t*math.tau/16))) for t in range(17)],.26,'yellow',12) for s in(-1,1)]; blob(q@V((0,0,3.7)),(.6,.4,.8),'yellow',0,3)
    # loading bays on the right, with lorries backed up to them
    for y in(-60,-68,-76): box(X1-.02,X1+.12,y-1.7,y+1.7,1.0,4.4,'metal',.02); [box(X1+.1,X1+.15,y-1.6,y+1.6,1.1+k*.36,1.4+k*.36,'metal',.01) for k in range(9)]; solid(X1,X1+1.2,y-2,y+2,0,1.0,'stone',.03); [box(X1+1.2,X1+1.34,y+s*1.5-.15,y+s*1.5+.15,.45,.95,'dark',.02) for s in(-1,1)]; box(X1,X1+1.6,y-1.9,y+1.9,4.5,4.65,'red2',.03)
    patch('road',-73.9,-60.5,-84,-51.7,.012,6); lorry(-68.6,-60,R,'red2'); lorry(-68.6,-76,R,'blue2','yellow2'); forklift(-71.2,-68,.6) if 0 else None
    # the yard: fence, gate, booth, crates, pipes
    def fence(a,b):
        a,b=V(a),V(b); L=(b-a).length; n=round(L/2.5); d=(b-a)/n; r=math.atan2(d.y,d.x)
        for i in range(n+1): q=a+d*i; box(-.05,.05,-.05,.05,0,2.3,'dark',0,place(q.x,q.y,r))
        for i in range(n): q=a+d*i; p=place(q.x,q.y,r); [box(0,d.length,-.025,.025,z,z+.06,'dark',0,p) for z in(.25,2.0)]; [box(k*.22-.012,k*.22+.012,-.012,.012,.1,2.2,'dark',0,p) for k in range(1,round(d.length/.22))]
        col(min(a.x,b.x)-.06,max(a.x,b.x)+.06,min(a.y,b.y)-.06,max(a.y,b.y)+.06,0,4)
    fence((-128,-30),(-102,-30)); fence((-92,-30),(-62,-30)); fence((-128,-88),(-128,-30)); fence((-62,-88),(-62,-30))
    for x in(-101.5,-92.5): solid(x-.5,x+.5,-30.5,-29.5,0,3.0,'brick',.03); box(x-.6,x+.6,-30.6,-29.4,3.0,3.2,'cream',.04); lathe([(.05,3.2),(.22,3.5),(.05,3.8)],'glowwarm',place(x,-30),16)
    for s,x in((1,-92.6),(-1,-101.4)): p=place(x,-30.2,-R+.12*s); [box(0,4.0,-.03,.03,z,z+.08,'red2',0,p) for z in(.2,1.2,2.3)]; [box(k*.4,k*.4+.05,-.02,.02,.2,2.3,'red2',0,p) for k in range(11)]; pcol(p,0,4,-.05,.05,0,2.4)
    p=place(-89.6,-33); b=bx(p); b(-1.1,1.1,-1,1,0,1.1,m='red2',b=.02); [b(*sorted((s*1.1,s*1.0)),*sorted((t*1.0,t*.9)),1.1,2.4,m='white',b=.01) for s in(-1,1) for t in(-1,1)]; b(-1.0,1.0,-.9,.9,1.1,2.35,m='glass2',b=0); b(-1.4,1.4,-1.3,1.3,2.4,2.6,m='yellow2',b=.04); pcol(p,-1.1,1.1,-1,1,0,2.5); box(-100.6,-92.0,-33.1,-32.95,1.0,1.12,'hazard',0,place(0,0)@M.Translation((-90.8,-33,1.0))@M.Rotation(1.15,4,'Y')@M.Translation((90.8,33,-1.0))) if 0 else None
    for x,y,s in((-122,-45,1.5),(-120.4,-45.2,1.3),(-122,-43.4,1.2),(-121.6,-45,1.1),(-110,-49,1.1),(-108.7,-49.2,.9),(-80,-49.4,1.2),(-78.6,-49.3,1.0)): crate(x,y,s,random.uniform(-.2,.2),1.5 if s==1.1 and x<-121 else 0)
    [barrel(x,y,m) for x,y,m in((-84,-49.6,'blue2'),(-83.2,-49.9,'red2'),(-83.6,-49.1,'yellow2'),(-116,-49.8,'moss'))]; [pallet(x,y,r,n) for x,y,r,n in((-115,-46.5,.1,5),(-112.8,-46.8,1.5,3))]; forklift(-111,-43,.7)
    [post(x,y,6.5,a) for x,y,a in((-124,-38,(1,0)),(-104,-34,(0,-1)),(-66,-40,(-1,0)),(-86,-49.9,(0,1)),(-64,-17.6,(0,-1)),(-84,-17.6,(0,-1)),(-108,-17.6,(0,-1)),(-126,-17.6,(0,-1)))]; car(-118,-36,R,'cream',0); car(-112.5,-35.8,R,'moss',1); car(-74,-36,R,'blue2',0)
    # the water tower
    q=place(-124,-93)if 0 else place(-68,-91.5); [tube([q@V((1.8*math.cos(a),1.8*math.sin(a),0)),q@V((1.3*math.cos(a),1.3*math.sin(a),9))],.12,'metal',8) for a in(.78,2.36,3.93,5.5)]; lathe([(.4,8.6),(2.2,9.2),(2.3,12.2),(2.4,12.3),(.2,14.0)],'yellow2',q,26); lathe([(2.32,10.2),(2.34,11.2)],'red2',q,26); col(-70,-66,-93.5,-89.5,0,9)
    [tree(x,y,s,x) for x,y,s in((-62,-28.6,1),(-131,-40,1.2),(-131,-70,1.1),(-116,-94,1.2),(-90,-95,1.1),(-64,-14,1.1),(-90,-13,1.2),(-120,-14,1.1),(-46,-28.8,1))]; signpost(-43.6,-17.0,[(math.pi,2.6)],'w')

def depot():                                        # the station: hall, clock tower, platforms, and the night train waiting
    street(-132,-41,N0,N1); ground(-134,-60,N1+1.6,60.5); ground(-134,-60,72,100); patch('mud',-134,-60,60.4,72.1,.0,6); far(0)
    patch('walk',-112,-82,N1+1.6,44,.02,6); patch('road',-124,-112,N1-.1,44,.034); patch('road',-82,-70,N1-.1,44,.034); P=parking(-81.6,-70.4,34,39); car(P[1],36.5,0,'navy'); car(P[3],36.4,math.pi,'red2',1); car(-118,37.5,0,'yellow2',0); car(-118,42.5,0,'yellow2',0)
    X0,X1,Y0,Y1=-114,-80,44,54; H_=5.6
    solid(X0,-99.4,Y0,Y1,0,H_,'brick',0); solid(-94.6,X1,Y0,Y1,0,H_,'brick',0); box(-99.4,-94.6,Y0,Y1,3.9,H_,'brick',0); col(-99.4,-94.6,Y0,Y1,3.9,H_); [box(x-.02,x+.02,Y0,Y1,0,3.9,'cream',0) for x in(-99.38,-94.62)]; [box(*sorted((x,x+s*.05)),Y0,Y1,0,1.1,'oak',.01) for x,s in((-99.4,1),(-94.6,-1))]; patch('check',-99.4,-94.6,Y0,Y1,.03,2); box(-99.4,-94.6,Y0,Y1,3.86,3.92,'oak',0); point(-97,49,3.2,60,(1,.75,.45),.3); lathe([(.05,3.5),(.05,3.9)],'dark',place(-97,49),8); lathe([(.10,3.1),(.28,3.25),(.28,3.4),(.10,3.52)],'glowwarm',place(-97,49),18)
    for y,s in((Y0,-1),(Y1,1)):
        q=lambda a,b:sorted((y+s*a,y+s*b)); [box(a,b,*q(0,.12),0,.8,'stone',.02) for a,b in((X0-.1,-99.4),(-94.6,X1+.1))]; box(X0-.2,X1+.2,*q(-.02,.25),H_-.3,H_,'cream',.03)
        for x in(-99.4,-94.6): box(x-.35,x+.35,*q(-.05,.30),0,4.0,'stone',.04)
        bm=bmesh.new(); n=16; L=[[bm.verts.new((-97+r*math.cos(math.pi*i/n),yy,3.7+r*.55*math.sin(math.pi*i/n))) for i in range(n+1)] for r,yy in((2.1,y+s*.02),(2.1,y+s*.32),(2.8,y+s*.32),(2.8,y+s*.02))]; [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for A,B in zip(L,L[1:]) for i in range(n)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'stone')
        for x in(-111.5,-107.5,-103.5,-90.5,-86.5,-82.5): window(x,y,1.2,2.0,2.7,0 if s<0 else math.pi,'glowwarm' if x in(-107.5,-86.5) else 'glass2',bars=3)
    gable(X0,X1,Y0,Y1,H_,3.6,.9,'shingle','brick'); [lathe([(.5,H_+1),(.42,H_+4.6),(.52,H_+4.7),(.52,H_+5.0)],'brick',place(x,49+1.4),14) for x in(-110,-84)]
    box(-103.0,-91.0,Y0-.45,Y0-.2,H_-1.0+.55,H_+1.35,'navy',.06); box(-102.8,-91.2,Y0-.5,Y0-.4,H_-.28,H_+1.18,'cream',.04); box(-102.6,-91.4,Y0-.53,Y0-.45,H_-.12,H_+1.02,'navy',.03); anchor('name',place(-97,Y0-.54,0,H_+.45))
    # clock tower
    T0,T1=-120.5,-114; solid(T0,T1,45,51.5,0,13,'brick',0); box(T0-.15,T1+.15,44.85,51.65,0,.8,'stone',.02); [box(T0-.25,T1+.25,44.75,51.75,z,z+.35,'cream',.05) for z in(5.6,9.2,13)]; bm=bmesh.new(); v=[bm.verts.new(q) for q in((T0-.5,44.5,13.35),(T1+.5,44.5,13.35),(T1+.5,52,13.35),(T0-.5,52,13.35),(-117.25,48.25,18.4))]; [bm.faces.new((v[i],v[(i+1)%4],v[4])) for i in range(4)]; finish(bm,'shingle'); lathe([(.1,18.2),(.1,19.2),(.22,19.4),(.02,20.2)],'yellow',place(-117.25,48.25),12)
    for k,(x,y,r) in enumerate(((-117.25,45,0),(-114,48.25,R),(-120.5,48.25,-R))): p=place(x,y,r,11.25); lathe([(1.55,0),(1.6,.10),(1.42,.14)],'dark',p@M.Rotation(R,4,'X'),32); lathe([(1.40,.02),(1.40,.11)],'white',p@M.Rotation(R,4,'X'),32); [box(-.035,.035,-.14,-.11,1.05,1.28,'dark',0,p@M.Rotation(a*math.tau/12,4,'Y')) for a in range(12)]; anchor(f'clock{k}',p@M.Translation((0,-.13,0))); window(x+(0 if r else 0),y,2.0,1.4,2.4,r,bars=2)
    window(-117.25,45,6.4,1.2,1.9,0,bars=2)
    # the platform and its glass roof
    solid(-126,-66,54.2,61.0,-.2,.16,'stone',.03); cols[-1].append(1); box(-126,-66,60.5,60.75,.155,.17,'yellow2',0); patch('walk',-125.9,-66.1,54.3,60.4,.166,6)
    for x in range(-122,-68,6):
        if x in(-98,): x=-100.6
        lathe([(.18,.16),(.18,.3),(.08,.4),(.07,3.9)],'moss',place(x,58.6),12); col(x-.1,x+.1,58.5,58.7,0,3.9); [tube([(x,58.6,3.1),(x+s*.0,58.6+s*.5,3.6),(x,58.6+s*1.3,3.95)],.035,'moss',7) for s in(-1,1)]
    box(-124,-68,54.3,60.7,4.0,4.10,'moss',.02); [box(x-.05,x+.05,54.4,60.7,4.05,4.22,'white',0) for x in range(-123,-67,2)]; [box(-124+k*.5,-123.75+k*.5,60.68,60.74,3.62-.0,4.05,'cream',0) for k in range(112)]
    for x in(-108,-86): [bench(x,56.0,math.pi)]; 
    [bench(x,55.2,math.pi) for x in(-111,-104,-90,-83)]; bin_(-101.5,55.2); bin_(-92.5,55.2)
    for x,y,r in((-93,58.0,.3),(-105.5,57.6,-.2)):            # luggage trolleys
        p=place(x,y,r,.17); b=bx(p); b(-.9,.9,-.45,.45,.30,.36,m='oak',b=.02); [tyre(p,s*.55,yy,.15,.04) for s in(-1,1) for yy in(-.35,.35)]; tube([p@V((.9,-.4,.36)),p@V((1.05,-.4,1.1)),p@V((1.05,.4,1.1)),p@V((.9,.4,.36))],.025,'metal',8); [b(*q,m=m,b=.05) for q,m in(((-.8,-.1,-.35,.05,.37,.82),'red2'),((-.75,-.2,.10,.35,.37,.95),'blue2'),((.05,.75,-.3,.3,.37,.70),'oak'),((.12,.62,-.2,.2,.71,1.0),'moss'))]; pcol(p,-.9,1.1,-.45,.45,0,.9)
    box(-99.0,-95.0,54.5,54.62,3.05,3.75,'dark',.04) if 0 else None; box(-104.2,-99.8,54.05,54.2,2.6,4.3,'dark',.04); anchor('board',place(-102.0,54.21,math.pi,3.45)); [box(x-.75,x+.75,60.2,60.26,3.0,3.45,'navy',.02) for x in(-112,-82)]; [anchor(f'plat{i}',place(x,60.19,0,3.22)) for i,x in enumerate((-112,-82))]; [tube([(x+s*.6,60.23,3.45),(x+s*.6,60.23,4.0)],.015,'dark',5) for x in(-112,-82) for s in(-1,1)]
    # tracks
    for c in(63.0,68.6):
        for x in range(-133,-60,1): box(x,x+.32,c-1.25,c+1.25,-.02,.05,'bark',0) if x%1==0 else 0
        for s in(-1,1): box(-134,-60,c+s*.72-.035,c+s*.72+.035,.05,.17,'metal',0); box(-134,-60,c+s*.72-.07,c+s*.72+.07,.05,.07,'metal',0)
    # the night train: engine on the left, five cars... the last one has its door open
    TY=63.0
    def coach(x0,x1,open_=None):
        L=x1-x0; y0,y1=TY-1.35,TY+1.35; spans=[(x0,x1)] if open_ is None else [(x0,open_-.72),(open_+.72,x1)]
        for a,b in spans: box(a,b,y0,y0+.12,.62,1.65,'navy',.01); box(a,b,y0,y0+.12,2.75,3.35,'navy',.01); box(a,b,y0-.03,y0,1.55,1.63,'yellow',0); box(a,b,y0-.03,y0,.78,.83,'yellow',0); col(a,b,y0,y1,0,3.8)
        box(x0,x1,y1-.12,y1,.62,3.35,'navy',.01); [box(*sorted((x,x+s*.12)),y0,y1,.62,3.35,'navy',.01) for x,s in((x0,1),(x1,-1))]; box(x0,x1,y0,y1,.5,.64,'dark',.02); loft([(0,1.42,3.05,3.85),(L,1.42,3.05,3.85)],'slate',M.Translation((x1,TY,0))@M.Rotation(R,4,'Z'),20,3)
        x=x0+.6
        while x<x1-1.4:
            if open_ is None or abs(x+.65-open_)>1.6:
                box(x,x+1.3,y0+.05,y0+.07,1.65,2.75,'glowwarm',0); [box(*q,y0-.02,y0+.12,1.65,2.75,'navy',.01) for q in((x-.12,x),(x+1.3,x+1.42))]; random.random()<.62 and (box(x+.40,x+.92,y0+.02,y0+.05,1.65,2.10,'dark',.0),blob((x+.66,y0+.05,2.28),(.17,.04,.20),'dark',.02,3),[blob((x+.66+s*.18,y0+.05,2.30),(.05,.03,.07),'dark',0,2) for s in(-1,1)])
            else: box(x-.1,x+1.42,y0,y0+.12,1.65,2.75,'navy',0) if x+1.42<open_-.7 or x>open_+.7 else 0
            x+=1.62
        for c in(x0+1.6,x1-1.6): box(c-1.2,c+1.2,TY-1.0,TY+1.0,.30,.52,'dark',.03); [tyre(M.Translation((0,0,0))@place(c+d,TY,R,.17),s*.78,0,.42,.07) for d in(-.8,.8) for s in(-1,1)]
        if open_ is not None:
            o=open_; box(o-.72,o+.72,y0,y0+.12,2.75,3.35,'navy',.01); [box(*sorted((o+s*.72,o+s*.62)),y0-.06,y0+.14,.55,2.8,'yellow',.02) for s in(-1,1)]; box(o-.72,o+.72,y0-.06,y0+.14,2.7,2.8,'yellow',.02); box(o-.72,o+.72,y1-.3,y1-.2,.62,3.0,'velvet',0); [box(*sorted((o+s*.72,o+s*.74)),y0,y1,.62,3.0,'oak',0) for s in(-1,1)]; box(o-.72,o+.72,y0,y1-.2,.60,.65,'rug',0); point(o,TY,2.6,18,(1,.7,.35),.2)
            for k,(d,z) in enumerate(((.62,.36),(.30,.52))): box(o-.65,o+.65,y0-d,y0-d+.36,z-.08,z,'metal',.02); slab(o-.65,o+.65,y0-d,y0-d+.36,0,z)
            slab(o-.72,o+.72,y0,y1-.2,0,.65); anchor('door',place(o,TY))
        col(x0,x1,y1-.2,y1,0,3.8)
    coach(-80.5,-66.5); coach(-95.6,-81.6,-88.6+0) ; coach(-110.7,-96.7)
    [box(a,b,TY-.12,TY+.12,.6,.75,'dark',.02) for a,b in((-81.7,-80.4),(-96.8,-95.5),(-112.0,-110.6))]
    # the engine, nose to the left
    E=lambda x,z=0:M.Translation((x,TY,z))@M.Rotation(-R,4,'Y')           # lathe axis runs along -x
    lathe([(1.02,0),(1.05,.05),(1.05,5.4),(1.12,5.45),(1.12,5.75),(1.0,5.85),(.55,5.95),(.1,6.0)],'dark',E(-117.4,2.05),32); [lathe([(1.07,z),(1.07,z+.09)],'yellow',E(-117.4,2.05),32) for z in(.5,2.0,3.5,5.0)]; lathe([(.30,3.0),(.24,3.9),(.36,4.3),(.42,4.35),(.36,4.42)],'dark',place(-122.2,TY),18); lathe([(.40,2.95),(.40,3.4),(.22,3.62)],'yellow',place(-120.2,TY),18); lathe([(.30,2.95),(.30,3.25),(.16,3.4)],'dark',place(-118.8,TY),18)
    box(-117.6,-114.9,TY-1.35,TY+1.35,.6,2.0,'navy',.04); [box(x-.08,x+.08,TY+s*1.27-.08,TY+s*1.27+.08,2.0,3.3,'navy',.01) for x in(-117.5,-115.0) for s in(-1,1)]; box(-117.9,-114.5,TY-1.5,TY+1.5,3.3,3.45,'dark',.06); box(-114.5,-112.0,TY-1.3,TY+1.3,.6,2.1,'navy',.05); [blob((x,y,2.15),(.4,.4,.25),'dark',.4,2,x+y) for x in(-114,-113.3,-112.6) for y in(TY-.6,TY+.5)]
    box(-123.6,-112,TY-.9,TY+.9,.62,.85,'dark',.03); box(-123.9,-123.6,TY-1.3,TY+1.3,.55,.95,'red2',.04); lathe([(.24,0),(.26,.12),(.20,.20)],'yellow',E(-123.35,3.05)@M.Translation((0,0,0)),18); lathe([(.19,.18),(.19,.23)],'glowwarm',E(-123.35,3.05),18); bm=bmesh.new(); v=[bm.verts.new(q) for q in((-123.8,TY-1.2,.6),(-123.8,TY+1.2,.6),(-125.1,TY,.12),(-123.8,TY-1.2,.12),(-123.8,TY+1.2,.12))]; [bm.faces.new([v[i] for i in f]) for f in((0,1,2),(0,2,3),(1,4,2))]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'red2')
    for x,r in((-122.9,.42),(-120.9,.72),(-119.2,.72),(-117.5,.72),(-113.2,.45)): [tyre(place(x,TY,R,.17),s*.80,0,r,.08) for s in(-1,1)]
    for s in(-1,1): box(-121.0,-117.4,TY+s*.98-.04,TY+s*.98+.04,.80,.92,'metal',.01); box(-123.3,-122.0,*sorted((TY+s*.72,TY+s*1.15)),.85,1.35,'dark',.06)
    lathe([(1.0,.0),(.98,.08),(.2,.12)],'metal',E(-123.36,2.05),24); col(-125,-112,TY-1.4,TY+1.4,0,4); anchor('steam',place(-122.2,TY,0,4.5)); anchor('nose',M.Translation((-123.50,TY,2.05))@M.Rotation(-R,4,'Z'))
    # the far side: signals, a water crane, trees; and a wall so nobody walks off down the line
    for x in(-128,-64.5): lathe([(.14,0),(.10,.2),(.08,5.6)],'white',place(x,66),10); box(x-.18,x+.18,65.8,65.92,4.4,5.4,'dark',.04); [lathe([(.11,0),(.11,.04)],m,place(x,65.8,0,z)@M.Rotation(R,4,'X'),14) for z,m in((5.15,'glowred'),(4.7,'moss'))]; col(x-.1,x+.1,65.9,66.1,0,5)
    for x in(-130.5,-61.8): [box(x-.1,x+.1,yy-.1,yy+.1,0,1.2,'red2',.02) for yy in(62.3,63.7,67.9,69.3)]; [box(x-.16,x+.16,c-1.2,c+1.2,.9,1.3,'red2',.05) for c in(63,68.6)]
    for q in((-134,-126,54,61),): solid(-126.1,-126,54.2,61,.16,1.3,'moss',.0); solid(-66,-65.9,54.2,61,.16,1.3,'moss',0)
    [post(x,y,5.4,a) for x,y,a in((-108,33.8,(0,1)),(-86,33.8,(0,1)),(-112.6,40,(0,0)),(-70,23.4,(0,1)),(-126,23.4,(0,1)))][:0]; [bench(x,42.6,0) for x in(-107,-87)]; [bush(x,43.3,.6,x) for x in(-112.6,-104.5,-101.5,-92.5,-89.5,-82)]; [solid(x-1.3,x+1.3,36.2,38.8,0,.45,'stone',.05) for x in(-104,-90)]; [tree(x,37.5,.85,x) for x in(-104,-90)]
    for x,y in((-108,34),(-86,34),(-100.6,43),(-93.4,43)): lathe([(.14,0),(.14,.12),(.06,.2),(.05,3.2),(.11,3.25)],'dark',place(x,y),10); lathe([(.14,3.25),(.20,3.42),(.15,3.7)],'glowwarm',place(x,y),12); lathe([(.23,3.7),(.05,3.95)],'dark',place(x,y),12); col(x-.1,x+.1,y-.1,y+.1,0,3.5)
    [tree(x,y,s,x) for x,y,s in((-66,40,1.2),(-64,52,1.1),(-128,38,1.2),(-130,50,1.1),(-120,78,1.2),(-104,82,1.1),(-90,77,1.3),(-74,80,1.1),(-128,88,1.2),(-66,90,1.1),(-60.5,36,1))]; signpost(-43.6,23.0,[(math.pi,2.6)],'n')
dict(diner=diner,lake=lake,works=works,depot=depot)[PART](); light(); export(PART)
