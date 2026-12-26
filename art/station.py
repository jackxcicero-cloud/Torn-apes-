"""Channel 4, Security Cameras: the back corridors of the television station. usage: python station.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(21); HH=2.95; I0,I1,O=.85,4.55,6.3; setup(HH,[(-O,O,-O,O)],1,[(0,.12,'dark',.02),(1.0,1.08,'hazard',.012)])
for a in((-O-.2,O+.2,O,O+.2),(-O-.2,O+.2,-O-.2,-O),(-O-.2,-O,-O,O),(O,O+.2,-O,O)): wall(*a,m='sage')
for sx,sy in((1,1),(-1,1),(1,-1)): wall(*sorted((sx*I0,sx*I1)),*sorted((sy*I0,sy*I1)),m='sage')
def T4(m,x0,x1,y0,y1): wall(x0,x1,y0,y1,m=m)                # the control room, two doorways
T4('slate',-I1,-3.3,-I0-.12,-I0); T4('slate',-1.9,-I0,-I0-.12,-I0); wall(-3.3,-1.9,-I0-.12,-I0,2.55,HH,m='slate'); T4('slate',-I1,-I0,-I1,-I1+.12); T4('slate',-I1,-I1+.12,-I1+.12,-3.4); T4('slate',-I1,-I1+.12,-2.0,-I0-.12); wall(-I1,-I1+.12,-3.4,-2.0,2.55,HH,m='slate'); T4('slate',-I0-.12,-I0,-I1+.12,-I0-.12)
floors('check','ceil')
def tv(q,w,h,n=None,m='metal'):
    b=bx(q); b(-w/2-.05,w/2+.05,0,.3,-.05,h+.05,m=m,b=.02); b(-w/2,w/2,-.012,.01,0,h,m='glass2',b=.005)
    if n: anchor(n,q@M.Translation((0,-.016,h/2)))
p=place(-I0-.13,-2.7,-R); B=bx(p); B(-1.3,1.3,-.75,-.1,.5,.58,m='slate',b=.02); [B(*sorted((s*1.2,s*1.1)),-.7,-.1,0,.5,m='dark') for s in(-1,1)]; pcol(p,-1.3,1.3,-.75,0,0,.58); [tv(p@M.Translation((-.9+i*.6,-.36,.62+j*.52)),.46,.38,f'mon{j*4+i}') for i in range(4) for j in range(3)]; [B(-1.0+i*.28,-.82+i*.28,-.68,-.5,.58,.61,m=['red2','dark','yellow'][i%3],b=.008) for i in range(8)]
p=place(-2.7,-I1+.13,math.pi); tv(p@M.Translation((0,-.32,.22)),1.3,1.1,'exit','red2'); pcol(p,-.7,.7,-.1,.1,0,1.4)
# three breakers in the far corners
for i,(x,y,r) in enumerate(((O,-5.4,-R),(O-.0,5.4,-R),(-O,5.4,R))): q=place(x,y,r,.75); B=bx(q); B(-.3,.3,-.10,0,0,.8,m='yellow',b=.02); B(-.05,.05,-.115,-.09,.15,.65,m='dark',b=.005); anchor(f'sw{i}',q@M.Translation((0,-.11,.4))); 
def lever(): lathe([(.028,-.03),(.028,.03)],'metal',M.Rotation(R,4,'Y'),14); box(-.014,.014,-.24,0,-.014,.014,'metal',.005); lathe([(.035,0),(.04,.05),(.03,.1)],'red2',M.Translation((0,-.22,0))@M.Rotation(R,4,'X'),14)
solo('lever',lever)
def carry():                                             # the little television you carry
    box(-.17,.17,0,.17,-.13,.13,'red2',.03); box(-.145,.075,-.006,.01,-.10,.10,'dark',.01); [lathe([(.018,0),(.016,.018)],'cream',M.Translation((.12,0,z))@M.Rotation(R,4,'X'),12) for z in(.06,.0)]; [box(.095,.15,-.004,.004,-.05-k*.016,-.044-k*.016,'dark',0) for k in range(4)]; tube([(-.12,.08,.13),(-.10,.08,.18),(.10,.08,.18),(.12,.08,.13)],.012,'dark',8); [tube([(0,.1,.13),(s*.12,.12,.34)],.004,'metal',5) for s in(-1,1)]
solo('carry',carry)
# wires, racks, lights
for x in(-5.4,0,5.4): pipe((x-.55,-O,2.8),(x-.55,O,2.8),.05,'dark'); pipe((x-.4,-O,2.82),(x-.4,O,2.82),.03,'red2')
for y in(-5.4,0,5.4): pipe((-O,y+.6,2.75),(O,y+.6,2.75),.04,'metal')
def rackp(x,y,r):
    p=place(x,y,r); B=bx(p); B(-.55,.55,-.18,0,.05,2.1,m='dark',b=.01)
    for k in range(9): B(-.5,.5,-.195,-.18,.15+k*.21,.32+k*.21,m=random.choice(['metal','metal','blue','dark']),b=.004); [B(-.44+j*.1,-.41+j*.1,-.2,-.19,.26+k*.21,.28+k*.21,m='glowred' if random.random()<.3 else 'metal',b=0) for j in range(4)]
    pcol(p,-.55,.55,-.2,0,0,2.1)
for x,y,r in((I0,2.0,-R),(-I0,3.4,R),(I0,-3.2,-R),(2.6,I1,math.pi),(-2.2,I0,0),(I1,2.8,R),(3.0,-I1,0),(-3.4,I1,math.pi)): rackp(x,y,r)
for i,(x,y,r) in enumerate(((-O,0,R),(O,0,-R),(0,O,0),(2.7,I0,0),(-2.7,O,0),(2.7,-O,math.pi))): [tv(place(x,y,r)@M.Translation((-.62+j*.62,-.3,1.45)),.5,.4,f'hall{i*3+j}') for j in range(3)]
for x,y,w in((0,0,26),(-5.4,-5.4,9),(5.4,5.4,9),(-5.4,2.6,12),(2.7,-5.4,12),(-2.7,5.4,9),(5.4,-1,10)): lamp(x,y,w)
lamp(-2.7,-2.7,18)
for x,y,nx,ny in((O,-4.5,-1,0),(O,4.5,-1,0),(-O,4.5,1,0)): alarm(x,y,2.2,nx,ny,9)
for x,y,r in((-5.95,-2.4,.3),(5.9,1.6,1),(-1.0+.4,-5.9,2)): box(-.2,.2,-.2,.2,0,.3,'card',.01,place(x,y,r))
export('station')
