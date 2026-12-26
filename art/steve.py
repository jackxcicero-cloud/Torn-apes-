"""The house across the yard: The Thing Wearing Steve. usage: python steve.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(5); HH=2.8; D=2.15; setup(HH,[(-6,2,-5,2),(2.2,8,-5,-.2),(2.2,8,0,6),(-6,-1.2,2.2,8),(-1,2,2.2,8)],5,[(0,.16,'wood',.025),(.88,.95,'wood',.03)])
def W(a,b,c,d,z0=0,z1=HH,hi='paper'):
    if z0<.9: wall(a,b,c,d,z0,min(.9,z1),'oak')
    if z1>.9: wall(a,b,c,d,max(.9,z0),z1,hi)
def run(ax,at,lo,hi,ops,m='paper'):
    q=lambda a,b,z0=0,z1=HH:W(*((at-.1,at+.1,a,b) if ax=='y' else (a,b,at-.1,at+.1)),z0,z1,m); u=lo
    for a,b,z0,z1 in ops: q(u,a); u=b; z0 and q(a,b,0,z0); q(a,b,z1,HH)
    q(u,hi)
def casing(x,y,r,w):
    B=bx(place(x,y,r)); [B(*sorted((s*w/2,s*(w/2+.1))),-.13,.13,0,D+.08,m='wood') for s in(-1,1)]; B(-w/2-.14,w/2+.14,-.14,.14,D,D+.12,m='wood')
run('y',-6.1,-5.2,8.2,[(4.4,6.0,.95,2.1)]); run('y',8.1,-5.2,6.2,[(2.2,3.8,.95,2.1)]); run('x',-5.1,-6,8,[(-4.4,-2.6,.95,2.15),(4.2,5.6,1.05,2.0)]); run('x',8.1,-6,2.2,[]); run('x',6.1,2.2,8,[])
run('y',2.1,-5,8.2,[(-3.1,-1.7,0,D),(3,4.4,0,D)]); run('x',-.1,2.2,8,[(4.4,5.8,0,D)],'sage'); run('x',2.1,-6,2,[(-4.6,-3.2,0,D),(0,1.4,0,D)]); run('y',-1.1,2.2,8,[(5.4,6.8,0,D)])
for q in((2.1,-2.4,R),(2.1,3.7,R),(5.1,-.1,0),(-3.9,2.1,0),(.7,2.1,0),(-1.1,6.1,R)): casing(*q,1.4)
floors('plank','cream',{(2.2,-5):'check'})
def win(x,y,r,w,z0,z1,boards=True):
    p=place(x,y,r); B=bx(p); [B(*sorted((s*w/2,s*(w/2+.1))),-.13,.13,z0-.06,z1+.1,m='wood') for s in(-1,1)]; B(-w/2-.1,w/2+.1,-.14,.14,z1,z1+.1,m='wood'); B(-w/2-.1,w/2+.1,-.18,.14,z0-.07,z0,m='wood'); B(-w/2,w/2,.06,.075,z0,z1,m='dark',b=0); pcol(p,-w/2,w/2,-.1,.1,z0,z1)
    if boards: [box(-w/2-.14,w/2+.14,-.17,-.14,-.09,.09,'plank',.008,p@M.Translation((0,0,z0+.2+k*.32))@M.Rotation(random.uniform(-.13,.13),4,'Y')) for k in range(int((z1-z0)/.32)+1)]
win(-6.1,5.2,R,1.6,.95,2.1); win(8.1,3,-R,1.6,.95,2.1); win(4.9,-5.1,math.pi,1.4,1.05,2.0)
# the window he came through
p=place(-3.5,-5.1,math.pi); B=bx(p); [B(*sorted((s*.9,s*1.02)),-.13,.13,.9,2.25,m='white') for s in(-1,1)]; B(-1.02,1.02,-.14,.14,2.15,2.27,m='white'); B(-1.02,1.02,-.2,.14,.88,.95,m='white'); pcol(p,-.9,.9,-.1,.1,.9,2.2)
for a,z,s,t in((-.8,.95,.3,0),(-.5,.95,.22,0),(.2,.95,.18,0),(.75,.95,.38,0),(-.8,2.15,.3,1),(-.2,2.15,.2,1),(.6,2.15,.34,1)): bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in((a-.13,0,z),(a+.15,0,z),(a+.05,0,z+(-s if t else s)))]); finish(bm,'glass2',p)
def splat(x,y,s,z=.006):
    bm=bmesh.new(); n=24; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.2*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.2*random.random()),z)) for a in range(n)]); finish(bm,'blood')
splat(-3.5,-4.3,.55); splat(-3.2,-3.2,.25); splat(6.3,-3.4,.4); splat(.5,5.2,.3)
# living room: the fireplace is what matters
p=place(-6,-1.4,R); B=bx(p)
for s in(-1,1): B(*sorted((s*.75,s*1.25)),-.7,0,0,1.25,m='brick')
B(-1.25,1.25,-.7,0,1.25,1.55,m='brick'); B(-1.0,1.0,-.45,0,1.55,HH,m='brick'); B(-.75,.75,-.06,0,0,1.25,m='dark'); B(-1.4,1.4,-.82,0,1.55,1.66,m='wood',b=.02); B(-1.5,1.5,-1.15,-.7,0,.07,m='brick'); pcol(p,-1.25,-.75,-.7,0,0,1.55); pcol(p,.75,1.25,-.7,0,0,1.55); pcol(p,-1.4,1.4,-.75,0,1.25,1.7); pcol(p,-.75,.75,-.35,0,0,1.25)
[tube([p@V(a),p@V(b)],.07,'bark',10) for a,b in(((-.45,-.42,.09),(.45,-.35,.1)),((-.4,-.2,.09),(.42,-.22,.1)),((-.32,-.32,.22),(.3,-.26,.25)))]
[lathe([(.05,.16),(.08,.26),(.05,.26+h*.5),(.008,.26+h)],'glowfire',p@M.Translation((-.32+k*.16,-.3-.04*(k%2),0)),10) for k,h in enumerate((.25,.42,.55,.38,.3))]; point(-5.35,-1.4,.7,60,(1,.4,.1),.15); anchor('fire',p@M.Translation((0,-.36,.1)))
p=place(-6,.85,R); box(-.62,.62,-.05,0,.98,2.02,'wood',.012,p); anchor('board',p@M.Translation((0,-.055,1.5)))
ALIAS['sofa']='velvet'; sofa(-2.2,-1.4,-R,w=2.2); sofa(-1.6,1.25,0,w=1.3); ALIAS.pop('sofa'); rug(-4,-1.5,2.4,2.9); table(-3.6,-1.4,R,1.1,.55,.4); floorlamp(1.5,-4.5,1.6,20); floorlamp(-5.6,-4.5,1.6,16)
for x,y,z,r,w,h,m in((-1.2,1.98,1.75,0,.6,.75,'pic1'),(1.98,.6,1.7,-R,.7,.55,'pic2'),(-.2,1.98,1.6,0,.4,.5,'pic2'),(2.22,1.4,1.7,R,.6,.45,'pic1'),(-.98,3.4,1.7,R,.5,.62,'pic1'),(1.98,7.0,1.7,-R,.6,.5,'pic2')): picture(x,y,z,r,w,h,m)
# kitchen
p=place(5,-4.7,math.pi); B=bx(p); B(-2.6,2.6,-.33,.3,.08,.86,m='white'); B(-2.63,2.63,-.36,.3,.86,.91,m='slate'); pcol(p,-2.6,2.6,-.33,.3,0,.91); [B(-2.55+k*.65,-1.97+k*.65,-.35,-.325,.16,.8,m='sage',b=.012) for k in range(8)]; p=place(7.62,-3.0,-R); B=bx(p); B(-.42,.42,-.36,.36,0,1.8,m='cream',b=.04); B(.28,.32,-.41,-.36,.9,1.4,m='metal'); pcol(p,-.42,.42,-.36,.36,0,1.8); table(5.2,-2.2,0,1.3,.9,.72); chair(4.3,-2.2,R); chair(6.1,-2.2,-R)
# dining room
table(5.1,3.1,0,2.4,1.1,.74); [chair(x,y,r) for x,y,r in((4.4,2.15,math.pi),(5.8,2.15,math.pi),(4.4,4.05,0),(5.8,4.05,0),(3.5,3.1,R))]; [lathe([(.11,.80),(.13,.815)],'white',place(x,y),16) for x,y in((4.4,2.8),(5.8,2.8),(4.4,3.4),(5.8,3.4))]; blob((5.1,3.1,.88),(.24,.17,.1),'flesh',.3,3,2); splat(5.1,3.1,.3,.797)
def shelf(x,y,r):
    p=place(x,y,r); B=bx(p); B(-.7,.7,-.18,.18,0,2.0); pcol(p,-.7,.7,-.18,.18,0,2.0)
    for z in(.12,.58,1.04,1.5): B(-.65,.65,-.195,-.17,z,z+.4,m='dark',b=0); [random.random()<.8 and B(-.62+k*.085,-.555+k*.085,-.215,-.18,z,z+random.uniform(.22,.34),m=random.choice(['red2','teal','navy','moss','butter']),b=.003) for k in range(14)]
shelf(5,5.8,0); shelf(1.8,5.9,-R); shelf(-5.8,3.2,R)
# bedroom
p=place(-4.6,6.7,0); B=bx(p); B(-.8,.8,-1.0,1.05,.12,.32); B(-.78,.78,-.98,1.0,.3,.5,m='white',b=.07); B(-.81,.81,-1.0,.4,.36,.55,m='shag',b=.06); B(-.85,.85,1.02,1.12,0,1.05); [B(*sorted((s*.06,s*.7)),.5,.9,.5,.66,m='white',b=.07) for s in(-1,1)]; pcol(p,-.85,.85,-1,1.1,0,.55); splat(-4.6,6.3,.4,.557); table(-1.7,7.55,0,.7,.6,.6); floorlamp(-1.55,2.6,1.5,15); locker(-2.8,7.7,0); rug(-3.3,4.5,1.8,1.6)
for x,y,pw in((-1.6,-1.6,14),(5,-2.4,24),(5.1,3.1,24),(.5,5,16),(-3.4,5.2,10)): pipe((x,y,HH-.5),(x,y,HH),.008,'dark'); lathe([(.20,-.12),(.17,0),(.05,.1)],'cream',place(x,y,0,HH-.58),18); lathe([(.05,-.1),(.06,-.03),(.03,.02)],'glowwarm',place(x,y,0,HH-.58),12); point(x,y,HH-.8,pw,(1,.68,.36),.08)
for l in bpy.data.lights: l.energy*=2.6
export('steve')
