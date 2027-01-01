"""The Waiting Room: a small cellar where everybody votes on the next round of Be the Monster. Pictures of the modes on the far wall, maps on the right, two monsters in alcoves on the left, a television on a cart.
usage: LM=2048 python hub.py TEXDIR OUTDIR SAMPLES"""
import kit; from kit import *
kit.SEG=1; random.seed(8); HH=4.0; X_,Y_=6.4,5.6; AL=(-3.5,0,3.5)          # big enough for a whole server
setup(HH,[(-X_,X_,-Y_,Y_)],0,[(0,.16,'dark',.02)])
for q in((-X_-.3,X_+.3,Y_,Y_+.3),(-X_-.3,X_+.3,-Y_-.3,-Y_),(X_,X_+.3,-Y_,Y_)): wall(*q,0,HH,'brick')
for a,b in((-Y_,-4.7),(-2.3,-1.2),(1.2,2.3),(4.7,Y_)): wall(-X_-.3,-X_,a,b,0,HH,'brick')          # three alcoves on the left
for y in AL: wall(-X_-.3,-X_,y-1.2,y+1.2,2.95,HH,'brick')
sheet((-X_,X_,-Y_,Y_),0,'plank'); sheet((-X_,X_,-Y_,Y_),HH,'ceil',True); box(-2.9,2.9,-2.3,2.5,.0,.022,'rug',.008)
for y,n in zip(AL,(2,1,0)):                            # a cage without a front, a round base, a plate to press
    s=1 if y>0 else -1; XB=-X_-2.1; box(XB,-X_-.3,y-1.35,y-1.2,0,3.05,'brick',.01); box(XB,-X_-.3,y+1.2,y+1.35,0,3.05,'brick',.01); box(XB,XB+.15,y-1.2,y+1.2,0,3.05,'brick',.01); box(XB,-X_,y-1.35,y+1.35,3.0,3.15,'dark',.01); sheet((XB+.1,-X_,y-1.2,y+1.2),.001,'stone')
    lathe([(.86,0),(.88,.02),(.88,.10),(.80,.12),(0.01,.12)],'metal',place(XB+1.08,y),36); lathe([(.70,.121),(.66,.126),(.62,.121)],'hazard',place(XB+1.08,y),36); col(XB,-X_-.28,y-1.2,y+1.2,0,3); anchor(f'pick{n}',place(XB+1.08,y,R,.12)); point(XB+1.5,y+.5*s,2.6,75,((.55,.75,1),(1,.62,.35),(.55,1,.70))[n],.12); point(XB+.6,y,.5,18,(1,.15,.08),.2)
    for k in range(5): pipe((-X_-.12,y-1.1+k*.55,2.86),(-X_-.12,y-1.1+k*.55,2.62),.02)
    box(-X_-.02,-X_+.30,y-.46,y+.46,.30,.46,'metal',.02); [pipe((-X_+.14,y+t*.36,0),(-X_+.14,y+t*.36,.30),.03) for t in(-1,1)]; col(-X_,-X_+.30,y-.46,y+.46,0,.46); anchor(f'plate{n}',place(-X_+.14,y,R,.46))
for i in range(7):                                   # seven frames for the modes
    x=-5.16+i*1.72; w,h_=.72,.92; z=1.14; box(x-w,x+w,Y_-.07,Y_,z-h_,z-h_+.09,'oak',.015); box(x-w,x+w,Y_-.07,Y_,z+h_-.09,z+h_,'oak',.015); [box(*sorted((x+s*w,x+s*(w-.09))),Y_-.07,Y_,z-h_,z+h_,'oak',.015) for s in(-1,1)]; box(x-w+.05,x+w-.05,Y_-.03,Y_,z-h_+.05,z+h_-.05,'dark',0); anchor(f'mode{i}',place(x,Y_-.036,0,z))
    pipe((x,Y_-.02,z+h_+.18),(x,Y_-.30,z+h_+.24),.014,'metal'); lathe([(.03,.09),(.10,0),(.11,.005),(.035,.10)],'metal',place(x,Y_-.32,0,z+h_+.13),16); blob((x,Y_-.32,z+h_+.14),(.04,.04,.03),'glowwarm',0,1); point(x,Y_-.55,z+h_+.02,13,(1,.80,.52),.08)
for i in range(3):                                   # three televisions for the maps, in a shelf
    y=2.1-i*2.1; box(X_-.42,X_,y-.76,y+.76,.46,1.56,'plank',.02); box(X_-.46,X_-.36,y-.70,y+.70,.52,1.50,'dark',.03); anchor(f'map{i}',place(X_-.468,y,-R,1.01)); [lathe([(.03,0),(.032,.02),(.02,.03)],'metal',place(X_-.46,y+t,0,.58)@M.Rotation(-R,4,'Y'),12) for t in(-.55,.55)]
    col(X_-.46,X_,y-.76,y+.76,.46,1.56)
box(X_-.44,X_,-3.1,3.1,.36,.46,'plank',.015); [box(X_-.40,X_-.30,y-.05,y+.05,0,.36,'plank',.01) for y in(-2.95,-1.05,1.05,2.95)]; col(X_-.44,X_,-3.1,3.1,.0,.46)
p=place(5.1,-4.5,4.05); box(-.42,.42,-.30,.30,.34,.40,'metal',.01,p); box(-.42,.42,-.30,.30,.12,.16,'metal',.01,p); [pipe(p@V((a*.38,b*.26,.06)),p@V((a*.38,b*.26,.40)),.018) for a in(-1,1) for b in(-1,1)]; [blob(p@V((a*.38,b*.26,.04)),(.04,.02,.04),'dark',0,1) for a in(-1,1) for b in(-1,1)]     # the television that shows what the monster sees
box(-.46,.46,-.34,.30,.40,1.10,'oak',.03,p); box(-.40,.20,-.37,-.32,.47,1.03,'dark',.03,p); anchor('tv',p@place(-.10,-.372,0,.75)); [lathe([(.04,0),(.045,.02),(.03,.035)],'metal',p@place(.33,-.34,0,z)@M.Rotation(R,4,'X'),14) for z in(.91,.76)]; [tube([p@V((0,.05,1.10)),p@V((s*.34,.12,1.60))],.007,'metal',5) for s in(-1,1)]; pcol(p,-.46,.46,-.34,.30,0,1.10)
box(-1.0,1.0,-Y_-.02,-Y_+.05,0,2.5,'metal',.02); box(-.88,.88,-Y_+.04,-Y_+.075,.08,2.42,'red2',.02); box(-.12,.12,-Y_+.07,-Y_+.13,1.0,1.10,'metal',.01); anchor('exit',place(0,-Y_+.10,math.pi,2.72))
sofa(-3.6,-Y_+.65,math.pi,w=1.9); col(-4.55,-2.65,-Y_+.2,-Y_+1.1,0,.45); sofa(2.9,-Y_+.65,math.pi,w=1.9); col(1.95,3.85,-Y_+.2,-Y_+1.1,0,.45)
crate(5.75,4.95,.95,.1); crate(5.7,4.1,.66,-.15); crate(5.75,4.95,.6,.5,.95); barrel(-5.95,5.15,'red'); barrel(-5.9,-5.1,'green'); crate(-5.1,-5.05,.7,.3)
box(1.55,4.25,-Y_,-Y_+.06,1.55,2.85,'oak',.02); box(1.63,4.17,-Y_+.05,-Y_+.075,1.63,2.77,'corkb',0); anchor('list',place(2.9,-Y_+.082,math.pi,2.20)); point(2.9,-Y_+.9,3.1,24,(1,.80,.52),.1)     # who is here
box(-1.15,1.15,-.10,.10,2.62,3.06,'dark',.02,place(0,Y_-.62)); [pipe((s*.9,Y_-.62,3.06),(s*.9,Y_-.62,HH),.012) for s in(-1,1)]; anchor('clock',place(0,Y_-.725,0,2.84))
for x in(-3.4,3.4): pipe((x,-Y_,3.75),(x,Y_,3.75),.05)
for x,y in((-3.2,2.1),(3.2,2.1),(-3.2,-2.2),(3.2,-2.2)): pipe((x,y,HH),(x,y,3.3),.010,'dark'); lathe([(.03,.16),(.24,.0),(.25,.004),(.035,.17)],'navy',place(x,y,0,3.16),20); blob((x,y,3.17),(.06,.06,.07),'glowlamp',0,2); point(x,y,2.98,100,(1,.80,.55),.12)
def splat(x,y,s,z=.026):
    bm=bmesh.new(); n=22; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(j*math.tau/n)*(1+.35*math.sin(j*1.9+q)+.2*random.random()),y+s*math.sin(j*math.tau/n)*(1+.3*math.cos(j*1.3+q)+.2*random.random()),z)) for j in range(n)]); finish(bm,'blood')
def spy():                                         # the little television for people who are dead. Its screen looks along -y
    box(-.23,.23,-.13,.14,0,.33,'red2',.03); box(-.215,.14,-.15,-.12,.035,.295,'dark',.02); box(-.13,.13,-.02,.02,.33,.39,'dark',.012); [lathe([(.022,0),(.024,.012),(.012,.018)],'metal',M.Translation((.185,-.125,z))@M.Rotation(R,4,'X'),12) for z in(.24,.17)]; [box(.155,.215,-.136,-.126,.06+k*.02,.068+k*.02,'dark',0) for k in range(4)]
    [tube([V((0,.04,.33)),V((s*.17,.07,.56))],.004,'metal',5) for s in(-1,1)]; [blob((s*.17,.07,.56),(.010,.010,.010),'metal',0,1) for s in(-1,1)]; [blob((s*.17,0,-.01),(.03,.03,.02),'dark',0,1) for s in(-1,1)]
solo('spytv',spy)
splat(-5.2,3.3,.45,.006); splat(-4.8,-.4,.3,.006); splat(-4.6,-3.4,.38,.006); splat(1.1,.7,.34)
export('hub')
