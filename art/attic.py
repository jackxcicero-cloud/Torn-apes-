"""The attic: the spirit board, the summoning circle, and the mouth of a blanket fort that is bigger on the inside.
usage: python attic.py TEXTURES OUTDIR SAMPLES. y runs into the fort."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
import random
random.seed(23); kit.SEG=1; kit.TINY=.004
WX,EX,SY,NYY=-6.4,6.4,-4.6,6.4; Y0=4.4; WALL=1.35; RIDGE=5.4; SL=(RIDGE-WALL)/EX
setup(WALL,[(WX,EX,SY,NYY)],1,[(0,.12,'wood',.02)])
wall(WX-.2,WX,SY,NYY,0,WALL,'plank'); wall(EX,EX+.2,SY,NYY,0,WALL,'plank'); sheet((WX,EX,SY,NYY),0,'oldwood' if os.path.exists(f'{TEX}/oldwood.jpg') else 'wood'); slab(WX-.3,EX+.3,SY-.3,NYY+.3,-.3,0)
def poly(m,pts,flip=False):
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new(p) for p in pts]); bm.normal_update()
    if flip: f.normal_flip()
    finish(bm,m)
poly('plank',[(WX,SY,0),(WX,SY,WALL),(0,SY,RIDGE),(EX,SY,WALL),(EX,SY,0)]); poly('plank',[(EX,NYY,0),(EX,NYY,WALL),(0,NYY,RIDGE),(WX,NYY,WALL),(WX,NYY,0)]); col(WX,EX,SY-.3,SY,0,6); col(WX,EX,NYY,NYY+.3,0,6)
for s in(-1,1):
    e=EX*s; poly('plank',[(e,SY,WALL),(0,SY,RIDGE),(0,NYY,RIDGE),(e,NYY,WALL)],s<0)
    for k in range(8): x=EX*(k+.5)/8; z=RIDGE-SL*x; col(*sorted((s*EX*k/8,s*EX*(k+1)/8)),SY,NYY,z,z+.5)
    for k in range(7):                                          # rafters
        y=SY+.5+k*(NYY-SY-1)/6; L=math.hypot(EX,RIDGE-WALL); box(-L/2,L/2,-.05,.05,-.16,0,'wood',.004,M.Translation((s*EX/2,y,(WALL+RIDGE)/2))@M.Rotation(s*math.atan(SL),4,'Y'))
box(-.10,.10,SY,NYY,RIDGE-.34,RIDGE-.1,'wood',.004)
for k in range(3): y=SY+1.6+k*3.6; box(-4.2,4.2,y-.06,y+.06,3.45,3.62,'wood',.004)
def cloth(p0,p1,z,m,seed,two=True):                               # a blanket hung from a line: folds that get deeper lower down, a wavy hem
    p0,p1=V((*p0,0)),V((*p1,0)); d=(p1-p0); L=d.length; d/=L; n=V((-d.y,d.x,0)); a,b=14,7; bm=bmesh.new(); S=[]
    for s in(-1,1):
        g=[]
        for i in range(a+1):
            u=i/a; r=[]
            for k in range(b+1): w=k/b; t=z*(1-w)+(.012+.018*math.sin(u*9+seed))*w; off=(.010+.045*w)*math.sin(u*L*8.5+seed*1.7+w*1.2)+.02*w*math.sin(u*21+seed); q=p0+d*(u*L)+n*(off+s*.011)+V((0,0,t-(.05*math.sin(math.pi*u))*(1-w))); r.append(bm.verts.new(q))
            g.append(r)
        S.append(g)
        for i in range(a):
            for k in range(b): f=(g[i][k],g[i+1][k],g[i+1][k+1],g[i][k+1]); bm.faces.new(f if s<0 else f[::-1])
    for k in range(b):
        for i in(0,a): f=(S[0][i][k],S[0][i][k+1],S[1][i][k+1],S[1][i][k]); bm.faces.new(f if i==0 else f[::-1])
    for i in range(a): bm.faces.new((S[0][i][b],S[0][i+1][b],S[1][i+1][b],S[1][i][b]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,m,None,0,True)
def fairy(p,q,n,sag=.12):                                        # strings of little lights
    p,q=V(p),V(q); P=[p.lerp(q,t/12)+V((0,0,-sag*math.sin(math.pi*t/12))) for t in range(13)]; tube(P,.005,'dark',5)
    for k in range(n): t=(k+.5)/n*12; i=int(t); c=P[i].lerp(P[min(12,i+1)],t-i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.019); bm.transform(M.Translation(c-V((0,0,.02)))); finish(bm,'glowwarm',None,0,True)
def pillow(x,y,z,s,m,r):
    bm=bmesh.new(); N=8
    for q in(-1,1):
        g=[[bm.verts.new((s*(u/N-.5)*1.5*(1-.06*math.sin(math.pi*v/N)),s*(v/N-.5)*(1-.06*math.sin(math.pi*u/N)),q*s*.20*(max(0,math.sin(math.pi*u/N)*math.sin(math.pi*v/N)))**.42)) for v in range(N+1)] for u in range(N+1)]
        for u in range(N):
            for v in range(N): f=(g[u][v],g[u+1][v],g[u+1][v+1],g[u][v+1]); bm.faces.new(f if q>0 else f[::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004); finish(bm,m,M.Translation((x,y,z))@M.Rotation(r,4,'Z')@M.Rotation(random.uniform(-.25,.25),4,'X'),0,True)
# ---- the mouth of the fort: blankets hung from a line right across the room, and a low way in that is only dark
CL=['quilt','red2','blue2','teal','yellow2','moss','tentr']; line=2.35; tube([(WX,Y0,line+.1),(0,Y0,line),(EX,Y0,line+.1)],.012,'dark',6)
for k in range(8):
    a,b=WX+k*1.6,WX+(k+1)*1.6
    if k in(3,4): a,b=(a,-.62) if k==3 else (.62,b)
    cloth((a,Y0+.05*(k%2)),(b,Y0+.05*(k%2)),line,CL[k%7],k*3+1); col(a,b,Y0-.08,Y0+.12,0,2.5)
bm=bmesh.new(); f=bm.faces.new([bm.verts.new(q) for q in((-.95,Y0-.05,1.35),(.95,Y0-.05,1.35),(.75,Y0-.02,line+.04),(-.75,Y0-.02,line+.04))]); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=7,use_grid_fill=True)
for v in bm.verts: v.co.y+=.05*math.sin(v.co.x*9); v.co.z-=.10*(1-abs(v.co.x))*(line-v.co.z)
bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=.02); finish(bm,'quilt',None,0,True); box(-.95,.95,Y0+.5,Y0+.56,0,2.2,'dark'); col(-.95,.95,Y0+.1,Y0+.5,0,2.5)
for s in(-1,1): tube([(s*.66,Y0-.02,1.5),(s*.60,Y0-.05,1.0),(s*.66,Y0-.07,.5),(s*.58,Y0-.05,.02)],lambda t:.05+.05*abs(math.sin(t*4+1)),'tentr',9)
point(0,Y0+.3,.5,1.2,(1,.12,.06),.1); anchor('mouth',place(0,Y0))
for a,b,z in(((WX+.2,-2.2),(EX-.2,-2.0),2.6),((WX+.2,2.6),(EX-.2,2.4),2.7)): fairy((*a,z),(*b,z),16,.35)
for x,y,s,m,r in((-2.3,3.6,.62,'red2',.3),(-3.0,3.3,.6,'blue2',1.2),(2.5,3.5,.64,'quilt',2),(3.2,3.0,.6,'yellow2',.4),(2.4,2.7,.6,'teal',1),(-1.4,3.7,.55,'moss',2.4),(4.2,3.5,.6,'plush',.2)): pillow(x,y,.12,s,m,r)
# ---- the landing: the stairs came up behind you; the circle and the board
for a,b,c_ in((2.05,2.12,72),(1.42,1.47,60)):
    bm=bmesh.new(); r=[(bm.verts.new((a*math.cos(t),a*math.sin(t),.006)),bm.verts.new((b*math.cos(t),b*math.sin(t),.006))) for t in[k*math.tau/c_ for k in range(c_)]]; [bm.faces.new((p[0],p[1],q[1],q[0])) for p,q in zip(r,r[1:]+r[:1])]; bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); [f.normal_flip() for f in bm.faces if f.normal.z<0]; finish(bm,'white')
star=[(1.42*math.sin(k*math.tau*3/7),1.42*math.cos(k*math.tau*3/7)) for k in range(8)]
for (x,y),(u,v) in zip(star,star[1:]): L=math.dist((x,y),(u,v)); box(-L/2,L/2,-.018,.018,.003,.007,'white',0,place((x+u)/2,(y+v)/2,math.atan2(v-y,u-x)))
for k in range(7):                                               # candles on the points, and scratched marks between the rings
    t=k*math.tau/7; x,y=1.76*math.sin(t),1.76*math.cos(t); h=.10+.05*(k*5%4); lathe([(.075,0),(.085,.012),(.05,.02),(.034,.03),(.032,h),(.020,h+.004)],'cream',place(x,y),14); lathe([(.003,h),(.011,h+.02),(.008,h+.045),(.001,h+.07)],'glowfire',place(x,y),8); point(x,y,h+.12,3.2,(1,.42,.12),.03)
    t+=math.pi/7
    for q in range(3): box(-.05+q*.04,-.036+q*.04,-.10,.10,.003,.007,'white',0,place(1.76*math.sin(t),1.76*math.cos(t),-t+q*.6))
B=bx(place(0,0)); B(-.42,.42,-.30,.30,.10,.125,m='oak',b=.01); [B(*sorted((s*.40,s*.32)),*sorted((t*.28,t*.20)),0,.10,m='wood',b=.006) for s in(-1,1) for t in(-1,1)]; col(-.42,.42,-.30,.30,0,.125); anchor('board',place(0,0,0,.127))
anchor('rise',place(0,2.9)); anchor('stairs',place(0,SY+.5)); [anchor(f'seat{k}',place(1.05*math.sin(k*math.tau/8+math.pi),1.05*math.cos(k*math.tau/8+math.pi))) for k in range(8)]
box(-1.0,1.0,SY,SY+.9,0,.03,'dark',.004); box(-1.05,1.05,SY+.9,SY+.96,0,.9,'wood',.01); col(-1.05,1.05,SY+.88,SY+.98,0,.95); [box(s-.03,s+.03,SY,SY+.96,0,.9,'wood',.01) for s in(-1.05,1.05)]
for x,y,s,r in((-5.75,-3.9,.9,.12),(-4.75,-4.05,.7,.4),(-5.8,-2.85,.66,-.1),(5.75,-3.95,.9,-.12),(5.85,-2.85,.72,.3)): crate(x,y,s,r)
for x,y,z,r in((-5.7,-3.9,.9,.4),(5.7,-3.95,.9,.2),(4.7,-4.15,0,.1),(4.75,-4.12,.4,.3),(-3.8,-4.1,0,.2),(5.85,-2.85,.72,.1)): carton(x,y,z,.6,.45,.4,r)
sofa(-5.1,.4,R,w=1.8); floorlamp(5.5,1.9,1.15,26); table(5.55,.55,R,1.1,.7,.6); chair(3.9,-2.5,2.4); floorlamp(-5.6,1.95,1.15,26)
box(-5.9,-4.3,-1.35,1.95,0,.014,'rug',.004); box(4.1,5.9,-1.9,1.9,0,.014,'rug2' if os.path.exists(f'{TEX}/rug2.jpg') else 'rug',.004)
def mattress(x,y,r,m,c):                                         # where the sleepover sleeps: a mattress, a blanket pushed aside, a pillow
    p=place(x,y,r); box(-.48,.48,-.95,.95,.015,.17,'cream',.05,p); col(x-.5,x+.5,y-.5,y+.5,0,.17)
    bm=bmesh.new(); N=14; g=[[bm.verts.new((-.56+1.12*u/N,-1.0+1.25*v/N,.232+.022*math.sin(u*1.3+v*.9+x)+.018*math.sin(v*1.7-u*.6)-(.13*max(0,abs(u/N-.5)*2-.82)/.18))) for v in range(N+1)] for u in range(N+1)]
    for u in range(N):
        for v in range(N): bm.faces.new((g[u][v],g[u+1][v],g[u+1][v+1],g[u][v+1]))
    bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=-.03); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); finish(bm,m,p,0,True); pillow(x-math.sin(r)*.68,y+math.cos(r)*.68,.27,.5,c,r)
mattress(-3.5,-1.9,.35,'quilt','blue2'); mattress(4.9,-.9,-.12,'teal','yellow2'); mattress(-2.1,-3.3,1.2,'red2','moss')
# a round window in the gable behind you, with the moon outside
zc=3.35; lathe([(.50,-.03),(.62,-.03),(.64,.05),(.50,.05),(.50,-.03)],'wood',M.Translation((0,SY+.01,zc))@M.Rotation(-R,4,'X'),36); lathe([(.0,.012),(.51,.012)],'glow',M.Translation((0,SY+.01,zc))@M.Rotation(-R,4,'X'),36)
box(-.52,.52,SY+.02,SY+.06,zc-.025,zc+.025,'wood',.004); box(-.025,.025,SY+.02,SY+.06,zc-.52,zc+.52,'wood',.004)
anchor('sign',M.Translation((0,Y0-.35,3.05))); l=bpy.data.lights.new('moon','AREA'); l.shape='DISK'; l.size=.9; l.energy=150; l.color=(.45,.6,1); o=bpy.data.objects.new('moon',l); o.location=(0,SY+.14,zc); o.rotation_euler=(1.15,0,0); sc.collection.objects.link(o)
point(0,1,4.2,30,(.35,.48,1),.6); point(-3.4,3.0,2.0,26,(1,.60,.30),.18); point(3.4,3.0,2.0,26,(1,.60,.30),.18); point(0,2.9,2.9,20,(1,.70,.45),.2)
# ---- the way up from the loft in the lobby: a pull-down stair and a hatch. Its own part, set down in the lobby by the game (bottom step at the origin, going towards -x)
def climb():
    n=9; rise=2.45; run=2.35
    for i in range(n): z=(i+1)*rise/n; x=-i*run/n; box(x-.30,x,-.42,.42,z-.05,z,'wood',.01)
    for s in(-1,1):
        bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,s*.45,z)) for x,z in((.06,0),(.06,.20),(-run-.05,rise+.02),(-run-.05,rise-.26),(-.18,0))]); bmesh.ops.solidify(bm,geom=[f],thickness=.05); finish(bm,'honey')
        tube([(-.2,s*.47,.85),(-run,s*.47,rise+.55)],.022,'wood',8); [tube([(x,s*.47,.2-x*1.02),(x,s*.47,.66-x*1.02+(-x)*-.02)],.014,'wood',6) for x in(-.25,-1.2,-2.1)]
    box(-3.15,-2.45,-.62,.62,2.40,2.45,'wood',.01); box(-3.2,-3.15,-.66,.66,2.2,3.42,'plank',.01); [box(-3.15,-2.42,*sorted((s*.66,s*.60)),2.2,3.42,'plank',.01) for s in(-1,1)]
    box(-3.14,-3.12,-.6,.6,2.45,3.38,'dark'); [box(-2.46,-2.38,*sorted((s*.74,s*.58)),2.3,3.28,'white',.02) for s in(-1,1)]; box(-2.46,-2.38,-.74,.74,3.24,3.40,'white',.02); lathe([(.0,3.05),(.05,3.08),(.05,3.13),(.0,3.16)],'glowwarm',place(-2.8,0),10)
solo('atticstair',climb)
export('attic')
