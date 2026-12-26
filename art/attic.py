"""The attic: a landing with the spirit board and the summoning circle, and past it a blanket fort the size of the whole house.
usage: python attic.py TEXTURES OUTDIR SAMPLES. y runs into the fort. The fort is a maze of 1.7 m squares with cloth walls and low blanket roofs."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
import random
random.seed(23); kit.SEG=1; kit.TINY=.004
G=1.7; NX,NY=11,11; X0=-G*NX/2; Y0=4.6; WX=X0-.5; EX=-WX; SY=-4.6; NYY=Y0+G*NY+.5; WALL=1.35; RIDGE=5.4; SL=(RIDGE-WALL)/EX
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
    for k in range(15):                                          # rafters
        y=SY+.5+k*(NYY-SY-1)/14; L=math.hypot(EX,RIDGE-WALL); box(-L/2,L/2,-.05,.05,-.16,0,'wood',.004,M.Translation((s*EX/2,y,(WALL+RIDGE)/2))@M.Rotation(s*math.atan(SL),4,'Y'))
box(-.10,.10,SY,NYY,RIDGE-.34,RIDGE-.1,'wood',.004)
for k in range(5): y=SY+1.4+k*5.4; box(-4.2,4.2,y-.06,y+.06,3.45,3.62,'wood',.004)
# ---- the maze
E=set(); seen={(5,0)}; st=[(5,0)]
while st:
    c=st[-1]; n=[(c[0]+a,c[1]+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=c[0]+a<NX and 0<=c[1]+b<NY and (c[0]+a,c[1]+b) not in seen]
    if not n: st.pop(); continue
    d=random.choice(n); seen.add(d); E.add(frozenset((c,d))); st.append(d)
DEN=[(5,5),(4,5),(6,5),(5,4),(5,6),(4,4),(6,4),(4,6),(6,6)]              # the big middle room where everybody can meet
for a in DEN:
    for b in DEN:
        if abs(a[0]-b[0])+abs(a[1]-b[1])==1: E.add(frozenset((a,b)))
R2=[((1,1),(2,1),(1,2),(2,2)),((8,8),(9,8),(8,9),(9,9)),((1,8),(1,9),(2,8),(2,9)),((8,1),(9,1),(8,2),(9,2))]          # four small dens
for r in R2:
    for a in r:
        for b in r:
            if abs(a[0]-b[0])+abs(a[1]-b[1])==1: E.add(frozenset((a,b)))
deg=lambda c:sum(frozenset((c,(c[0]+a,c[1]+b))) in E for a,b in((1,0),(-1,0),(0,1),(0,-1)))
for i in range(NX):                                              # no dead ends to be cornered in, and plenty of loops
    for j in range(NY):
        c=(i,j); n=[(i+a,j+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if 0<=i+a<NX and 0<=j+b<NY and frozenset((c,(i+a,j+b))) not in E]
        if n and (deg(c)==1 or random.random()<.13): E.add(frozenset((c,random.choice(n))))
CX=lambda i:X0+G*(i+.5); CY=lambda j:Y0+G*(j+.5)
big={c:2.35 for c in DEN}; big.update({c:1.95 for r in R2 for c in r}); roof=lambda c:big.get(c,1.62)
CL=[m for m in('quilt','red2','blue2','teal','yellow2','moss','plush','velvet','shag','white') if os.path.exists(f'{TEX}/{m}.jpg')]; pick=lambda i,j,k=0:CL[(i*7+j*3+k*5)%len(CL)]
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
    finish(bm,m,None,0,True)
def tent(i,j,z,m,seed):                                          # one sagging sheet of roof
    bm=bmesh.new(); N=8; g=[]
    for s in(0,.022):
        q=[[bm.verts.new((CX(i)+G*(u/N-.5)*1.03,CY(j)+G*(v/N-.5)*1.03,z+s-.17*math.sin(math.pi*u/N)*math.sin(math.pi*v/N)*(1+.25*math.sin(seed))+.010*math.sin(u*2.3+seed)*math.sin(v*2.9))) for v in range(N+1)] for u in range(N+1)]; g.append(q)
        for u in range(N):
            for v in range(N): f=(q[u][v],q[u+1][v],q[u+1][v+1],q[u][v+1]); bm.faces.new(f if s else f[::-1])
    finish(bm,m,None,0,True)
GATE=[(5,0),(1,0),(9,0)]                                          # three ways in from the landing
for i in range(NX):
    for j in range(NY):
        z=roof((i,j)); tent(i,j,z,pick(i//2,j//2,1) if (i,j) in big else pick(i,j,1),i*3+j); col(CX(i)-G/2,CX(i)+G/2,CY(j)-G/2,CY(j)+G/2,z-.02,z+.1)
        for a,b in((1,0),(0,1)):
            q=(i+a,j+b); x0,x1,y0,y1=CX(i)-G/2,CX(i)+G/2,CY(j)-G/2,CY(j)+G/2; ends=((x1,y0),(x1,y1)) if a else ((x0,y1),(x1,y1))
            if q[0]>=NX or q[1]>=NY or frozenset(((i,j),q)) not in E: h=max(z,roof(q)) if q[0]<NX and q[1]<NY else z; cloth(*ends,h,pick(i,j,a),i*5+j*2+a); col(min(ends[0][0],ends[1][0])-.05,max(ends[0][0],ends[1][0])+.05,min(ends[0][1],ends[1][1])-.05,max(ends[0][1],ends[1][1])+.05,0,h)
            elif abs(z-roof(q))>.05: h,l=max(z,roof(q)),min(z,roof(q)); bm=bmesh.new(); f=bm.faces.new([bm.verts.new((*e,k)) for e,k in((ends[0],l),(ends[1],l),(ends[1],h),(ends[0],h))]); bmesh.ops.solidify(bm,geom=[f],thickness=.02); finish(bm,pick(i,j,2))
        if i==0: cloth((CX(0)-G/2,CY(j)-G/2),(CX(0)-G/2,CY(j)+G/2),z,pick(j,4),j*3); col(X0-.05,X0+.05,CY(j)-G/2,CY(j)+G/2,0,z)
        if j==0 and (i,0) not in GATE: cloth((CX(i)-G/2,Y0),(CX(i)+G/2,Y0),z,pick(i,9),i*3+1); col(CX(i)-G/2,CX(i)+G/2,Y0-.05,Y0+.05,0,z)
for i,j in GATE:                                                 # the curtains at the way in are tied open
    for s in(-1,1): tube([(CX(i)+s*.80,Y0,1.6),(CX(i)+s*.74,Y0-.02,1.0),(CX(i)+s*.79,Y0-.03,.5),(CX(i)+s*.72,Y0-.02,.02)],lambda t:.05+.05*abs(math.sin(t*4+1)),pick(i,3),9)
for i in range(NX+1):                                            # broomsticks and poles that hold it all up
    for j in range(NY+1):
        near=[(i-a,j-b) for a in(0,1) for b in(0,1) if 0<=i-a<NX and 0<=j-b<NY]
        if not any(c==(5,5) for c in near) or True:
            inner=[c for c in near if c in DEN]
            if len(inner)==4: continue
            z=max(roof(c) for c in near); x,y=X0+G*i,Y0+G*j; lathe([(.022,0),(.022,z+.12),(.03,z+.13),(.03,z+.18)],'wood',place(x,y),8); col(x-.03,x+.03,y-.03,y+.03,0,z)
# ---- things to find: guns, darts, pillows. The game puts them on these spots
cells=[(i,j) for i in range(NX) for j in range(NY)]; random.shuffle(cells); SPOTS=[]
for k,c in enumerate([(5,4),(4,5),(6,5),(1,1),(9,9),(1,9),(9,1),(5,8),(2,5),(8,5)]): anchor(f'gun{k}',place(CX(c[0])+.35,CY(c[1])+.3,k*1.3,.10))
PIL=[]
for c in cells:
    ways=[(a,b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if frozenset((c,(c[0]+a,c[1]+b))) in E]
    if len(ways)==2 and c not in big and len(PIL)<26 and all(abs(c[0]-q[0])+abs(c[1]-q[1])>1 for q in PIL): PIL.append(c)
for k,c in enumerate(PIL):                                       # corridors that can be stuffed shut: a pile of pillows waits in the corner
    a,b=next((a,b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) if frozenset((c,(c[0]+a,c[1]+b))) in E); anchor(f'block{k}',place(CX(c[0])+a*G/2,CY(c[1])+b*G/2,R if a else 0)); anchor(f'pile{k}',place(CX(c[0])-a*.05+(.52 if b else 0),CY(c[1])-b*.05+(.52 if a else 0),0))
for k,c in enumerate([(5,5),(1,2),(9,2),(2,9),(8,9),(5,9),(0,5),(10,5),(3,3),(7,7),(3,7),(7,3)]): anchor(f'home{k}',place(CX(c[0]),CY(c[1])))
def fairy(p,q,n,sag=.12):                                        # strings of little lights
    p,q=V(p),V(q); P=[p.lerp(q,t/12)+V((0,0,-sag*math.sin(math.pi*t/12))) for t in range(13)]; tube(P,.005,'dark',5)
    for k in range(n): t=(k+.5)/n*12; i=int(t); c=P[i].lerp(P[min(12,i+1)],t-i); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.019); bm.transform(M.Translation(c-V((0,0,.02)))); finish(bm,'glowwarm',None,0,True)
for i in range(NX):
    for j in range(NY):
        if (i,j) in big or (i*3+j*5)%4==0:
            z=roof((i,j))-.07; fairy((CX(i)-.8,CY(j)-.8,z),(CX(i)+.8,CY(j)+.8,z),5); point(CX(i),CY(j),z-.35,7 if (i,j) in big else 9,random.choice([(1,.55,.22),(1,.62,.30),(1,.48,.26)]),.12)
        elif (i+j)%3==0: point(CX(i),CY(j),1.0,1.6,(.35,.45,1),.2)
for c in DEN+[q for r in R2 for q in r]: rug(CX(c[0]),CY(c[1]),G*.98,G*.98,pick(*c,3)); 
def pillow(x,y,z,s,m,r):
    bm=bmesh.new(); N=8
    for q in(-1,1):
        g=[[bm.verts.new((s*(u/N-.5)*1.5*(1-.06*math.sin(math.pi*v/N)),s*(v/N-.5)*(1-.06*math.sin(math.pi*u/N)),q*s*.20*(max(0,math.sin(math.pi*u/N)*math.sin(math.pi*v/N)))**.42)) for v in range(N+1)] for u in range(N+1)]
        for u in range(N):
            for v in range(N): f=(g[u][v],g[u+1][v],g[u+1][v+1],g[u][v+1]); bm.faces.new(f if q>0 else f[::-1])
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0004); finish(bm,m,M.Translation((x,y,z))@M.Rotation(r,4,'Z')@M.Rotation(random.uniform(-.25,.25),4,'X'),0,True)
for c in DEN+[q for r in R2 for q in r]+cells[:26]:
    for _ in range(2 if c in big else 1): a=random.choice((-1,1)); pillow(CX(c[0])+a*.60,CY(c[1])+random.choice((-1,1))*.60,.10,.40,pick(*c,random.randrange(6)),random.random()*6)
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
for x,y,s,r in((-6.8,-2.9,.9,.2),(-5.6,-3.6,.7,.5),(-6.6,-3.4,.6,.1),(6.4,-3.3,1.0,-.2),(7.4,-2.2,.75,.4),(5.2,-3.8,.6,.7)): crate(x,y,s,r)
for x,y,z,r in((-6.7,-2.95,.9,.4),(6.4,-3.3,1.0,.2),(3.9,-3.9,0,.1),(4.0,-3.85,.4,.3),(-3.8,-3.9,0,.2)): carton(x,y,z,.6,.45,.4,r)
sofa(-4.4,1.2,R*.8,w=1.8); floorlamp(5.0,1.6,1.5,16); table(6.6,.6,.3,1.1,.7,.6); chair(3.6,-2.2,2.4)
anchor('sign',M.Translation((0,Y0-.09,1.95))); l=bpy.data.lights.new('moon','AREA'); l.shape='RECTANGLE'; l.size=1.6; l.size_y=1.4; l.energy=130; l.color=(.45,.6,1); o=bpy.data.objects.new('moon',l); o.location=(-3.6,SY+.2,3.0); o.rotation_euler=(1.25,0,-.3); sc.collection.objects.link(o)
for y in(8,16,22): point(0,y,4.3,38,(.35,.48,1),.6)
# ---- walking routes: one point per square, joined where there is no blanket between
anchors['_']=[0]*16; del anchors['_']; idx=lambda i,j:i*NY+j; pts=[[round(CX(i),2),round(CY(j),2)] for i in range(NX) for j in range(NY)]; ed=[[idx(*sorted(e)[0]),idx(*sorted(e)[1])] for e in map(tuple,sorted(map(sorted,E)))]; n=len(pts)
extra=[[CX(i),Y0-1.0] for i,_ in GATE]+[[0,2.7],[0,-3.0],[-3,0],[3,0],[-2.4,2.6],[2.4,2.6]]; pts+=[[round(a,2),round(b,2)] for a,b in extra]; ed+=[[idx(5,0),n],[idx(1,0),n+1],[idx(9,0),n+2],[n,n+3],[n+3,n+7],[n+3,n+8],[n+7,n+1],[n+8,n+2],[n+7,n+5],[n+8,n+6],[n+5,n+4],[n+6,n+4]]
open(f'{OUT}/attic_nav.js','w').write('NAV.attic = new Nav('+json.dumps([[a,-b] for a,b in pts],separators=(',',':'))+',\n  '+json.dumps(ed,separators=(',',':'))+');\n'); print('blocks',len(PIL),'edges',len(E),flush=True)
export('attic')
