"""The play place: three floors of foam, nets, tubes and slides, for Be the Monster. usage: LM=3072 python play.py TEXDIR OUTDIR SAMPLES
Nets and soft foam panels are not baked in. They go into play.json as a list, because the monster can break them."""
from kit import *
import kit
kit.SEG,kit.TINY=1,.02; SCALE.update(foamg=1.4,foamp=1.4,mats=1.2,carpet=3.2,balls=1.6)
if not SPP:                                         # only the plan is wanted: make no shapes
    kit.finish=finish=lambda bm,*a,**k:bm.free(); kit.lathe=lathe=lambda *a,**k:None
rnd=random.Random(int(__import__('os').environ.get('SEED',11))); random.seed(5); H9=7.8
HALL=(-33,33,-27,18); WK=(-2,2,-36,-31.5); ROOM=[HALL,WK]; DOOR=[]          # the whole building is the play place. WK is where the monster waits, shut away from it
setup(H9,ROOM,len(ROOM)); walls(ROOM,DOOR,0,H9,2.6,m='navy')
sheet(HALL,0,'mats'); sheet(HALL,H9,'navy',True); sheet(WK,0,'floor'); sheet(WK,4.2,'ceil',True); slab(*WK,4.2,4.4); box(-2,2,-31.52,-31.5,0,4.2,'cream',0)
F4=['red2','blue2','yellow2','foamg','foamp','teal']; BR=[]; SLIDES=[]; PTS=[]
def pad(x0,x1,y0,y1,z0,z1,m,solid=True):
    box(x0,x1,y0,y1,z0,z1,m,.03)
    if solid: col(x0,x1,y0,y1,z0,z1)
# ---- the frame: 22 by 15 cells of 3 metres, three floors, wall to wall. OPEN are the tall spaces in it for the slides, trampolines and ball pit
NX,NY,C_,X0,Y0,LV=22,15,3.0,-33.,-27.,[0,2.5,5.0]; TOPZ=7.4; cx=lambda i:X0+C_*(i+.5); cy=lambda j:Y0+C_*(j+.5)
OPEN=[(7,14,0,4),(0,3,3,6),(0,3,10,14),(18,21,3,7),(18,21,10,14),(7,15,13,14)]; is_open=lambda i,j:any(a<=i<=b and c<=j<=d for a,b,c,d in OPEN)
IN=[(i,j) for i in range(NX) for j in range(NY) if not is_open(i,j)]; INS=set(IN)
STAIR=[(0,'x',5,6,6,1),(0,'x',15,16,11,-1),(1,'x',10,11,6,1),(1,'x',10,11,11,-1),(0,'x',1,2,1,1),(0,'x',19,20,1,-1),(1,'x',19,20,9,-1),(1,'x',1,2,8,1)]             # level, axis, first and last cell, row, direction up
solid_=[set() for _ in LV]; hole=[set() for _ in LV]
for l,_,a,b,j,d in STAIR:
    for i in range(a,b+1): solid_[l].add((i,j)); hole[l+1].add((i,j))
MOUTH={(2,'W',4,10):'tube',(1,'E',17,6):'tube',(1,'N',7,12):'tube',(2,'S',10,5):'wide',(2,'S',11,5):'wide',(1,'E',17,11):'wide',(2,'N',14,12):'tube'}
KEEP={(l,i,j) for l,_,i,j in MOUTH}|{(s[0]+1,(s[3]+1 if s[5]>0 else s[2]-1),s[4]) for s in STAIR}
def brk(t,k,x,y,z): BR.append([t,k,round(x,3),round(y,3),z,rnd.randrange(6)])
def edge(kind,axis,x,y,z):                          # a wall between two cells. axis: which way the wall runs
    P=(lambda u0,u1,w0,w1,z0,z1,m:pad(x+u0,x+u1,y+w0,y+w1,z+z0,z+z1,m)) if axis=='x' else (lambda u0,u1,w0,w1,z0,z1,m:pad(x+w0,x+w1,y+u0,y+u1,z+z0,z+z1,m)); m=rnd.choice(F4)
    if kind=='w': P(-1.4,1.4,-.08,.08,0,2.28,m)
    if kind=='n': brk('n',axis,x,y,z)
    if kind=='f': brk('f',axis,x,y,z)
    if kind=='c':                                   # a small door. The monster just fits
        s=rnd.choice([-.6,0,.6]); P(-1.4,s-.6,-.08,.08,0,2.28,m); P(s+.6,1.4,-.08,.08,0,2.28,m); P(s-.6,s+.6,-.08,.08,1.76,2.28,m); t=rnd.choice(F4); P(s-.67,s-.6,-.11,.11,0,1.83,t); P(s+.6,s+.67,-.11,.11,0,1.83,t); P(s-.67,s+.67,-.11,.11,1.76,1.83,t)
    if kind=='a': P(-1.4,1.4,-.10,.10,1.98,2.28,m)
def level(l):
    z=LV[l]; cells=[c for c in IN if c not in solid_[l]]; E=[]
    for i,j in cells:
        if (i+1,j) in cells: E.append(((i,j),(i+1,j),'y',X0+C_*(i+1),cy(j)))
        if (i,j+1) in cells: E.append(((i,j),(i,j+1),'x',cx(i),Y0+C_*(j+1)))
    rnd.shuffle(E); par={c:c for c in cells}; stay=lambda c:c in hole[l]
    def top(c):
        while par[c]!=c: c=par[c]
        return c
    for a,b,ax,x,y in E:
        if stay(a) or stay(b):                      # around an opening in the floor: nets, except where the stairs come out
            st=[s for s in STAIR if s[0]==l-1 and ((s[2] if s[5]<0 else s[3])+(s[5]),s[4]) in(a,b) and (s[2] if s[5]<0 else s[3],s[4]) in(a,b)]
            if not st and not(stay(a) and stay(b)): brk('n',ax,x,y,z)
            continue
        A,B=top(a),top(b)
        if A!=B: par[A]=B; edge(rnd.choices('oa',(.6,.4))[0],ax,x,y,z)
        else: edge(rnd.choices('oanfcw',(.10,.06,.27,.24,.18,.15))[0],ax,x,y,z)
    for i,j in cells:                               # sides that look into a tall space. The building's own walls are padded further down
        for s,n,ax,x,y in(('W',(i-1,j),'y',X0+C_*i,cy(j)),('E',(i+1,j),'y',X0+C_*(i+1),cy(j)),('S',(i,j-1),'x',cx(i),Y0+C_*j),('N',(i,j+1),'x',cx(i),Y0+C_*(j+1))):
            if n in INS or not(0<=n[0]<NX and 0<=n[1]<NY): continue
            k=MOUTH.get((l,s,i,j))
            if k=='tube':
                P=(lambda u0,u1,z0,z1:pad(x+u0,x+u1,y-.08,y+.08,z+z0,z+z1,'blue2')) if ax=='x' else (lambda u0,u1,z0,z1:pad(x-.08,x+.08,y+u0,y+u1,z+z0,z+z1,'blue2')); P(-1.4,-.72,0,2.28); P(.72,1.4,0,2.28); P(-.72,.72,1.76,2.28)
            elif k: pass
            elif l==0: edge(rnd.choices('anfcw',(.40,.26,.12,.14,.08))[0],ax,x,y,z)
            else: edge(rnd.choices('nfw',(.64,.14,.22))[0],ax,x,y,z)
    if l:
        for i,j in IN:
                if (i,j) in hole[l]: continue
                x,y=cx(i),cy(j); near=any(abs(i-a)<=1 and j==q for a,q in hole[l]) or (l,i,j) in KEEP or (i,j) in solid_[l]; t='p' if near else rnd.choices('pnf',(.72,.18,.10))[0]
                if t=='p': box(x-1.44,x+1.44,y-1.44,y+1.44,z-.2,z,rnd.choice(F4),.03); slab(x-1.5,x+1.5,y-1.5,y+1.5,z-.2,z)
                else: brk(t,'z',x,y,z)
    PTS.extend((cx(i),cy(j),z) for i,j in cells if (i,j) not in hole[l])
for l in(0,1,2): level(l)
NODE={(i+a,j+b) for i,j in IN for a in(0,1) for b in(0,1)}
for i,j in sorted(NODE): x,y=X0+C_*i,Y0+C_*j; lathe([(.085,0),(.085,TOPZ)],F4[(i*2+j)%5],place(x,y),8); col(x-.07,x+.07,y-.07,y+.07,0,TOPZ)          # padded posts and the bars between them
def bar(a,b,m='metal'): tube([a,b],.03,m,6)
def runs(ok,n):
    o=[]; a=None
    for k in range(n+1):
        if k<n and ok(k): a=k if a is None else a
        elif a is not None: o.append((a,k)); a=None
    return o
for z in(2.4,4.9,TOPZ-.05):
    for j in range(1,NY):
        for a,b in runs(lambda i:(i,j) in INS or (i,j-1) in INS,NX): bar((X0+C_*a,Y0+C_*j,z),(X0+C_*b,Y0+C_*j,z))
    for i in range(1,NX):
        for a,b in runs(lambda j:(i,j) in INS or (i-1,j) in INS,NY): bar((X0+C_*i,Y0+C_*a,z),(X0+C_*i,Y0+C_*b,z))
for l,_,a,b,j,d in STAIR:
    lo,hi=(X0+C_*a+.4,X0+C_*(b+1)) if d>0 else (X0+C_*(b+1)-.4,X0+C_*a); stairs('x',cy(j)-1.4,cy(j)+1.4,lo,hi,LV[l],LV[l+1],F4[l+1],F4[4-l])
# ---- things to ride: a hollow tube or an open slide along a curve
def curve(P,n=26):                                  # smooth line through points
    P=[V(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; o=[]
    for k in range(1,len(Q)-2):
        for s in range(max(3,n//(len(P)-1))): t=s/max(3,n//(len(P)-1)); a,b,c,d=Q[k-1:k+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o+[P[-1]]
def ride(P,kind,m,w=.72):
    L=curve(P,34); bm=bmesh.new(); R_=[]; n=14
    for k,p in enumerate(L):
        d=(L[min(k+1,len(L)-1)]-L[max(k-1,0)]).normalized(); s=V((d.y,-d.x,0)).normalized() if abs(d.z)<.98 else V((1,0,0)); u=s.cross(d)
        if u.z<0: u=-u
        if kind=='tube': pr=[(w*math.cos(a*math.tau/n),w*math.sin(a*math.tau/n)+w-.05) for a in range(n)]
        else: pr=[(-w-.10,.55),(-w-.10,-.12),(w+.10,-.12),(w+.10,.55),(w,.55),(w-.03,.06),(-w+.03,.06),(-w,.55)]
        R_.append([bm.verts.new(p+s*a+u*b) for a,b in pr])
    for A,B in zip(R_,R_[1:]):
        for i in range(len(A)): bm.faces.new((A[i],A[(i+1)%len(A)],B[(i+1)%len(A)],B[i]))
    if kind=='tube':
        inner=[f.copy() for f in bm.faces[:]]
        for f in inner: f.normal_flip()
    bm.normal_update()
    if kind!='tube': bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    finish(bm,m,None,0,kind=='tube')
    if kind=='tube':
        for k in range(0,len(L),6):
            d=(L[min(k+1,len(L)-1)]-L[max(k-1,0)]).normalized(); q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); up_=V((0,0,1))-d*d.z; up_=up_.normalized() if up_.length>.2 else V((0,0,0)); lathe([(w,-.05),(w+.07,-.05),(w+.07,.05),(w,.05)],'dark',M.Translation(L[k]+up_*(w-.05))@q,14)
    for k in range(3,len(L)-2,2):
        p=L[k]
        if math.dist(p[:2],L[0][:2])<1.15 and L[0].z-p.z<.8: continue      # leave the way in open
        col(p.x-w*.8,p.x+w*.8,p.y-w*.8,p.y+w*.8,max(0,p.z-.1),p.z+(1.3 if kind=='tube' else .45))
    for k in range(5,len(L)-5,7):
        p=L[k]; tube([(p.x,p.y,0),(p.x,p.y,p.z-.05)],.05,'metal',6) if p.z>.8 else 0
    SLIDES.append(dict(kind=kind,pts=[[round(p.x,2),round(p.y,2),round(p.z,2)] for p in L])); e=L[-1]; f=(L[-1]-L[-3]).normalized(); c_=e+f*1.0; box(c_.x-1.2,c_.x+1.2,c_.y-1.2,c_.y+1.2,0,.08,'blue2' if m!='blue2' else 'red2',.03); slab(c_.x-1.2,c_.x+1.2,c_.y-1.2,c_.y+1.2,0,.08)
s_=lambda j:-12+C_*(j+.5)          # rows counted from the middle block
ride([(-21,4.5,5.02),(-23.2,4.5,4.7),(-25.4,5.4,3.9),(-26.6,7.5,3.0),(-26.4,9.8,2.0),(-27.4,11.8,1.0),(-28.3,13.2,.35),(-28.9,14.2,.12)],'tube','red2')
ride([(21,s_(1),2.52),(22.8,s_(1),2.3),(24.4,-8.8,1.5),(24.8,-10.8,.6),(24.8,-12.4,.12)],'tube','yellow2')
ride([(-10.5,12,2.52),(-10.5,13.4,2.35),(-10.5+1.4,14.8,1.6),(-10.5+3.4,15.4,.7),(-10.5+5.0,15.4,.12)],'tube','foamg')
ride([(10.5,12,5.02),(10.5,13.6,4.7),(10.5-1.6,15.2,3.9),(10.5-4,15.8,2.7),(10.5-6.4,15.6,1.4),(10.5-8.2,15.2,.5),(10.5-9.4,15.0,.12)],'tube','foamp')
for i in(6,7): xx=-21+C_*(i+.5); ride([(xx,-12,5.02),(xx,-13.4,4.6),(xx,-15,3.0),(xx,-16.2,2.5),(xx,-17.8,.9),(xx,-18.8,.62)],'wide','yellow2' if i==6 else 'red2',1.15)
ride([(21,s_(6),2.52),(22.4,s_(6),2.2),(24.2,s_(6),1.1),(25.6,s_(6),.3),(26.4,s_(6),.12)],'wide','blue2',1.1)
# ---- the ball pit under the big slides
bx0,bx1,by0,by1=-9.5,9.5,-24.5,-16.6; PIT=[bx0,bx1,by0,by1]
for q in((bx0-.35,bx0,by0-.35,by1+.35),(bx1,bx1+.35,by0-.35,by1+.35),(bx0,bx1,by0-.35,by0),(bx0,-6.2,by1,by1+.35),(-4.6,-3.2,by1,by1+.35),(3.2,4.6,by1,by1+.35),(6.2,bx1,by1,by1+.35)): pad(*q,0,.62,F4[int(abs(q[0]*3+q[2]))%5])
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=38,y_segments=16,size=1)
for v in bm.verts: v.co=V((v.co.x*(bx1-bx0)/2,(by0+by1)/2+v.co.y*(by1-by0)/2,.42+.05*math.sin(v.co.x*17+v.co.y*5)+.04*math.sin(v.co.y*13-v.co.x*7)))
finish(bm,'balls',None,0,True)
# ---- trampolines, west
TRAMP=[]
for x,y in((-29.6,-9),(-24.6,-9),(-29.6,-15),(-24.6,-15)):
    TRAMP.append([x-1.5,x+1.5,y-1.5,y+1.5]); box(x-1.5,x+1.5,y-1.5,y+1.5,.30,.34,'dark',0); slab(x-1.95,x+1.95,y-1.95,y+1.95,0,.34)
    for q in((-1.95,1.95,-1.95,-1.5),(-1.95,1.95,1.5,1.95),(-1.95,-1.5,-1.5,1.5),(1.5,1.95,-1.5,1.5)): box(x+q[0],x+q[1],y+q[2],y+q[3],0,.40,F4[int(x+y)%4],.04)
    PTS.append((x,y,.34))
# ---- foam cubes to hide behind, in the tall spaces
for x,y,s,z in((-31.8,4.4,1.2,0),(-31.6,5.8,1.3,0),(-31.8,5.0,1.0,1.3),(-23,15.6,1.3,0),(-24.6,16.6,1.2,0),(-22.6,8.4,1.1,0),(30.6,16.2,1.3,0),(31.8,14.8,1.2,0),(31.2,16.4,1.0,1.3),(23,15.4,1.2,0),(24.4,16.6,1.1,0),(22.6,4.2,1.1,0),(31.6,4.4,1.2,0),(22.6,-16.6,1.2,0),(31.7,-4.4,1.3,0),(30.3,-4.2,1.1,0),(4.2,17,1.2,0),(-.6,12.9,1.1,0),(-2,17,1.2,0),(13.8,16.8,1.2,0),(-11,-14.2,1.2,0),(11,-14.4,1.2,0),(0,-13.6,1.0,0)):
    p=place(x,y,rnd.uniform(-.25,.25),z); box(-s/2,s/2,-s/2,s/2,0,s,rnd.choice(F4),.05,p); pcol(place(x,y,0,z),-s/2,s/2,-s/2,s/2,0,s)
def bag(x,y,m): lathe([(.05,.55),(.24,.6),(.27,.8),(.27,1.9),(.24,2.1),(.05,2.15)],m,place(x,y),14); tube([(x,y,2.1),(x,y,TOPZ)],.02,'dark',5); col(x-.2,x+.2,y-.2,y+.2,.55,2.15)
for k in range(9): bag(27.6+1.9*(k%3)+(.8 if k//3%2 else 0)-.4,-14.6+2.3*(k//3),F4[k%5])
# ---- soft walls all the way round, bottom to top
for k in range(22):
    for r_ in range(3): x=X0+C_*k; z=[0,2.5,5.0][r_]; m=F4[(k*2+r_)%6]; m2=F4[(k+r_*2+1)%6]; box(x+.05,x+2.95,-27,-26.9,z+.03,z+2.42,m,.03); box(x+.05,x+2.95,17.9,18,z+.03,z+2.42,m2,.03)
for k in range(15):
    for r_ in range(3): y=Y0+C_*k; z=[0,2.5,5.0][r_]; m=F4[(k*2+r_+1)%6]; m2=F4[(k+r_*2)%6]; box(-33,-32.9,y+.05,y+2.95,z+.03,z+2.42,m,.03); box(32.9,33,y+.05,y+2.95,z+.03,z+2.42,m2,.03)
for x0,x1,y0,y1 in((-33,33,-27,-26.9),(-33,33,17.9,18),(-33,-32.9,-27,18),(32.9,33,-27,18)): col(x0,x1,y0,y1,0,TOPZ)
# ---- where the monster waits
def smear(x,y,z,s,wall=False):
    bm=bmesh.new(); n=30; q=random.random()*9; bm.faces.new([bm.verts.new((x+r*math.cos(t),-31.512,z+r*1.3*math.sin(t)) if wall else (x+r*math.cos(t),y+r*math.sin(t),.006)) for t,r in((k*math.tau/n,s*(.6+.25*math.sin(k*1.7+q)+.3*random.random())) for k in range(n))]); finish(bm,'blood')
for q in((-1.15,0,1.2,.3),(1.2,0,1.75,.22),(1.05,0,.8,.16),(-.75,0,.7,.1)): smear(*q,True)
smear(.3,-34.3,0,.7); smear(1.2,-32.6,0,.35); smear(-1.2,-33,0,.25)
box(-1.9,.2,-35.95,-35.1,.32,.42,'metal',.02); box(-1.85,.15,-35.9,-35.15,.42,.56,'cream',.04); col(-1.9,.2,-35.95,-35.1,0,.56); box(-.345,.345,-31.53,-31.5,1.225,2.135,'cream',0); blob((1.4,-35.2,.1),(.3,.22,.14),'flesh',seed=3); point(0,-33.2,3.6,16,(1,.55,.35),.1); alarm(0,-36,2.9,0,1,30)
warm,cool,pink,grn=(1,.72,.42),(.55,.75,1),(1,.3,.55),(.4,1,.5)
def dome(x,y,z,pw,c): lathe([(.36,z-.30),(.30,z-.18),(.06,z-.05)],'dark',place(x,y),16); lathe([(.26,z-.29),(.05,z-.22)],'glowwarm' if c==warm else 'glow',place(x,y),12); tube([(x,y,z-.05),(x,y,H9)],.012,'dark',4); point(x,y,z-.45,pw,c)
for x,y,pw,c in((-8,-20,260,warm),(0,-24,220,cool),(8,-20,260,warm),(0,-15,160,cool),(-27,-12,300,cool),(-27,4.5,150,pink),(-26,13,280,warm),(27,-7,260,cool),(27,-14,220,warm),(27,6,220,grn),(27,14,260,cool),(-8,15,190,warm),(3,15.5,190,cool),(12,15,190,pink)): dome(x,y,7.3,pw,c)
for l,z in((0,2.2),(1,4.7),(2,7.15)):                         # little lights hanging inside the frame
    for i,j in IN:
        if (i+j*2+l)%3 or (i,j) in solid_[l]: continue
        x,y=cx(i)-.9,cy(j)+.9; c=[warm,pink,cool,grn][(i//2+j+l)%4]; dim=rnd.random()<.2; blob((x,y,z-.05),(.055,.055,.07),'dark' if dim else 'glowwarm',0,1)
        if not dim: point(x,y,z-.2,62,c,.1)
for q in((-32.9,1.5,2.0,1,0,26),(32.9,0,2.0,-1,0,26),(-13.5,-26.9,2.0,0,1,26),(16.5,-26.9,2.0,0,1,26)): alarm(*q)
for a,b,c,d in OPEN:                                # routes through the tall spaces
    PTS+=[(X0+C_*(i+.5),Y0+C_*(j+.5),0) for i in range(a,b+1) for j in range(c,d+1)]
data=dict(breaks=BR,slides=SLIDES,pit=PIT,tramp=TRAMP); print('nets',sum(b[0]=='n' for b in BR),'foam',sum(b[0]=='f' for b in BR))
if not SPP:                                         # for the route finder everything is still whole
    for t,k,x,y,z,_ in BR:
        if k=='z': slab(x-1.5,x+1.5,y-1.5,y+1.5,z-.2,z)
        elif k=='x': col(x-1.45,x+1.45,y-.1,y+.1,z,z+2.3)
        else: col(x-.1,x+.1,y-1.45,y+1.45,z,z+2.3)
export('play'); f=f'{OUT}/play{"" if SPP else "_plan"}.json'; q=json.load(open(f)); q['play']=data
if not SPP: q['pts']=[[round(float(v),2) for v in p] for p in PTS]
json.dump(q,open(f,'w'))
