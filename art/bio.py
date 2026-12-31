"""The Parasite Lab: a padded white test chamber behind thick glass, a dark control room full of buttons, and the loading hall behind it for when something gets out.
usage: LM=3072 python bio.py TEXDIR OUTDIR SAMPLES. Chamber y 2..14, control room y -6..2, hall y -21..-6"""
import kit; from kit import *
kit.SEG=1; random.seed(5); HH=3.5; CH=6.2; LH=7.0; setup(HH,[(-8,8,-6,2)],0,[(0,.16,'dark',.02)])
def W(x0,x1,y0,y1,z0,z1,m,b=.012): box(x0,x1,y0,y1,z0,z1,m,b); col(x0,x1,y0,y1,z0,z1)
# ---- chamber
W(-7.3,-7,2,14.3,0,CH,'padw'); W(7,7.3,2,14.3,0,CH,'padw'); W(-7.3,-1.3,14,14.3,0,CH,'padw'); W(1.3,7.3,14,14.3,0,CH,'padw'); W(-1.3,1.3,14,14.3,2.7,CH,'padw'); col(-1.3,1.3,14,14.3,0,2.7)
for q in minus((-7,7,2,14),[(2.2,4.2,8.6,10.6)]): sheet(q,0,'padf')
for q in minus((-7,7,2,14),[(-4.6,-1.6,7,10)]): sheet(q,CH,'tile',True)
box(-1.3,1.3,14.02,14.10,0,2.7,'dark',.01); [box(-1.25,1.25,13.97,14.03,.1+.24*k,.28+.24*k,'metal',.02) for k in range(11)]; box(-1.5,1.5,13.86,14.0,2.7,3.0,'dark',.02); [box(*sorted((s*1.3,s*1.5)),13.9,14.0,0,2.7,'hazard',.01) for s in(-1,1)]
for q in((-4.9,-4.6,6.7,10.3),(-1.6,-1.3,6.7,10.3),(-4.6,-1.6,6.7,7),(-4.6,-1.6,10,10.3)): box(*q,CH-.1,CH+.06,'dark',.01); 
for a,b,c,d in((-4.65,-4.6,7,10),(-1.6,-1.55,7,10),(-4.6,-1.6,6.95,7),(-4.6,-1.6,10,10.05)): box(a,b,c,d,CH,CH+2,'dark',0)
box(-4.6,-1.6,7,10,CH+1.9,CH+2,'dark',0)
for a,b,c,d in((2.15,2.2,8.6,10.6),(4.2,4.25,8.6,10.6),(2.2,4.2,8.55,8.6),(2.2,4.2,10.6,10.65)): box(a,b,c,d,-2.2,0,'metal',0)
for a,b,c,d in((2.05,2.2,8.45,10.75),(4.2,4.35,8.45,10.75),(2.2,4.2,8.45,8.6),(2.2,4.2,10.6,10.75)): box(a,b,c,d,0,.012,'hazard',0)
solo('biohatch',lambda:(box(0,1.0,-1,1,-.06,.006,'metal',.006),box(.35,.65,-.1,.1,.006,.02,'dark',.004))); solo('biolift',lambda:box(-.95,.95,-.95,.95,-.06,0,'metal',.01)); anchor('hatch',place(3.2,9.6))
for x in(-5.4,-1.8,1.8,5.4):
    for y in(4,8.6,12.4):
        if x==-1.8 and y==8.6: continue
        box(x-.75,x+.75,y-.38,y+.38,CH-.04,CH,'white',.01); box(x-.68,x+.68,y-.31,y+.31,CH-.052,CH-.038,'glow',0); l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=1.3; l.size_y=.6; l.energy=95; l.color=(.95,1,.94); o=bpy.data.objects.new('l',l); o.location=(x,y,CH-.08); sc.collection.objects.link(o)
for x,y,s in((-6.98,5,1),(6.98,11,-1)): box(*sorted((x,x+s*.05)),y-.6,y+.6,3.6,4.5,'dark',.01); [box(*sorted((x+s*.04,x+s*.07)),y-.55,y+.55,3.65+.1*k,3.69+.1*k,'metal',.003) for k in range(8)]
for x in(-3.6,3.6): box(x-.45,x+.45,13.95,14,4.2,4.8,'dark',.01); [box(x-.40,x+.40,13.92,13.96,4.24+.09*k,4.28+.09*k,'metal',.003) for k in range(6)]
[box(x-.06,x+.06,2,14,CH-.20,CH-.06,'dark',.01) for x in(-6.2,6.2)]          # rails for the crane
solo('biobeam',lambda:(box(-6.3,6.3,-.11,.11,-.16,.10,'red2',.02),[box(*sorted((s*6.3,s*6.1)),-.22,.22,-.05,.16,'dark',.02) for s in(-1,1)]))
solo('biotrolley',lambda:(box(-.26,.26,-.20,.20,-.34,-.14,'dark',.03),lathe([(.10,-.46),(.12,-.34)],'metal',M(),16),lathe([(.05,-.60),(.075,-.44)],'yellow',place(.20,0),14)))
solo('bioclaw',lambda:(lathe([(.05,-.02),(.13,-.06),(.15,-.16),(.08,-.22)],'metal',M(),18),lathe([(.03,0),(.03,.16)],'dark',M(),10)))
solo('biofinger',lambda:(tube([(0,0,0),(.16,0,-.05),(.27,0,-.24),(.24,0,-.44),(.10,0,-.58)],lambda t:.034*(1-.6*t),'metal',8),blob((.16,0,-.05),(.05,.05,.05),'dark',0,1)))
for i,(x,y,r) in enumerate(((-6.95,6.5,-R),(6.95,6.5,R),(-6.95,11,-R),(6.95,11,R))): p=place(x,y,r,2.3); box(-.20,.20,-.10,.0,-.20,.20,'dark',.02,p@M.Rotation(math.pi,4,'Z')); lathe([(.10,0),(.12,.05),(.06,.10),(.05,.09)],'yellow',p@M.Rotation(-R,4,'X'),16); anchor(f'rope{i}',place(x*.98,y,r,2.3))
box(-6.4,-6.15,13.0,13.7,.4,.45,'blue',.01); crate(5.9,13.0,.8,.2); chair(-5.6,12.6,2.4,'metal')
# ---- the window wall. The glass itself is separate, because it can break
SILL=.66; TOP=3.0
W(-8.3,-6.0,1.85,2.15,0,CH,'metal'); W(5.4,5.6,1.85,2.15,0,CH,'metal'); W(-6.0,5.4,1.85,2.15,0,SILL,'dark'); W(-6.0,8.3,1.85,2.15,TOP,CH,'metal'); W(-.38,-.22,1.85,2.15,SILL,TOP,'metal'); W(7.0,8.3,1.85,2.15,0,TOP,'metal')
for a,b in((-6,-.38),(-.22,5.4)): box(a,b,1.80,1.86,SILL-.02,SILL+.05,'hazard',.004); box(a,b,1.80,1.86,TOP-.05,TOP+.03,'dark',.004); [box(*sorted((u,u+s*.05)),1.82,2.18,SILL,TOP,'dark',.004) for u,s in((a,1),(b,-1))]
solo('bioglass',lambda:box(-2.76,2.76,-.02,.02,SILL,TOP,'glass2',0)); anchor('glass0',place(-3.19,2)); anchor('glass1',place(2.59,2))
solo('biodoor',lambda:(box(-.72,.72,-.06,.06,0,TOP,'metal',.02),box(-.72,.72,-.075,.075,.9,1.12,'hazard',.004),box(-.30,.30,-.075,.075,1.5,2.2,'dark',.02),lathe([(.13,0),(.16,.02),(.16,.04),(.13,.06)],'red2',M.Translation((.42,-.07,1.0))@M.Rotation(R,4,'X'),18))); anchor('door',place(6.3,2)); anchor('doorbtn',place(5.5,1.80,0,1.1)); anchor('doorbtn2',place(5.5,2.20,math.pi,1.1))
box(5.6,7,1.85,2.15,TOP-.10,TOP,'hazard',.004)
# ---- control room
W(-8.3,-8,-6,2,0,HH,'slate'); W(8,8.3,-6,2,0,HH,'slate'); [box(*sorted((s*8,s*7.98)),-6,2,1.5,HH,'stone',0) for s in(-1,1)]; [box(*sorted((s*8,s*7.95)),-6,2,1.46,1.52,'dark',.005) for s in(-1,1)]
W(-8.3,-1.9,-6.3,-6,0,LH,'slate'); W(1.9,8.3,-6.3,-6,0,LH,'slate'); W(-1.9,1.9,-6.3,-6,2.9,LH,'slate'); [box(*sorted((s*1.9,s*2.05)),-6.4,-5.92,0,3.0,'hazard',.01) for s in(-1,1)]; box(-2.05,2.05,-6.4,-5.92,2.9,3.05,'hazard',.01); box(-8,-1.9,-6.0,-5.98,1.5,HH,'stone',0); box(1.9,8,-6.0,-5.98,1.5,HH,'stone',0)
sheet((-8,8,-6.3,2),0,'floor'); sheet((-8,8,-6.3,2),HH,'ceil',True)
# the long desk: buttons lie on the slope
DY0,DY1,DZ=1.02,1.80,.52; W(-5.9,5.3,DY0,DY1,DZ-.05,DZ,'metal',.012); [box(x-.35,x+.35,DY0+.06,DY1,0,DZ-.05,'metal',.012) for x in(-5.4,-2.7,0,2.7,4.8)]; [[box(x-.29,x+.29,DY0+.04,DY0+.07,.05+k*.21,.23+k*.21,'metal',.01) for k in(0,1)] for x in(-5.4,-2.7,2.7,4.8)]; col(-5.9,5.3,DY0+.1,DY1,0,DZ-.05)
T0=.30
def slope(x0,x1): box(0,x1-x0,0,.62,-.05,.0,'dark',.015,place(x0,DY0+.10,0,DZ+.045)@M.Rotation(T0,4,'X')); box(x0,x1,DY1-.12,DY1-.05,DZ,DZ+.18,'dark',.01)
slope(-4.45,4.15); SL=lambda x,v,h=0:place(x,DY0+.10,0,DZ+.045)@M.Rotation(T0,4,'X')@M.Translation((0,v,h))
bx_=[-4.15+i*.66 for i in range(4)]+[-.98+i*.62 for i in range(4)]+[1.86+i*.62 for i in range(4)]
for i,x in enumerate(bx_): anchor(f'btn{i}',SL(x,.24)); anchor(f'lab{i}',SL(x,.50,.004))
anchor('stick',SL(-1.62,.26)); solo('bigbtn',lambda:lathe([(.115,0),(.125,.012),(.125,.030),(.105,.042),(.10,.042)],'metal',M(),24)); solo('bigcap',lambda:lathe([(.093,.03),(.095,.058),(.085,.072),(.02,.076)],'white',M(),24))
solo('biostick',lambda:(lathe([(.018,0),(.016,.20)],'metal',M(),10),blob((0,0,.235),(.046,.046,.055),'red2',0,2))); lathe([(.12,0),(.13,.01),(.12,.025),(.05,.045)],'dark',SL(-1.62,.26),20)
# monitors stand at the ends of the desk, turned to the chair
def crt(p,w=.62): box(-w/2,w/2,-.20,.24,0,w*.82,'cream',.03,p); box(-w/2+.05,w/2-.05,-.215,-.19,.08,w*.82-.05,'dark',.015,p); return p@place(0,-.218,0,.08+(w*.82-.13)/2)
q=crt(place(-5.45,1.42,-.45,DZ),.74); anchor('mon0',q); q=crt(place(4.85,1.42,.45,DZ),.74); anchor('mon1',q); pcol(place(-5.45,1.42,-.45,DZ),-.37,.37,-.2,.24,0,.6); pcol(place(4.85,1.42,.45,DZ),-.37,.37,-.2,.24,0,.6)
# the mug and the coffee machine
solo('biomug',lambda:(lathe([(.030,0),(.038,.004),(.040,.095),(.036,.095),(.034,.012),(.002,.010)],'white',M(),24),tube([(.036,0,.078),(.068,0,.074),(.072,0,.045),(.062,0,.022),(.036,0,.018)],.007,'white',8))); solo('biocoffee',lambda:lathe([(.0345,0),(.034,.002)],'mud',M(),20))
table(-3.6,-5.5,0,1.7,.62,.58,'metal'); p=place(-3.9,-5.52,math.pi,.63); box(-.20,.20,-.16,.20,0,.52,'dark',.03,p); box(-.17,.17,-.18,-.02,.30,.50,'red2',.02,p); box(-.14,.14,-.18,.05,.0,.03,'metal',.01,p); lathe([(.03,.24),(.02,.30)],'metal',p@place(0,-.09),12); anchor('brew',p@place(0,-.10,0,.035)); anchor('brewbtn',p@place(.12,-.185,0,.40)); pcol(p,-.2,.2,-.2,.2,0,.52); [lathe([(.030,0),(.038,.004),(.040,.095),(.036,.095)],'white',place(-3.3+.1*i,-5.6+.05*(i%2),0,.63),16) for i in range(4)]
anchor('mug',SL(-2.18,.10))
# ---- the gene tank, on the left. A big glass tube with a panel next to it
TX,TY=-6.6,-2.0; lathe([(.92,0),(.95,.03),(.95,.32),(.88,.40),(.80,.42)],'metal',place(TX,TY),36); lathe([(.80,2.55),(.90,2.58),(.95,2.70),(.95,3.0),(.6,3.2),(.25,HH)],'metal',place(TX,TY),36); col(TX-.78,TX+.78,TY-.78,TY+.78,0,3); [pipe((TX+.86*math.cos(a),TY+.86*math.sin(a),.4),(TX+.86*math.cos(a),TY+.86*math.sin(a),2.6),.028,'dark') for a in(.6,2.3,3.9,5.4)]; pipe((TX,TY,HH-.1),(TX,1.9,HH-.1),.13,'metal'); anchor('tank',place(TX,TY,R*0,1.42)); point(TX,TY,2.4,26,(.35,1,.55),.2); point(TX+1.2,TY,.7,10,(.35,1,.55),.2)
def tankglass():
    bm=bmesh.new(); n=36; A=[[bm.verts.new((.79*math.cos(i*math.tau/n),.79*math.sin(i*math.tau/n),z)) for i in range(n)] for z in(.41,2.56)]; [bm.faces.new((A[0][i],A[0][(i+1)%n],A[1][(i+1)%n],A[1][i])) for i in range(n)]; finish(bm,'glass2',None,0,True)
solo('tankglass',tankglass)
p=place(-7.95,.55,R); box(-.98,.98,-.06,.0,.42,2.05,'dark',.02,p); anchor('genes',p@place(0,-.064,0,1.235)); anchor('keys',place(-7.95,-4.45,R,1.16)); box(-.80,.80,-.05,0,.72,1.62,'dark',.02,place(-7.95,-4.45,R))
p=place(-5.15,-3.25,.9); box(-.42,.42,-.28,.28,0,.62,'metal',.02,p); box(-.44,.44,-.30,.30,.62,.66,'dark',.01,p); pcol(p,-.42,.42,-.28,.28,0,.66); [anchor(f'tk{i}',p@place(-.26+.26*i,-.08,0,.66)) for i in range(3)]; [anchor(f'tl{i}',p@place(-.26+.26*i,.17,0,.664)@M.Rotation(.0,4,'X')) for i in range(3)]
# ---- samples and the breeding machine, on the right
for r in range(2):
    box(7.52,7.95,-3.0,.75,.62+r*.55,.66+r*.55,'metal',.01); [anchor(f'jar{r*4+i}',place(7.68,.40-i*.94+0*r,-R,.66+r*.55)) for i in range(4)]
col(7.52,8,-3.0,.75,.58,1.24); box(7.55,7.95,-3.05,-2.98,0,1.6,'metal',.01); box(7.55,7.95,.75,.82,0,1.6,'metal',.01); box(7.55,7.95,-3.05,.82,1.62,1.66,'metal',.01)
def jar(): lathe([(.09,0),(.10,.01),(.10,.02)],'metal',M(),20); lathe([(.10,.27),(.10,.31),(.09,.32)],'metal',M(),20)
solo('biojar',jar); solo('jarglass',lambda:lathe([(.092,.02),(.095,.05),(.095,.24),(.088,.27)],'glass2',M(),20))
p=place(7.45,-4.55,-R); box(-.75,.75,-.35,.45,0,.60,'metal',.03,p); box(-.75,.75,.20,.45,.60,1.5,'dark',.03,p); pcol(p,-.75,.75,-.35,.45,0,.6); pcol(p,-.75,.75,.2,.45,.6,1.5); [lathe([(.15,.0),(.16,.01),(.14,.03)],'yellow',p@place(s*.42,-.08,0,.60),24) for s in(-1,1)]; [anchor(f'pad{i}',p@place((-.42,.42)[i],-.08,0,.63)) for i in(0,1)]; anchor('breed',p@place(0,-.12,0,.60)); anchor('breedscr',p@place(0,.195,0,1.12)); [pipe(p@V((s*.42,.2,.8)),p@V((s*.42,-.0,.95)),.03,'dark') for s in(-1,1)]
# syringes in a rack between the desk and the gene panel; guns by the way out
p=place(4.0,-5.72,math.pi); box(-1.55,1.55,-.02,.28,.50,.56,'metal',.01,p); box(-1.55,1.55,.2,.28,.0,1.7,'metal',.01,p); pcol(p,-1.55,1.55,-.02,.28,0,1.7); [anchor(f'gun{i}',p@place(-1.05+.70*i,.10,0,.98)) for i in range(4)]; [[pipe(p@V((-1.05+.7*i+s*.10,.2,.90)),p@V((-1.05+.7*i+s*.10,.06,.90)),.012,'dark') for s in(-1,1)] for i in range(4)]
p=place(2.35,-2.1,0); table(2.35,-2.1,0,1.9,.7,.56,'metal'); [anchor(f'ser{i}',p@place(-.75+.30*i,0,0,.62)) for i in range(6)]; box(-.92,.92,-.09,.09,.61,.66,'dark',.008,p)
def syr(): lathe([(.028,.05),(.030,.055),(.030,.19),(.028,.195)],'glass2',M(),14); lathe([(.034,.19),(.036,.20),(.010,.205),(.010,.27),(.030,.272),(.030,.285)],'metal',M(),14); lathe([(.012,.02),(.014,.05)],'metal',M(),10); lathe([(.0025,-.06),(.0035,.02)],'metal',M(),6)
solo('syringe',syr); solo('serum',lambda:lathe([(.024,.055),(.025,.06),(.025,.17),(.024,.175)],'white',M(),12))
solo('keycard',lambda:(box(-.043,.043,-.003,.003,0,.13,'white',.004),box(-.035,.035,-.0045,-.002,.075,.115,'red2',.002),box(-.035,.035,-.0045,-.002,.02,.035,'dark',.001),box(-.010,.010,-.004,.004,.122,.14,'metal',.002)))
# weapons: a revolving shotgun made from a pipe, a flame thrower, a shock gun, a freezer. All point along -Y
def gun(k):
    box(-.022,.022,.02,.075,-.16,-.01,'oak' if k==0 else 'dark',.012); box(-.03,.03,-.20,.13,-.02,.055,'metal',.012); box(-.008,.008,-.07,.03,-.065,-.055,'dark',.003); Y=M.Rotation(R,4,'X')
    if k==0: [lathe([(.022,.18),(.022,.62),(.026,.63),(.026,.66),(.016,.66)],'dark',M.Translation((s*.024,0,.025))@Y,14) for s in(-1,1)]; box(-.045,.045,-.45,-.28,-.01,.03,'oak',.014)
    if k==1: lathe([(.03,.18),(.035,.5),(.055,.54),(.055,.60),(.03,.60)],'yellow',M.Translation((0,0,.025))@Y,16); lathe([(.05,-.1),(.06,-.08),(.06,.16),(.05,.18)],'red2',M.Translation((0,.0,.12))@Y,18); blob((0,-.61,.025),(.02,.02,.02),'glowfire',0,1)
    if k==2: lathe([(.03,.18),(.03,.42)],'dark',M.Translation((0,0,.025))@Y,14); [lathe([(.075,.24+.07*i),(.080,.25+.07*i),(.075,.262+.07*i)],'yellow',M.Translation((0,0,.025))@Y,20) for i in range(4)]; [pipe((s*.03,-.44,.025),(s*.05,-.60,.025),.008,'metal') for s in(-1,1)]; blob((0,-.46,.025),(.035,.035,.035),'glow',0,2)
    if k==3: lathe([(.045,.18),(.05,.2),(.05,.46),(.03,.52),(.05,.60),(.04,.60)],'blue2',M.Translation((0,0,.025))@Y,18); lathe([(.045,-.02),(.05,0),(.05,.16),(.04,.18)],'white',M.Translation((.07,0,.0))@Y,16)
for k in range(4): solo(f'biogun{k}',lambda k=k:gun(k))
# the two red things under glass covers: end the test, and be the test
p=place(5.05,-1.2,.0); [box(-.24,.24,-.24,.24,0,.66,'dark',.02,place(x,y)) or pcol(place(x,y),-.24,.24,-.24,.24,0,.66) for x,y in((-1.35,-2.1),)]; anchor('self',place(-1.35,-2.1,0,.66)); anchor('selftag',place(-1.35,-2.345,0,.42)); lathe([(.20,0),(.21,.01),(.20,.02)],'hazard',place(-1.35,-2.1,0,.66),24); point(-1.35,-2.1,1.6,9,(1,.12,.08),.1)
chair(-2.7,.35,math.pi+.2,'metal'); chair(3.2,.25,math.pi-.3,'metal'); [locker(x,-5.7,math.pi) for x in(6.6,)]; barrel(-7.4,1.45,'yellow')
def tubes(x,y,e):                                   # long fluorescent tubes in a steel tray
    box(x-.85,x+.85,y-.16,y+.16,2.86,2.93,'metal',.01); [pipe((x+s*.7,y,2.93),(x+s*.7,y,HH),.010,'dark') for s in(-1,1)]; [box(x-.80,x+.80,y+s-.03,y+s+.03,2.82,2.86,'glow',0) for s in(-.08,.08)]; l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=1.6; l.size_y=.25; l.energy=e; l.color=(.80,.95,1); o=bpy.data.objects.new('l',l); o.location=(x,y,2.80); bpy.context.scene.collection.objects.link(o)
for x in(-4.6,0,4.6): tubes(x,-.6,46)
for x in(-3.4,3.6): tubes(x,-4.4,38)
[pipe((x,-6,HH-.18),(x,2,HH-.18),.045) for x in(-1.2,-1.0,6.9)]; anchor('danger',place(0,1.78,0,3.24)); point(7.6,-.5,2.2,9,(.6,.8,1),.2); point(7.2,-4.5,1.9,9,(1,.3,.2),.2)
# ---- loading hall: room to fight
W(-10.3,-10,-21,-14.8,0,LH,'brick'); W(-10.3,-10,-12.2,-6.3,0,LH,'brick'); W(-10.3,-10,-14.8,-12.2,2.55,LH,'brick'); [box(-10.02,-9.9,*sorted((-13.5+q*1.3,-13.5+q*1.5)),0,2.7,'hazard',.01) for q in(-1,1)]; box(-10.02,-9.9,-15,-12,2.55,2.7,'hazard',.01); W(10,10.3,-21,-6.3,0,LH,'brick'); W(-10.3,10.3,-21.3,-21,0,LH,'brick'); W(-10.3,-8.3,-6.3,-6,0,LH,'brick'); W(8.3,10.3,-6.3,-6,0,LH,'brick'); sheet((-10,10,-21,-6.3),0,'floor'); sheet((-10,10,-21,-6.3),LH,'ceil',True)
for x in(-5.5,5.5):
    for y in(-10.5,-16.5): W(x-.35,x+.35,y-.35,y+.35,0,LH,'stone'); box(x-.38,x+.38,y-.38,y+.38,0,1.1,'hazard',.02)
for x0,x1,y0,y1,z in((-10,-7.6,-20,-9,2.7),(7.6,10,-18.5,-8.5,2.7),(-3,3,-21,-19,3.4)): box(x0,x1,y0,y1,z-.14,z,'metal',.01); slab(x0,x1,y0,y1,z-.14,z)
for a in((-7.6,-20,-7.6,-9.8),(7.6,-17.6,7.6,-8.5)): rail(*a,2.7)
crate(-6.6,-19.6,1.2,.1); crate(-6.4,-18.3,1.1,-.2); crate(-6.5,-19.5,1.1,.2,1.2); crate(6.4,-18.4,1.2,.1); crate(6.5,-18.3,1.1,-.1,1.2); crate(3.8,-19.8,1.2,.2); crate(3.7,-19.7,1.1,0,1.2); crate(-1.8,-12.8,1.0,.4); barrel(2.3,-10.4,'blue'); barrel(2.9,-10.2,'yellow'); barrel(-8.9,-7.3,'red'); forklift(1.3,-15.6,.6); pallet(-3.6,-8.2,.2,3); rack(9.4,-7.4,0,1.0) if 0 else None
box(-2.2,2.2,-21.0,-20.92,0,3.2,'dark',.01) ; [box(-2.1,2.1,-20.95,-20.88,.1+.26*k,.31+.26*k,'metal',.02) for k in range(12)]
for x in(-6,0,6):
    for y in(-9.5,-14.5,-19): box(x-.8,x+.8,y-.2,y+.2,LH-.5,LH-.42,'dark',.01); box(x-.75,x+.75,y-.12,y+.12,LH-.52,LH-.49,'glow',0); l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=1.5; l.size_y=.3; l.energy=95; l.color=(.80,.92,1); o=bpy.data.objects.new('l',l); o.location=(x,y,LH-.55); sc.collection.objects.link(o)
[alarm(x,y,3.6,s,0,6) for x,y,s in((-9.95,-8,1),(9.95,-19,-1))]
def splat(x,y,s,z=.006):
    bm=bmesh.new(); n=72; q=random.random()*9; f=lambda a:1+.20*math.sin(3*a+q)+.13*math.sin(5*a+q*2)+.07*math.sin(9*a+q*3)
    bm.faces.new([bm.verts.new((x+s*math.cos(a)*f(a),y+s*math.sin(a)*f(a),z)) for a in [k*math.tau/n for k in range(n)]])
    for k in range(5):
        a=random.random()*math.tau; d=s*random.uniform(1.35,2.0); r=s*random.uniform(.05,.14); bm.faces.new([bm.verts.new((x+d*math.cos(a)+r*math.cos(e),y+d*math.sin(a)+r*math.sin(e),z)) for e in [w*math.tau/16 for w in range(16)]])
    finish(bm,'blood')
for x,y,s in((-2,5.5,.45),(-1.2,5.0,.22),(4.6,12.2,.6),(-5,11,.35),(0,9.4,.3),(.7,9.8,.14),(-4,-13,.7)): splat(x,y,s)
export('biolab')
