"""Channel 2, Missing: an empty town at night, one street lamp at a time. usage: python street.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(9); HH=12; setup(HH,[(-12,12,-19,19)],0)
def ground(m,a,b,c,d,z=0):
    for i in range(max(1,round((b-a)/4))):
        for j in range(max(1,round((d-c)/4))):
            n,k=max(1,round((b-a)/4)),max(1,round((d-c)/4)); x0,x1=a+(b-a)*i/n,a+(b-a)*(i+1)/n; y0,y1=c+(d-c)*j/k,c+(d-c)*(j+1)/k; bm=bmesh.new(); bm.faces.new([bm.verts.new(q) for q in((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z))]); finish(bm,m)
ground('road',-3.2,3.2,-19,19); [ground('walk',*sorted((s*3.2,s*5.6)),-19,19,.012) for s in(-1,1)]; ground('walk',5.6,9,-9.6,-7.4,.012); ground('walk',5.6,9,6.4,8.6,.012); ground('road',9,12,-19,19); ground('lawn',-12,-5.6,-4,6)
[box(*sorted((s*3.12,s*3.26)),-19,19,0,.05,'stone',.01) for s in(-1,1)]; [box(-.07,.07,-18+k*3,-16.6+k*3,0,.006,'butter',0) for k in range(13)]
def window(p,w,h,lit=None):
    B=bx(p); B(-w/2,w/2,-.03,.0,0,h,m=lit or 'glass2',b=0); [B(*q,m='white',b=.008) for q in((-w/2-.06,-w/2,-.07,0,-.05,h+.05),(w/2,w/2+.06,-.07,0,-.05,h+.05),(-w/2-.06,w/2+.06,-.07,0,h,h+.08),(-w/2-.1,w/2+.1,-.12,0,-.08,0),(-.02,.02,-.05,0,0,h))]
def front(x,y0,y1,r,m,h,awn=None,shop=True):                 # one building front; r faces the street
    L=y1-y0; p=place(x,(y0+y1)/2,r); B=bx(p); B(-L/2,L/2,0,.3,0,h,m=m,b=0); B(-L/2,L/2,-.16,.3,h,h+.22,m='stone',b=.02); B(-L/2,L/2,-.05,0,0,.35,m='stone',b=.01); n=max(1,int(L/1.8))
    for z in[3.4+k*1.9 for k in range(int((h-3.2)/1.9))]:
        for i in range(n): window(p@M.Translation((-L/2+(i+.5)*L/n,0,z)),.85,1.15,'glowwarm' if random.random()<.05 else None)
    if shop:
        window(p@M.Translation((-L*.2,0,.9 if L>4 else 1.6)),L*.42,1.35); B(L*.22,L*.22+.95,-.05,.0,0,2.2,m=random.choice(['red2','teal','navy']),b=.01); B(L*.22+.1,L*.22+.85,-.06,-.04,1.1,2.0,m='glass2',b=0); B(-L/2+.1,L/2-.1,-.12,0,2.5,3.0,m='dark',b=.02)
    if awn:
        for k in range(8): q=p@M.Translation((0,0,2.48))@M.Rotation(.42,4,'X'); box(-L*.42+k*L*.105,-L*.42+(k+1)*L*.105,-1.0,0,-.01,.01,awn if k%2 else 'white',0,q)
R_=R
for x,y0,y1,r,m,h,a in((5.6,-19,-14.3,-R,'brick',6.9,'tentr'),(5.6,-14.3,-9.6,-R,'butter',5.2,None),(5.6,-7.4,-2.6,-R,'slate',7.4,'tentg'),(5.6,-2.6,2,-R,'brick',5.4,None),(5.6,2,6.4,-R,'sidy',6.4,'tentr'),(5.6,8.6,13.6,-R,'stone',7.2,None),(5.6,13.6,19,-R,'brick',5.6,'tentg'),(-5.6,-19,-13,R,'sidb',6.2,None),(-5.6,-13,-8.5,R,'brick',7.2,'tentg'),(-5.6,-8.5,-4,R,'butter',5.2,'tentr'),(-5.6,15.2,19,R,'slate',6.6,None),(-5.6,6,10.2,R,'brick',5.6,None)): front(x,y0,y1,r,m,h,a)
for y0,y1 in((-19,-9.6),(-7.4,6.4),(8.6,19)):
    col(5.6,9,y0,y1,0,HH); box(8.98,9.0,y0,y1,0,5,'brick',0)
    for y in(y0,y1):
        if abs(y)<18: box(5.6,9,*sorted((y,y-.02 if y==y1 else y+.02)),0,5.2,'brick',0)
box(12,12.2,-19,19,0,3.4,'brick',0); col(12,12.3,-19,19,0,HH)
for y0,y1 in((-19,-4),(6,10.2),(15.2,19)): col(-6.2,-5.6,y0,y1,0,HH)
box(-12,-5.6,-4.02,-4,0,5,'brick',0); box(-12,-5.6,6,6.02,0,5,'brick',0); col(-12,-5.6,-4.3,-4,0,HH); col(-12,-5.6,6,6.3,0,HH)
for y in[-4+i*.26 for i in range(39)]: box(-12.04,-12,y,y+.23,0,2.3+.1*random.random(),'wood',.006)
col(-12.3,-12,-4,6,0,HH)
for y,s in((-19,1),(19,-1)):                              # the town stops here
    box(-12,12,*sorted((y,y-s*.2)),0,5.5,'brick',0); col(-12,12,*sorted((y,y-s*.4)),0,HH)
    for x in(-2.1,0,2.1): p=place(x,y+s*.8,0 if s<0 else math.pi); B=bx(p); [B(-.95,.95,-.03,.03,z,z+.2,m='hazard') for z in(.45,.85)]; [B(q-.04,q+.04,-.25,.25,0,1.1,m='metal') for q in(-.8,.8)]
    col(-3.2,3.2,y+s*.5,y+s*1.1,0,1.1)
# the television shop: no glass left in the window
p=place(-5.6,12.7,R); B=bx(p); 
for q in((-2.5,-2.1,0,.3,0,5.4),(2.1,2.5,0,.3,0,5.4),(-2.5,2.5,0,.3,2.6,5.4)): B(*q,m='teal',b=.02)
B(-2.2,2.2,0,1.9,0,.12,m='oak',b=.01); B(-2.4,2.4,1.9,2.0,0,2.7,m='navy',b=0); [B(*sorted((s*2.4,s*2.5)),.2,2.0,0,2.7,m='navy',b=0) for s in(-1,1)]; B(-2.4,2.4,.2,2.0,2.62,2.7,m='dark',b=0); B(-2.3,2.3,-.14,0,2.75,3.3,m='dark',b=.02); anchor('sign',p@M.Translation((0,-.15,3.02)))
pcol(p,-2.6,2.6,1.1,2.4,0,HH); [pcol(p,*sorted((s*2.1,s*2.6)),0,1.4,0,HH) for s in(-1,1)]
def tv(q,w,h,n,m='honey'): b=bx(q); b(-w/2-.09,w/2+.09,0,.5,-.09,h+.09,m=m,b=.03); b(-w/2-.03,w/2+.03,-.02,.02,-.03,h+.03,m='dark',b=.01); anchor(n,q@M.Translation((0,-.025,h/2)))
tv(p@M.Translation((0,1.2,.22)),1.5,1.25,'exit'); 
for i,(x,z,w) in enumerate(((-1.55,.2,.8),(-1.55,1.05,.7),(1.55,.2,.75),(1.55,1.0,.8),(-1.3,1.78,.5),(1.2,1.8,.55),(0,1.75,.8))): tv(p@M.Translation((x,1.15+random.random()*.1,z)),w*.8,w*.62,f'stv{i}',random.choice(['red2','teal','white','wood']))
# lamps
LAMPS=[(-4.5,-15,0),(4.5,-9,math.pi),(-4.5,-3.2,0),(4.5,3,math.pi),(-4.5,8.4,0),(4.5,14.5,math.pi),(11.6,-8.5,math.pi),(11.6,7.5,math.pi),(-11.4,1,0)]
for i,(x,y,r) in enumerate(LAMPS):
    q=place(x,y,r); lathe([(.14,0),(.14,.08),(.07,.16),(.055,.5),(.045,4.1)],'dark',q,14); box(0,1.0,-.03,.03,4.05,4.12,'dark',.01,q); box(.72,1.2,-.12,.12,4.0,4.12,'dark',.03,q); box(.78,1.14,-.08,.08,3.985,4.0,'glowwarm',0,q); col(x-.12,x+.12,y-.12,y+.12,0,4)
    c=q@V((.96,0,3.9)); l=bpy.data.lights.new('s','SPOT'); l.energy=620; l.spot_size=1.25; l.spot_blend=.55; l.color=(1,.72,.40); l.shadow_soft_size=.08; o=bpy.data.objects.new('s',l); o.location=c; sc.collection.objects.link(o); anchor(f'lamp{i}',M.Translation((c.x,c.y,0)))
# things left outside
for x,y,m in((5.1,-12.6,'metal'),(-5.2,-9.4,'metal'),(9.5,-3,'green'),(9.5,-2.3,'metal'),(9.6,12,'metal'),(-5.2,17,'green')): barrel(x,y,m)
p=place(11.3,1.5,-R); B=bx(p); B(-1.1,1.1,-.6,.6,.12,1.2,m='green',b=.04); B(-1.14,1.14,-.64,.64,1.2,1.28,m='dark',b=.03); pcol(p,-1.1,1.1,-.6,.6,0,1.3); crate(9.7,3.5,.8,.2); crate(9.8,-14,.9,.4); crate(9.75,-13.9,.5,.9,.9)
for x,y,r in((-5.1,-7.6,R),(5.1,12.6,-R)): p=place(x,y,r); B=bx(p); [B(-.8,.8,-.2+k*.14,-.1+k*.14,.44,.48) for k in range(3)]; [B(-.8,.8,.22,.26,.6+k*.16,.72+k*.16) for k in range(2)]; [B(*sorted((s*.7,s*.62)),-.2,.26,0,.44,m='dark') for s in(-1,1)]; pcol(p,-.8,.8,-.22,.28,0,.5)
lathe([(.13,0),(.13,.05),(.09,.08),(.09,.5),(.12,.52),(.10,.62),(.03,.70)],'red2',place(3.6,-6),16); col(3.5,3.7,-6.1,-5.9,0,.7)
p=place(-9,3.4); [B2 for B2 in[bx(p)(*q,m='blue',b=.02) for q in((-1.5,-1.4,-.05,.05,0,2.4),(1.4,1.5,-.05,.05,0,2.4),(-1.5,1.5,-.05,.05,2.35,2.45))]]; [tube([(-9+x,3.4,2.35),(-9+x,3.4,.55)],.012,'metal',6) for x in(-.95,-.45,.45,.95)]; [box(-9+x-.27,-9+x+.27,3.28,3.52,.5,.55,'red2',.01) for x in(-.7,.7)]; pcol(p,-1.5,-1.4,-.05,.05,0,2.4); pcol(p,1.4,1.5,-.05,.05,0,2.4)
box(2.2,2.9,-13,-12.2,0,.006,'blood',0)
# where posters can hang: front of the paper faces the street
P=[(5.58,y,-R) for y in(-17.19,-12.49,-5.55,-.83,3.69,10.52,15.68)]+[(-5.58,y,R) for y in(-15.31,-10.23,-5.73,8.58)]+[(-11.98,-2,R),(-11.98,4.3,R),(11.98,-13,-R),(11.98,4.6,-R),(9.02,-4.8,R)]      # between each shop window and its door, and out the back
for i,(x,y,r) in enumerate(P): q=place(x,y,r,1.0); box(-.37,.37,-.004,.03,-.48,.48,'wood',.004,q); anchor(f'poster{i}',q@M.Translation((0,-.012,0)))
l=bpy.data.lights.new('m','SUN'); l.energy=.05; l.color=(.45,.58,1); l.angle=.2; o=bpy.data.objects.new('m',l); o.rotation_euler=(.5,.35,0); sc.collection.objects.link(o); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.016,.034,1)
export('street')
