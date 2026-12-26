"""The play place: three floors of foam, nets, tubes and slides, for Be the Monster. usage: LM=3072 python play.py TEXDIR OUTDIR SAMPLES
Nets and soft foam panels are not baked in. They go into play.json as a list, because the monster can break them."""
from kit import *
import kit
kit.SEG,kit.TINY=1,.02; SCALE.update(foamg=1.4,foamp=1.4,mats=1.2,carpet=3.2,balls=1.6)
if not SPP:                                         # only the plan is wanted: make no shapes
    kit.finish=finish=lambda bm,*a,**k:bm.free(); kit.lathe=lathe=lambda *a,**k:None
rnd=random.Random(int(__import__('os').environ.get('SEED',11))); random.seed(5); H9=9.0
HALL=(-33,33,-27,18.7); ARC=(12.3,33,18.4,27); PARTY=[(-33,-21.3,19,27),(-21,-9.3,19,27),(-9,12,19,27)]; WK=(-2,2,-36,-31.5)
ROOM=[HALL,ARC,*PARTY,WK]; DOOR=[(-28.4,-25.8,18.7,19),(-16.4,-13.8,18.7,19),(-5.4,-2.8,18.7,19),(5.6,8.2,18.7,19),(-21.3,-21,21,23.2),(-9.3,-9,23,25.2)]
setup(H9,ROOM+DOOR,len(ROOM),[(0,.9,'teal',.03),(.9,1.0,'yellow2',.045)]); walls(ROOM,DOOR,0,H9,2.6,m='cream'); setup(H9,ROOM+DOOR,len(ROOM))
sheet(HALL,0,'mats'); sheet((12.3,33,18.7,27),0,'carpet'); [sheet(q,0,'check') for q in PARTY]; [sheet(q,0,'dark') for q in DOOR]; sheet(WK,0,'floor')
for q in(HALL,(12.3,33,18.7,27)): sheet(q,H9,'dark',True)
for q in PARTY+DOOR: sheet(q,3.2,'white',True); slab(*q,3.2,3.4)
sheet(WK,4.2,'ceil',True); slab(*WK,4.2,4.4)
F4=['red2','blue2','yellow2','foamg','foamp','teal']; BR=[]; SMALL=[]; SLIDES=[]; PTS=[]
def pad(x0,x1,y0,y1,z0,z1,m,solid=True):
    box(x0,x1,y0,y1,z0,z1,m,.03)
    if solid: col(x0,x1,y0,y1,z0,z1)
# ---- the frame: 14 by 8 cells of 3 metres, three floors
NX,NY,C_,X0,Y0,LV=14,8,3.0,-21.,-12.,[0,2.5,5.0]; TOPZ=7.4; cx=lambda i:X0+C_*(i+.5); cy=lambda j:Y0+C_*(j+.5)
STAIR=[(0,'x',1,2,1,1),(0,'x',11,12,6,-1),(1,'x',6,7,1,1),(1,'x',6,7,6,-1)]             # level, axis, first and last cell, row, direction up
solid_=[set() for _ in LV]; hole=[set() for _ in LV]
for l,_,a,b,j,d in STAIR:
    for i in range(a,b+1): solid_[l].add((i,j)); hole[l+1].add((i,j))
MOUTH={(2,'W',5):'tube',(1,'E',1):'tube',(1,'N',3):'tube',(2,'S',6):'wide',(2,'S',7):'wide',(1,'E',6):'wide',(2,'N',10):'tube'}; BRIDGE={(1,'E',4),(1,'W',4)}
GATE={(0,'S',1),(0,'S',5),(0,'S',8),(0,'S',12),(0,'N',2),(0,'N',6),(0,'N',11),(0,'W',2),(0,'W',6),(0,'E',3),(0,'E',5)}
def brk(t,k,x,y,z): BR.append([t,k,round(x,3),round(y,3),z,rnd.randrange(6)])
def edge(kind,axis,x,y,z):                          # a wall between two cells. axis: which way the wall runs
    P=(lambda u0,u1,w0,w1,z0,z1,m:pad(x+u0,x+u1,y+w0,y+w1,z+z0,z+z1,m)) if axis=='x' else (lambda u0,u1,w0,w1,z0,z1,m:pad(x+w0,x+w1,y+u0,y+u1,z+z0,z+z1,m)); m=rnd.choice(F4)
    if kind=='w': P(-1.4,1.4,-.08,.08,0,2.28,m)
    if kind=='n': brk('n',axis,x,y,z)
    if kind=='f': brk('f',axis,x,y,z)
    if kind=='c':                                   # a hole at the bottom that only a grub fits through
        s=rnd.choice([-.7,0,.7]); P(-1.4,s-.55,-.08,.08,0,2.28,m); P(s+.55,1.4,-.08,.08,0,2.28,m); P(s-.55,s+.55,-.08,.08,1.4,2.28,m); q=[x+s-.55,x+s+.55,y-.08,y+.08] if axis=='x' else [x-.08,x+.08,y+s-.55,y+s+.55]; SMALL.append([*q,z,z+1.4]); t=rnd.choice(F4); P(s-.62,s-.55,-.11,.11,0,1.47,t); P(s+.55,s+.62,-.11,.11,0,1.47,t); P(s-.62,s+.62,-.11,.11,1.4,1.47,t)
    if kind=='a': P(-1.4,1.4,-.10,.10,1.98,2.28,m)
def level(l):
    z=LV[l]; cells=[(i,j) for i in range(NX) for j in range(NY) if (i,j) not in solid_[l]]; E=[]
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
    for i,j in cells:                               # the outside
        for s,ok,ax,x,y in(('W',i==0,'y',X0,cy(j)),('E',i==NX-1,'y',-X0,cy(j)),('S',j==0,'x',cx(i),Y0),('N',j==NY-1,'x',cx(i),-Y0)):
            if not ok: continue
            k=(l,s,j if s in'WE' else i)
            if k in GATE: edge('a',ax,x,y,z)
            elif k in MOUTH or k in BRIDGE:
                if MOUTH.get(k)=='tube':
                    P=(lambda u0,u1,z0,z1:pad(x+u0,x+u1,y-.08,y+.08,z+z0,z+z1,'blue2')) if ax=='x' else (lambda u0,u1,z0,z1:pad(x-.08,x+.08,y+u0,y+u1,z+z0,z+z1,'blue2')); P(-1.4,-.62,0,2.28); P(.62,1.4,0,2.28); P(-.62,.62,1.42,2.28); q=[x-.62,x+.62,y-.08,y+.08] if ax=='x' else [x-.08,x+.08,y-.62,y+.62]; SMALL.append([*q,z,z+1.42])
            elif l==0: edge(rnd.choices('nfcw',(.42,.2,.22,.16))[0],ax,x,y,z)
            else: edge(rnd.choices('nfw',(.62,.13,.25))[0],ax,x,y,z)
    if l:
        for i in range(NX):
            for j in range(NY):
                if (i,j) in hole[l]: continue
                x,y=cx(i),cy(j); near=any(abs(i-a)<=1 and j==q for a,q in hole[l]) or (i in(0,NX-1) and j in(4,5,1,6)) or (i,j) in solid_[l]; t='p' if near else rnd.choices('pnf',(.70,.19,.11))[0]
                if t=='p': box(x-1.44,x+1.44,y-1.44,y+1.44,z-.2,z,rnd.choice(F4),.03); slab(x-1.5,x+1.5,y-1.5,y+1.5,z-.2,z)
                else: brk(t,'z',x,y,z)
    PTS.extend((cx(i),cy(j),z) for i,j in cells if (i,j) not in hole[l])
for l in(0,1,2): level(l)
for i in range(NX+1):                               # padded posts and the bars between them
    for j in range(NY+1): x,y=X0+C_*i,Y0+C_*j; lathe([(.085,0),(.085,TOPZ)],F4[(i*2+j)%5],place(x,y),8); col(x-.07,x+.07,y-.07,y+.07,0,TOPZ)
def bar(a,b,m='metal'): tube([a,b],.03,m,6)
for z in(2.4,4.9,TOPZ-.05):
    for j in range(NY+1): bar((X0,Y0+C_*j,z),(-X0,Y0+C_*j,z))
    for i in range(NX+1): bar((X0+C_*i,Y0,z),(X0+C_*i,-Y0,z))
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
s_=lambda j:cy(j)
ride([(-21,s_(5),5.02),(-23.2,s_(5),4.7),(-24.6,3.2,3.9),(-23.4,1.7,3.1),(-22.4,3.4,2.4),(-23.8,5.2,1.6),(-25.0,7.0,.7),(-25.2,8.8,.12)],'tube','red2')
ride([(21,s_(1),2.52),(22.8,s_(1),2.3),(24.4,-8.8,1.5),(24.8,-10.8,.6),(24.8,-12.4,.12)],'tube','yellow2')
ride([(cx(3),12,2.52),(cx(3),13.4,2.35),(cx(3)+1.4,14.8,1.6),(cx(3)+3.4,15.4,.7),(cx(3)+5.0,15.4,.12)],'tube','foamg')
ride([(cx(10),12,5.02),(cx(10),13.6,4.7),(cx(10)-1.6,15.2,3.9),(cx(10)-4,15.8,2.7),(cx(10)-6.4,15.6,1.4),(cx(10)-8.2,15.2,.5),(cx(10)-9.4,15.0,.12)],'tube','foamp')
for i in(6,7): ride([(cx(i),-12,5.02),(cx(i),-13.4,4.6),(cx(i),-15,3.0),(cx(i),-16.2,2.5),(cx(i),-17.8,.9),(cx(i),-18.8,.62)],'wide','yellow2' if i==6 else 'red2',1.15)
ride([(21,s_(6),2.52),(22.4,s_(6),2.2),(24.2,s_(6),1.1),(25.6,s_(6),.3),(26.4,s_(6),.12)],'wide','blue2',1.1)
# ---- the ball pit under the big slides
bx0,bx1,by0,by1=-9.5,9.5,-24.5,-16.6; PIT=[bx0,bx1,by0,by1]
for q in((bx0-.35,bx0,by0-.35,by1+.35),(bx1,bx1+.35,by0-.35,by1+.35),(bx0,bx1,by0-.35,by0),(bx0,-6.2,by1,by1+.35),(-4.6,-3.2,by1,by1+.35),(3.2,4.6,by1,by1+.35),(6.2,bx1,by1,by1+.35)): pad(*q,0,.62,F4[int(abs(q[0]*3+q[2]))%5])
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=38,y_segments=16,size=1)
for v in bm.verts: v.co=V((v.co.x*(bx1-bx0)/2,(by0+by1)/2+v.co.y*(by1-by0)/2,.42+.05*math.sin(v.co.x*17+v.co.y*5)+.04*math.sin(v.co.y*13-v.co.x*7)))
finish(bm,'balls',None,0,True)
# ---- bridges of net to two lookouts
for sx,yb,x0,x1 in((1,s_(4),21,27),(-1,s_(4),-27,-21)):
    for k in range(2):
        x=x0+1.5+3*k; brk('n','z',x,yb,2.5); [brk('n','x',x,yb+s*1.5,2.5) for s in(-1,1)]; PTS.append((x,yb,2.5))
    for x in(x0,x0+3,x1): [(lathe([(.085,0),(.085,4.9)],'yellow2',place(x,yb+s*1.5),8),col(x-.07,x+.07,yb+s*1.5-.07,yb+s*1.5+.07,0,4.9)) for s in(-1,1)]; bar((x,yb-1.5,4.85),(x,yb+1.5,4.85))
    [bar((x0,yb+s*1.5,z),(x1,yb+s*1.5,z)) for s in(-1,1) for z in(2.42,4.85)]
    a,b=sorted((sx*27,sx*32.6)); box(a,b,-1,5,2.3,2.5,'foamp',.03); slab(a,b,-1,5,2.3,2.5); kitz=2.5
    [pad(x-.12,x+.12,y-.12,y+.12,0,4.4,'red2') for x in(a+.2,b-.2) for y in(-.8,4.8)]; box(a-.2,b+.2,-1.2,5.2,4.4,4.55,'tentr',.02); PTS+=[(sx*29.8,2,2.5),(sx*28.4,3.9,2.5),(sx*31,.4,2.5)]
    u,v=sorted((sx*29.6,sx*32.4)); stairs('y',u,v,-6,-1,0,2.5,'blue2','red2'); [pad(*q,2.5,3.3,'yellow2') for q in((a,b,4.86,5),(*sorted((sx*27.0,sx*29.4)),-1,-.86))]; pad(*sorted((sx*27,sx*27.14)),3.3,5,2.5,3.3,'foamg'); pad(*sorted((sx*27,sx*27.14)),-1,-.0,2.5,3.3,'foamg')
# ---- trampolines, west
TRAMP=[]
for x,y in((-30,-10),(-26,-10),(-30,-14),(-26,-14)):
    TRAMP.append([x-1.5,x+1.5,y-1.5,y+1.5]); box(x-1.5,x+1.5,y-1.5,y+1.5,.30,.34,'dark',0); slab(x-1.95,x+1.95,y-1.95,y+1.95,0,.34)
    for q in((-1.95,1.95,-1.95,-1.5),(-1.95,1.95,1.5,1.95),(-1.95,-1.5,-1.5,1.5),(1.5,1.95,-1.5,1.5)): box(x+q[0],x+q[1],y+q[2],y+q[3],0,.40,F4[int(x+y)%4],.04)
    PTS.append((x,y,.34))
# ---- foam cubes to hide behind
for x,y,s,z in((-31.4,-2.9,1.2,0),(-30,-2.7,1.1,0),(-30.8,-2.8,1.0,1.2),(-28,9.4,1.2,0),(-31.6,9,1.3,0),(-30.4,10.6,1.2,0),(-31.4,9.4,1.0,1.3),(-28.6,13.4,1.1,0),(-24.2,14.8,1.2,0),(-31.8,15.6,1.4,0),(29.4,9.2,1.2,0),(31.6,9.6,1.3,0),(30.6,11.4,1.2,0),(31.5,9.7,1.0,1.3),(27.6,13.4,1.2,0),(24.4,11.8,1.1,0),(31.8,14.4,1.3,0),(-13,-14.6,1.2,0),(12.4,-14.2,1.2,0),(13.4,-15.2,1.0,0),(0,15.4,1.1,0),(-3,14.4,1.2,0),(17,14.4,1.2,0),(18.4,15.6,1.1,0),(-22.6,-22,1.2,0)):
    p=place(x,y,rnd.uniform(-.25,.25),z); box(-s/2,s/2,-s/2,s/2,0,s,rnd.choice(F4),.05,p); pcol(place(x,y,0,z),-s/2,s/2,-s/2,s/2,0,s)
# ---- toddler castle, south east corner of the hall; soft bags hanging, east
def bag(x,y,m): lathe([(.05,.55),(.24,.6),(.27,.8),(.27,1.9),(.24,2.1),(.05,2.15)],m,place(x,y),14); tube([(x,y,2.1),(x,y,4.6)],.02,'dark',5); col(x-.2,x+.2,y-.2,y+.2,.55,2.15)
for k in range(9): bag(23.4+1.9*(k%3)+(.8 if k//3%2 else 0),-2.6+1.7*(k//3),F4[k%5])
[bar((22.6,-2.6+1.7*k,4.6),(28.6,-2.6+1.7*k,4.6)) for k in range(3)]; [lathe([(.07,0),(.07,4.6)],'metal',place(x,y),8) for x in(22.6,28.6) for y in(-2.6,.8)]
def tower(x,y,m,h=2.6): lathe([(.8,0),(.8,h),(.92,h+.02),(.92,h+.4),(.8,h+.4)],m,place(x,y),18); lathe([(.95,h+.4),(.04,h+1.6)],'foamp',place(x,y),18); col(x-.65,x+.65,y-.65,y+.65,0,h)
for x,y,m in((23.5,-17,'red2'),(30.5,-17,'blue2'),(23.5,-23.5,'foamg'),(30.5,-23.5,'yellow2')): tower(x,y,m)
for a,b,c,d in((24.3,26,-17.1,-16.8),(28,29.7,-17.1,-16.8),(24.3,29.7,-23.7,-23.4),(23.4,23.7,-22.7,-17.8),(30.4,30.7,-22.7,-21),(30.4,30.7,-19.4,-17.8)): pad(a,b,c,d,0,1.7,'butter'); [box(*((a+k*.6,a+k*.6+.32,c,d) if b-a>1 else (a,b,c+k*.6,c+k*.6+.32)),1.7,2.0,'butter',.03) for k in range(int(max(b-a,d-c)/.6))]
# ---- front desk, cubbies and the locked doors, south west
box(-28.6,-22.4,-19.2,-18.4,0,1.05,'yellow2',.03); box(-28.8,-22.2,-19.35,-18.25,1.05,1.12,'white',.02); col(-28.8,-22.2,-19.35,-18.25,0,1.12); box(-24.4,-23.8,-19,-18.6,1.12,1.5,'dark',.02)
for k in range(3): x=-19.6+k*2.2; box(x-1,x+1,-26.98,-26.5,0,1.9,'oak',.02); col(x-1,x+1,-27,-26.5,0,1.9); [box(x-.92+.62*i,x-.36+.62*i,-26.52,-26.48,.12+.45*r,.48+.45*r,'dark',0) for i in range(3) for r in range(4)]; [box(x-.8+.62*i,x-.62+.62*i,-26.6,-26.4,.12+.45*r,.24+.45*r,rnd.choice(['red2','white','blue2']),.02) for i in range(3) for r in range(4) if rnd.random()<.55]
for s in(-1,1): x=-26.5+s*.95; box(x-.92,x+.92,-26.98,-26.9,0,2.5,'metal',.02); box(x-.75,x+.75,-26.92,-26.88,.3,2.3,'navy',0); box(*sorted((x-s*.7,x-s*.62)),-26.88,-26.8,.9,1.4,'dark',.01)
for k in range(4): tube([(-27.5,-26.82,1.05+.08*k),(-25.5,-26.82,1.0+.09*((k*2)%4))],.022,'dark',6)
# ---- snack bar
box(11.6,20.4,-22.4,-21.6,0,1.05,'red2',.03); box(11.4,20.6,-22.6,-21.4,1.05,1.12,'white',.02); col(11.4,20.6,-22.6,-21.4,0,1.12); box(11.4,20.6,-26.98,-26.6,1.2,2.6,'teal',.02); [box(11.8+k*2.2,13.6+k*2.2,-26.62,-26.55,1.35,2.45,'glowwarm' if k%2 else 'cream',0) for k in range(4)]; box(11.6,20.4,-26.98,-26,0,.95,'metal',.02); col(11.6,20.4,-27,-26,0,.95)
for k in range(6): x=12.4+k*1.4; lathe([(.2,0),(.2,.03),(.04,.06),(.04,.68),(.2,.7),(.2,.78)],'red2' if k!=2 else 'yellow2',place(x,-20.8),12); col(x-.16,x+.16,-20.96,-20.64,0,.78)
for x,y in((13.4,-18),(17.6,-18.4)): table(x,y,.2,1.6,.9,.7,'yellow2'); [chair(x+u,y+v,0 if v<0 else math.pi,'blue2') for u in(-.4,.45) for v in(-.8,.8)]
# ---- party rooms: one is still waiting
def cake(x,y,z): lathe([(.24,z),(.24,z+.12),(.17,z+.13),(.17,z+.24)],'gump',place(x,y),18); [lathe([(.010,z+.24),(.010,z+.33)],'white',place(x+.1*math.cos(k*1.26),y+.1*math.sin(k*1.26)),6) for k in range(5)]
for n,(a,b,c,d) in enumerate(PARTY):
    for q in((a+b)/2-(3 if n==2 else 0),(a+b)/2+4)[:1 if n<2 else 2]:
        table(q,23,0,4.2,1.1,.72,['yellow2','blue2','red2'][n]); cake(q,23,.77)
        for k in range(4):
            for s in(-1,1): chair(q-1.6+k*1.06,23+s*(.95+.35*(rnd.random()<.3)),0 if s<0 else math.pi,F4[(k+n)%5]); lathe([(.07,.77),(.005,.95)],F4[(k*2+n)%5],place(q-1.6+k*1.06,23+s*.35),10); lathe([(.10,.77),(.11,.785)],'white',place(q-1.75+k*1.06,23+s*.3),12)
    for k in range(7): x,y=rnd.uniform(a+.6,b-.6),rnd.choice([c+.5,d-.5]); z=2.85; blob((x,y,z),(.17,.17,.21),F4[k%5],0,2); tube([(x,y,z-.2),(x+.05,y,z-1.1)],.004,'white',4)
    for k in range(int((b-a)/.55)): x=a+.3+k*.55; bm=bmesh.new(); bm.faces.new([bm.verts.new(p) for p in((x,d-.03,2.9),(x+.45,d-.03,2.9),(x+.22,d-.03,2.45))][::-1]); finish(bm,F4[k%5])
bm=bmesh.new(); bm.faces.new([bm.verts.new((-27+r*1.5*math.cos(t),21+r*math.sin(t),.006)) for k in range(26) for t,r in[(k*math.tau/26,.8+.35*math.sin(k*1.9)+.25*rnd.random())]]); finish(bm,'blood')
# ---- arcade
def cab(x,y,r,m,on):
    p=place(x,y,r); B=bx(p); B(-.36,.36,-.35,.40,0,.95,m=m,b=.02); B(-.36,.36,.0,.40,.95,1.95,m=m,b=.02); B(-.36,.36,-.38,.10,.92,1.0,m='dark',b=.02); B(-.30,.30,-.02,.02,1.08,1.58,m=on,b=0); B(-.36,.36,-.12,.40,1.68,1.95,m=m,b=.02); B(-.31,.31,-.135,-.115,1.72,1.91,m='glowwarm' if on!='dark' else 'dark',b=0); pcol(p,-.36,.36,-.38,.4,0,1.95)
    for k in range(3): lathe([(.022,1.0),(.022,1.025)],['red2','blue2','yellow2'][k],p@M.Translation((.02+.09*k,-.2,0)),8)
    tube([p@V((-.18,-.2,1.0)),p@V((-.18,-.2,1.12))],.012,'metal',6)
scr=['glow','dark','glowred','glow','dark','glowfire']
for k in range(9): cab(16.4+k*1.3,26.5,0,F4[k%5],scr[k%6])
for k in range(5): cab(32.5,18.6+k*1.35,-R,F4[(k+2)%5],scr[(k+3)%6])
for k in range(4): cab(18+k*1.3,22.4,0,F4[(k+1)%5],scr[(k*2+1)%6]); cab(18+k*1.3,21.5,math.pi,F4[(k+3)%5],scr[(k*2)%6])
for k in range(3): p=place(25.6+k*1.5,22,0); B=bx(p); B(-.5,.5,-.5,.5,0,.85,m='red2',b=.02); [B(a-.025,a+.025,b-.025,b+.025,.85,2.0,m='metal',b=0) for a in(-.47,.47) for b in(-.47,.47)]; B(-.5,.5,-.5,.5,2.0,2.2,m='yellow2',b=.02); [blob((25.6+k*1.5+rnd.uniform(-.33,.33),22+rnd.uniform(-.33,.33),.95),(.11,.11,.10),rnd.choice(F4),.1,1) for _ in range(7)]; pcol(p,-.5,.5,-.5,.5,0,2.2)
# ---- where the monster waits
def smear(x,y,z,s,wall=False):
    bm=bmesh.new(); n=30; q=random.random()*9; bm.faces.new([bm.verts.new((x+r*math.cos(t),-31.512,z+r*1.3*math.sin(t)) if wall else (x+r*math.cos(t),y+r*math.sin(t),.006)) for t,r in((k*math.tau/n,s*(.6+.25*math.sin(k*1.7+q)+.3*random.random())) for k in range(n))]); finish(bm,'blood')
for q in((-1.15,0,1.2,.3),(1.2,0,1.75,.22),(1.05,0,.8,.16),(-.75,0,.7,.1)): smear(*q,True)
smear(.3,-34.3,0,.7); smear(1.2,-32.6,0,.35); smear(-1.2,-33,0,.25)
box(-1.9,.2,-35.95,-35.1,.32,.42,'metal',.02); box(-1.85,.15,-35.9,-35.15,.42,.56,'cream',.04); col(-1.9,.2,-35.95,-35.1,0,.56); box(-.345,.345,-31.53,-31.5,1.225,2.135,'cream',0); blob((1.4,-35.2,.1),(.3,.22,.14),'flesh',seed=3); point(0,-33.2,3.6,16,(1,.55,.35),.1); alarm(0,-36,2.9,0,1,30)
# ---- walls: big happy shapes, and lights
for k in range(16): x=-31+k*4.1; rr=rnd.uniform(.5,1.1); lathe([(rr,0),(rr,.03)],F4[k%6],M.Translation((x,-26.99,rnd.uniform(4.2,7.4)))@M.Rotation(-R,4,'X'),20)
for k in range(9): y=-24+k*4.6; [lathe([(rr,0),(rr,.03)],F4[(k+s)%6],M.Translation((s*32.99,y,rnd.uniform(4.4,7.2)))@M.Rotation(-s*R,4,'Y'),20) for s in(-1,1) for rr in[rnd.uniform(.5,1.1)]]
warm,cool,pink,grn=(1,.72,.42),(.55,.75,1),(1,.3,.55),(.4,1,.5)
def dome(x,y,z,pw,c): lathe([(.36,z-.30),(.30,z-.18),(.06,z-.05)],'dark',place(x,y),16); lathe([(.26,z-.29),(.05,z-.22)],'glowwarm' if c==warm else 'glow',place(x,y),12); tube([(x,y,z-.05),(x,y,H9)],.012,'dark',4); point(x,y,z-.45,pw,c)
for x,y,pw,c in((-16,-7,300,warm),(-4,3,300,cool),(8,-4,300,warm),(17,6,260,cool),(-14,7,240,cool),(4,9,180,warm)): dome(x,y,8.6,pw,c)
for x,y,pw,c in((-27,-22,300,warm),(-28,-12,240,cool),(-27,0,190,pink),(-28,11,300,cool),(0,-22,420,warm),(-14,-19,200,cool),(16,-19,320,warm),(27,-20,300,pink),(27,-9,220,cool),(27,2,190,grn),(28,12,260,cool),(-10,16,180,warm),(6,16,180,cool),(20,16,200,pink)): dome(x,y,6.4,pw,c)
for a,b,c,d in PARTY:
    for q in((a+b)/2-(4 if b-a>15 else 0),(a+b)/2+5)[:1 if b-a<15 else 2]: lathe([(.3,3.1),(.12,3.2)],'glowwarm',place(q,23),14); point(q,23,2.7,60,warm)
for k in range(5): point(17+k*3.4,24.4,2.6,34,[pink,cool,grn,pink,cool][k])
for l,z in((0,2.2),(1,4.7)):                         # little lights hanging inside the frame
    for i in range(0,NX,2):
        for j in range(l,NY,2):
            if (i,j) in solid_[l] or (i+1,j) in solid_[l]: continue
            x,y=X0+C_*(i+1),Y0+C_*j+1.5; c=[warm,pink,cool,grn][(i//2+j)%4]; dim=rnd.random()<.25; blob((x-.2,y-1.4,z-.05),(.055,.055,.07),'dark' if dim else 'glowwarm',0,1)
            if not dim: point(x-.35,y-1.1,z-.15,17,c,.1)
for q in((-33,-6,2.9,1,0,30),(33,6,2.9,-1,0,30),(-24,-27,3,0,1,35),(22,18.7,2.9,0,-1,0)): alarm(*q)
for x in range(-31,33,3):                           # routes outside the frame
    for y in range(-26,19,3): 
        if not(-21.5<x<21.5 and -12.5<y<12.5): PTS.append((x,y,0))
for a,b,c,d in PARTY+[(12.3,33,18.7,27)]: PTS+=[(x,y,0) for x in np.arange(a+.8,b-.5,2.2) for y in(c+1,d-1,c+3.4)]
PTS+=[((a+b)/2,(c+d)/2,0) for a,b,c,d in DOOR]; [navs.append([(x0_,y_,z_) for x0_,y_,z_ in s]) for s in[]]
data=dict(breaks=BR,small=SMALL,slides=SLIDES,pit=PIT,tramp=TRAMP); print('nets',sum(b[0]=='n' for b in BR),'foam',sum(b[0]=='f' for b in BR))
if not SPP:                                         # for the route finder everything is still whole
    for t,k,x,y,z,_ in BR:
        if k=='z': slab(x-1.5,x+1.5,y-1.5,y+1.5,z-.2,z)
        elif k=='x': col(x-1.45,x+1.45,y-.1,y+.1,z,z+2.3)
        else: col(x-.1,x+.1,y-1.45,y+1.45,z,z+2.3)
export('play'); f=f'{OUT}/play{"" if SPP else "_plan"}.json'; q=json.load(open(f)); q['play']=data
if not SPP: q['pts']=[[round(float(v),2) for v in p] for p in PTS]
json.dump(q,open(f,'w'))
