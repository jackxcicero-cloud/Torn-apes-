"""The lobby treehouse hall + cosmetics room. usage: python lobby.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(11)
setup(7.5,[(-13,13,-11,11),(13.3,20,-3.6,3.6),(13,13.3,-1.3,1.3)],2,[(0,.2,'wood',.05),(1.15,1.3,'wood',.06)])
for w in [(-13.3,-13,-11.3,11.3),(-13.3,13.3,-11.3,-11),(-13.3,13.3,11,11.3),(13,13.3,-11,-1.3),(13,13.3,1.3,11),(13,13.3,-1.3,1.3,2.8),(13.3,20.3,-3.9,-3.6),(13.3,20.3,3.6,3.9),(20,20.3,-3.6,3.6)]: wall(*w,m='stone')
floors('plank','plank'); box(13.3,20,-3.6,3.6,3.3,3.4,'wood',0); col(13.3,20,-3.6,3.6,3.3,3.4)
for y in range(-9,11,3): box(-13,13,y-.14,y+.14,7.1,7.5,'bark',.03)
for s in(-1,1): box(*sorted((13-.0,13-.12)),*sorted((s*1.3,s*1.55)),0,2.8,'wood',.02)
box(12.86,13.02,-1.6,1.6,2.8,3.1,'wood',.02)
from mathutils import noise
def tree(x,y,r0,seed):
    bm=bmesh.new(); seg=40; rings=[]; zs=[7.6*(i/26)**1.5 for i in range(27)]
    for z in zs:
        ring=[]
        for a in range(seg):
            t=a*math.tau/seg; f=math.exp(-z/.5); r=r0*(1+.95*f*(.55+.45*math.cos(5*t+seed))+.12*noise.noise(V((math.cos(t)*2,math.sin(t)*2,z*.7+seed)))+.05*math.cos(9*t+z))*(1-.02*z)
            ring.append(bm.verts.new((x+.12*math.sin(z*.8+seed)*z*.3+r*math.cos(t),y+.1*math.cos(z*.7+seed)*z*.2+r*math.sin(t),z)))
        rings.append(ring)
    uv=[]
    for A,B in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    finish(bm,'bark',None,0,True); k=r0*.92; col(x-k,x+k,y-k*.6,y+k*.6,0,7.5); col(x-k*.6,x+k*.6,y-k,y+k,0,7.5)
    for i in range(5):
        a=i*1.26+seed; z=4.0+(i%3)*.7; L=random.uniform(1.7,2.6); pts=[(x+math.cos(a+t*.35)*L*t,y+math.sin(a+t*.35)*L*t,z+1.3*t**.7) for t in(0,.2,.4,.6,.8,1)]
        tube(pts,lambda t:.17*r0/.6*(1-.75*t)+.02,'bark',10); e=pts[-1]
        for j in range(2): blob((e[0]+random.uniform(-.6,.6),e[1]+random.uniform(-.6,.6),min(6.7,e[2]+random.uniform(-.1,.5))),(random.uniform(.8,1.2),random.uniform(.8,1.2),random.uniform(.45,.65)),'leaf',.35,3,seed*7+i*3+j)
tree(-9,4.6,.62,1); tree(9.2,4.8,.66,2.3); tree(-9.4,-8.4,.55,3.7); tree(9.4,-7.6,.6,5.1)
def deck(x,y,z,w,d):                              # climbable platform on posts
    box(x-w/2,x+w/2,y-d/2,y+d/2,z,z+.08,'plank',.01); col(x-w/2,x+w/2,y-d/2,y+d/2,z-.1,z+.08)
    for s in(-1,1): box(x-w/2,x+w/2,*sorted((y+s*d/2,y+s*(d/2-.1))),z-.14,z,'wood',.01)
    for s in(-1,1):
        for t in(-1,1): q=(x+s*(w/2-.1),y+t*(d/2-.1)); lathe([(.09,0),(.075,z)],'bark',place(*q),12); col(q[0]-.08,q[0]+.08,q[1]-.08,q[1]+.08,0,z)
deck(9.4,-1.6-3,1.5,3.2,2.6); deck(11,-8.6,2.9,3,3.4); deck(-10.8,1.2,1.4,3,3); deck(-11,7.8,2.8,3.2,3.4)
crate(7.2,-4.2,.8,.1); crate(-8.7,1.3,.7,-.2); crate(9.9,-6.9,.75,.2,1.58); crate(-11,4.6,1.1,.1); crate(-11.2,3.3,.8,.3); crate(-11,4.6,.8,.35,1.1); crate(6.4,-9.6,1.1,.2); crate(5.3,-9.9,.8,-.15); barrel(-6.4,-10.3,'green'); barrel(-5.7,-10.4,'blue')
sofa(-4.6,-3.4,R*1.0+math.pi); sofa(4.6,-3.4,R*1.0-0*math.pi); rug(0,-3.4,6,4.4); table(5.2,-.6,0,.9,.9,.5)
# lanterns
def lantern(x,y,z,power):
    pipe((x,y,z+.3),(x,y,7.2),.012,'dark'); p=place(x,y,0,z); lathe([(.05,.33),(.2,.24),(.21,.21)],'dark',p,20); lathe([(.13,-.02),(.17,.1),(.13,.22)],'glowwarm',p,20); lathe([(.10,-.06),(.16,-.02)],'dark',p,20); point(x,y,z-.22,power,(1,.62,.32),.12)
for x,y in((-4.5,-5.5),(4.5,-5.5),(-5,2),(5,2),(0,-1.5),(-10.6,-4.6),(11,.3),(0,-9)): lantern(x,y,3.7,95)
# portals
PORT=[(-5.6,(.9,.05,.03)),(0,(1,.42,.06)),(5.6,(.35,.2,1))]
for i,(x,c) in enumerate(PORT):
    p=place(x,10.2); B=lambda *a:box(*a,'stone',.03,p)
    for s in(-1,1):
        for k in range(5): j=random.uniform(-.03,.03); B(*sorted((s*(1.2+j*.3),s*(1.72+j))),-.3+j,.35,k*.42,k*.42+.41)
        pcol(p,*sorted((s*1.2,s*1.72)),-.3,.35,0,3.6)
    for k in range(11):
        a0,a1=[math.pi*(k+q)/11 for q in(.03,.97)]; bm=bmesh.new(); j=random.uniform(-.03,.05); vs=[]
        for yy in(-.3-j*.5,.35):
            for a,r in((a0,1.2),(a1,1.2),(a1,1.72+j),(a0,1.72+j)): vs.append(bm.verts.new((r*math.cos(a),yy,2.1+r*math.sin(a))))
        for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): bm.faces.new([vs[q] for q in f])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'stone',p,.03)
    box(-1.9,1.9,-1.0,.5,0,.07,'stone',.02,p); col(x-1.72,x+1.72,10.3,11,0,4); anchor(f'portal{i}',p@M.Translation((0,.05,0))); point(x,9.6,1.7,60,c,.5)
# computer: desk, chunky monitor, big keyboard (front = -Y)
p=place(-12.15,-4.6,R); B=bx(p); B(-1.25,1.25,-.45,.6,.40,.46,b=.015); pcol(p,-1.25,1.25,-.1,.6,0,.9)
for s in(-1,1): B(*sorted((s*1.2,s*1.12)),-.4,.55,0,.4)
B(-.95,.95,.1,.7,.62,1.78,m='cream',b=.06); B(-.25,.25,.2,.5,.46,.64,m='cream',b=.03); B(-.84,.84,.055,.12,.74,.80,m='dark'); B(-.84,.84,.055,.12,1.60,1.66,m='dark')
for s in(-1,1): B(*sorted((s*.84,s*.78)),.055,.12,.74,1.66,m='dark')
B(-.785,.785,.09,.11,.795,1.605,m='dark',b=0); anchor('screen',p@M.Translation((0,.085,1.2)))
kb=p@M.Translation((0,-.24,.53))@M.Rotation(.42,4,'X'); K=bx(kb); K(-.99,.99,-.27,.27,-.07,0,m='cream',b=.02); anchor('keys',kb)
for row in range(4):
    for c in range(12):
        if c==11: continue
        w=.105; x0=-.93+c*w if c<10 else .30+.0
        if c==10: continue
        K(x0+.005,x0+w-.005,.225-row*.115-.1,.225-row*.115,0,.028,m='metal',b=.008)
    K(.20,.545,.225-row*.115-.1,.225-row*.115,0,.028,m='green' if row==3 else 'metal',b=.008); K(.585,.93,.225-row*.115-.1,.225-row*.115,0,.028,m='teal',b=.008)
point(-10.9,-4.6,1.5,10,(.5,1,.7),.3)
# cosmetics room
rug(16.6,0,3.6,2.6)
for i,x in enumerate((14.5,16.0,17.5,19.0)):
    for s in(-1,1):
        p=place(x,s*2.95); lathe([(.3,0),(.3,.06),(.22,.1),(.2,.45),(.27,.52),(.27,.56)],'stone',p,24); pcol(p,-.22,.22,-.22,.22,0,.56); anchor(f'stand{i*2+(s>0)}',place(x,s*2.95,0 if s>0 else math.pi)@M.Translation((0,0,.56)))
        l=bpy.data.lights.new('s','SPOT'); l.energy=45; l.spot_size=.75; l.color=(1,.88,.7); l.shadow_soft_size=.06; o=bpy.data.objects.new('s',l); o.location=(x,s*2.5,3.2); o.rotation_euler=(s*.18,0,0); sc.collection.objects.link(o); lathe([(.07,3.18),(.05,3.3)],'dark',place(x,s*2.5),14)
point(16.6,0,2.8,45,(1,.8,.55),.3); anchor('mirror',M.Translation((19.97,0,0)))
export('lobby')
