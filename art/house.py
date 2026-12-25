"""The house for Lock the Doors. usage: python house.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(8)
HH=2.9
setup(HH,[(-4,4,-3.5,3.5),(4.2,9,-3.5,3.5),(-4,2,3.7,8.2),(2.2,9,3.7,8.2),(4,4.2,-1.1,.3),(-2.2,-.9,3.5,3.7),(6,7.3,3.5,3.7),(2,2.2,5.3,6.6)],4,[(0,.16,'cream',.025),(.86,.94,'cream',.03)])
def W(x0,x1,y0,y1,z0=0,z1=HH):
    if z0<.9: wall(x0,x1,y0,y1,z0,min(.9,z1),'teal')
    if z1>.9: wall(x0,x1,y0,y1,max(.9,z0),z1,'paper')
# outer walls with openings, then inner walls with doorways
for w in [(-4.2,-.6,-3.7,-3.5),(.6,9.2,-3.7,-3.5),(-.6,.6,-3.7,-3.5,2.15), (-4.2,-4,-3.5,-.7),(-4.2,-4,.7,8.4),(-4.2,-4,-.7,.7,0,.9),(-4.2,-4,-.7,.7,2.1),
 (9,9.2,-3.5,-1),(9,9.2,.4,5.4),(9,9.2,6.6,8.4),(9,9.2,-1,.4,0,.9),(9,9.2,-1,.4,2.1),(9,9.2,5.4,6.6,2.15), (-4,-1.7,8.2,8.4),(-.3,9,8.2,8.4),(-1.7,-.3,8.2,8.4,0,.9),(-1.7,-.3,8.2,8.4,2.1),
 (4,4.2,-3.5,-1.1),(4,4.2,.3,3.5),(4,4.2,-1.1,.3,2.15),(-4,-2.2,3.5,3.7),(-.9,6,3.5,3.7),(7.3,9,3.5,3.7),(-2.2,-.9,3.5,3.7,2.15),(6,7.3,3.5,3.7,2.15),(2,2.2,3.7,5.3),(2,2.2,6.6,8.2),(2,2.2,5.3,6.6,2.15)]: W(*w)
floors('plank','cream',{(4.2,-3.5):'check'})
def casing(p,w,z0,z1):
    B=bx(p)
    for s in(-1,1): B(*sorted((s*w/2,s*(w/2+.1))),-.14,.14,z0-.05 if z0 else 0,z1+.1,m='cream')
    B(-w/2-.14,w/2+.14,-.15,.15,z1,z1+.12,m='cream')
    if z0: B(-w/2-.14,w/2+.14,-.2,.15,z0-.06,z0,m='cream')
for q in((4.1,-.4,R,1.4),(-1.55,3.6,0,1.3),(6.65,3.6,0,1.3),(2.1,5.95,R,1.3)): casing(place(*q[:3]),q[3],0,2.15)
ENT=[('door',0,-3.6,math.pi,1.2),('door',9.1,6,-R,1.2),('win',-4.1,0,R,1.4),('win',9.1,-.3,-R,1.4),('win',-1,8.3,0,1.4)]
for i,(k,x,y,r,w) in enumerate(ENT):
    p=place(x,y,r); k=='door' and box(-w/2,w/2,-.16,.16,-.02,.012,'wood',.004,p); casing(p,w,0 if k=='door' else .9,2.15 if k=='door' else 2.1); anchor(f'{k}{i}',p); pcol(p,-w/2,w/2,-.1,.1,0,2.2)
def door():
    box(-.595,.595,-.03,.03,.01,2.14,'wood',.008)
    for s in(-1,1):
        for z0,z1 in((.2,.85),(1.05,1.95)):
            for f in(-1,1): box(*sorted((s*.08,s*.48)),*sorted((f*.03,f*.045)),z0,z1,'wood',.012)
    lathe([(.0301,-.09),(.03,-.07),(.02,-.05),(.02,.05),(.03,.07),(.0301,.09)],'yellow',M.Translation((-.48,0,.98))@M.Rotation(R,4,'X'),16)
solo('door',door)
def sash():
    for a in((-.7,-.63,0,1.2),(.63,.7,0,1.2),(-.7,.7,0,.08),(-.7,.7,1.12,1.2),(-.7,.7,.57,.63),(-.025,.025,0,1.2)): box(a[0],a[1],-.025,.025,a[2],a[3],'cream',.006)
solo('sash',sash)
def bolt(): lathe([(.028,-.16),(.028,.16)],'metal',M.Rotation(R,4,'Y'),16); lathe([(.018,0),(.018,.09),(.034,.1),(.034,.14)],'red',M.Rotation(R,4,'X'),16)
solo('bolt',bolt)
def plate(): box(-.30,.30,-.012,0,-.07,.07,'dark',.006); [box(x-.03,x+.03,-.06,-.01,-.055,.055,'metal',.01) for x in(-.2,.2)]
solo('plate',plate)
def cdoor():                                      # slatted closet door you can peek through, hinge at x=0
    for a in((0,.07,0,1.9),(.48,.55,0,1.9),(.07,.48,0,.12),(.07,.48,1.78,1.9),(.07,.48,.88,.96)): box(a[0],a[1],-.02,.02,a[2],a[3],'cream',.005)
    for k in range(23):
        z=.16+k*.071
        if not .84<z<.99: box(.06,.49,-.014,.014,z,z+.030,'cream',.003)
solo('cdoor',cdoor)
def closet(x,y,r,i):                              # opening 1.1 wide, 0.95 deep, front = -Y
    p=place(x,y,r); B=bx(p)
    for s in(-1,1): B(*sorted((s*.56,s*.64)),-.5,.5,0,2.15,m='cream'); pcol(p,*sorted((s*.56,s*.64)),-.5,.5,0,2.15)
    B(-.64,.64,.44,.5,0,2.15,m='cream'); pcol(p,-.64,.64,.44,.5,0,2.15); B(-.68,.68,-.54,.5,1.94,2.2,m='cream'); pipe(p@V((-.56,.1,1.75)),p@V((.56,.1,1.75)),.015,'metal')
    for k in range(6): c=random.choice(['sofa','teal','blue','quilt']); u=-.42+k*.16; B(u-.03,u+.03,.0,.3,1.05,1.70,m=c,b=.02)
    anchor(f'closet{i}',p)
closet(1.4,4.35,-R,0); closet(8.35,4.4,-R,1); closet(-3.4,-2.95,R,2)
def tbl(x,y,r,w,d,i): table(x,y,r,w,d,.95); anchor(f'table{i}',place(x,y,r))
tbl(6.5,-1.0,0,2.0,1.3,0); tbl(4.2,7.2,0,1.8,1.2,1)
chair(5.9,-2.05,math.pi); chair(7.2,.05,0); chair(7.85,-1.1,-R)
# living room
sofa(1.3,2.75,0); rug(-.4,.6,3.6,2.4); floorlamp(-3.55,3.05); floorlamp(3.5,-3.05,1.5,16); picture(1.7,3.48,1.7,0,.9,.65,'pic1'); picture(-3.98,2.2,1.7,R,.6,.75,'pic2')
p=place(3.45,1.9,-R); B=bx(p); B(-.65,.65,-.3,.3,.08,.55,b=.02); [B(*sorted((s*.03,s*.6)),-.32,-.29,.14,.5,b=.01) for s in(-1,1)]; pcol(p,-.65,.65,-.3,.3,0,1.35)
B(-.55,.55,-.26,.28,.57,1.35,m='wood',b=.05); B(-.48,.30,-.285,-.25,.64,1.28,m='dark',b=.02); [lathe([(.045,0),(.04,.03)],'yellow',p@M.Translation((.42,-.26,z))@M.Rotation(R,4,'X'),14) for z in(1.18,1.04)]; anchor('tv',p@M.Translation((-.09,-.29,.96)))
p=place(2.2,-3.3,math.pi); B=bx(p); B(-.6,.6,-.2,.2,0,1.9); pcol(p,-.6,.6,-.2,.2,0,1.9)
for z in(.12,.55,.98,1.41):
    B(-.55,.55,-.215,-.19,z,z+.36,m='dark',b=0); u=-.52
    while u<.45: w=random.uniform(.04,.08); B(u,u+w,-.235,-.2,z,z+random.uniform(.22,.33),m=random.choice(['sofa','teal','blue','green','yellow','cream','red']),b=.004); u+=w+.004
# kitchen
p=place(6.6,-3.18,math.pi); B=bx(p); B(-2.3,1.1,-.3,.32,.08,.86,m='cream'); B(-2.33,1.13,-.33,.32,.86,.91,m='dark'); pcol(p,-2.3,1.1,-.33,.32,0,.91)
for k in range(5): B(-2.24+k*.67,-1.64+k*.67,-.32,-.295,.16,.8,m='teal',b=.012); B(-1.98+k*.67,-1.9+k*.67,-.345,-.315,.68,.70,m='yellow',b=.004)
for k in range(3): B(-2.2+k*.8,-1.45+k*.8,.0,.32,1.6,2.3,m='teal',b=.015)
p=place(4.62,2.95,R); B=bx(p); B(-.4,.4,-.36,.36,.05,1.85,m='cream',b=.05); B(-.38,.38,-.40,-.35,.09,.6,m='cream',b=.03); B(-.38,.38,-.40,-.35,.64,1.82,m='cream',b=.03); B(.26,.30,-.46,-.40,.8,1.3,m='metal'); pcol(p,-.4,.4,-.4,.36,0,1.85)
# bedroom
p=place(-3.0,6.2,R); B=bx(p); B(-.8,.8,-1.0,1.0,.15,.35,b=.02); B(-.78,.78,-.98,.96,.34,.58,m='cream',b=.07); B(-.81,.81,-1.0,.4,.40,.62,m='quilt',b=.06); B(-.85,.85,.96,1.04,0,1.15,b=.02); [B(*sorted((s*.06,s*.7)),.5,.9,.57,.73,m='cream',b=.07) for s in(-1,1)]; pcol(p,-.85,.85,-1,1.04,0,.62); rug(-.6,6,1.6,2.4)
floorlamp(-3.7,7.85,1.4,14); picture(-.2,3.72,1.7,math.pi,.7,.6,'pic1')
# back room
crate(8.4,7.7,.7,.1); carton(7.6,7.8,0,.5,.4,.4,.2); barrel(2.65,7.8,'green'); floorlamp(2.65,4.1,1.5,16)
def ceil(x,y,pw): p=place(x,y); lathe([(.2,HH-.12),(.24,HH-.05),(.12,HH)],'glowwarm',p,24); point(x,y,HH-.35,pw,(1,.6,.3),.2)
ceil(0,0,20); ceil(6.6,-.6,26); ceil(6,6,16); ceil(-1,6,12)
# outside: moonlit yard and trees
bm=bmesh.new(); n=14
for a in range(-n,n):
    for b in range(-n,n):
        x0,y0=2.5+a*1.6,2.4+b*1.6
        if -4.2<x0+.8<9.2 and -3.7<y0+.8<8.4: continue
        bm.faces.new([bm.verts.new((x0+i*1.6,y0+j*1.6,-.12)) for i,j in((0,0),(1,0),(1,1),(0,1))])
finish(bm,'grass'); 
for i,(x,y) in enumerate(((-9,2.4),(-10,-3.5),(14,-2),(14.5,2.2),(-2.6,14),(1.8,15),(-6,-10),(5,-10))):
    tube([(x,y,-.2),(x+.1,y,1.5),(x,y+.1,3.2),(x+.2,y,4.6)],lambda t:.24-.12*t,'bark',10); [blob((x+random.uniform(-.9,.9),y+random.uniform(-.9,.9),3.9+j*.5),(1.4,1.4,.9),'leaf',.35,2,i*5+j) for j in range(3)]
l=bpy.data.lights.new('moon','SUN'); l.energy=.5; l.color=(.45,.6,1); l.angle=.02; o=bpy.data.objects.new('moon',l); o.rotation_euler=(.9,.3,.6); sc.collection.objects.link(o)
box(-4.3,9.3,-3.8,8.5,HH+.02,HH+.1,'dark',0)
export('house')
