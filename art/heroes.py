"""Everything the hero mode is built from: a city that comes apart, the landmarks of Shatterworld, the machine, and what the heroes wear.
Every piece is modelled around its own origin and all of them share one painted, baked sheet per set.
usage: python heroes.py assets/tex OUTDIR SAMPLES city|shatter|gear [SIZE]"""
import sys, os; sys.path.insert(0,os.path.dirname(__file__)); SET=sys.argv[4]; SZ=int(sys.argv[5]) if len(sys.argv)>5 else 2048
from kit import *
import kit; kit.SEG=1; kit.TINY=.011
RY=lambda a:M.Rotation(a,4,'Y'); RX=lambda a:M.Rotation(a,4,'X'); RZ=lambda a:M.Rotation(a,4,'Z'); at=lambda x,y,z,*r:__import__('functools').reduce(lambda a,b:a@b,r,M.Translation((x,y,z)))
def flat(n,c,rough=.6,glow=0):
    if n in mats: return n
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); k=[(int(c[i:i+2],16)/255)**2.2 for i in(0,2,4)]+[1]; b.inputs['Base Color'].default_value=k if not glow else (0,0,0,1); b.inputs['Roughness'].default_value=rough
    if glow: b.inputs['Emission Color'].default_value=k; b.inputs['Emission Strength'].default_value=glow
    return n
C_=dict(ink='17161c',steel='8f98a4',gun='3b4048',gold='e0a92e',bronze='a8672c',cream2='efe6d2',win='27394d',winb='3d5a78',winl='ffd98a',asph='3a3b40',concr='9d9a93',concd='6f6c68',brk='9a4a36',brd='6d3024',tan='c9a877',crim='c22334',navy2='1d2c52',sky2='4aa3e8',lime='79d334',purp='6a35b0',mag='d8338f',oran='f07a22',leaf2='4d8a35',bark2='6b4a30',ice='bfe6f5',lava='ff6a1a',bone='e6dcc0',rock='6d5f63',sand='d3b27c',mint='7fd6c0')
for k,c in C_.items(): flat(k,c)
for k,c,g in(('g_blue','4fd0ff',1),('g_red','ff3a2a',1),('g_gold','ffd45a',1),('g_purp','b06aff',1),('g_white','ffffff',1),('g_lava','ff7a1a',1),('g_green','8dff6a',1)): flat(k,c,.5,g)
W={}                                                   # how much of the sheet a piece gets, for its size
def piece(n,fn,w=1.): W[n]=w; solo(n,fn)
b_=lambda *a,m='concr',b=0,xf=None:box(*a,m,b,xf)
def torus(R,r,m,xf=None,seg=28,s2=8,arc=1.): 
    bm=bmesh.new(); n=seg if arc<1 else seg; rings=[[bm.verts.new(((R+r*math.cos(j/s2*math.tau))*math.cos(i/seg*math.tau*arc),(R+r*math.cos(j/s2*math.tau))*math.sin(i/seg*math.tau*arc),r*math.sin(j/s2*math.tau))) for j in range(s2)] for i in range(seg+(arc<1))]
    for i in range(seg):
        A,B=rings[i],rings[(i+1)%len(rings)]
        for j in range(s2): bm.faces.new((A[j],B[j],B[(j+1)%s2],A[(j+1)%s2]))
    if arc<1: bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
    return finish(bm,m,xf,0,True)
def prism(pts,z0,z1,m,xf=None,bev=0):                  # a cut-out with thickness
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,z0)) for x,y in pts]); e=bmesh.ops.extrude_face_region(bm,geom=[f])['geom']; [setattr(v.co,'z',z1) for v in e if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return finish(bm,m,xf,bev)
ring=lambda r,n=24,a0=0:[(r*math.cos(i/n*math.tau+a0),r*math.sin(i/n*math.tau+a0)) for i in range(n)]
cyl=lambda x,y,z0,z1,r,m,seg=12,r2=None,xf=None:lathe([(r,z0),(r2 if r2 is not None else r,z1)],m,(xf or M())@M.Translation((x,y,0)),seg)
ball=lambda c,s,m,sub=2,rough=0,seed=0:blob(c,s if isinstance(s,tuple) else (s,)*3,m,rough,sub,seed)
# ---------------------------------------------------------------- the city: wall pieces 4 m wide, 3.6 m high, front towards -Y
BW,FH,TH=4.,3.6,.30
def hole(m,wins,inner='wallp',z1=FH):                  # a wall with openings (x0,x1,z0,z1), made of as few blocks as possible
    xs=sorted({-BW/2,BW/2,*[v for w in wins for v in w[:2]]}); 
    for a,b in zip(xs,xs[1:]):
        c=(a+b)/2; hs=sorted([w[2:] for w in wins if w[0]<c<w[1]]); z=0
        for p,q in hs+[(z1,z1)]:
            if p>z: b_(a,b,0,TH-.04,z,p,m=m); b_(a,b,TH-.04,TH,z,p,m=inner)
            z=q
def window(x0,x1,z0,z1,fr='cream2',gl='win',lit=0,bars=1,sill=None):
    b_(x0,x1,.13,.17,z0,z1,m='winl' if lit else gl)
    if not lit: prism([(x0+.12*(x1-x0),z0),(x0+.30*(x1-x0),z0),(x0+.62*(x1-x0),z1),(x0+.44*(x1-x0),z1)],0,.004,'winb',at(0,.128,0,RX(R)))
    for a in(x0,x1-.07): b_(a,a+.07,.04,.20,z0,z1,m=fr)
    for a in(z0,z1-.07): b_(x0,x1,.04,.20,a,a+.07,m=fr)
    if bars: b_(x0,x1,.09,.13,(z0+z1)/2-.025,(z0+z1)/2+.025,m=fr); 
    if bars>1: b_((x0+x1)/2-.03,(x0+x1)/2+.03,.09,.13,z0,z1,m=fr)
    if sill: b_(x0-.10,x1+.10,-.10,.06,z0-.12,z0,m=sill,b=.02); b_(x0-.08,x1+.08,-.05,.04,z1,z1+.20,m=sill,b=.02)
def p_brick(lit=0):
    w=[(-1.45,-.35,1.0,2.75),(.35,1.45,1.0,2.75)]; hole('brick',w); [window(*q,lit=lit and i,bars=2,sill='concr') for i,q in enumerate(w)]; b_(-2,2,-.05,0,3.36,3.52,m='concr',b=.02)
def p_brick2():
    hole('brick',[(-.5,.5,1.1,2.7)]); window(-.5,.5,1.1,2.7,sill='concr'); b_(-2,2,-.05,0,3.36,3.52,m='concr',b=.02); b_(-.42,.42,-.42,.02,.62,1.02,m='steel',b=.02); [b_(-.38,.38,-.43,-.41,.68+k*.08,.71+k*.08,m='gun') for k in range(4)]; tube([(1.6,-.09,0),(1.6,-.09,3.6)],.06,'gun',7)
def p_conc(lit=0): hole('concr',[(-1.75,1.75,.95,2.95)]); [window(a,a+1.14,.95,2.95,fr='gun',lit=lit and k==1,bars=0) for k,a in enumerate((-1.75,-.57,.61))]; b_(-2,2,-.12,0,.72,.95,m='concd',b=.02); b_(-2,2,-.12,0,2.95,3.12,m='concd',b=.02)
def p_glass(lit=0):
    b_(-2,2,.04,.10,.06,3.54,m='winb'); b_(-2,2,.22,TH,0,3.6,m='win'); [b_(a,b,.03,.05,z0,z1,m=m) for a,b,z0,z1,m in((-1.95,-.70,.42,3.0,'win'),(-.62,.62,.42,3.0,'winl' if lit else 'win'),(.70,1.95,.42,3.0,'win'))]
    [b_(x-.05,x+.05,-.06,.12,0,3.6,m='steel') for x in(-1.95,-.66,.66,1.95)]; [b_(-2,2,-.03,.12,z,z+.09,m='steel') for z in(0,.34,3.0,3.51)]; [prism([(a,.5),(a+.22,.5),(a+.95,2.95),(a+.70,2.95)],0,.004,'sky2',at(0,.028,0,RX(R))) for a in(-1.85,.80)]
def p_shop():
    hole('tan',[(-1.7,.55,.55,2.45),(.8,1.7,0.02,2.45)]); window(-1.7,.55,.55,2.45,fr='crim',gl='winb',bars=0); window(.8,1.7,.02,2.45,fr='crim',bars=0); b_(-1.7,.55,-.05,.0,.05,.5,m='crim',b=.02); b_(-2,2,-.10,0,2.72,3.40,m='navy2',b=.03); b_(-1.6,1.6,-.12,-.09,2.86,3.26,m='g_gold')
    for i in range(9): x=-1.95+i*.433; b_(x,x+.433,0,.95,-.012,.012,m='crim' if i%2 else 'cream2',xf=at(0,-.02,2.66,RX(-math.pi+.55)))
    [ball((-1.3+i*.42,.32,.78),(.13,.10,.15+.05*(i%2)),('oran','lime','mag','gold','sky2')[i%5],1) for i in range(5)]
def p_door():
    hole('brick',[(-.75,.75,0.02,2.75)]); b_(-.75,.75,.16,.22,.02,2.75,m='oak'); [b_(s*.38-.27,s*.38+.27,.13,.17,z0,z1,m='wood',b=.02) for s in(1,-1) for z0,z1 in((.25,1.05),(1.25,2.0))]; b_(-.75,.75,.12,.2,2.15,2.7,m='winl'); [ball((s*.08,.10,1.12),.045,'gold',1) for s in(1,-1)]; b_(-1.1,1.1,-.55,0,2.85,3.05,m='concr',b=.02); [b_(s*.95-.12,s*.95+.12,-.14,.02,0,2.85,m='concr',b=.02) for s in(1,-1)]; [b_(-1.0+.1*k,1.0-.1*k,-.62+.2*k,0,0,.06+.07*k,m='concd') for k in range(3)]
def p_gar(): hole('concr',[(-1.6,1.6,.02,2.8)]); [b_(-1.6,1.6,.14+(k%2)*.02,.2,.02+k*.278,.30+k*.278,m='steel' if k%2 else 'concd') for k in range(10)]; b_(-1.85,1.85,-.08,.02,2.85,3.1,m='hazard')
def floor_(): b_(-2,2,-2,2,-.02,0,m='plank'); b_(-2,2,-2,2,-.24,-.02,m='concd'); [b_(-1.96+i*1.32,-1.78+i*1.32,-2,2,-.34,-.24,m='concd') for i in range(4)]
def roof_(): b_(-2,2,-2,2,-.02,0,m='asph'); b_(-2,2,-2,2,-.24,-.02,m='concd'); [b_(-2,2,y,y+.03,0,.006,m='gun') for y in(-1,1)]
def para(): b_(-2,2,0,.28,0,.75,m='concr'); b_(-2,2,-.10,.34,.75,.90,m='concd',b=.02); [b_(x-.14,x+.14,-.08,0,.42,.75,m='concd') for x in(-1.5,-.5,.5,1.5)]
def post(): b_(-.22,.22,-.22,.22,0,3.6,m='concr',b=.02); b_(-.27,.27,-.27,.27,3.36,3.52,m='concd',b=.02)
def wheel_(x,y,z,r=.36,w=.24): lathe([(r*.4,-w/2),(r*.96,-w/2),(r,-w/2+.04),(r,w/2-.04),(r*.96,w/2),(r*.4,w/2)],'ink',at(x,y,z,RY(R)),16); lathe([(r*.52,-w/2-.012),(r*.52,w/2+.012)],'steel',at(x,y,z,RY(R)),12)
def body_(pts,w,m,bev=.06): return prism(pts,-w/2,w/2,m,RZ(R)@RX(R)@M.Identity(4) if 0 else M(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))),bev)
def car():                                            # long side along Y, front -Y; the paint is grey so the game can colour it
    body_([(-2.15,.34),(2.1,.34),(2.18,.62),(2.05,.95),(1.25,1.02),(-.95,1.0),(-2.0,.86),(-2.2,.62)],1.78,'cream2',.05); body_([(-1.05,.98),(1.45,1.0),(1.05,1.52),(-.45,1.52)],1.56,'win',.05); body_([(-.42,1.47),(1.02,1.47),(.90,1.58),(-.32,1.58)],1.44,'cream2',.03)
    for s in(1,-1): [wheel_(s*.80,y,.36) for y in(-1.35,1.32)]; b_(s*.62-.2,s*.62+.2,-2.23,-2.15,.60,.76,m='g_white'); b_(s*.66-.16,s*.66+.16,2.12,2.2,.66,.82,m='g_red'); b_(s*.90-.012,s*.90+.012,-.15,.06,.80,.84,m='gun'); b_(s*.79-.01,s*.79+.01,.20,.28,1.0,1.5,m='cream2')
    b_(-.86,.86,-2.28,-2.12,.34,.52,m='gun',b=.02); b_(-.86,.86,2.1,2.25,.34,.52,m='gun',b=.02); b_(-.36,.36,-2.225,-2.16,.58,.78,m='ink')
def bus():
    b_(-1.25,1.25,-5.2,5.2,.45,2.95,m='gold',b=.12); b_(-1.27,1.27,-4.7,4.6,1.45,2.35,m='win'); [b_(-1.285,1.285,y,y+.12,1.45,2.35,m='gold') for y in(-3.6,-2.4,-1.2,0,1.2,2.4,3.6)]; b_(-1.29,1.29,-5.0,5.0,.95,1.10,m='ink'); b_(-1.1,1.1,-5.24,-5.18,1.3,2.5,m='win'); b_(-.8,.8,-5.26,-5.18,2.58,2.85,m='g_gold'); b_(-1.0,1.0,5.18,5.24,1.5,2.4,m='win'); [b_(s*.9-.18,s*.9+.18,-5.26,-5.18,.72,.92,m='g_white') for s in(1,-1)]; [b_(s*.95-.12,s*.95+.12,5.18,5.26,.8,1.1,m='g_red') for s in(1,-1)]; [wheel_(s*1.1,y,.48,.48,.32) for s in(1,-1) for y in(-3.4,3.2)]
def light_(): lathe([(.22,0),(.20,.25),(.09,.35),(.07,4.6)],'gun',M(),10); tube([(0,0,4.5),(0,-.2,4.95),(0,-.8,5.1),(0,-1.4,5.05)],.05,'gun',7); b_(-.16,.16,-1.75,-1.2,4.92,5.05,m='gun',b=.02); b_(-.12,.12,-1.70,-1.25,4.90,4.93,m='g_gold')
def signal(): lathe([(.16,0),(.14,.2),(.07,.3),(.06,3.9)],'gun',M(),10); b_(-.2,.2,-.30,.0,3.0,4.1,m='gold',b=.03); [lathe([(.11,0),(.11,.03)],c,at(0,-.30,z,RX(R)),12) for z,c in((3.85,'g_red'),(3.55,'gold'),(3.25,'g_green'))]
def tree(): tube([(0,0,0),(.04,0,.9),(-.03,.03,1.9),(.05,0,2.8)],lambda t:.19-.09*t,'bark2',8); tube([(0,0,1.7),(.5,.1,2.5)],.05,'bark2',6); [ball(c,(r,r,r*.86),'leaf2',2,.35,i) for i,(c,r) in enumerate((((0,0,3.6),1.25),((.75,.2,3.0),.80),((-.7,-.3,3.1),.85),((.1,-.7,3.0),.75),((-.1,.7,3.1),.75)))]; b_(-.7,.7,-.7,.7,0,.10,m='concd',b=.02)
def hydrant(): lathe([(.17,0),(.17,.06),(.12,.08),(.12,.52),(.15,.54),(.15,.60),(.10,.70),(.03,.76)],'crim',M(),12); [lathe([(.06,0),(.06,.10)],'gold',at(s*.10,0,.40,RY(s*R)),8) for s in(1,-1)]
def bench(): [b_(-.9,.9,y,y+.11,.44,.49,m='wood') for y in(-.25,-.11,.03)]; [b_(-.9,.9,.20,.24,z,z+.12,m='wood') for z in(.60,.78)]; [b_(x-.03,x+.03,-.25,.24,0,.44,m='gun') and b_(x-.03,x+.03,.18,.22,.4,.92,m='gun') for x in(-.75,.75)]
def dump(): prism([(-.6,.15),(.6,.15),(.75,1.25),(-.75,1.05)],-1.0,1.0,'leaf2',M(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))),.02); b_(-1.02,1.02,-.76,.78,1.12,1.2,m='gun',xf=at(0,0,0,RX(.10))); [wheel_(s*.8,y,.10,.10,.06) for s in(1,-1) for y in(-.45,.45)]
def tower(): [tube([(sx*1.0,sy*1.0,0),(sx*.8,sy*.8,2.6)],.07,'gun',6) for sx in(1,-1) for sy in(1,-1)]; [tube([(-.9,s*.9,1.3),(.9,s*.9,1.3)],.04,'gun',5) and tube([(s*.9,-.9,1.3),(s*.9,.9,1.3)],.04,'gun',5) for s in(1,-1)]; lathe([(1.3,2.6),(1.35,2.65),(1.3,5.0),(1.36,5.05),(.05,6.1)],'wood',M(),18); [lathe([(1.36,z),(1.36,z+.07)],'gun',M(),18) for z in(3.0,3.8,4.6)]
def bill(): [b_(x-.08,x+.08,.1,.26,0,2.2,m='gun') for x in(-2,0,2)]; b_(-3,3,-.05,.12,1.4,4.4,m='gun'); b_(-2.85,2.85,-.08,-.04,1.55,4.25,m='gold'); prism([(-1.0,2.0),(.2,2.95),(-.1,2.95),(1.0,3.95),(.35,2.75),(.65,2.75),(-.45,1.9)],0,.03,'crim',at(0,-.08,0,RX(R))); torus(1.25,.06,'ink',at(0,-.10,2.92,RX(R)),28,6)
def vent_(): b_(-.7,.7,-.5,.5,0,.9,m='steel',b=.03); lathe([(.36,.9),(.36,.96)],'gun',M(),16); [b_(-.72,-.69,-.42+.14*k,-.34+.14*k,.12,.78,m='gun') for k in range(6)]
def cross(): [b_(x,x+.42,-1.6,1.6,0,.012,m='cream2') for x in np.arange(-3.6,3.5,.84)]
def chunk(seed,m,n=2):
    def f():
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=.5); R_=random.Random(seed); [setattr(v,'co',V((v.co.x*R_.uniform(.5,1.4),v.co.y*R_.uniform(.4,1.2),v.co.z*R_.uniform(.4,1.1)))) for v in bm.verts]; finish(bm,m,None,.03); n>2 and tube([(-.35,0,.05),(.3,.05,.0),(.42,.02,.10)],.014,'bark2',5)
    return f
def pile(): [chunk(s,('concr','brick','concd')[s%3])() and None for s in range(1)]; R_=random.Random(3); [box(-a,a,-b,b,-c,c,('concr','brick','concd','plank')[i%4],0,at(R_.uniform(-1.5,1.5),R_.uniform(-1.5,1.5),R_.uniform(.05,.5),RZ(R_.uniform(0,6)),RX(R_.uniform(-.6,.6)))) for i in range(16) for a,b,c in((R_.uniform(.2,.7),R_.uniform(.15,.4),R_.uniform(.06,.18)),)]
def machine():                                        # the thing that can stop two worlds, if somebody holds it
    lathe([(4.2,0),(4.2,.18),(3.9,.30),(3.3,.30),(3.2,.55),(2.4,.62)],'concd',M(),32); lathe([(2.3,.6),(2.1,1.0),(1.1,1.35),(.9,1.9)],'gun',M(),24); [torus(r,.10,'gold',at(0,0,z),32,8) for r,z in((2.25,.66),(1.15,1.36))]
    for i in range(6):
        a=i/6*math.tau; q=RZ(a); tube([q@V(p) for p in((2.9,0,.4),(3.3,0,2.4),(2.7,0,5.0),(1.3,0,7.4),(.55,0,8.6))],lambda t:.30-.17*t,'steel',10); [torus(.33-.05*k,.05,'g_blue',at(0,0,0,q)@at(3.12-.02*k,0,1.5+.8*k),14,6) for k in range(2)]; b_(2.5,3.4,-.25,.25,.3,.9,m='gun',b=.04,xf=q); torus(.17,.035,'crim',at(0,0,0,q)@at(3.62,0,1.25,RY(R)),16,6); tube([q@V((3.2,0,.9)),q@V((3.6,0,1.08))],.05,'gun',6)
    lathe([(.75,1.9),(.85,2.1),(.85,2.2),(.6,2.3)],'gold',M(),20); lathe([(.60,7.9),(.75,8.2),(.55,9.2),(.05,10.4)],'gold',M(),16); [b_(-.05,.05,-1.55,-.8,1.9+k*0,2.0,m='gun') for k in range(1)]
    [b_(s*.42-.16,s*.42+.16,-1.35,-.85,1.45,1.75,m='gun',b=.03) and torus(.13,.03,'g_gold',at(s*.42,-1.36,1.60,RX(R)),16,6) for s in(1,-1)]
def core(): ball((0,0,0),.62,'g_white',3); [torus(.86,.045,'gold',at(0,0,0,RX(a),RY(b)),36,6) for a,b in((.4,0),(1.7,.6),(2.6,-.7))]
def slabm(): b_(-1.5,1.5,-.22,.22,0,2.9,m='concd',b=.05); b_(-1.75,1.75,-.42,.42,0,.28,m='concr',b=.04); b_(-1.32,1.32,-.25,-.20,.45,2.7,m='ink'); prism([(-1.5,0),(1.5,0),(0,.65)],-.22,.22,'concd',at(0,0,2.9,RX(R)),.03); torus(.17,.03,'gold',at(0,-.24,3.10,RX(R)),18,6)
# ---------------------------------------------------------------- Shatterworld: pieces of other places, torn out and dropped
def tent():
    for i in range(16):
        a,b=i/16*math.tau,(i+1)/16*math.tau
        if i in(3,4): continue
        for (r0,z0),(r1,z1) in(((9,0),(9.3,4.2)),((9.9,4.0),(4.2,7.4)),((4.2,7.4),(.4,12.5))):
            bm=bmesh.new(); bm.faces.new([bm.verts.new(p) for p in((r0*math.cos(a),r0*math.sin(a),z0),(r0*math.cos(b),r0*math.sin(b),z0),(r1*math.cos(b),r1*math.sin(b),z1),(r1*math.cos(a),r1*math.sin(a),z1))]); g=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:])['geom']; [setattr(v,'co',v.co*.985) for v in g if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'crim' if i%2 else 'cream2')
    lathe([(.16,0),(.14,14.2)],'wood',M(),8); prism([(0,0),(2.2,.5),(0,1.0)],-.03,.03,'gold',at(.1,0,13.1,RX(R))); [ball((9.7*math.cos(i/32*math.tau),9.7*math.sin(i/32*math.tau),4.1),.13,'g_gold',1) for i in range(32)]
def ferris():
    for s in(1,-1): torus(8.5,.16,'crim',at(0,s*.9,10.2,RX(R)),40,6); torus(5.2,.10,'gold',at(0,s*.9,10.2,RX(R)),32,6); [tube([(0,s*.9,10.2),(8.5*math.cos(a),s*.9,10.2+8.5*math.sin(a))],.07,'steel',5) for a in np.arange(0,6.28,.628)]; [tube([(q*4.5,s*2.2,0),(0,s*1.1,10.2)],.24,'navy2',8) for q in(1,-1)]
    tube([(0,-1.5,10.2),(0,1.5,10.2)],.5,'gold',12)
    for i,a in enumerate(np.arange(0,6.28,.628)): x,z=8.5*math.cos(a),10.2+8.5*math.sin(a); c=('oran','sky2','lime','mag','gold')[i%5]; lathe([(.55,-1.7),(.80,-1.5),(.80,-1.0),(.72,-1.0),(.72,-1.4)],c,at(x,0,z),12); lathe([(.85,-.15),(.1,.12)],c,at(x,0,z),12); [tube([(x+q*.6,0,z-1.0),(x+q*.6,0,z-.15)],.03,'steel',5) for q in(1,-1)]
def school_():
    for x in(-8,-4,0,4,8): 
        if x==0: continue
        for z in(0,3.8): b_(x-2,x+2,0,.4,z,z+1.0,m='brick'); b_(x-2,x-1.5,0,.4,z+1.0,z+3.0,m='brick'); b_(x+1.5,x+2,0,.4,z+1.0,z+3.0,m='brick'); b_(x-2,x+2,0,.4,z+3.0,z+3.8,m='brick'); b_(x-1.5,x+1.5,.15,.22,z+1,z+3,m='win'); [b_(x+d-.04,x+d+.04,.08,.2,z+1,z+3,m='cream2') for d in(-1.46,-.5,.5,1.46)]; b_(x-1.7,x+1.7,-.1,.1,z+.85,z+1,m='concr')
    b_(-2,2,-.8,.6,0,.3,m='concr'); [b_(s*1.8-.3,s*1.8+.3,-1.6,-1.0,0,4.4,m='concr',b=.04) for s in(1,-1)]; prism([(-3,0),(3,0),(0,1.8)],-1.9,.5,'concr',at(0,0,4.4,RX(R))); b_(-2,2,0,.4,3.2,8.6,m='brick'); lathe([(1.1,0),(1.1,.1)],'cream2',at(0,-.02,6.8,RX(R)),24); torus(1.12,.1,'gold',at(0,-.08,6.8,RX(R)),24,6); [b_(-.05,.05,-.16,-.12,0,l,m='ink',xf=at(0,0,6.8,RY(a))) for a,l in((.6,.8),(2.6,.55))]; b_(-10,10,-.15,.55,7.6,7.95,m='concr'); b_(-1.6,1.6,.1,.3,.3,3.0,m='oak'); b_(-10,-9,.4,9,0,5.2,m='brick'); b_(9.2,10,.4,5,0,3.1,m='brick'); b_(-10,10,.4,9,-.3,.05,m='check')
def traincar():
    b_(-1.6,1.6,-7,7,1.0,1.25,m='gun'); [b_(s*1.55-.08,s*1.55+.08,-7,7,1.25,2.1,m='crim') for s in(1,-1)]; [b_(s*1.55-.08,s*1.55+.08,-7,7,3.1,3.5,m='crim') for s in(1,-1)]; [b_(s*1.55-.08,s*1.55+.08,y-.25,y+.25,2.1,3.1,m='crim') for s in(1,-1) for y in np.arange(-6.75,7,1.93)]; [b_(s*1.52-.03,s*1.52+.03,-6.6,6.6,2.1,3.1,m='winl') for s in(1,-1)]; [b_(s*1.66-.02,s*1.66+.02,-7,7,1.95,2.07,m='gold') for s in(1,-1)]
    n=8; pts=[(1.75*math.cos(a),1.0*math.sin(a)) for a in np.linspace(0,math.pi,n)]; prism(pts,-7.1,7.1,'gun',at(0,0,3.45,RX(R))); [b_(-1.6,1.6,s*7-.1,s*7+.1,1.2,3.5,m='crim') for s in(1,-1)]; [wheel_(s*1.0,y,.5,.5,.2) for s in(1,-1) for y in(-5.4,-4.0,4.0,5.4)]
def boat():
    sec=[(0,.05,.2),(.8,1.0,.0),(2.5,1.7,-.1),(5,1.9,-.1),(8,1.75,0),(10,1.5,.1)]; bm=bmesh.new(); L=[[bm.verts.new(p) for p in((-w,y-5,2.0+.8*max(0,1-y/3)),(-w*.75,y-5,.9+z),(0,y-5,.3+z),(w*.75,y-5,.9+z),(w,y-5,2.0+.8*max(0,1-y/3)))] for y,w,z in sec]
    for A,B in zip(L,L[1:]): [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(4)]; bm.faces.new((A[4],A[0],B[0],B[4]))
    bm.faces.new(L[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'navy2'); b_(-1.1,1.1,.5,3.6,1.9,4.1,m='cream2',b=.05); b_(-1.12,1.12,.46,3.2,2.9,3.6,m='win'); b_(-1.3,1.3,.2,3.9,4.1,4.3,m='crim',b=.04); lathe([(.35,4.2),(.35,6.0)],'gold',at(0,2.6,0),12); tube([(0,-1.5,1.9),(0,-1.5,6.5)],.09,'wood',7); tube([(0,-1.5,6.2),(0,-4.5,3.4)],.05,'wood',6)
def lighth(): 
    for k in range(6): z=k*2.4; r=2.5-.24*k; lathe([(r,z),(r-.24,z+2.4)],'crim' if k%2 else 'cream2',M(),20)
    lathe([(1.7,14.4),(1.7,14.7)],'gun',M(),20); lathe([(.85,14.7),(.85,16.4)],'g_gold',M(),14); [tube([(1.0*math.cos(a),1.0*math.sin(a),14.7),(1.0*math.cos(a),1.0*math.sin(a),16.4)],.05,'gun',5) for a in np.arange(0,6.28,.785)]; lathe([(1.35,16.4),(.1,17.8)],'crim',M(),16); torus(1.65,.05,'gun',at(0,0,15.5),20,5); b_(-.6,.6,-2.55,-2.2,0,2.2,m='oak')
def blocks():
    for i,(x,y,z,r,c,c2) in enumerate(((0,0,0,.2,'crim','cream2'),(3.6,1,0,-.4,'sky2','cream2'),(-3.4,1.4,0,.7,'lime','cream2'),(.6,.3,3,.5,'gold','crim'),(.2,0,6,-.2,'mag','cream2'),(3.4,1.2,3,.1,'oran','navy2'))): q=at(x,y,z,RZ(r)); b_(-1.5,1.5,-1.5,1.5,0,3,m=c,b=.12,xf=q); [b_(-1.1,1.1,-1.53,-1.5,.4,2.6,m=c2,xf=q@at(0,0,0,RZ(k*R))) for k in range(4)]; [prism(ring(.8,(3,4,5,6,24,8)[i],.5),0,.04,c,q@at(0,0,0,RZ(k*R))@at(0,-1.53,1.5,RX(R))) for k in range(4)]
def windup():
    b_(-1.8,1.8,-1.2,1.2,2.6,6.4,m='sky2',b=.2); b_(-1.3,1.3,-1.25,-1.18,3.4,5.6,m='cream2'); [lathe([(.42,0),(.42,.1)],c,at(x,-1.24,z,RX(R)),16) for x,z,c in((-.6,4.9,'crim'),(.6,4.9,'gold'),(0,4.0,'g_green'))]; b_(-1.4,1.4,-1.1,1.1,6.7,8.9,m='steel',b=.2); [lathe([(.42,0),(.36,.18)],'g_red' if s>0 else 'ink',at(s*.62,-1.1,7.9,RX(R)),16) for s in(1,-1)]; [b_(-.9+k*.3,-.68+k*.3,-1.14,-1.08,6.95,7.25,m='ink') for k in range(6)]; [tube([(s*.8,0,0.5),(s*.8,0,2.7)],.38,'steel',10) and b_(s*.8-.7,s*.8+.7,-1.4,.9,0,.7,m='crim',b=.12) for s in(1,-1)]; tube([(1.8,0,5.8),(3.2,-.4,4.9),(3.6,-1.8,4.2)],.34,'steel',10); tube([(-1.8,0,5.8),(-3.0,.2,7.2),(-3.4,-.2,8.8)],.34,'steel',10); [ball(c,.55,'crim',2) for c in((3.7,-2.1,4.1),(-3.4,-.2,9.1))]; tube([(0,1.2,4.8),(0,2.4,4.8)],.14,'gold',8); [torus(.55,.14,'gold',at(s*.6,2.5,4.8,RX(R)),18,6) for s in(1,-1)]; lathe([(.12,8.9),(.12,9.7)],'gun',M(),8); ball((0,0,9.9),.26,'g_red',2)
def cane_(): 
    P=[(0,0,z) for z in np.arange(0,5.6,.5)]+[(1.4-1.4*math.cos(a),0,5.5+1.4*math.sin(a)) for a in np.linspace(0,math.pi,9)][1:]+[(2.8,0,4.7)]; [tube([P[i],P[i+1]],.42,'crim' if i%2 else 'cream2',12) for i in range(len(P)-1)]; [ball(p,.42,'crim' if i%2 else 'cream2',2) for i,p in enumerate(P)]
def lolly_(): tube([(0,0,0),(0,0,4.2)],.13,'cream2',8); [torus(.25+.34*k,.19,('mag','cream2','sky2','cream2','gold')[k],at(0,0,5.9,RX(R)),30,8) for k in range(5)]; ball((0,0,5.9),(.3,.2,.3),'gold',2)
def icecream(): lathe([(.3,0),(3.0,3.6),(3.2,3.7),(3.0,3.9)],'cookie',M(),20); ball((0,0,4.9),(3.2,3.2,2.3),'mag',3,.12,1); ball((0,0,7.2),(2.4,2.4,1.9),'mint',3,.12,2); ball((0,0,9.1),(1.6,1.6,1.4),'cream2',3,.12,3); ball((.2,0,10.6),.5,'crim',2); [tube([(2.4*math.cos(a),2.4*math.sin(a),5.6),(2.7*math.cos(a+.1),2.7*math.sin(a+.1),5.9)],.08,('sky2','lime','gold')[i%3],5) for i,a in enumerate(np.arange(0,6.28,.52))]
def hut():                                             # the lobby's own house, or what is left of it
    b_(-5,5,-4,4,0,.3,m='plank'); b_(-5,5,3.7,4,.3,3.8,m='siding'); b_(-5,-4.7,-4,4,.3,3.8,m='siding'); b_(4.7,5,0,4,.3,3.8,m='siding'); b_(-5,-1.2,-4,-3.7,.3,3.8,m='siding'); b_(1.2,3.2,-4,-3.7,.3,2.2,m='siding'); b_(-1.2,1.2,-4,-3.7,2.7,3.8,m='siding'); b_(-4.2,-2.0,-4.06,-3.98,1.2,2.8,m='winl'); [b_(-3.14,-3.06,-4.1,-4.0,1.2,2.8,m='cream2'),b_(-4.3,-1.9,-4.1,-4.0,1.1,1.22,m='cream2')]; prism([(-5.6,3.7),(1.2,3.7),(-1.4,6.7)],-4.4,4.4,'shingle',at(0,0,0,RX(R))); b_(-3.6,-2.6,1.5,2.5,4.6,7.8,m='brick'); b_(1.4,2.6,-4.6,-3.4,0,.12,m='rug',xf=at(0,0,0)); [box(-.8,.8,-.1,.1,-.02,.02,'plank',0,at(3+i*.7,-2+i,.6+i*.3,RZ(i),RY(.5))) for i in range(4)]
def tank_(): lathe([(2.2,0),(2.2,.5),(1.9,.7)],'gun',M(),24); lathe([(1.7,.7),(1.7,5.2)],'g_green',M(),24); [torus(1.76,.09,'steel',at(0,0,z),24,6) for z in(.75,2.9,5.2)]; lathe([(1.9,5.2),(2.0,5.5),(1.4,6.1),(.3,6.3)],'gun',M(),24); [tube([(1.8*math.cos(a),1.8*math.sin(a),.4),(1.85*math.cos(a),1.85*math.sin(a),5.4)],.09,'steel',6) for a in(0,1.57,3.14,4.71)]; [tube([(1.2,0,6.0),(2.6,s*.6,6.4),(3.2,s*1.2,3.0),(3.0,s*1.8,0)],.12,'crim' if s>0 else 'navy2',7) for s in(1,-1)]
def crystal(): [lathe([(r*.7,-.4),(r,h*.35),(r*.82,h*.8),(.02,h)],c,at(x,y,0,RZ(a),RX(t)),6) for x,y,h,r,a,t,c in((0,0,6.5,1.0,0,.05,'g_purp'),(1.1,.3,4.2,.65,1,.35,'purp'),(-1.0,.5,4.8,.7,3,.30,'purp'),(.2,-1.1,3.2,.5,5,.42,'g_purp'),(-.5,1.1,2.8,.45,2.4,.5,'purp'))]
def spike(): ball((0,0,2.4),(2.4,2.1,5.0),'rock',3,.38,3); ball((1.6,.5,.6),(1.9,1.7,2.2),'rock',3,.35,5); [tube([(x,-1.4,4.5),(x*1.3,-1.9,2.6),(x*1.5+.2,-2.1,.4)],.12,'g_lava',6) for x in(-.5,.6)]
def arch(): P=[(6*math.cos(a),0,7*math.sin(a)) for a in np.linspace(0,math.pi,14)]; [ball(p,(1.15,1.3,1.15),'rock',2,.35,i) for i,p in enumerate(P)]
def dtree(): tube([(0,0,-.2),(.2,.1,1.6),(-.1,0,3.2),(.3,.1,4.8)],lambda t:.42-.27*t,'bark2',9); [tube([(0,0,z),(x*.5,y*.5,z+.8),(x,y,z+1.3),(x*1.3,y*1.2,z+2.2)],lambda t:.18-.15*t,'bark2',6) for x,y,z in((1.5,.4,2.2),(-1.6,-.3,2.9),(.3,1.4,3.5),(-.2,-1.5,3.8))]
def hippo_():                                         # nobody knows who built this statue
    q='gold'; b_(-2.6,2.6,-2.2,2.2,0,1.2,m='concd',b=.1); ball((0,.2,3.4),(1.9,1.6,2.1),q,3); ball((0,-.4,6.2),(1.35,1.2,1.15),q,3); ball((0,-1.3,5.7),(1.25,1.0,.72),q,3); [ball((s*.62,-.9,7.15),.42,'cream2',2) and ball((s*.62,-1.24,7.1),.19,'ink',2) and ball((s*1.15,.1,7.1),(.3,.2,.34),q,2) and ball((s*.5,-2.15,6.05),.14,'ink',1) for s in(1,-1)]; [tube([(s*1.6,0,4.4),(s*2.9,-.3,5.4),(s*2.6,-.6,7.4)],.48,q,10) and ball((s*2.6,-.6,7.7),.62,q,2) and tube([(s*.9,-.2,1.2),(s*.9,-.2,2.2)],.72,q,10) for s in(1,-1)]; [lathe([(.10,-.35),(.06,.02)],'cream2',at(s*.7,-2.1,5.55),7) for s in(1,-1)]
def gate():                                            # the only way home
    P=[(3.6*math.cos(a),0,3.9+3.6*math.sin(a)) for a in np.linspace(-.9,math.pi+.9,20)]; tube(P,.42,'concd',10); [ball(P[i],.62,'gold',2) for i in(0,5,9,10,14,19)]; b_(-4.6,4.6,-1.6,1.6,0,.4,m='concd',b=.08); b_(-3.8,3.8,-2.2,2.2,0,.2,m='concr',b=.06); [torus(.30,.06,'g_purp',at(3.6*math.cos(a),-.45,3.9+3.6*math.sin(a),RX(R)),14,6) for a in(.5,1.57,2.64)]
def shard(): lathe([(.02,-.42),(.20,-.12),(.23,.05),(.02,.50)],'g_gold',M(),5); torus(.32,.022,'gold',at(0,0,0,RX(.4)),24,5)
def bridge(): [b_(-1.4,1.4,-6+i*.8,-5.3+i*.8,-.06,.06,m='wood',xf=at(0,0,.02*(i%3),RY(.03*(i%2)))) for i in range(15)]; [tube([(s*1.4,-6,1.0),(s*1.4,-2,.72),(s*1.4,2,.72),(s*1.4,6,1.0)],.05,'tan',5) and [tube([(s*1.4,y,0),(s*1.4,y,.95)],.06,'wood',5) for y in(-6,-3,0,3,6)] for s in(1,-1)]
def snowp(): lathe([(.24,0),(.2,1.0)],'bark2',M(),8); [lathe([(1.7-.36*k,.8+1.05*k),(.25,2.5+1.05*k)],'leaf2',M(),12) and lathe([(1.2-.27*k,1.42+1.05*k),(.2,2.56+1.05*k)],'cream2',M(),12) for k in range(4)]
# ---------------------------------------------------------------- what the heroes wear: modelled around the player's own body
def dome(prof,m,c=(0,0,0),seg=24): return lathe([(r,z) for r,z in prof],m,at(*c),seg)
def shell(c_,s,m,cut,sub=3,comb=9):                           # part of an egg around the head, everything cut(p) says no to is left out
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts: v.co=V((v.co.x*s[0]+c_[0],v.co.y*s[1]+c_[1],v.co.z*s[2]+c_[2]))
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not cut(f.calc_center_median())],context='FACES'); seen=set(); isl=[]
    for f in bm.faces:                                # keep the biggest part only, and comb its ragged edge smooth
        if f in seen: continue
        st,q=[f],[]; seen.add(f)
        while st: g=st.pop(); q.append(g); [seen.add(h) or st.append(h) for e in g.edges for h in e.link_faces if h not in seen]
        isl.append(q)
    big=max(isl,key=len); bmesh.ops.delete(bm,geom=[f for q in isl if q is not big for f in q],context='FACES')
    for _ in range(comb):
        new={v:sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),V())/2 for v in bm.verts if v.is_boundary and sum(e.is_boundary for e in v.link_edges)==2}
        for v,c in new.items(): p=v.co.lerp(c,.6)-V(c_); k=((p.x/s[0])**2+(p.y/s[1])**2+(p.z/s[2])**2)**.5; v.co=V(c_)+p/k
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.004); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.002); bm.normal_update(); ex=bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=-.010); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); return finish(bm,m,None,0,True)
HC=(0,.022,.045); HS=(.168,.160,.158); face=lambda p:p.y<-.055 and -.075<p.z<.085; hood=lambda p:p.z>-.06 and not face(p) and not(abs(p.x)>.128 and -.06<p.z<.075)
def cape(m,trim=None,L=.62,w=.24,col=0):
    n=9; bm=bmesh.new(); rows=[[bm.verts.new(((w*.62+(w*.62)*t)*(-1+2*i/(n-1)),.135+.055*t+.022*math.sin(i*1.6)*t+.05*(1-abs(-1+2*i/(n-1)))**.5*(.3+t*.3),-.17-L*t)) for i in range(n)] for t in np.linspace(0,1,8)]
    for A,B in zip(rows,rows[1:]): [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(n-1)]
    bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.012); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,m,None,0,True); torus(.115,.026,trim or m,at(0,.028,-.158,RX(-.12)),24,8); trim and ball((0,-.095,-.168),.030,'gold',2)
    if col: [prism([(-.02,0),(.10,.02),(.13,.17),(.03,.12)],-.008,.008,m,at(s*.055,.10,-.16,RZ(.55*s+(0 if s>0 else math.pi)),RX(R))) for s in(1,-1)]
def h_webs(): shell(HC,HS,'ink',hood); [lathe([(.030,0),(.030,.022),(.022,.028)],'g_gold',at(s*x,y,z,RX(R)),12) for s in(1,-1) for x,y,z in((.036,-.150,.100),(.090,-.120,.106))]; [lathe([(.037,0),(.037,.016)],'steel',at(s*x,y+.006,z,RX(R)),12) for s in(1,-1) for x,y,z in((.036,-.150,.100),(.090,-.120,.106))]; tube([(-.13,-.085,.104),(0,-.148,.112),(.13,-.085,.104)],.010,'crim',6)
def b_webs(): b_(-.095,.095,.13,.21,-.44,-.24,m='ink',b=.02); [tube([(s*.05,.21,-.27),(s*.16,.26,-.16),(s*.24,.24,-.26),(s*.27,.20,-.38)],lambda t:.014-.009*t,'crim',6) for s in(1,-1)]; [tube([(s*.05,.21,-.40),(s*.17,.27,-.40),(s*.24,.24,-.52),(s*.25,.20,-.62)],lambda t:.014-.009*t,'crim',6) for s in(1,-1)]; lathe([(.045,0),(.045,.012)],'g_gold',at(0,.22,-.34,RX(-R)),14)
def h_rocket(): shell(HC,(.178,.170,.168),'cream2',hood); [prism([(-.02,0),(.12,-.02),(.17,.10),(.05,.10)],-.008,.008,'oran',at(s*.165,.03,.05,RZ(R+.25*s),RX(R))) for s in(1,-1)]; prism([(-.10,0),(.12,0),(.16,.09),(.02,.075)],-.009,.009,'oran',at(0,.03,.195,RZ(R),RX(R))); tube([(-.13,-.090,.098),(0,-.158,.108),(.13,-.090,.098)],.013,'gun',6)
def c_rocket(): shell((0,.035,-.36),(.200,.180,.20),'cream2',lambda p:p.y<.06 and -.50<p.z<-.24,3,2); prism(ring(.052,6),0,.020,'g_blue',at(0,-.142,-.335,RX(R))); prism(ring(.070,6),0,.010,'gun',at(0,-.140,-.335,RX(R)))
def b_rocket(): b_(-.11,.11,.15,.24,-.47,-.23,m='gun',b=.02); [lathe([(.030,-.56),(.062,-.50),(.055,-.28),(.02,-.20)],'cream2',at(s*.125,.215,0),14) and lathe([(.036,-.57),(.030,-.555)],'g_blue',at(s*.125,.215,0),12) for s in(1,-1)]; [prism([(0,0),(.20,-.12),(.20,-.18),(0,-.12)],-.007,.007,'oran',at(s*.16,.215,-.30,RZ(0 if s>0 else math.pi),RX(R))) for s in(1,-1)]
def gaunt(): lathe([(.050,-.13),(.066,-.10),(.062,.0),(.072,.02),(.066,.05)],'cream2',RX(R),16); lathe([(.074,-.02),(.074,.0)],'oran',RX(R),16); lathe([(.026,0),(.026,.012)],'g_blue',at(0,-.02,-.066,RX(math.pi)),12)
def h_thunder(): shell(HC,(.176,.168,.166),'steel',lambda p:p.z>.055 or (p.y>.0 and p.z>-.05 and abs(p.x)<.12)); torus(.158,.014,'gold',at(0,.020,.065,RX(.10)),28,6); [prism([(0,0),(.05,.10),(.02,.10),(.075,.23),(-.03,.12),(.0,.12),(-.035,.02)],-.009,.009,'g_gold',at(s*.160,.02,.07,RZ(0 if s>0 else math.pi),RX(R),RZ(-.35))) for s in(1,-1)]
def hammer(): lathe([(.020,-.24),(.018,.10)],'bark2',M(),10); [torus(.021,.005,'gold',at(0,0,z),12,5) for z in(-.22,-.14,-.06,.02)]; prism(ring(.095,8,.39),-.15,.15,'steel',at(0,0,.20,RY(R)),.010); [prism(ring(.103,8,.39),x-.015,x+.015,'gold',at(0,0,.20,RY(R))) for x in(-.12,.12)]; [prism([(-.02,-.05),(.022,.012),(.0,.012),(.02,.055),(-.022,-.004),(.0,-.004)],0,.006,'g_blue',at(0,s*-.090,.20,RZ(0 if s>0 else math.pi),RX(R))) for s in(1,-1)]; torus(.03,.007,'gold',at(0,0,-.265,RX(R)),12,5)
def h_titan(): [ball((s*x,y,z),(.030,.028,.045),'rock',2,.3,i) for i,(x,y,z) in enumerate(((.05,-.07,.19),(.10,-.02,.18),(.0,-.02,.215),(.06,.05,.20),(.12,.06,.15),(.03,.11,.18))) for s in(1,-1)]; [tube([(s*.12,-.02,.14),(s*.19,-.04,.20),(s*.20,-.07,.28)],lambda t:.030-.026*t,'bone',8) for s in(1,-1)]
def c_titan(): [ball((s*.215,.045,-.225),(.095,.088,.070),'rock',3,.30,4+s) for s in(1,-1)]; [tube([(s*.22,.04+.05*k,-.18),(s*(.27+.01*k),.04+.09*k,-.09)],lambda t:.024-.021*t,'g_lava',7) for s in(1,-1) for k in(-1,0,1)]; [torus(.017,.0055,'gun',at(-.17+.034*i,-.135-.018*math.cos(i*.6-1.5),-.30-.05*math.sin(i*.314),RX(R*(i%2)),RY(.3)),10,5) for i in range(11)]
def h_shield(): shell(HC,(.178,.170,.168),'bronze',hood); b_(-.013,.013,-.172,-.125,-.03,.10,m='bronze',b=0); prism([(-.12,0),(.13,0),(.17,.05),(.10,.13),(-.02,.12),(-.13,.05)],-.014,.014,'navy2',at(0,.02,.19,RZ(R),RX(R))); torus(.166,.010,'gold',at(0,.022,.075,RX(.06)),28,5)
def shield_():                                         # a gear with a sun on it
    P=[]; [P.extend([((.33 if k<2 else .285)*math.cos((i+k*.25)/14*math.tau),(.33 if k<2 else .285)*math.sin((i+k*.25)/14*math.tau)) for k in range(4)]) for i in range(14)]; prism(P,-.012,.014,'bronze',RX(R)); lathe([(.275,.014),(.25,.030),(.12,.052),(.02,.058)],'navy2',RX(R),28); torus(.200,.010,'gold',at(0,-.040,0,RX(R)),30,5); prism([(r*math.cos(i/16*math.tau),r*math.sin(i/16*math.tau)) for i in range(16) for r in((.125 if i%2==0 else .072),)],0,.012,'g_gold',at(0,-.050,0,RX(R))); torus(.06,.012,'bark2',at(0,.045,0,RY(R)),14,6)
def h_portals(): shell(HC,HS,'purp',lambda p:p.z>.05 and not(p.y<-.10 and p.z<.10)); [torus(.150-.012*k,.022,'mag' if k%2 else 'purp',at(0,.022,.10+.028*k,RX(.06*(k%2))),26,8) for k in range(4)]; lathe([(.036,0),(.036,.016)],'gold',at(0,-.142,.135,RX(R-.2)),16); ball((0,-.155,.137),(.020,.012,.020),'g_green',2)
def h_hex(): [prism([(0,0),(.05,.02),(.085,.15),(.13,.25),(.03,.16)],-.010,.010,'crim',at(s*.075,-.02,.125,RZ(0 if s>0 else math.pi),RX(R))) for s in(1,-1)]; torus(.152,.017,'crim',at(0,.022,.110,RX(.16)),28,8); prism([(0,-.05),(.03,0),(0,.05),(-.03,0)],0,.018,'g_red',at(0,-.148,.128,RX(R)))
def h_nova(): shell(HC,HS,'navy2',lambda p:hood(p) and p.z<.17); [prism([(.075*k*math.cos(i/10*math.tau+R),.075*k*math.sin(i/10*math.tau+R)) for i in range(10) for k in((1 if i%2==0 else .42),)],0,.016,'g_gold',at(0,-.148,.120,RX(R)))]; [tube([(0,.0+.04*k,.19-.004*k*k),(0,.09+.04*k,.235-.02*k)],lambda t:.022-.018*t,'gold',7) for k in range(3)]
def c_nova(): [lathe([(.115,0),(.105,.035),(.05,.062),(.01,.066)],'gold',at(s*.205,.045,-.225,RY(s*.75)),18) for s in(1,-1)]; prism([(.085*k*math.cos(i/10*math.tau+R),.085*k*math.sin(i/10*math.tau+R)) for i in range(10) for k in((1 if i%2==0 else .42),)],0,.014,'g_gold',at(0,-.140,-.335,RX(R)))
def h_speed(): shell(HC,(.176,.172,.164),'sky2',hood); [prism([(0,0),(.22,.05),(.16,.075),(.02,.06)],-.007,.007,'cream2',at(s*(.05+.055*k),.06,.155-.035*k,RZ(R),RX(R))) for s in(1,-1) for k in(0,1)]; tube([(-.142,-.07,.028),(-.075,-.138,.034),(0,-.156,.036),(.075,-.138,.034),(.142,-.07,.028)],.024,'g_white',8); torus(.168,.012,'cream2',at(0,.022,.075,RX(.1)),28,5)
def h_shrink(): shell(HC,(.182,.176,.170),'lime',hood); [tube([(s*.05,-.04,.20),(s*.09,-.08,.29),(s*.14,-.16,.33)],.009,'ink',6) and ball((s*.145,-.17,.335),.021,'g_red',2) for s in(1,-1)]; b_(-.006,.006,.02,.19,.0,.215,m='ink',xf=at(0,0,0)); [ball((s*.085,.14,.10),(.030,.02,.030),'ink',2) and ball((s*.10,.05,.185),(.028,.028,.018),'ink',2) for s in(1,-1)]
def disc(): lathe([(.055,-.010),(.062,0),(.055,.010)],'steel',M(),18); lathe([(.034,-.013),(.034,.013)],'g_red',M(),14)
def h_claws(): shell(HC,HS,'ink',hood); [prism([(-.045,0),(.045,0),(.02,.10)],-.012,.012,'ink',at(s*.095,.0,.170,RY(s*.35),RX(R))) and prism([(-.024,.008),(.024,.008),(.013,.070)],0,.006,'purp',at(s*.095,-.012,.170,RY(s*.35),RX(R))) for s in(1,-1)]; [prism([(-.035,0),(.04,.026),(.0,.030)],0,.012,'g_purp',at(s*.068,-.150,.098,RZ(0 if s>0 else math.pi),RX(R))) for s in(1,-1)]; [lathe([(.012,0),(.002,.045)],'bone',at(x,-.125-.010*math.cos(x*20),-.185,RX(math.pi-.25)),7) for x in(-.09,-.06,-.03,0,.03,.06,.09)]; torus(.112,.011,'gold',at(0,.024,-.170,RX(-.1)),24,5)
def claws_(): [tube([(x,-.03,.0),(x,-.10,.012),(x*1.1,-.17,-.010),(x*1.15,-.215,-.045)],lambda t:.010-.0085*t,'g_purp',6) for x in(-.036,-.012,.012,.036)]; torus(.055,.010,'ink',at(0,-.01,0,RX(R)),16,6)
def h_ghost(): shell(HC,HS,'mint',lambda p:hood(p)); prism([(0,-.034),(.028,.010),(0,.050),(-.028,.010)],0,.018,'g_gold',at(0,-.150,.118,RX(R))); [tube([(s*.05,-.14,.112),(s*.15,-.05,.13),(s*.17,.08,.10)],.007,'gold',6) for s in(1,-1)]
def h_hippo(): lathe([(.092,0),(.105,.015),(.100,.055)],'gold',at(0,.075,.215),20); [lathe([(.026,0),(.004,.075)],'gold',at(.088*math.cos(a),.075+.088*math.sin(a),.262),8) and ball((.088*math.cos(a),.075+.088*math.sin(a),.342),.012,'g_red',1) for a in np.arange(0,6.28,1.047)]; torus(.103,.010,'gold',at(0,.075,.222),24,5)
def c_hippo(): lathe([(.092,0),(.092,.016)],'gold',at(0,-.158,-.42,RX(R+.12)),24); lathe([(.078,.016),(.078,.022)],'purp',at(0,-.158,-.42,RX(R+.12)),24); [b_(a,b,-.012,.012,c,d,m='g_gold',xf=at(0,-.182,-.42,RX(.12))) for a,b,c,d in((-.045,-.020,-.050,.050),(.020,.045,-.050,.050),(-.02,.02,-.012,.012))]
def heart_():                                          # a big cartoon heart, still going
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=1)
    for v in bm.verts: x,y,z=v.co; a=math.atan2(x,z); r=math.hypot(x,z); v.co=V((16*math.sin(a)**3/17*r,y*.62*(1-.2*r),(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17*r))*.082
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'crim',None,0,True); tube([(-.02,0,.045),(-.03,.0,.095),(.02,.0,.125)],.017,'crim',9); tube([(.02,.01,.045),(.045,.01,.10)],.014,'navy2',8); tube([(-.05,.0,.05),(-.075,.0,.085)],.012,'mag',8); [tube(p,.0045,'mag',5) for p in([(-.05,-.040,.03),(-.02,-.050,-.01),(-.02,-.044,-.045)],[(.05,-.040,.025),(.03,-.050,-.015)],[(-.02,-.050,-.01),(.01,-.050,-.03)])]
def web(): 
    for i in range(8): a=i/8*math.tau; tube([(0,0,0),(.45*math.cos(a),.45*math.sin(a),.015)],.010,'g_white',4)
    for r in(.14,.27,.40): [tube([(r*math.cos(i/8*math.tau),r*math.sin(i/8*math.tau),.008),(r*.86*math.cos((i+.5)/8*math.tau),r*.86*math.sin((i+.5)/8*math.tau),.008),(r*math.cos((i+1)/8*math.tau),r*math.sin((i+1)/8*math.tau),.008)],.007,'g_white',4) for i in range(8)]
def cocoon(): ball((0,.02,-.38),(.27,.24,.34),'cream2',3,.10,3); [torus(.262-.02*abs(k),.014,'g_white',at(0,.02,-.38+.10*k,RX(.3*(-1)**k),RY(.25*k)),26,5) for k in range(-2,3)]
def ringp(): torus(1.0,.050,'g_gold',RX(R),48,7); [tube([(1.0*math.cos(a),0,1.0*math.sin(a)),(1.16*math.cos(a+.16),.03*(-1)**i,1.16*math.sin(a+.16))],lambda t:.030-.028*t,'g_gold',4) for i,a in enumerate(np.arange(0,6.28,.1963))]
def bolt3(): prism([(0,0),(.10,.28),(.02,.28),(.12,.62),(-.04,.34),(.04,.34),(-.05,.10)],-.02,.02,'g_white',RX(R))
def star(): ball((0,0,0),.10,'g_white',2)
CITY=[('p_brick',p_brick,1),('p_brickl',lambda:p_brick(1),1),('p_brick2',p_brick2,1),('p_conc',p_conc,1),('p_concl',lambda:p_conc(1),1),('p_glass',p_glass,1),('p_glassl',lambda:p_glass(1),1),('p_shop',p_shop,1),('p_door',p_door,1),('p_gar',p_gar,1),('floor_',floor_,.7),('roof_',roof_,.7),('para',para,.8),('post',post,.7),('car',car,1),('bus',bus,.7),('light_',light_,.8),('signal',signal,.8),('tree',tree,.7),('hydrant',hydrant,1),('bench',bench,.8),('dump',dump,.8),('tower',tower,.6),('bill',bill,.7),('vent_',vent_,.8),('cross',cross,.5),('chunk0',chunk(1,'concr',3),1),('chunk1',chunk(2,'brick'),1),('chunk2',chunk(3,'concd'),1),('pile',pile,.6),('machine',machine,.6),('core',core,1),('slabm',slabm,1)]
SHAT=[('tent',tent,1),('ferris',ferris,1),('school_',school_,1),('traincar',traincar,1),('boat',boat,1),('lighth',lighth,1),('blocks',blocks,1),('windup',windup,1.2),('cane_',cane_,1),('lolly_',lolly_,1),('icecream',icecream,1),('hut',hut,1),('tank_',tank_,1),('crystal',crystal,1),('spike',spike,1.1),('arch',arch,.9),('dtree',dtree,1),('snowp',snowp,1),('hippo_',hippo_,1.3),('gate',gate,1.3),('shard',shard,3),('bridge',bridge,1)]
GEAR=[(n,f,1) for n,f in dict(h_webs=h_webs,b_webs=b_webs,h_rocket=h_rocket,c_rocket=c_rocket,b_rocket=b_rocket,gaunt=gaunt,h_thunder=h_thunder,cape_t=lambda:cape('navy2','gold'),hammer=hammer,h_titan=h_titan,c_titan=c_titan,h_shield=h_shield,shield_=shield_,h_portals=h_portals,cape_p=lambda:cape('mag','purp',.62,.25,1),h_hex=h_hex,cape_h=lambda:cape('crim','crim',.55,.22),h_nova=h_nova,c_nova=c_nova,h_speed=h_speed,h_shrink=h_shrink,disc=disc,h_claws=h_claws,claws_=claws_,h_ghost=h_ghost,cape_g=lambda:cape('gold','mint',.66,.25,1),h_hippo=h_hippo,c_hippo=c_hippo,cape_o=lambda:cape('purp','gold',.66,.27),heart_=heart_,web=web,cocoon=cocoon).items()]+[('ringp',ringp,.35),('bolt3',bolt3,.5),('star',star,.6)]
for n,f,w in dict(city=CITY,shatter=SHAT,gear=GEAR)[SET]: piece(n,f,w)
# ---------------------------------------------------------------- one sheet for the whole set
sc.render.engine='CYCLES'; sc.cycles.device='CPU'
tot=0
for i,o in enumerate(solos):
    o.hide_render=False; o.location=((i%8)*60,(i//8)*60,0); me=o.data; k=me.uv_layers.new(name='sheet'); me.uv_layers.active=k; t=sum(len(p.vertices)-2 for p in me.polygons); tot+=t; print(o.name,t,end=' | ')
print('\ntotal',tot,flush=True); bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in solos]; bpy.context.view_layer.objects.active=solos[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=0,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
for o in solos:
    u=o.data.uv_layers['sheet'].data; a=np.empty(len(u)*2,np.float32); u.foreach_get('uv',a); u.foreach_set('uv',a*W[o.name])
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=2.2/SZ,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('sheet',SZ,SZ,float_buffer=True)
for m in mats.values(): q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; u=m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map='sheet'; m.node_tree.links.new(u.outputs[0],q.inputs[0]); m.node_tree.nodes.active=q
def bake(kind,spp,**k):
    sc.cycles.samples=spp; bpy.ops.object.bake(type=kind,margin=3,use_clear=True,**k); a=np.empty(SZ*SZ*4,np.float32); im.pixels.foreach_get(a); return a.reshape(SZ,SZ,4)[::-1,:,:3].copy()
colr=bake('DIFFUSE',4,pass_filter={'COLOR'}); glow=bake('EMIT',4); w=bpy.data.worlds.new('w'); sc.world=w; w.light_settings.distance=1.1 if SET!='gear' else .09; ao=bake('AO',SPP); ao=cv2.bilateralFilter(ao.astype(np.float32),7,.25,2)
on=glow.max(2)>.02; a=colr*(.28+.72*ao**1.25); a[on]=np.clip(glow[on],0,1); s=np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055); s=np.clip(s,0,1)
cv2.imwrite(f'{OUT}/hero_{SET}.jpg',(s[...,::-1]*255+.5).astype(np.uint8),[1,92])
for o in solos:                                       # glow in the corners' colour: these parts light themselves
    me=o.data; c=me.color_attributes.new('glow','BYTE_COLOR','CORNER'); v=np.ones((len(me.loops),4),np.float32)
    for p in me.polygons: v[p.loop_start:p.loop_start+p.loop_total,0]=1 if me.materials[p.material_index].name.startswith(('g_','winl')) else 0
    v[:,1:3]=0; c.data.foreach_set('color',v.ravel()); me.color_attributes.active_color=c; o.location=(0,0,0)
    for l in[l for l in me.uv_layers if l.name!='sheet']: me.uv_layers.remove(l)
one=bpy.data.materials.new('hero_'+SET); one.use_nodes=True
for o in solos: o.data.materials.clear(); o.data.materials.append(one)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/hero_{SET}.glb',export_format='GLB',use_selection=True,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False); print('done')
