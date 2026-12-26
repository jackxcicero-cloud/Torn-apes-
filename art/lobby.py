"""The lobby: a house on a neighborhood street, with a wardrobe room and a front yard. usage: python lobby.py TEXDIR OUTDIR SAMPLES"""
from kit import *
import kit
random.seed(11); WH=4.2; RIDGE=7.4; SL=(RIDGE-WH)/10; TH=math.atan(SL)
ALIAS.update(wood='honey',plank='oak',cream='white',metal='slate',green='moss',grass='lawn',green2='moss')
setup(WH,[(-10,10,-9,9),(10.3,17,-3.6,3.6),(10,10.3,-1.3,1.3)],2,[(0,.18,'white',.03),(.95,1.03,'white',.035)])
def W(x0,x1,y0,y1,z0=0,z1=WH,hi='butter'):                # white panelling below, paint above
    if z0<.95: wall(x0,x1,y0,y1,z0,min(.95,z1),'white')
    if z1>.95: wall(x0,x1,y0,y1,max(.95,z0),z1,hi)
def window(p,w,z0,z1):                                   # p: on the wall line, local y runs through the wall
    B=bx(p)
    for f in(-1,1):
        for s in(-1,1): B(*sorted((s*w/2,s*(w/2+.12))),*sorted((f*.14,f*.19)),z0-.1,z1+.12,m='white')
        B(-w/2-.18,w/2+.18,*sorted((f*.14,f*.21)),z1,z1+.14,m='white'); B(-w/2-.18,w/2+.18,*sorted((f*.14,f*.26)),z0-.08,z0,m='white')
    n=max(2,round(w/.8))
    for k in range(n+1): u=-w/2+k*w/n; B(u-.03,u+.03,-.04,.04,z0,z1,m='white')
    for z in(z0+.03,(z0+z1)/2,z1-.03): B(-w/2,w/2,-.035,.035,z-.03,z+.03,m='white')
    pcol(p,-w/2,w/2,-.15,.15,z0,z1)
def run(axis,at,lo,hi,ops,hi_m='butter'):                 # a wall with openings (from, to, sill, head)
    def w(a,b,z0,z1): W(*((at-.15,at+.15,a,b) if axis=='y' else (a,b,at-.15,at+.15)),z0,z1,hi_m)
    u=lo
    for a,b,z0,z1 in sorted(ops):
        w(u,a,0,WH); u=b
        if z0: w(a,b,0,z0); window(place(*((at,(a+b)/2,R) if axis=='y' else ((a+b)/2,at,0))),b-a,z0,z1)
        w(a,b,z1,WH)
    w(u,hi,0,WH)
run('y',-10.15,-9.3,9.3,[(-1.9,.5,1.0,2.9),(5.4,7.8,1.0,2.9)]); run('y',10.15,-9.3,9.3,[(-1.3,1.3,0,2.8),(4.6,7.4,1.0,2.9)])
run('x',9.15,-10,10,[],'sage'); run('x',-9.15,-10,10,[(-8,-4.6,.9,2.9),(-1.4,.2,0,2.4),(6.2,8.4,1.15,2.0)])
for w in[(10.3,17.3,-3.9,-3.6),(10.3,17.3,3.6,3.9),(17,17.3,-3.6,3.6)]: W(*w,hi='sage')
def quad(m,pts): bm=bmesh.new(); bm.faces.new([bm.verts.new(p) for p in pts]); return finish(bm,m)
rect=lambda m,a,b,c,d,z,up=1: quad(m,[(a,c,z),(b,c,z),(b,d,z),(a,d,z)][::up])
rect('oak',-10,10,-9,9,0); rect('oak',10.3,17,-3.6,3.6,0); rect('oak',10,10.3,-1.3,1.3,0); rect('white',10.3,17,-3.6,3.6,3.3,-1); col(10.3,17,-3.6,3.6,3.3,3.4); rect('oak',-1.4,.2,-9.3,-9,0)
# gable ends, pitched ceiling, beams
quad('sage',[(-10,9,WH),(10,9,WH),(0,9,RIDGE)]); quad('butter',[(10,-9,WH),(-10,-9,WH),(0,-9,RIDGE)]); quad('siding',[(-10.3,-9.33,WH),(10.3,-9.33,WH),(0,-9.33,RIDGE)]); col(-10,10,9,9.3,WH,7.5); col(-10,10,-9.3,-9,WH,7.5)
for s in(-1,1):
    p=M.Translation((s*5,0,(WH+RIDGE)/2))@M.Rotation(s*TH,4,'Y'); box(-5.26,5.26,-9,9,0,.06,'white',0,p); box(-5.9,5.32,-10.1,9.3,.08,.2,'shingle',.01,p); box(-5.9,5.9,-10.1,-10.0,-.06,.2,'white',.01,p) if s<0 else box(-5.9,5.9,-10.1,-10.0,-.06,.2,'white',.01,p)
    for y in(-6,-2,2,6): box(-5.2,5.2,y-.09,y+.09,-.2,0,'wood',.015,p)
    for i in range(10): z=RIDGE-SL*(i+.5); col(*sorted((s*i,s*(i+1))),-9,9,z,z+.4)
box(-.12,.12,-9,9,RIDGE-.32,RIDGE,'wood',.015)
for y in(-6,-2,2): box(-10,10,y-.1,y+.1,WH-.1,WH+.12,'wood',.015); col(-10,10,y-.1,y+.1,WH-.1,WH+.12)
for s in(-1,1): box(9.94,10.05,*sorted((s*1.3,s*1.44)),0,2.8,'white',.01)
box(9.92,10.05,-1.5,1.5,2.8,2.98,'white',.01)
# outside of the house
for a,b,z0,z1 in((-10.3,-8,0,WH),(-4.6,-1.4,0,WH),(.2,6.2,0,WH),(8.4,10.3,0,WH),(-8,-4.6,0,.9),(-8,-4.6,2.9,WH),(-1.4,.2,2.4,WH),(6.2,8.4,0,1.15),(6.2,8.4,2.0,WH)): box(a,b,-9.33,-9.3,z0,z1,'siding',0)
for s in(-1,1): box(10.3,17.33,*sorted((s*3.9,s*3.93)),0,3.6,'siding',0)
box(17.3,17.33,-3.93,3.93,0,3.6,'siding',0)
box(-10.3,10.3,9.3,9.33,0,WH,'siding',0); quad('siding',[(10.3,9.33,WH),(-10.3,9.33,WH),(0,9.33,RIDGE)])              # the back, and both ends
def skin(x0,x1,ops,lo=-9.33,hi=9.33):
    u=lo
    for a_,b_,z0,z1 in ops: box(x0,x1,u,a_,0,WH,'siding',0); box(x0,x1,a_,b_,0,z0,'siding',0); box(x0,x1,a_,b_,z1,WH,'siding',0); u=b_
    box(x0,x1,u,hi,0,WH,'siding',0)
skin(-10.33,-10.3,[(-1.9,.5,1.0,2.9),(5.4,7.8,1.0,2.9)]); skin(10.3,10.33,[],-9.33,-3.93); skin(10.3,10.33,[(4.6,7.4,1.0,2.9)],3.93,9.33); box(10.3,10.33,-3.93,3.93,3.75,WH,'siding',0); box(10.3,17.6,-4.2,4.2,3.6,3.75,'shingle',.02)
p=place(-.6,-9.15); B=bx(p)
for f in(-1,1):
    for s in(-1,1): B(*sorted((s*.8,s*.94)),*sorted((f*.14,f*.19)),0,2.4,m='white')
    B(-1,1,*sorted((f*.14,f*.21)),2.4,2.58,m='white')
p=place(-1.36,-9.0,R*.93); box(0,1.5,-.03,.03,.02,2.36,'red2',.01,p)
for a,b in((.2,1.0),(1.2,2.15)):
    for q in((.16,.68),(.82,1.34)): [box(*q,*sorted((f*.03,f*.045)),a,b,'red2',.012,p) for f in(-1,1)]
lathe([(.03,-.09),(.03,-.07),(.02,-.05),(.02,.05),(.03,.07),(.03,.09)],'yellow',p@M.Translation((1.4,0,1.05))@M.Rotation(R,4,'X'),16); pcol(p,0,1.5,-.05,.05,0,2.36)
# front yard, street and neighbors
def patch(m,x0,x1,y0,y1,z,step=4):
    bm=bmesh.new(); nx=max(1,round((x1-x0)/step)); ny=max(1,round((y1-y0)/step)); g=[[bm.verts.new((x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,z)) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    finish(bm,m)
patch('lawn',-34,34,-17,-9.3,-.004); n0=len(objs)
patch('lawn',-34,-10.3,-9.3,24,-.004); patch('lawn',10.3,34,-9.3,24,-.004); patch('lawn',-10.3,10.3,9.3,24,-.004); patch('walk',-34,34,-18.6,-17,0)
patch('road',-41,41,-25,-18.6,-.03); patch('road',-41,-34,-18.6,24,-.03); patch('road',34,41,-18.6,24,-.03); patch('road',-41,41,24,31,-.03)
patch('walk',-42.6,42.6,-26.6,-25,0); patch('walk',-42.6,42.6,31,32.6,0); patch('walk',-42.6,-41,-25,31,0); patch('walk',41,42.6,-25,31,0)
patch('lawn',-60,60,-48,-26.6,-.004,6); patch('lawn',-60,60,32.6,50,-.004,6); patch('lawn',-60,-42.6,-26.6,32.6,-.004,6); patch('lawn',42.6,60,-26.6,32.6,-.004,6)
for k in range(13): box(-35+k*5.6,-32.6+k*5.6,-21.9,-21.7,-.03,-.02,'butter',0); box(-35+k*5.6,-32.6+k*5.6,27.4,27.6,-.03,-.02,'butter',0)
for k in range(8): [box(u-.1,u+.1,-16+k*5,-13.6+k*5,-.03,-.02,'butter',0) for u in(-37.5,37.5)]
far(n0); box(-1.5,.3,-10.9,-9.33,0,.02,'walk',.004); patch('walk',-1.3,.1,-17,-10.9,.006)
def picket(x0,y0,x1,y1):
    L=math.hypot(x1-x0,y1-y0); p=place(x0,y0,math.atan2(y1-y0,x1-x0)); n=round(L/.24)
    for z in(.3,.75): box(0,L,.02,.06,z,z+.08,'white',0,p)
    for i in range(n): u=(i+.5)*L/n; box(u-.05,u+.05,-.02,.02,.06,1.0,'white',0,p); box(-.035,.035,-.02,.02,-.035,.035,'white',0,p@M.Translation((u,0,1.0))@M.Rotation(math.pi/4,4,'Y'))
    pcol(p,0,L,-.06,.06,0,6)
picket(-9.8,-9.4,-9.8,-15.6); picket(-9.8,-15.6,-1.5,-15.6); picket(.3,-15.6,9.8,-15.6); picket(9.8,-15.6,9.8,-9.4)
[box(.27,.31,-17.05+i*.2,-16.93+i*.2,.06,.85+.25*math.sin(math.pi*(i+.5)/7),'white',.004) for i in range(7)]; [box(.23,.27,-17.1,-15.66,z,z+.08,'white',.004) for z in(.25,.7)]; col(.2,.34,-17.1,-15.6,0,1.1)       # the gate stands open
p=place(1.0,-15.1); box(-.05,.05,-.05,.05,0,.95,'wood',.01,p); box(-.12,.12,-.25,.25,.95,1.2,'blue2',.05,p); box(.12,.135,.05,.09,1.1,1.36,'red2',0,p); pcol(p,-.12,.12,-.25,.25,0,1.2)
def home(x,y,r,side,roof='shingle',door='red2',s=1,hollow=False,peep=False):
    p=place(x,y,r); B=bx(p); shell=[(-5,5,-4,4,0,3.4)] if not hollow else [(-5,-4.9,-4,4,0,3.4),(4.9,5,-4,4,0,3.4),(-5,5,3.9,4,0,3.4),(-5,-.5,-4,-3.9,0,3.4),(.5,5,-4,-3.9,0,3.4),(-.5,.5,-4,-3.9,2.2,3.4)]      # hollow: you can go inside (den.py)
    if peep:                                             # one real window: somebody lives here
        shell=[(-5,-4.9,-4,4,0,3.4),(4.9,5,-4,4,0,3.4),(-5,5,3.9,4,0,3.4),(-5,-4.02,-4,-3.9,0,3.4),(-2.38,5,-4,-3.9,0,3.4),(-4.02,-2.38,-4,-3.9,0,1.05),(-4.02,-2.38,-4,-3.9,2.35,3.4)]; B(-4.9,-1.4,-2.3,-2.2,0,3.3,m='navy',b=0); B(-1.5,-1.4,-3.9,-2.2,0,3.3,m='navy',b=0); B(-4.9,-4.8,-3.9,-2.2,0,3.3,m='navy',b=0); B(-4.9,-1.4,-3.9,-2.2,3.2,3.3,m='dark',b=0); B(-4.9,-1.4,-3.9,-2.2,.2,.3,m='dark',b=0); anchor('peep',p@M.Translation((-3.2,-4,1.7)))
    for w in shell: B(*w,m=side,b=0); pcol(p,*w[:4],w[4],6 if w[5]==3.4 else w[5])
    bm=bmesh.new(); v=[bm.verts.new(q) for q in((-5,-4,3.4),(-5,4,3.4),(-5,0,6),(5,-4,3.4),(5,4,3.4),(5,0,6))]; bm.faces.new((v[0],v[2],v[1])); bm.faces.new((v[3],v[4],v[5])); finish(bm,side,p)
    for t in(-1,1): box(-5.4,5.4,-2.6,2.55,0,.14,roof,0,p@M.Translation((0,t*2.05,4.72))@M.Rotation(-t*.576,4,'X'))
    B(1.9,2.6,.6,1.3,4.5,6.9,m='brick',b=0); ph=.02 if hollow else .2
    if hollow: [B(*sorted((t*.5,t*.6)),-4.08,-3.88,0,2.3,m='white',b=0) for t in(-1,1)]; B(-.6,.6,-4.08,-3.88,2.2,2.3,m='white',b=0)
    else: B(-.6,.6,-4.08,-4,0,2.3,m='white',b=0); B(-.48,.48,-4.12,-4.06,.05,2.2,m=door,b=0)
    B(-1.1,1.1,-5.3,-4,0,ph,m='walk',b=0); pcol(p,-1.1,1.1,-5.3,-4,0,ph); B(-1.4,1.4,-5.4,-4,2.7,2.85,m=roof,b=0)
    for t in(-1,1): B(*sorted((t*1.2,t*1.05)),-5.3,-5.15,ph,2.7,m='white',b=0)
    for u in(-3.2,3.2):
        if peep and u<0: [B(*q,-4.07,-3.9,*z,m='white',b=0) for q,z in(((-4.15,-4.02),(.95,2.45)),((-2.38,-2.25),(.95,2.45)),((-4.15,-2.25),(.92,1.05)),((-4.15,-2.25),(2.35,2.48)))]; continue
        B(u-.95,u+.95,-4.07,-4,.95,2.45,m='white',b=0); B(u-.82,u+.82,-4.09,-4.05,1.05,2.35,m='slate',b=0); B(u-.03,u+.03,-4.11,-4.05,1.05,2.35,m='white',b=0); B(u-.82,u+.82,-4.11,-4.05,1.67,1.73,m='white',b=0)
    for k in range(4): q=p@V(((-4.2,-2.2,2.2,4.2)[k],-4.7,.35)); blob(q,(.75,.6,.6),'leaf',.2,1,k+x)
def oaktree(x,y,s,sd):
    col(x-.25*s,x+.25*s,y-.25*s,y+.25*s,0,3*s)
    tube([(x,y,-.1),(x+.1,y,1.4*s),(x,y+.1,2.8*s)],lambda t:(.26-.1*t)*s,'bark',10)
    for j in range(4): blob((x+math.cos(j*1.9+sd)*.9*s,y+math.sin(j*1.9+sd)*.9*s,(3.1+.45*j)*s),(1.35*s,1.35*s,1.0*s),'leaf',.3,2,sd+j)
n0=len(objs); home(-15,-33,math.pi,'sidb'); home(0,-33.5,math.pi,'sidy',hollow=True); home(15.5,-33,math.pi,'sidr',door='white'); home(-31,-33.5,math.pi,'siding',door='moss'); home(33,-33.5,math.pi,'sidy',door='red2'); home(-24,2,R,'sidy',peep=True); home(26,8,-R,'sidb',door='red2')
home(-49,-12,R,'sidr',door='white'); home(-49,8,R,'sidb'); home(49,-10,-R,'siding',door='blue2'); home(49,12,-R,'sidr',door='white'); home(-18,39,0,'siding'); home(2,39,0,'sidb',door='white'); home(22,39,0,'sidy',door='blue2')
# the cellar hatch you climb out of
p=place(24.2,-31.5,math.pi); B=bx(p)
for t in(-1,1): B(*sorted((t*.75,t*.95)),-.9,.9,0,.42,m='brick',b=.02); pcol(p,*sorted((t*.75,t*.95)),-.9,.9,0,.42); box(*sorted((0,t*.76)),-.88,.88,0,.06,'green2',.01,p@M.Translation((t*.95,0,.42))@M.Rotation(t*.9,4,'Y')); [B(*sorted((t*(1.05+q*.1),t*(1.09+q*.1))),-.3,.3,.5-q*.02,.52,m='slate',b=0) for q in range(1)]
B(-.95,.95,.8,1.0,0,.55,m='brick',b=.02); B(-.75,.75,-.85,.8,.0,.012,m='dark',b=0); anchor('hatch',p)
for i,q in enumerate(((-7.6,-28.5,1.1),(7.6,-28.8,1.2),(28.5,-28.4,1),(-22,-28.4,1.2),(-15.5,-13.5,1),(15,-13.2,1.1),(-16,7,1),(17.5,13,1.1),(-23,-32,1.3),(40,-31,1.2),(-46,4,1.2),(46,1,1.2),(-47,22,1.3),(47,24,1.2),(-8,37,1.2),(12,37,1.2),(31,16,1.1),(-30,17,1.1))): oaktree(*q,i*3+1)
far(n0); oaktree(6.8,-12.9,.95,40)
patch('mud',-60,-42.6,-3.2,-.8,.004,3); [box(-52.4,-52.2,y,y+.2,0,1.5,'wood',.02) for y in(-4.6,.4)]; box(-52.36,-52.24,-4.6,-4.0,.9,1.35,'plank',.01)          # a trail that nobody put a sign on
for i in range(7): x=(-9,-8.1,-7.2,-5.4,-4.5,-3.6,-2.7)[i]; blob((x,-9.85,.35),(.5,.38,.45),'leaf',.2,2,i); [blob((x+random.uniform(-.35,.35),-10.1+random.uniform(-.1,.1),.45+random.uniform(-.1,.25)),(.06,.06,.06),random.choice(['red2','yellow2','white']),.1,1,j) for j in range(5)]
col(-9.5,-2.3,-10.2,-9.33,0,.7)
# living room: fireplace, couches, shelves
p=place(-9.6,3,R); B=bx(p)
for s in(-1,1): B(*sorted((s*.55,s*1.05)),-.4,.45,0,1.0,m='brick')
B(-1.05,1.05,-.4,.45,1.0,1.3,m='brick'); B(-.8,.8,-.3,.45,1.45,4.4,m='brick'); B(-.55,.55,.3,.45,0,1.0,m='dark'); B(-1.25,1.25,-.52,.45,1.3,1.45,b=.02); B(-1.15,1.15,-.95,-.4,0,.10,m='brick'); pcol(p,-1.25,1.25,-.5,.45,0,1.45); pcol(p,-.8,.8,-.3,.45,1.45,4.4); pcol(p,-1.15,1.15,-.95,-.4,0,.1)
for k,(a,b) in enumerate((((-.38,-.1,.08),(.38,-.05,.10)),((-.36,.12,.08),(.36,.1,.1)),((-.3,-.08,.2),(.28,.12,.24)))): tube([p@V(a),p@V(b)],.065,'bark',10)
for k in range(5): u=-.24+k*.12; h=(.28,.42,.52,.38,.26)[k]; lathe([(.05,.18),(.075,.26),(.05,.26+h*.5),(.008,.26+h)],'glowfire',p@M.Translation((u,.02,0)),10)
point(-9.35,3,.6,28,(1,.42,.12),.15); picture(-9.27,3,2.35,R,1.2,.9,'pic1')
for u in(-.95,.95): lathe([(.05,1.45),(.05,1.6),(.012,1.62),(.012,1.66)],'white',p@M.Translation((u,-.2,0)),12)
ALIAS['sofa']='navy'; sofa(-5.9,3,-R,w=2.4); sofa(-7.9,5.3,0,w=1.3); ALIAS.pop('sofa'); rug(-7.5,3,2.6,3.0); table(-7.4,3,R,1.1,.6,.42)
def shelf(x,y,r):
    p=place(x,y,r); B=bx(p); B(-.8,.8,-.2,.2,0,2.1); pcol(p,-.8,.8,-.2,.2,0,2.1)
    for z in(.12,.6,1.08,1.56):
        B(-.75,.75,-.215,-.19,z,z+.42,m='slate',b=0); u=-.72
        while u<.62: w=random.uniform(.04,.09); random.random()<.88 and B(u,u+w,-.235,-.2,z,z+random.uniform(.24,.36),m=random.choice(['red2','teal','blue2','moss','yellow2','white','navy']),b=.004); u+=w+.004
shelf(9.78,2.6,-R); shelf(-8.9,8.75,0)
def plant(x,y,s=1):
    p=place(x,y); lathe([(.16*s,0),(.22*s,.3*s),(.2*s,.32*s),(.17*s,.28*s)],'white',p,20); col(x-.2,x+.2,y-.2,y+.2,0,.5*s)
    for k in range(11): a=k*2.4; L=random.uniform(.35,.6)*s; tube([(x,y,.25*s),(x+math.cos(a)*L*.4,y+math.sin(a)*L*.4,(.8+.03*k)*s),(x+math.cos(a)*L,y+math.sin(a)*L,(.75+.04*k)*s)],lambda t:.012+.05*s*math.sin(math.pi*min(1,t*1.02))**2*(t>.2),'leaf',6)
plant(9.4,7.0,1.2); plant(-9.4,.9,1.2); plant(-3.6,-8.5,1.3); 
rug(0,-3.2,5,4); picture(-9.98,-3.0,2.0,R,.7,.55,'pic2'); picture(9.98,-2.3,1.9,-R,.8,.6,'pic1'); floorlamp(-5.4,5.6,1.6,20); floorlamp(9.4,-1.9,1.6,20)
# kitchen under the loft, loft bedroom, stairs
LX=4.6; LY=-5.4; box(LX,10,-9,LY,2.3,2.45,'oak',.01); col(LX,10,-9,LY,2.25,2.45); box(LX-.05,10,LY-.02,LY+.05,2.18,2.48,'white',.01); box(LX-.05,LX+.02,-9,LY,2.18,2.48,'white',.01); rect('white',LX,10,-9,LY,2.295,-1)
for x in(LX+.1,): box(x-.09,x+.09,LY-.18,LY,0,2.3,'white',.02); col(x-.09,x+.09,LY-.18,LY,0,2.3)
for i in range(9): z=(i+1)*2.45/9; x=LX-3.2+i*.355; box(x,x+.40,-8.95,-7.75,z-.06,z,'wood',.01); box(x,x+.03,-8.95,-7.75,z-.27,z-.05,'white',.004); box(x,LX,-7.80,-7.75,z-.27,z-.06,'white',0)
for k in range(26): col(LX-3.35+k*.123,LX,-9,-7.75,max(0,(k-3)*2.45/26),(k+1)*2.45/26)      # gentle slope for feet
def rail(a,b,axis,at,z):
    n=round((b-a)/.16); q=lambda u,w,v0,v1,m: box(*((u-w,u+w,at-w,at+w) if axis=='x' else (at-w,at+w,u-w,u+w)),v0,v1,m,.004)
    for i in range(n+1): q(a+(b-a)*i/n,.018,z,z+.75,'white')
    box(*((a,b,at-.04,at+.04) if axis=='x' else (at-.04,at+.04,a,b)),z+.75,z+.82,'wood',.015); col(*((a,b,at-.05,at+.05) if axis=='x' else (at-.05,at+.05,a,b)),z,z+.82)
rail(LX,9.95,'x',LY-.05,2.45); rail(-7.7,LY-.05,'y',LX+.05,2.45)
p=place(8.8,-7.8,-R,2.45); B=bx(p); B(-.8,.8,-1.0,1.0,.1,.3); B(-.78,.78,-.98,.96,.28,.5,m='white',b=.07); B(-.81,.81,-1.0,.4,.34,.54,m='quilt',b=.06); B(-.85,.85,.96,1.04,0,1.0); [B(*sorted((s*.06,s*.7)),.5,.9,.49,.65,m='white',b=.07) for s in(-1,1)]; pcol(p,-.85,.85,-1,1.04,0,.54)
point(7,-7,3.9,40,(1,.75,.48),.2)
p=place(7.2,-8.68,math.pi); B=bx(p); B(-2.7,2.5,-.3,.3,.08,.86,m='white'); B(-2.73,2.53,-.33,.3,.86,.91,m='slate'); pcol(p,-2.7,2.5,-.33,.32,0,.91)
for k in range(8): B(-2.65+k*.65,-2.07+k*.65,-.32,-.295,.16,.8,m='teal',b=.012); B(-2.4+k*.65,-2.32+k*.65,-.345,-.315,.68,.70,m='yellow2',b=.004)
p=place(5.2,-8.62,math.pi); 
table(7.3,-4.0,0,1.7,1.0,.75); chair(6.6,-4.75,math.pi); chair(8.0,-4.75,math.pi); chair(6.6,-3.25,0); chair(8.0,-3.25,0); lathe([(.10,.8),(.16,.86),(.17,.9),(.14,.87)],'teal',place(7.3,-4.0),20); [blob((7.3+a,-4+b,.92),(.05,.05,.05),m,.1,1,3) for a,b,m in((0,.05,'red2'),(.06,-.04,'yellow2'),(-.06,-.03,'red2'))]
point(7.3,-7,2.0,22,(1,.8,.55),.2)
# hanging lamps
def pendant(x,y,z,power): pipe((x,y,z+.3),(x,y,RIDGE-SL*abs(x)),.012,'dark'); p=place(x,y,0,z); lathe([(.34,0),(.30,.12),(.10,.30),(.04,.32)],'white',p,28); lathe([(.10,-.02),(.12,.06),(.06,.14)],'glowwarm',p,18); point(x,y,z-.15,power,(1,.82,.6),.18)
for x,y,z in((-4,-2.6,4.0),(4,-2.6,4.0),(-4.4,3.4,4.4),(4.4,3.4,4.4),(0,1.2,4.9)): pendant(x,y,z,215)
point(0,0,6.4,170,(1,.88,.72),1.2)
# portals: white archways
PORT=[(-7.7,(.9,.05,.03)),(-3.85,(1,.42,.06)),(0,(.12,1,.55)),(3.85,(1,.15,.65)),(7.7,(.35,.2,1))]
for i,(x,c) in enumerate(PORT):
    p=place(x,8.2); B=lambda *a:box(*a,'white',.015,p)
    for s in(-1,1):
        for k in range(5): j=0; B(*sorted((s*(1.2+j*.3),s*(1.72+j))),-.3+j,.35,k*.42,k*.42+.41)
        pcol(p,*sorted((s*1.2,s*1.72)),-.3,.35,0,3.6)
    for k in range(11):
        a0,a1=[math.pi*(k+q)/11 for q in(.03,.97)]; bm=bmesh.new(); j=0; vs=[]
        for yy in(-.3-j*.5,.35):
            for a,r in((a0,1.2),(a1,1.2),(a1,1.72+j),(a0,1.72+j)): vs.append(bm.verts.new((r*math.cos(a),yy,2.1+r*math.sin(a))))
        for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): bm.faces.new([vs[q] for q in f])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,'white',p,.012)
    box(-1.9,1.9,-1.0,.5,0,.07,'wood',.02,p); col(x-1.72,x+1.72,8.3,9,0,4); anchor(f'portal{i}',p@M.Translation((0,.05,0))); point(x,7.6,1.7,60,c,.5)
# computer: desk, chunky monitor, big keyboard (front = -Y)
p=place(-9.15,-4.6,R); B=bx(p); B(-1.25,1.25,-.45,.6,.40,.46,b=.015); pcol(p,-1.25,1.25,-.1,.6,0,.9)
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
point(-7.9,-4.6,1.5,8,(.5,1,.7),.3)
# cosmetics room
rug(13.6,0,3.6,2.6)
for i,x in enumerate((11.5,13.0,14.5,16.0)):
    for s in(-1,1):
        p=place(x,s*2.95); lathe([(.3,0),(.3,.06),(.22,.1),(.2,.45),(.27,.52),(.27,.56)],'white',p,24); pcol(p,-.22,.22,-.22,.22,0,.56); anchor(f'stand{i*2+(s>0)}',place(x,s*2.95,0 if s>0 else math.pi)@M.Translation((0,0,.56)))
        l=bpy.data.lights.new('s','SPOT'); l.energy=45; l.spot_size=.75; l.color=(1,.88,.7); l.shadow_soft_size=.06; o=bpy.data.objects.new('s',l); o.location=(x,s*2.5,3.2); o.rotation_euler=(s*.18,0,0); sc.collection.objects.link(o); lathe([(.07,3.18),(.05,3.3)],'dark',place(x,s*2.5),14)
p=place(16.2,1.62); lathe([(.36,0),(.36,.06),(.28,.1),(.26,.45),(.34,.52),(.34,.56)],'white',p,28); pcol(p,-.27,.27,-.27,.27,0,.56); anchor('stand8',place(16.2,1.62,-R)@M.Translation((0,0,.56))); point(15.4,1.4,2.2,10,(1,.88,.7),.1)       # the milk carton
p=place(16.2,-1.62); lathe([(.36,0),(.36,.06),(.28,.1),(.26,.45),(.34,.52),(.34,.56)],'white',p,28); pcol(p,-.27,.27,-.27,.27,0,.56); anchor('stand9',place(16.2,-1.62,-R)@M.Translation((0,0,.56))); point(15.4,-1.4,2.2,10,(1,.88,.7),.1)      # the computer head
point(13.6,0,2.7,120,(1,.8,.55),.3); anchor('mirror',M.Translation((16.97,0,0)))
# daylight
def skylight(x,y,z,w,h,r,power):                          # soft light coming in through a window
    l=bpy.data.lights.new('w','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=h; l.energy=power; l.color=(.80,.90,1); o=bpy.data.objects.new('w',l); o.matrix_world=place(x,y,r,z)@M.Rotation(-R,4,'X'); sc.collection.objects.link(o)
for q in((-9.6,-.7,1.95,2.2,1.8,-R,110),(-9.6,6.6,1.95,2.2,1.8,-R,110),(9.6,6,1.95,2.6,1.8,R,120),(-6.3,-8.6,1.9,3.2,1.9,0,150),(-.6,-8.6,1.3,1.5,2.3,0,110),(7.3,-8.3,1.6,2,.8,0,40)): skylight(*q)
w=bpy.data.worlds.new('sky'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.55,.74,1,1); b.inputs[1].default_value=.8
l=bpy.data.lights.new('sun','SUN'); l.energy=2.4; l.color=(1,.86,.66); l.angle=.02; o=bpy.data.objects.new('sun',l); o.matrix_world=V((.62,-.55,.62)).to_track_quat('Z','Y').to_matrix().to_4x4(); sc.collection.objects.link(o)
for a in((-57,57,-45,-44),(-57,57,47,48),(-57,-56,-45,48),(56,57,-45,48)): col(*a,0,8)
# the van (front = -Y), its own moving part
from van import van,wheel
solo('van',van)
solo('wheel',wheel)
export('lobby')
