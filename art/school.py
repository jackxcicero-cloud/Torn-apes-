"""Night School: one old classroom after dark. usage: python school.py TEXDIR OUTDIR SAMPLES"""
from kit import *
random.seed(21); HH=3.3
setup(HH,[(-6.4,6.4,-6.8,4.8),(-6.7,-6.4,2.6,3.6)],1,[(0,.13,'wood',.03),(1.05,1.13,'wood',.03)])
ALIAS.update(card='paper')
for w in((-6.7,-6.4,-6.8,2.6),(-6.7,-6.4,3.6,4.8),(-6.7,-6.4,2.6,3.6,2.15),(-6.7,6.7,4.8,5.1),(-6.7,6.7,-7.1,-6.8)): wall(*w,m='schw')
wall(6.4,6.7,-6.8,4.8,0,1.15,'schw'); wall(6.4,6.7,-6.8,4.8,2.75,HH,'schw'); col(6.4,6.7,-6.8,4.8,1.15,2.75)
floors('check','ceil'); box(-6.7,-6.62,2.6,3.6,0,2.15,'wood',.01); col(-6.8,-6.5,2.6,3.6,0,2.2); box(-6.63,-6.60,2.75,3.45,1.25,1.95,'glass2',.01); lathe([(.03,0),(.045,.03),(.02,.07)],'yellow',M.Translation((-6.61,3.48,1.0))@M.Rotation(R,4,'Y'),14)
for s in(2.55,3.65): box(-6.41,-6.35,s-.05,s+.05,0,2.25,'wood',.01)
box(-6.41,-6.35,2.5,3.7,2.15,2.27,'wood',.01)
# tall windows, moonlight and dead trees
for k in range(5): y=-5.6+k*2.4; [box(6.4,6.7,*sorted((y+s*1.0,y+s*1.2)),1.15,2.75,'wood',.01) for s in(-1,1)]; [box(6.53,6.57,y-1,y+1,z-.025,z+.025,'wood',.004) for z in(1.7,2.2)]; [box(6.53,6.57,y+q-.02,y+q+.02,1.15,2.75,'wood',.004) for q in(-.34,.34)]
box(6.30,6.7,-6.8,4.8,1.10,1.16,'wood',.01)
for k,(y,s) in enumerate(((-3.2,1.),(.6,1.3),(3.9,.9))):
    tube([(9.6,y,-1),(9.5,y+.1,1.2),(9.7,y-.1*s,2.6),(9.5,y+.3,4.4)],lambda t:.24*(1-.7*t),'bark',10)
    for a,z,l in((1,1.8,1.6),(-1,2.2,1.5),(1,2.8,1.2),(-1,3.0,1.1)): tube([(9.6,y,z),(9.2,y+a*.5*l,z+.35),(9.0,y+a*.8*l,z+.3),(8.8,y+a*l,z+.75)],lambda t:.07*(1-.85*t),'bark',7)
# blackboard, notice boards
box(-2.6,2.6,4.72,4.80,.95,2.45,'wood',.015); box(-2.5,2.5,4.70,4.73,1.03,2.37,'slate',.004); box(-2.5,2.5,4.62,4.74,.93,.98,'wood',.008); anchor('board',place(0,4.69,0,1.70))
for q in(-1.8,-.6,.7,1.5): lathe([(.011,-.035),(.011,.035)],'white',M.Translation((q,4.66,.992))@M.Rotation(R,4,'Y'),8)
for x,m_,w_ in((-4.6,'pic1',.9),(4.6,'pic2',.9)): picture(x,4.79,1.85,0,w_,1.1,m_)
box(-6.4,-6.35,-3.4,.6,1.25,2.35,'wood',.01); box(-6.36,-6.34,-3.3,.5,1.32,2.28,'card',.0)
for i in range(13): y=-3.1+(i%5)*.72+random.uniform(-.08,.08); z=1.5+(i//5)*.3; box(-6.34,-6.33,y,y+.22,z-.05,z+.2,random.choice(['white','butter','sage','cream']),0,M.Translation((0,y,z))@M.Rotation(random.uniform(-.2,.2),4,'X')@M.Translation((0,-y,-z)))
lathe([(.0,0),(.19,0),(.21,.03),(.19,.05),(.18,.03)][1:],'white',M.Translation((0,4.79,2.85))@M.Rotation(R,4,'X'),28); anchor('clock',place(0,4.735,0,2.85))
# teacher's desk
p=place(-.2,3.1,math.pi); B=bx(p); B(-.95,.95,-.42,.42,.74,.80,b=.015); [B(*sorted((s*.9,s*.45)),-.36,.36,.02,.74,b=.012) for s in(-1,1)]; [B(*sorted((s*.88,s*.47)),-.39,-.355,.08+k*.22,.26+k*.22,b=.01) for s in(-1,1) for k in range(3)]; B(-.45,.45,.30,.34,.2,.74); pcol(p,-.95,.95,-.42,.42,0,.8)
anchor('key',place(-.55,2.98,0,.812)); [box(-.16+.01*k,.14+.012*k,-.12,.10,.80+k*.045,.84+k*.045,['red2','blue2','moss','butter'][k],.006,place(.25,3.12,.1*k)) for k in range(4)]; lathe([(.05,0),(.055,.02),(.045,.13),(.05,.14)],'teal',place(.62,3.2,0,.80),14)
lathe([(.10,0),(.10,.015),(.012,.03),(.012,.16)],'metal',place(-1.0,3.3,0,.80),18); blob((-1.0,3.3,1.06),(.12,.12,.12),'blue2',.04,3,2)
chair(-.2,3.95,0)
# pupils' desks: lid, legs, little bench
SEAT=[(x,y) for y in(.9,-1.1,-3.1,-5.1) for x in(-4.4,-2.2,0,2.2,4.4)]
for i,(x,y) in enumerate(SEAT):
    p=place(x,y); B=bx(p); B(-.42,.42,-.27,.27,.44,.48,b=.012); B(-.38,.38,-.22,.24,.36,.44); B(-.42,.42,.20,.27,.48,.492,b=.004); pcol(p,-.42,.42,-.27,.27,.34,.48)
    for s in(-1,1): tube([(x+s*.36,y+.2,.36),(x+s*.37,y+.22,.03),(x+s*.37,y-.95,.03),(x+s*.33,y-.92,.22)],.016,'dark',8); pcol(p,s*.37-.03,s*.37+.03,-.25,.25,0,.36)
    B(-.36,.36,-1.05,-.72,.20,.235,b=.01); pcol(p,-.36,.36,-1.05,-.72,.15,.235); anchor(f'desk{i}',place(x,y,0,.48))
# places to hide behind, clutter
def shelf(x,y,r):
    p=place(x,y,r); B=bx(p); [B(*sorted((s*.62,s*.58)),-.17,.17,0,1.75) for s in(-1,1)]; B(-.6,.6,.14,.17,0,1.75); [B(-.6,.6,-.17,.17,z,z+.04) for z in(.04,.46,.88,1.30,1.71)]; pcol(p,-.62,.62,-.17,.17,0,1.75)
    for z in(.08,.5,.92,1.34):
        u=-.56
        while u<.5: t=random.uniform(.03,.06); h_=random.uniform(.22,.33); B(u,u+t,-.13,.1,z,z+h_,m=random.choice(['red2','blue2','moss','butter','navy','sage','dark']),b=.004); u+=t+(.14 if random.random()<.1 else .003)
shelf(-5.9,-2.1,R); shelf(-5.9,-4.4,R); shelf(3.3,-6.58,0); shelf(1.9,-6.58,0); shelf(-3.0,-6.58,0); locker(5.6,-6.45,0); locker(-5.6,4.4,-R*0)
# cubby holes along the back wall, with whatever last year's class left behind
p=place(-.6,-6.58); B=bx(p); B(-1.2,1.2,.16,.20,0,.95); [B(-1.2,1.2,-.2,.2,z,z+.035) for z in(.03,.46,.92)]; [B(-1.2+k*.48-.017,-1.2+k*.48+.017,-.2,.18,.03,.95) for k in range(6)]; pcol(p,-1.2,1.2,-.2,.2,0,.95)
for k in range(5):
    for z in(.065,.495):
        if random.random()<.72: x=-.96+k*.48-.6; blob((x+random.uniform(-.05,.05),-6.60,z+.10),(.13,.09,.11),random.choice(['red2','blue2','moss','navy','plush','teal']),.35,2,k); tube([(x-.05,-6.70,z+.05),(x-.06,-6.73,z+.13),(x-.02,-6.70,z+.19)],.010,'dark',6)
# the hamster cage. It got away.
p=place(5.55,3.0,R); B=bx(p); B(-.55,.55,-.30,.30,.62,.67,b=.01); [B(*sorted((s*.52,s*.46)),*sorted((q*.27,q*.21)),0,.62) for s in(-1,1) for q in(-1,1)]; pcol(p,-.55,.55,-.30,.30,0,.67); B(-.42,.42,-.22,.22,.67,.73,m='teal',b=.012); B(-.40,.40,-.20,.20,.725,.745,m='straw' if 'straw' in mats else 'butter')
P3=lambda a,b_,c: tuple(p@V((a,b_,c)))
[tube([P3(-.40+k*.05,q*.20,.73),P3(-.40+k*.05,q*.20,1.10),P3(-.40+k*.05,0,1.17)],.0035,'metal',5) for k in range(17) for q in(-1,1) if not(q<0 and 6<k<11)]; [tube([P3(-.40,q*.20,z),P3(.40,q*.20,z)],.005,'metal',6) for q in(-1,1) for z in(.92,1.10)]; [tube([P3(-.10+k*.05,-.20,.73),P3(-.14+k*.07,-.27,.86),P3(-.18+k*.10,-.34,.95)],.0035,'metal',5) for k in range(4)]
tube([P3(.22+.0*a,.09*math.cos(a),.86+.09*math.sin(a)) for a in[i*math.tau/18 for i in range(19)]],.006,'red2',6); [tube([P3(.18,.09*math.cos(a),.86+.09*math.sin(a)),P3(.26,.09*math.cos(a),.86+.09*math.sin(a))],.003,'red2',5) for a in[i*math.tau/10 for i in range(10)]]
p=place(4.35,3.7); lathe([(.2,0),(.2,.03),(.02,.06),(.02,1.6)],'metal',p,18)           # skeleton on a stand
for k in range(6): z=1.22-k*.055; tube([(4.35+(.10-.006*k)*math.sin(a),3.66-(.075)*math.cos(a),z-.02*math.cos(a)) for a in[i*math.tau/14 for i in range(15)]],.008,'cream',6)
tube([(4.35,3.7,.85),(4.35,3.72,1.1),(4.35,3.7,1.4)],.018,'cream',8); blob((4.35,3.67,1.52),(.085,.10,.11),'cream',.05,3,5); [blob((4.35+s*.032,3.585,1.53),(.02,.02,.022),'dark',.02,2) for s in(-1,1)]; blob((4.35,3.70,.82),(.12,.07,.06),'cream',.2,2,4)
for s in(-1,1): tube([(4.35+s*.05,3.7,1.3),(4.35+s*.15,3.7,1.28),(4.35+s*.19,3.7,1.02),(4.35+s*.17,3.63,.78)],.013,'cream',7); tube([(4.35+s*.07,3.7,.8),(4.35+s*.08,3.68,.45),(4.35+s*.08,3.72,.1)],.016,'cream',7)
pcol(p,-.2,.2,-.2,.2,0,1.6)
lathe([(.13,0),(.17,.36),(.18,.36),(.16,.34),(.12,.02)],'metal',place(1.35,3.9),18); [blob((1.35+random.uniform(-.09,.09),3.9+random.uniform(-.09,.09),.34+random.uniform(0,.05)),(.05,.05,.045),'white',.4,2,k) for k in range(5)]
[blob((random.uniform(-5.8,5.8),random.uniform(-6.2,2.2),.03),(.04,.04,.035),'white',.5,2,k) for k in range(20)]
def stain(x,y,s): bm=bmesh.new(); n=24; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(a*math.tau/n)*(1+.35*math.sin(a*1.9+q)+.2*random.random()),y+s*math.sin(a*math.tau/n)*(1+.3*math.cos(a*1.3+q)+.2*random.random()),.006)) for a in range(n)]); finish(bm,'blood')
for q in((3.3,-2.0,.5),(3.9,-1.4,.22),(-3.9,3.9,.35),(.9,2.3,.2),(-1.1,-6.0,.45),(5.4,-4.0,.3)): stain(*q)
# lights: two sick tubes, the desk lamp, the moon
lamp(-3.0,1.6,48,R); lamp(2.8,-1.4,34,R); lamp(3.0,2.6,0,R); lamp(-3.0,-2.0,0,R); lamp(-2.2,-4.9,30,R); lamp(3.0,-5.2,0,R)
p=place(-.95,2.85,0,.80); lathe([(.07,0),(.07,.02),(.012,.03),(.012,.30)],'yellow',p,16); lathe([(.12,.26),(.05,.38)],'moss',p,18); lathe([(.03,.27),(.045,.31),(.02,.35)],'glowwarm',p,12); point(-.95,2.85,1.04,9,(1,.7,.38),.05)
l=bpy.data.lights.new('moon','SUN'); l.energy=1.5; l.color=(.45,.62,1); l.angle=.02; o=bpy.data.objects.new('moon',l); o.matrix_world=V((.80,-.28,.50)).to_track_quat('Z','Y').to_matrix().to_4x4(); sc.collection.objects.link(o)
def sky(y): l=bpy.data.lights.new('w','AREA'); l.shape='RECTANGLE'; l.size=10; l.size_y=1.5; l.energy=34; l.color=(.45,.6,1); o=bpy.data.objects.new('w',l); o.matrix_world=place(6.35,y,R,1.95)@M.Rotation(-R,4,'X'); sc.collection.objects.link(o)
sky(-1)
# things to throw
solo('apple',lambda:(blob((0,0,0),(.055,.055,.050),'red2',.10,3,1),tube([(0,0,.04),(.005,0,.075)],.004,'bark',6)))
solo('eraser',lambda:(box(-.07,.07,-.028,.028,-.02,.004,'dark',.006),box(-.072,.072,-.03,.03,.004,.022,'wood',.006)))
solo('paperball',lambda:blob((0,0,0),(.05,.05,.046),'white',.55,3,4))
solo('book',lambda:(box(-.10,.10,-.075,.075,-.018,.018,'red2',.004),box(-.094,.102,-.07,.07,-.013,.013,'cream',.002)))
export('school')
