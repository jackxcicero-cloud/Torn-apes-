"""What the candy world really is: one room, one straight hall, one way out. usage: python basement.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(13); HH=2.75
setup(HH,[(-4,4,-4,6),(-1.7,1.7,-13.2,-4.3),(-.75,.75,-4.3,-4),(1.7,3.6,-9.4,-7.2)],5,[(0,.10,'dark',.02)])
D=2.1
for w in[(-4.3,-4,-4,6),(4,4.3,-4,6),(-4.3,4.3,6,6.3),(-4.3,-.75,-4.3,-4),(.75,4.3,-4.3,-4),(-.75,.75,-4.3,-4,D),(-2,-1.7,-13.2,-4.3),(1.7,2,-13.2,-9.4),(1.7,2,-7.2,-4.3),(3.6,3.9,-9.4,-7.2),(2,3.9,-9.7,-9.4),(2,3.9,-7.2,-6.9),(-2,2,-13.5,-13.2)]: wall(*w,m='brick' if w[3]<-4.2 and w[2]>-13.6 else 'wall')
floors('floor','ceil')
p=place(0,-4.15); [box(*sorted((s*.75,s*.86)),-.19,.19,0,D+.1,'metal',.01,p) for s in(-1,1)]; box(-.86,.86,-.19,.19,D,D+.12,'metal',.01,p)
def splat(x,y,s,z=.006,r=None):                          # dried stain on the floor
    bm=bmesh.new(); n=26; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.25*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.25*random.random()),z)) for a in range(n)]); finish(bm,'blood')
def drag(a,b,w): 
    bm=bmesh.new(); a,b=V((*a,.005)),V((*b,.005)); d=(b-a); nrm=V((-d.y,d.x,0)).normalized(); P=[]
    for i in range(15): c=a+d*i/14+nrm*.12*math.sin(i*.8); k=w*random.uniform(.6,1.1); P.append((bm.verts.new(c-nrm*k),bm.verts.new(c+nrm*k)))
    [bm.faces.new((p[0],q[0],q[1],p[1])) for p,q in zip(P,P[1:])]; finish(bm,'blood')
for q in((0,4.0,.8),(-2.4,1,.4),(2.5,.4,.35),(.2,-3.1,.3),(.9,-6.4,.3)): splat(*q)
drag((0,3.4),(.1,-3.6),.2); drag((.1,-4.4),(.5,-9.3),.2)
def bulb(x,y,pw,c=(1,.72,.38),h_=.55): pipe((x,y,HH-h_),(x,y,HH),.008,'dark'); p=place(x,y,0,HH-h_-.1); lathe([(.02,.12),(.03,.09),(.045,.04),(.04,0),(.01,-.03)],'glowwarm',p,14); point(x,y,HH-h_-.12,pw,c,.04)
bulb(0,3.6,40); bulb(0,-1.6,20); bulb(0,-6,13,(1,.6,.3))
# butcher's table at the far end, his tools behind it
table(0,4.9,0,2.4,1.0,.62,'wood'); splat(-.4,4.9,.40,.672); splat(.6,5.0,.28,.672); anchor('table',place(0,4.9,0,.67)); anchor('victim0',place(-3.0,4.6,.6)); anchor('victim1',place(3.0,2.2,2.2))
p=place(0,5.97,0); B=bx(p); B(-1.2,1.2,-.05,.0,1.2,2.2,m='wood'); [B(-1.1+k*.36,-1.02+k*.36,-.09,-.05,2.0,2.04,m='metal',b=0) for k in range(7)]
for k in range(6): L=(.5,.35,.6,.42,.3,.55)[k]; B(-1.1+k*.4,-1.02+k*.4,-.09,-.075,2.0-L*.4,2.0,m='wood',b=.006); B(-1.14+k*.4-.02*(k%2),-.98+k*.4+.05*(k%3),-.086,-.076,2.0-L*1.5,2.0-L*.4,m='metal',b=.002)
barrel(-3.5,-.6,'blue'); barrel(3.5,-3.4,'green'); barrel(2.85,-3.5,'dark'); crate(-3.4,-2.9,.8,.2); carton(-3.4,-2.9,.8,.4,.3,.25,.4); rack(3.5,.2,R,2.2); rack(-3.5,1.7,-R,2.2); crate(3.4,5.3,.8,.1)
for i in range(8): carton(-2.3+.42*(i%3)-.4*(i//6),-3.6+.3*(i//3),0,.36,.28,.22,random.uniform(-.3,.3))
# hooks and wrapped bundles along one side of the hall
box(-1.18,-1.12,-9.6,-4.4,2.5,2.58,'metal',.005)
def hook(x,y,L):
    k=0
    while k<L: lathe([(.022,-.03),(.03,0),(.022,.03)],'metal',place(x,y,k*20,2.5-k)@M.Rotation(R*(int(k*16)%2),4,'Z')@M.Diagonal((1,.4,1,1)),8); k+=.062
    tube([(x,y,2.5-L),(x,y,2.4-L),(x+.05,y,2.31-L),(x+.12,y,2.32-L),(x+.14,y,2.40-L)],lambda t:.013*(1-.8*t)+.002,'metal',8)
for y,L in((-5.0,.5),(-6.2,.6),(-7.4,.7),(-8.2,.4),(-9.0,.6)): hook(-1.15,y,L)
for x,y,s in((-1.15,-6.2,.9),(-1.15,-9.0,.85)): z=1.1; blob((x,y,z),(.24*s,.22*s,.62*s),'card',.22,3,y); [tube([(x+.25*s*math.cos(a),y+.23*s*math.sin(a),z+q+.03*math.sin(a*2)) for a in[i*math.tau/14 for i in range(15)]],.014,'dark',6) for q in(-.25,.05,.3)]; splat(x+.05,y,.27); col(x-.2,x+.2,y-.2,y+.2,.5,1.8)
# spilled sweets show the way out: the only colour down here
for k in range(46): y=-2.4-k*.165; x=.35*math.sin(k*.45)+random.uniform(-.16,.16); lathe([(.012,0),(.034,.012),(.034,.028),(.012,.04)],random.choice(['gump','gumb','gumy','gumg']),place(x,y,random.random()*6,.004),12)
# boiler glowing in its corner
p=place(2.85,-8.3,0); lathe([(.55,.15),(.6,.2),(.6,1.7),(.45,2.0),(.2,2.1)],'red',p,30); lathe([(.15,2.0),(.15,HH)],'metal',p,18); q=place(2.24,-8.3,-R,1.1); box(-.25,.25,-.05,.05,-.2,.2,'dark',.02,q); box(-.17,.17,-.07,.04,-.11,.11,'glowred',.01,q); point(1.75,-8.3,.9,30,(1,.16,.04),.1); col(2.25,3.45,-8.9,-7.7,0,2.1)
pipe((1.55,-4.4,2.45),(1.55,-13.1,2.45),.07); pipe((1.4,-4.4,2.55),(1.4,-13.1,2.55),.04,'red')
# steps up to the hatch, moonlight coming through
for i in range(6): z=(i+1)*.22; y=-10.0-i*.42; box(-1.7,1.7,-13.2,y,z-.22,z,'stone',.01)
for k in range(14): col(-1.7,1.7,-13.2,-9.8-k*.18,0,(k+1)*1.32/14)                    # gentle slope for feet
p=place(0,-12.4,math.pi,HH); [box(*sorted((s*.70,s*.82)),-.62,.62,-.08,.02,'metal',.01,p) for s in(-1,1)]; [box(-.82,.82,*sorted((s*.62,s*.52)),-.08,.02,'metal',.01,p) for s in(-1,1)]; anchor('hatch',p); point(0,-11.9,2.35,16,(.5,.66,1),.1); point(0,-10.6,1.7,7,(.5,.66,1),.2)
def lid(): box(-.70,.70,-1.04,0,-.05,0,'wood',.01); [box(-.66,.66,-1.0+k*.45,-.9+k*.45,-.075,-.05,'metal',.006) for k in range(3)]; [lathe([(.02,0),(.02,.1)],'metal',M.Translation((s*.12,-.8,-.16)),10) for s in(-1,1)]; box(-.14,.14,-.82,-.78,-.18,-.15,'metal',.008)
solo('lid',lid)
def door(): box(0,1.44,-.04,.04,0,D,'metal',.01); [box(.05,1.39,-.065,.065,z,z+.14,'dark',.01) for z in(.25,1.0,1.8)]; [box(1.22,1.30,s*.10-.015,s*.10+.015,.95,1.2,'red',.01) for s in(-1,1)]; [box(1.22,1.30,*sorted((s*.04,s*.115)),z,z+.03,'red',.005) for s in(-1,1) for z in(.95,1.17)]
solo('slamdoor',door); anchor('door',place(-.72,-4.36,0))
for l in bpy.data.lights: l.energy*=5
export('basement')
