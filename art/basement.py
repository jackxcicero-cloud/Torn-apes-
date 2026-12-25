"""What the candy world really is. usage: python basement.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(13); HH=2.75
setup(HH,[(-4,4,-4,4),(4.3,6.1,-10,4),(-4,4,-10,-4.3),(-10,-4.3,-10,-3),(-10,-7.6,-2.7,1.6),(4,4.3,-.7,.7),(4,4.3,-9.2,-7.8),(-4.3,-4,-7.9,-6.5),(-9.5,-8.1,-3,-2.7)],5,[(0,.10,'dark',.02)])
D=2.1
for w in[(-4.3,-4,-4,4),(-4.3,6.4,4,4.3),(4,4.3,-4,-.7),(4,4.3,.7,4),(4,4.3,-.7,.7,D),(6.1,6.4,-10,4),(-10.3,6.4,-10.3,-10),(4,4.3,-10,-9.2),(4,4.3,-7.8,-4),(4,4.3,-9.2,-7.8,D),(-4.3,4,-4.3,-4),(-4.3,-4,-10,-7.9),(-4.3,-4,-6.5,-4),(-4.3,-4,-7.9,-6.5,D),(-10.3,-10,-10,1.9),(-10,-9.5,-3,-2.7),(-8.1,-4.3,-3,-2.7),(-9.5,-8.1,-3,-2.7,D),(-7.6,-7.3,-2.7,1.6),(-10,-7.3,1.6,1.9)]:
    wall(*w,m='grime' if (-4.4<(w[0]+w[1])/2<4.4 and -10.4<(w[2]+w[3])/2<-4.0) else ('brick' if w[0]<-4.3 or w[0]>5 else 'wall'))
floors('floor','ceil')
for x,y,r in((4.15,0,R),(4.15,-8.5,R),(-4.15,-7.2,R),(-8.8,-2.85,0)):
    p=place(x,y,r); [box(*sorted((s*.7,s*.8)),-.19,.19,0,D+.1,'metal',.01,p) for s in(-1,1)]; box(-.8,.8,-.19,.19,D,D+.12,'metal',.01,p)
def splat(x,y,s,z=.006,r=None):                          # dried stain on the floor
    bm=bmesh.new(); n=26; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.25*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.25*random.random()),z)) for a in range(n)]); finish(bm,'blood')
def drag(a,b,w): 
    bm=bmesh.new(); a,b=V((*a,.005)),V((*b,.005)); d=(b-a); nrm=V((-d.y,d.x,0)).normalized(); P=[]
    for i in range(15): c=a+d*i/14+nrm*.12*math.sin(i*.8); k=w*random.uniform(.6,1.1); P.append((bm.verts.new(c-nrm*k),bm.verts.new(c+nrm*k)))
    [bm.faces.new((p[0],q[0],q[1],p[1])) for p,q in zip(P,P[1:])]; finish(bm,'blood')
for q in((0,2.2,.7),(-2.2,-2,.4),(2.5,-1,.35),(5.2,-4,.4),(0,-7.4,.9),(2,-6,.5),(-2.4,-8.7,.5),(-7,-6,.45),(-8.8,-1.8,.3),(1.2,3.1,.4)): splat(*q)
drag((0,1.6),(3.9,.1),.22); drag((4.6,-.4),(5.3,-8),.2); drag((4.6,-8.5),(.4,-7.5),.24)
def bulb(x,y,pw,c=(1,.72,.38),h_=.55): pipe((x,y,HH-h_),(x,y,HH),.008,'dark'); p=place(x,y,0,HH-h_-.1); lathe([(.02,.12),(.03,.09),(.045,.04),(.04,0),(.01,-.03)],'glowwarm',p,14); point(x,y,HH-h_-.12,pw,c,.04)
bulb(0,1.6,34); bulb(5.2,1,8); bulb(5.2,-5.6,14); bulb(1.8,-6.4,16,(.75,1,.75)); bulb(-2.2,-8,10,(.75,1,.75)); bulb(-6.4,-8.3,9)
# butcher's table and his tools
table(0,2.5,0,2.4,1.1,.62,'wood'); splat(-.4,2.5,.42,.672); splat(.6,2.6,.28,.672); anchor('table',place(0,2.5,0,.67)); anchor('victim0',place(-3.2,2.6,.6)); anchor('victim1',place(-3.1,-2.9,2.2)); anchor('man',place(1.0,1.2,.2))
p=place(3.6,2.6,-R); B=bx(p); B(-1.2,1.2,-.02,.05,1.0,2.1,m='wood'); [B(-1.1+k*.36,-1.02+k*.36,-.06,-.02,1.9,1.94,m='metal',b=0) for k in range(7)]
for k in range(6): L=(.5,.35,.6,.42,.3,.55)[k]; B(-1.1+k*.4,-1.02+k*.4,-.06,-.045,1.9-L*.4,1.9,m='wood',b=.006); B(-1.14+k*.4-.02*(k%2),-.98+k*.4+.05*(k%3),-.056,-.046,1.9-L*1.5,1.9-L*.4,m='metal',b=.002)
shelfm=lambda x,y,r:(rack(x,y,r,1.8))
barrel(-3.5,.2,'blue'); barrel(3.4,-3.4,'green'); barrel(2.75,-3.6,'dark'); crate(-3.4,-1.2,.7,.2); carton(-3.4,-1.2,.7,.4,.3,.25,.4)
# candy boxes, the only colour down here
for i in range(9): carton(1.2+.42*(i%4)+random.uniform(-.05,.05),-3.55+.3*(i//4),0 if i<8 else .3,.36,.28,.22,random.uniform(-.3,.3)); 
# hanging hooks, chains and sacks in the cold room
for y in(-5.6,-8.8): box(-3.9,3.9,y-.03,y+.03,2.5,2.58,'metal',.005)
def hook(x,y,L):
    k=0
    while k<L: lathe([(.022,-.03),(.03,0),(.022,.03)],'metal',place(x,y,k*20,2.5-k)@M.Rotation(R*(int(k*16)%2),4,'Z')@M.Diagonal((1,.4,1,1)),8); k+=.062
    tube([(x,y,2.5-L),(x,y,2.4-L),(x+.05,y,2.31-L),(x+.12,y,2.32-L),(x+.14,y,2.40-L)],lambda t:.013*(1-.8*t)+.002,'metal',8)
for x,y,L in((-3,-5.6,.5),(-1.8,-5.6,.7),(-.4,-5.6,.4),(3,-5.6,.6),(-3,-8.8,.7),(-.6,-8.8,.5),(.8,-8.8,.8),(2.6,-8.8,.4)): hook(x,y,L)
for x,y,s in((-1.8,-5.6,1),(.8,-8.8,.9),(-3,-8.8,.85)):    # wrapped bundles
    z=1.15 if y>-7 else 1.05; blob((x,y,z),(.26*s,.22*s,.62*s),'card',.22,3,x); [tube([(x+.27*s*math.cos(a),y+.23*s*math.sin(a),z+q+.03*math.sin(a*2)) for a in[i*math.tau/14 for i in range(15)]],.014,'dark',6) for q in(-.25,.05,.3)]; splat(x,y,.4); col(x-.22,x+.22,y-.2,y+.2,.5,1.8)
table(2.2,-9.3,0,1.6,.8,.8,'metal'); crate(-3.4,-9.4,.8,.1)
# boiler room
p=place(-9.1,-9,0); lathe([(.55,.15),(.6,.2),(.6,1.7),(.45,2.0),(.2,2.1)],'red',p,30); lathe([(.15,2.0),(.15,HH)],'metal',p,18); box(-.25,.25,-.05,.05,.5,.9,'dark',.02,place(-8.55,-8.75,1.1)); box(-.17,.17,-.06,.04,.56,.78,'glowred',.01,place(-8.53,-8.74,1.1)); point(-8.1,-8.5,.7,34,(1,.16,.04),.1); col(-9.7,-8.5,-9.6,-8.4,0,2.1)
pipe((-9.9,-6,2.4),(-4.4,-6,2.4),.07); pipe((-9.9,-5.6,2.4),(-4.4,-5.6,2.4),.05,'red'); pipe((-9.1,-9,2.45),(-9.1,-3.1,2.45),.08); rack(-4.85,-4.3,R,2.0); rack(-7.2,-9.5,math.pi,2.4); barrel(-5.0,-9.3,'yellow'); barrel(-9.5,-6.9,'blue',True)
# steps up to the hatch
for i in range(6): z=(i+1)*.22; y=-1.6+i*.42; box(-9.95,-7.65,y,1.6,z-.22,z,'stone',.01)
for k in range(14): col(-10,-7.6,-1.8+k*.18,1.6,0,(k+1)*1.32/14)                    # gentle slope for feet
p=place(-8.8,1.0,0,HH); [box(*sorted((s*.70,s*.82)),-.62,.62,-.08,.02,'metal',.01,p) for s in(-1,1)]; [box(-.82,.82,*sorted((s*.62,s*.52)),-.08,.02,'metal',.01,p) for s in(-1,1)]; anchor('hatch',p); point(-8.8,.8,2.3,5,(.55,.7,1),.1)
def lid(): box(-.70,.70,-1.04,0,-.05,0,'wood',.01); [box(-.66,.66,-1.0+k*.45,-.9+k*.45,-.075,-.05,'metal',.006) for k in range(3)]; [lathe([(.02,0),(.02,.1)],'metal',M.Translation((s*.12,-.8,-.16)),10) for s in(-1,1)]; box(-.14,.14,-.82,-.78,-.18,-.15,'metal',.008)
solo('lid',lid)
for l in bpy.data.lights: l.energy*=5
export('basement')
