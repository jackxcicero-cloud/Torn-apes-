"""Your Turn To Be Dead: a cold room, a hall and the room where they get you ready. usage: python morgue.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(17); HH=3.0; D=2.3; setup(HH,[(-6,6,-5,5),(-1.3,1.3,5.3,11),(-6,6,11.3,19),(-.9,.9,19.3,22)],4,[(0,.14,'slate',.02)])
def W(a,b,c,d,z0=0,z1=HH):
    if z0<1.3: wall(a,b,c,d,z0,min(1.3,z1),'sage')
    if z1>1.3: wall(a,b,c,d,max(1.3,z0),z1,'white')
for q in((-6.3,-6,-5.3,5.3),(6,6.3,-5.3,5.3),(-6.3,6.3,-5.3,-5),(-6.3,-.75,5,5.3),(.75,6.3,5,5.3),(-1.6,-1.3,5.3,11),(1.3,1.6,5.3,11),(-6.3,-.75,11,11.3),(.75,6.3,11,11.3),(-6.3,-6,11,19.3),(6,6.3,11,19.3),(-6.3,-.75,19,19.3),(.75,6.3,19,19.3),(-1.2,-.9,19.3,22.3),(.9,1.2,19.3,22.3),(-1.2,1.2,22,22.3)): W(*q)
for y in(5,11,19): W(-.75,.75,y,y+.3,D); [box(*sorted((s*.75,s*.68)),y-.03,y+.33,0,D,'metal',.008) for s in(-1,1)]
floors('check','ceil')
def splat(x,y,s,z=.006):
    bm=bmesh.new(); n=24; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.2*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.2*random.random()),z)) for a in range(n)]); finish(bm,'blood')
# a wall of drawers
for i in range(6):
    for j in range(3): x=-3.3+i*1.12; p=place(x,-5,math.pi,.18+j*.86); B=bx(p); B(-.53,.53,-.05,0,0,.80,m='metal',b=.015); B(-.2,.2,-.1,-.05,.36,.41,m='dark',b=.008); B(-.14,.14,-.056,-.05,.56,.68,m='cream',b=0)
p=place(3.2,-4.1,math.pi,.18+.86); box(-.48,.48,-.1,.9,.05,.09,'metal',.01,p); col(2.7,3.7,-5,-3.2,.9,1.15)
def slab(x,y,r,i):                                       # steel table with a lip and a drain
    p=place(x,y,r); B=bx(p); B(-.42,.42,-1.0,1.0,.62,.68,m='metal',b=.01); [B(*sorted((s*.42,s*.46)),-1.0,1.0,.62,.73,m='metal',b=.008) for s in(-1,1)]; [B(-.46,.46,*sorted((s*1.0,s*1.04)),.62,.73,m='metal',b=.008) for s in(-1,1)]; B(-.12,.12,-.3,.3,.1,.62,m='metal',b=.02); B(-.35,.35,-.6,.6,0,.1,m='dark',b=.02); pcol(p,-.46,.46,-1.04,1.04,.55,.69); anchor(f'slab{i}',p@M.Translation((0,0,.69)))
n=0
for y in(-2.6,.1,2.8):
    for x in(-4.5,-1.7,1.7,4.5): slab(x,y,0,n); n+=1
for x,y in((-4.4,13.4),(-4.4,16.6),(4.4,13.4),(4.4,16.6)): slab(x,y,R,n); n+=1
# the middle of the last room: his table, his jars
table(0,15.2,0,1.5,2.0,.74,'metal'); splat(0,15.2,.45,.795); [lathe([(.07,0),(.08,.02),(.08,.2),(.06,.23),(.065,.25)],'glass2',place(-.5+.25*k,14.6+.1*(k%2),0,.79),14) for k in range(5)]
def cart(x,y,r): p=place(x,y,r); B=bx(p); [B(-.35,.35,-.22,.22,z,z+.03,m='metal',b=.006) for z in(.25,.72)]; [B(a-.015,a+.015,b-.015,b+.015,0,.85,m='metal',b=0) for a in(-.33,.33) for b in(-.2,.2)]; [B(-.25+k*.1,-.235+k*.1,-.12,.1,.75,.76,m='metal' if k%2 else 'dark',b=0) for k in range(6)]; pcol(p,-.35,.35,-.22,.22,0,.75)
cart(-3.1,-1.2,.3); cart(3.1,1.6,1.2); cart(-2.4,14.2,.2); cart(2.6,17.3,1.3)
for x,y,r in((5.68,-4,-R),(5.68,3.9,-R),(-5.68,4.2,R),(-5.68,11.9,R),(5.68,18.3,-R)): locker(x,y,r)
for x,y,r in((-1.05,7,R),(1.05,9.3,-R)): p=place(x,y,r); B=bx(p); B(-.5,.5,-.2,.2,.4,.46,m='wood'); [B(*sorted((s*.45,s*.38)),-.18,.18,0,.4,m='dark') for s in(-1,1)]; pcol(p,-.5,.5,-.2,.2,0,.46)
barrel(5.4,-1.2,'dark'); barrel(-5.5,15,'blue'); crate(5.4,11.9,.7,.1); splat(0,1.5,.6); splat(-.2,8,.35); splat(1.6,13,.5); splat(-3,-.6,.3)
def drag(a,b,w):
    bm=bmesh.new(); a,b=V((*a,.005)),V((*b,.005)); d=b-a; nr=V((-d.y,d.x,0)).normalized(); P=[]
    for i in range(18): c=a+d*i/17+nr*.12*math.sin(i*.8); k=w*random.uniform(.6,1.1); P.append((bm.verts.new(c-nr*k),bm.verts.new(c+nr*k)))
    [bm.faces.new((p[0],q[0],q[1],p[1])) for p,q in zip(P,P[1:])]; finish(bm,'blood')
drag((0,1.6),(.1,12.6),.17)
vent(-3.5,2.4,5,-1); vent(3.5,2.4,5,-1); pipe((-5.8,-5,2.75),(-5.8,5,2.75),.06); pipe((-1.15,5.3,2.8),(-1.15,11,2.8),.05); pipe((5.7,11.3,2.75),(5.7,19,2.75),.07,'red')
def dome(x,y,pw): p=place(x,y,0,HH); lathe([(.02,-.5),(.02,0)],'dark',p,8); lathe([(.34,-.55),(.30,-.45),(.06,-.38)],'metal',p,22); lathe([(.24,-.545),(.05,-.50)],'glow',p,16); point(x,y,HH-.68,pw,(.78,.92,1),.12)
for x,y,pw in((-3.1,-.6,44),(3.1,-.6,16),(0,2.9,26),(0,8.1,15),(-3,15,30),(0,15.2,30),(4.2,15,9)): dome(x,y,pw)
anchor('exit',place(0,20.8)); box(-.7,.7,18.955,18.99,2.36,2.66,'glowred',.01); point(0,18.5,2.5,16,(1,.06,.03),.1); point(0,21.4,1.6,60,(.8,.92,1),.3); anchor('start',place(0,-3.6))
for l in bpy.data.lights: l.energy*=2
export('morgue')
