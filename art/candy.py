"""The happy little candy world. usage: python candy.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(4); GUM=['gump','gumb','gumy','gumg']
setup(40,[(-22,22,-8,38)],0)
bm=bmesh.new(); g=[[bm.verts.new((-46+i*4,-26+j*4,0)) for j in range(24)] for i in range(24)]
[bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1])) for i in range(23) for j in range(23)]; finish(bm,'frost')
PATH=[(0,-3),(0,3),(-1.8,8),(.8,13.5),(1.5,18),(0,24)]
def on(t): k=min(int(t),len(PATH)-2); a,b=PATH[k],PATH[k+1]; f=t-k; f=f*f*(3-2*f)*.5+f*.5; return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
for i in range(20):                                       # cookie stepping stones
    x,y=on(i/19*(len(PATH)-1)); r=random.uniform(.56,.64); lathe([(r,0),(r,.03),(r-.05,.05)],'cookie',place(x+random.uniform(-.08,.08),y,random.random()*6),22)
def river(y0):
    bm=bmesh.new(); a=[]; 
    for i in range(41): x=-46+i*2.3; c=y0+1.2*math.sin(x*.22); a.append([bm.verts.new((x,c+s*1.5,.012)) for s in(-1,1)])
    [bm.faces.new((p[0],q[0],q[1],p[1])) for p,q in zip(a,a[1:])]; finish(bm,'choc')
river(10.7); p=place(-.35,10.6,-.1); box(-1.1,1.1,-2.1,2.1,.0,.09,'wafer',.02,p)
for s in(-1,1):
    for k in range(5): lathe([(.09,0),(.09,.5),(.05,.58)],random.choice(GUM),p@M.Translation((s*1.05,-1.9+k*.95,.05)),12)
def lolli(x,y,h_,r):
    pipe((x,y,0),(x,y,h_),.05,'white'); p=place(x,y,random.uniform(-.5,.5),h_+r*.8); o=lathe([(r-.03,-.09),(r,-.05),(r,.05),(r-.03,.09)],'lolly',p@M.Rotation(R,4,'X'),36); col(x-.1,x+.1,y-.1,y+.1,0,h_)
    for l in o.data.uv_layers['uv'].data: l.uv=(l.uv[0]/(2*r)+.5,l.uv[1]/(2*r)+.5)
for q in((-3.2,2.5,1.5,.6),(3,4.6,2.1,.8),(-5.2,6.8,2.5,1),(3.4,9,1.6,.65),(-3.1,14.8,2.2,.85),(5.2,15.6,2.7,1.1),(-6.4,19.5,2.8,1.1),(6.6,21,2,.8),(-9,12.6,2.4,.9),(9.5,7.4,2.6,1),(-9.5,3,2,.8),(8.4,1,1.8,.7),(-12.5,22,3,1.2),(12.4,18,3,1.2)): lolli(*q)
def cane(x,y,h_,r): tube([(x+.55*math.sin(max(0,t-.6)*7.8-1.57)*(t>.6)+.55*(t>.6),y,min(h_*t/.6,h_)+(.55*math.cos(max(0,t-.6)*7.8-1.57) if t>.6 else 0)) for t in[i/24 for i in range(25)]],.10,'cane',12); col(x-.13,x+.13,y-.13,y+.13,0,h_)
for i in range(6): t=.3+i*.92; x,y=on(min(t,4.95)); [cane(x+s*1.75,y,1.2,0) for s in(-1,1)]
def drop(x,y,r,m): lathe([(r,0),(r*1.02,r*.12),(r*.86,r*.62),(r*.60,r*1.05),(r*.30,r*1.3),(.02,r*1.38)],m,place(x,y),26); col(x-r*.7,x+r*.7,y-r*.7,y+r*.7,0,r*1.1)
for i in range(34):
    x,y=random.uniform(-15,15),random.uniform(-6,33)
    if min(math.dist((x,y),on(k/12)) for k in range(60))>2.4 and abs(y-10.7)>2.8: drop(x,y,random.uniform(.25,.7),GUM[i%4])
for i in range(26): a=i/26*math.tau; drop(28*math.cos(a)+random.uniform(-3,3),14+30*math.sin(a),random.uniform(4,8),GUM[i%4])     # hills all around
# gingerbread house
p=place(-8.6,25.5,.5); B=bx(p); B(-2.2,2.2,-1.8,1.8,0,2.3,m='cookie',b=.05); pcol(p,-2.2,2.2,-1.8,1.8,0,4)
bm=bmesh.new(); v=[bm.verts.new(q) for q in((-2.2,-1.8,2.3),(2.2,-1.8,2.3),(0,-1.8,4.2),(-2.2,1.8,2.3),(2.2,1.8,2.3),(0,1.8,4.2))]; bm.faces.new((v[0],v[1],v[2])); bm.faces.new((v[3],v[5],v[4])); finish(bm,'cookie',p)
for s in(-1,1): box(-1.65,1.65,-2.2,2.2,0,.2,'choc',.05,p@M.Translation((s*1.2,0,3.3))@M.Rotation(s*.71,4,'Y')); [lathe([(.16,0),(.14,.14),(.02,.2)],random.choice(GUM),p@M.Translation((s*(.35+.55*k),-1.8+j*.9,3.98-.47*k))@M.Rotation(s*.71,4,'Y'),12) for k in range(4) for j in range(5)]
B(-.5,.5,-1.9,-1.75,0,1.5,m='choc',b=.05); [B(u-.4,u+.4,-1.88,-1.78,.9,1.6,m='gumb',b=.05) for u in(-1.4,1.4)]; [lathe([(.13,-.05),(.13,.05)],'cane',p@M.Translation((-2.1+k*.6,-1.85,2.3))@M.Rotation(R,4,'X'),14) for k in range(8)]
# cotton candy clouds, rainbow
for i in range(9): x,y,z=random.uniform(-30,30),random.uniform(20,46),random.uniform(13,22); [blob((x+k*2.2-3,y+random.uniform(-1,1),z+random.uniform(-.5,.7)),(2.3,1.7,1.4),'gump' if i%2 else 'white',.15,2,i*4+k) for k in range(4)]
for k,m in enumerate(('red2','gumy','gumg','gumb','gump')): tube([(26*math.cos(a)*(1-.035*k),52,-3+24*math.sin(a)*(1-.04*k)) for a in[math.pi*i/32 for i in range(33)]],.55,m,8)
for a in((-17,17,-7,-6),(-17,17,34,35),(-17,-16,-7,35),(16,17,-7,35)): col(*a,0,9)
anchor('start',place(0,-2)); anchor('van',place(2.6,26.2,-R*.72)); anchor('man',place(.2,23.6))
for i,(x,y) in enumerate(((-7.2,5.2),(7.4,12.6),(-6.6,17))): anchor(f'candy{i}',place(x,y))
def candy():                                              # a wrapped candy with a happy face, eyes at the front (-Y)
    lathe([(.03,-.27),(.13,-.22),(.20,-.11),(.22,0),(.20,.11),(.13,.22),(.03,.27)],'gump',M.Rotation(R,4,'Y'),30)
    for s in(-1,1):
        bm=bmesh.new(); A=[]; n=22
        for r_,d_ in((.035,.25),(.10,.33),(.19,.43)): A.append([bm.verts.new((s*(d_+.02*math.cos(5*a*math.tau/n)),r_*(1+.16*math.cos(6*a*math.tau/n))*math.cos(a*math.tau/n),r_*(1+.16*math.cos(6*a*math.tau/n))*math.sin(a*math.tau/n))) for a in range(n)])
        for P_,Q_ in zip(A,A[1:]):
            for i in range(n): f_=(P_[i],P_[(i+1)%n],Q_[(i+1)%n],Q_[i]); bm.faces.new(f_[::int(s)])
        bm.faces.new(A[2][::int(s)]); finish(bm,'cane',None,0,True)
    for s in(-1,1): blob((s*.075,-.195,.05),(.036,.022,.046),'dark',0,2); blob((s*.066,-.214,.067),(.011,.008,.012),'white',0,1); blob((s*.125,-.172,-.01),(.03,.012,.018),'red2',0,2)
    tube([(.06*math.sin(a),-.212+.02*abs(math.sin(a)),-.012-.036*math.cos(a)) for a in[-1.2+.24*i for i in range(11)]],.008,'dark',6)
solo('sweet',candy)
w=bpy.data.worlds.new('s'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.95,.80,1,1); b.inputs[1].default_value=.75
l=bpy.data.lights.new('sun','SUN'); l.energy=2.3; l.color=(1,.92,.78); l.angle=.05; o=bpy.data.objects.new('sun',l); o.matrix_world=V((-.5,-.6,.75)).to_track_quat('Z','Y').to_matrix().to_4x4(); sc.collection.objects.link(o)
export('candy')
