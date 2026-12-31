"""The mansion of Fight Back: 36 x 30 m of small dark rooms around a tall hall, with two or more ways out of every room. The inside walls are NOT in the model: the game
builds them out of little blocks (voxel.js) so the Tenant can break them. This file writes where they are, and bakes their light into mansion_walls.jpg.
usage: LM=3072 python mansion.py TEXDIR OUTDIR SAMPLES      SAMPLES 0: only the plan"""
import kit; from kit import *
kit.SEG,kit.TINY=1,.006; random.seed(41); HH=3.0; G=.125; D_=40; SZ=2048
SCALE.update(oak=1.4,velvet=1.6,plank=1.8,rug=1.7)
XL=[-18,-13,-8.5,-4,4,8.5,13,18]; YL=[-15,-10,-5,0,5,10,15]; NX,NY=7,6
JOIN=[[(3,2),(3,3)],[(5,5),(6,5)],[(0,2),(0,3)],[(4,0),(5,0)],[(1,5),(2,5)]]          # the hall, the library, a long gallery, the kitchen, the big bedroom
room={}; 
for i in range(NX):
    for j in range(NY): room[i,j]=next((g[0] for g in JOIN if (i,j) in g),(i,j))
R_={}
for (i,j),r in room.items(): a=(XL[i],XL[i+1],YL[j],YL[j+1]); b=R_.get(r); R_[r]=a if not b else (min(a[0],b[0]),max(a[1],b[1]),min(a[2],b[2]),max(a[3],b[3]))
HALL=(3,2); setup(HH,list(R_.values()),0); STY={r:random.randrange(3) for r in R_}; STY[HALL]=0; STY[5,5]=1
TYPE={(3,2):'hall',(5,5):'library',(0,2):'gallery',(4,0):'kitchen',(1,5):'bed',(3,0):'foyer',(3,1):'music',(3,4):'dining',(3,5):'sitting'}
rest=[r for r in R_ if r not in TYPE]; random.shuffle(rest); KIND=['bed','study','sitting','store','bath','study','bed','store','trophy','bed','sitting']
for k,r in enumerate(rest): TYPE[r]=KIND[k%len(KIND)]
# ---- walls
WALLS=[]; OPEN=[]; posts=set(); pair={}
def edge(ax,at,lo,hi,A,B):                            # A on the lower side
    n=round((hi-lo)/G)-2; hard=A is None or B is None; WALLS.append(dict(ax=ax,at=at,lo=lo+G,n=n,a=A,b=B,hard=hard,holes=[]))
    for u in(lo,hi): posts.add((u,at) if ax==0 else (at,u))
for i in range(NX):
    for j in range(NY+1):
        A,B=room.get((i,j-1)),room.get((i,j))
        if A!=B: edge(0,YL[j],XL[i],XL[i+1],A,B)
for j in range(NY):
    for i in range(NX+1):
        A,B=room.get((i-1,j)),room.get((i,j))
        if A!=B: edge(1,XL[i],YL[j],YL[j+1],A,B)
inner=[w for w in WALLS if not w['hard']]; ways={r:0 for r in R_}
def hole(w,kind):
    n,rows=(9,17) if kind=='door' else (13,19); lo=6; hi=w['n']-n-6; k=random.choice([lo,lo+2,(lo+hi)//2,(lo+hi)//2,hi]); w['holes'].append([k,n,rows]); w['kind']=kind; ways[w['a']]+=1; ways[w['b']]+=1
    OPEN.append((w,kind,w['lo']+(k+n/2)*G,n*G,rows*G))
random.shuffle(inner)
for w in inner:                                       # most walls have a way through; nobody gets stuck in a dead end
    if min(ways[w['a']],ways[w['b']])<2 or random.random()<.62: hole(w,'arch' if (HALL in(w['a'],w['b'])) and random.random()<.7 or random.random()<.28 else 'door')
print('rooms',len(R_),'walls',len(inner),'openings',len(OPEN),'fewest ways out',min(ways.values()),flush=True)
xf=lambda w,u,off=0,z=0:place(*((u,w['at']+off) if w['ax']==0 else (w['at']+off,u)),0 if w['ax']==0 else R,z)
row=[0,0]; px=lambda m:int(round(m*D_))
def strip(L):                                         # a place for one side of a wall on the light picture
    if row[0]+px(L)+6>SZ: row[0]=0; row[1]+=px(HH)+5
    q=(row[0]+2,row[1]+2); row[0]+=px(L)+6; return q
for w in WALLS:
    L=w['n']*G; w['ua']=strip(L) if w['a'] else None; w['ub']=strip(L) if w['b'] else None
assert row[1]+px(HH)+4<SZ,row
vox=[]
def face(w,side):
    at=w['at']+(-.1 if side=='a' else .1)*(0 if w['hard'] else 1); L=w['n']*G; bm=bmesh.new(); uv=bm.loops.layers.uv.new('light'); u0,v0=w['u'+side]
    for a,b,c,d in minus((0,L,0,HH),[(h[0]*G,(h[0]+h[1])*G,0,h[2]*G) for h in w['holes']]):
        P=[(a,c),(b,c),(b,d),(a,d)]; vs=[bm.verts.new((w['lo']+s,at,z) if w['ax']==0 else (at,w['lo']+s,z)) for s,z in P]; f=bm.faces.new(vs); f.normal_update(); want=(-1 if side=='a' else 1); n=f.normal.y if w['ax']==0 else f.normal.x
        for l,(s,z) in zip(f.loops,P): l[uv].uv=((u0+s*D_)/SZ,1-(v0+(HH-z)*D_)/SZ)
        if n*want<0: f.normal_flip()
    me=bpy.data.meshes.new('v'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('v',me); sc.collection.objects.link(o); st=STY[w[side]]; n='vox'+'rgb'[st]; m=mats.get(n)
    if not m: m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=((.10,.03,.03,1),(.05,.08,.05,1),(.05,.06,.09,1))[st]; b.inputs['Roughness'].default_value=.8
    me.materials.append(m); vox.append(o)
for w in WALLS:
    for s in 'ab':
        if w[s]: face(w,s)
for w in WALLS:
    if w['hard']: s=1 if w['a'] else -1; q=sorted((w['at'],w['at']+.3*s)); col(*((w['lo']-.3,w['lo']+w['n']*G+.3,*q) if w['ax']==0 else (*q,w['lo']-.3,w['lo']+w['n']*G+.3)),0,HH)
for x,y in posts: h=5.5 if abs(x)<4.1 and abs(y)<5.1 else HH; box(x-.16,x+.16,y-.16,y+.16,0,h,'oak',.02); box(x-.20,x+.20,y-.20,y+.20,0,.22,'oak',.02); box(x-.20,x+.20,y-.20,y+.20,2.78,3.0,'oak',.02); col(x-.17,x+.17,y-.17,y+.17,0,h)
# ---- door frames; the doors themselves are made of blocks too
DOORS=[]
for w,kind,c,wd,hh in OPEN:
    p=xf(w,c); t=.05
    for s in(-1,1): box(*sorted((s*wd/2,s*(wd/2-t))),-.135,.135,0,hh,'oak',.012,p); box(*sorted((s*(wd/2-.005),s*(wd/2+.10))),-.125,.125,0,hh+.10,'oak',.012,p); pcol(p,*sorted((s*wd/2,s*(wd/2-t))),-.13,.13,0,hh)
    box(-wd/2,wd/2,-.135,.135,hh-t,hh,'oak',.012,p); box(-wd/2-.14,wd/2+.14,-.14,.14,hh-.005,hh+.13,'oak',.015,p); box(-wd/2,wd/2,-.10,.10,0,.012,'oak',.004,p)
    if kind=='door': DOORS.append([w['ax'],w['at'],round(c,4),round(wd-2*t,4),round(hh-t-.012,4),random.choice((-1,1)),round(random.choice((0,0,0,1.2,1.75)),2)])
# ---- floors and ceilings
for r,q in R_.items(): t=TYPE[r]; sheet(q,0,'check' if t in('kitchen','bath') else 'plank'); sheet(q,5.5 if r==HALL else HH,'oak' if r==HALL else 'ceil',True)
a,b,c,d=R_[HALL]; [col(*q,HH,HH+.2) for r,q in R_.items() if r!=HALL]
for x0,x1,y0,y1 in((a-.1,a+.02,c,d),(b-.02,b+.1,c,d),(a,b,c-.1,c+.02),(a,b,d-.02,d+.1)): box(x0,x1,y0,y1,3.0,5.5,'oak',.0); col(x0,x1,y0,y1,3.0,5.5)
for z in(3.05,4.2,5.35):
    for x0,x1,y0,y1 in((a,a+.09,c,d),(b-.09,b,c,d),(a,b,c,c+.09),(a,b,d-.09,d)): box(x0,x1,y0,y1,z,z+.13,'oak',.02)
for y in np.arange(c+1.25,d,1.25): box(a,b,y-.09,y+.09,5.25,5.5,'oak',.02)
# ---- furniture. front is -Y; each returns the places on top where something can lie
def candle(p,x,y,z,power=6,n=1):
    for k in range(n):
        q=p@V((x+(k-(n-1)/2)*.09,y,z)); h=random.uniform(.09,.17); lathe([(.045,0),(.05,.012),(.02,.02),(.018,h),(.0,h+.004)],'cream',place(q.x,q.y,0,q.z),10); lathe([(.002,h),(.013,h+.022),(.002,h+.06)],'glowwarm',place(q.x,q.y,0,q.z),8)
    q=p@V((x,y,z)); point(q.x,q.y,q.z+.30,power,(1,.55,.22),.10)
def bed(p):
    B=bx(p); B(-.8,.8,-1.0,1.0,.16,.36,m='oak',b=.02); B(-.77,.77,-.98,.96,.34,.58,m='cream',b=.06); B(-.80,.80,-1.0,.35,.42,.62,m='velvet',b=.05); B(-.86,.86,.94,1.04,0,1.45,m='oak',b=.03); [B(*sorted((s*.06,s*.7)),.45,.86,.57,.73,m='cream',b=.06) for s in(-1,1)]
    for sx in(-1,1):
        for sy in(-1,1): lathe([(.05,0),(.04,.3),(.055,.5),(.035,.8),(.045,1.5),(.03,2.1),(.06,2.16),(.0,2.24)],'oak',p@M.Translation((sx*.82,sy*.98,0)),10)
    pcol(p,-.86,.86,-1.02,1.04,0,.62); return []
def drawers(p):
    B=bx(p); B(-.6,.6,-.24,.24,.08,.92,m='oak',b=.012); B(-.64,.64,-.27,.26,.92,.96,m='oak',b=.012); pcol(p,-.62,.62,-.25,.25,0,.96)
    for z in(.13,.40,.67):
        for s in(-1,1): B(*sorted((s*.02,s*.57)),-.258,-.24,z,z+.23,m='oak',b=.008); B(*sorted((s*.26,s*.33)),-.275,-.255,z+.10,z+.125,m='yellow',b=.004)
    B(-.34,.34,.17,.22,1.0,1.75,m='oak',b=.02); B(-.29,.29,.155,.175,1.05,1.70,m='glass2',b=.004); return [(-.36,-.06,.965),(.30,-.08,.965)]
def books(p):
    B=bx(p); B(-.65,-.60,-.18,.2,0,2.3,m='oak'); B(.60,.65,-.18,.2,0,2.3,m='oak'); B(-.60,.60,.15,.2,0,2.3,m='oak',b=0); B(-.70,.70,-.21,.2,2.3,2.38,m='oak',b=.015); pcol(p,-.65,.65,-.18,.2,0,2.38)
    for z in(.06,.50,.94,1.38,1.82):
        B(-.6,.6,-.17,.16,z,z+.03,m='oak',b=0); u=-.58
        while u<.5:
            w=random.uniform(.035,.075)
            if random.random()<.9: B(u,u+w,-.11+random.uniform(-.03,.02),.08,z+.03,z+random.uniform(.24,.36),m=random.choice(['velvet','teal','navy','green','oak','sofa','cream']),b=.003)
            u+=w+.004
    return []
def wardrobe(p):
    B=bx(p); B(-.62,.62,-.28,.3,.1,2.1,m='oak',b=.012); B(-.68,.68,-.33,.3,2.1,2.2,m='oak',b=.02); B(-.66,.66,-.31,.3,0,.12,m='oak',b=.012); pcol(p,-.62,.62,-.3,.3,0,2.2)
    for s in(-1,1): B(*sorted((s*.015,s*.58)),-.30,-.28,.16,2.05,m='oak',b=.008); B(*sorted((s*.09,s*.50)),-.312,-.298,.26,1.0,m='oak',b=.010); B(*sorted((s*.09,s*.50)),-.312,-.298,1.12,1.94,m='oak',b=.010); B(*sorted((s*.035,s*.055)),-.33,-.298,1.0,1.12,m='yellow',b=.004)
    return []
def gclock(p):
    B=bx(p); B(-.26,.26,-.2,.2,0,.42,m='oak',b=.015); B(-.20,.20,-.16,.18,.42,1.55,m='oak',b=.012); B(-.15,.15,-.172,-.155,.50,1.48,m='dark',b=.004); B(-.27,.27,-.2,.2,1.55,2.1,m='oak',b=.015); B(-.31,.31,-.23,.2,2.1,2.2,m='oak',b=.02); lathe([(.0,0),(.19,0),(.20,.012),(.0,.012)],'cream',p@M.Translation((0,-.2,1.83))@M.Rotation(R,4,'X'),24); pcol(p,-.27,.27,-.2,.2,0,2.2)
    lathe([(.0,0),(.07,0),(.07,.012),(.0,.012)],'yellow',p@M.Translation((.03,-.176,.75))@M.Rotation(R,4,'X'),16); B(.025,.035,-.18,-.176,.8,1.45,m='yellow',b=0); B(-.006,.006,-.219,-.213,1.83,1.97,m='dark',b=0); B(-.006,.09,-.219,-.213,1.825,1.837,m='dark',b=0); return []
def fire(p):
    B=bx(p)
    for s in(-1,1): B(*sorted((s*.45,s*.85)),-.25,.25,0,1.15,m='brick',b=.01)
    B(-.85,.85,-.25,.25,.82,1.15,m='brick',b=.01); B(-.98,.98,-.34,.25,1.15,1.25,m='oak',b=.02); B(-.45,.45,.18,.25,0,.85,m='dark',b=0); B(-.9,.9,-.55,-.2,0,.05,m='stone',b=.01); B(-.55,.55,-.1,.25,1.25,HH-.01,m='brick',b=.01); pcol(p,-.95,.95,-.28,.25,0,1.25); pcol(p,-.55,.55,-.1,.25,1.2,HH)
    for k in range(4): a_=random.uniform(-.4,.4); q=p@M.Translation((random.uniform(-.12,.12),random.uniform(-.04,.10),.07+.05*k))@M.Rotation(R+a_*.3,4,'Y')@M.Rotation(a_,4,'X'); lathe([(.04,-.26),(.045,.26)],'bark',q,8)
    for k in range(5): u=random.uniform(-.2,.2); lathe([(.03,.10),(.045,.18),(.02,.32),(.001,random.uniform(.36,.5))],'glowfire',p@M.Translation((u,random.uniform(-.03,.08),.04)),8)
    q=p@V((0,-.42,.42)); point(q.x,q.y,q.z,34,(1,.38,.10),.16); return [(-.62,-.12,1.255),(.62,-.12,1.255)]
def couch(p): x,y=p.translation[:2]; sofa(x,y,p.to_euler().z,'velvet',2.0); return []
def desk(p):
    x,y=p.translation[:2]; r=p.to_euler().z; table(x,y,r,1.4,.68,.76,'oak'); q=p@V((.1,-.62,0)); chair(q.x,q.y,r+math.pi+random.uniform(-.3,.3),'oak'); B=bx(p); B(-.5,-.28,-.12,.18,.812,.87,m='velvet',b=.006); B(-.49,-.27,-.10,.17,.87,.91,m='teal',b=.006); candle(p,-.05,.2,.81,random.uniform(5,9)); return [(.30,-.04,.812),(.55,.12,.812)]
def counter(p):
    B=bx(p); B(-1.2,1.2,-.3,.32,.08,.86,m='oak'); B(-1.24,1.24,-.33,.32,.86,.92,m='stone',b=.01); pcol(p,-1.22,1.22,-.32,.32,0,.92)
    for k in range(4): B(-1.16+k*.585,-.62+k*.585,-.32,-.295,.14,.8,m='oak',b=.01); B(-.93+k*.585,-.85+k*.585,-.345,-.315,.68,.70,m='yellow',b=.003)
    return [(-.8,-.05,.925),(0,-.08,.925),(.75,-.02,.925)]
def stove(p):
    B=bx(p); B(-.45,.45,-.32,.32,.12,.92,m='dark',b=.02); B(-.35,.35,-.345,-.31,.25,.68,m='metal',b=.015); B(-.28,.28,-.38,-.34,.70,.73,m='yellow',b=.006); pcol(p,-.45,.45,-.32,.32,0,.92); [lathe([(.10,0),(.10,.012),(.0,.012)],'metal',p@M.Translation((a_,b_,.92)),14) for a_ in(-.2,.2) for b_ in(-.13,.13)]; lathe([(.08,.92),(.08,HH)],'dark',p@M.Translation((.25,.22,0)),10); return []
def tub(p):
    B=bx(p); B(-.8,.8,-.36,.36,.14,.24,m='cream',b=.05); [B(*q,.2,.62,m='cream',b=.03) for q in((-.82,.82,-.38,-.30),(-.82,.82,.30,.38),(-.84,-.76,-.36,.36),(.76,.84,-.36,.36))]; B(-.76,.76,-.31,.31,.24,.40,m='blood',b=0); [lathe([(.04,0),(.03,.08),(.05,.16)],'yellow',p@M.Translation((a_,b_,0)),8) for a_ in(-.65,.65) for b_ in(-.25,.25)]; pcol(p,-.84,.84,-.38,.38,0,.62); return []
def sink(p):
    B=bx(p); lathe([(.14,0),(.07,.1),(.06,.7),(.12,.76)],'cream',p,14); B(-.3,.3,-.24,.24,.76,.90,m='cream',b=.04); B(-.28,.28,.20,.24,1.15,1.85,m='yellow',b=.01); B(-.25,.25,.185,.205,1.18,1.82,m='glass2',b=.003); pcol(p,-.3,.3,-.24,.24,0,.9); return [(.2,-.1,.905)]
def boxes(p):
    x,y=p.translation[:2]; r=p.to_euler().z; crate(x,y,.72,r+.1); q=p@V((.70,.02,0)); crate(q.x,q.y,.62,r-.15); q=p@V((.05,.03,0)); crate(q.x,q.y,.5,r+.3,.72); return [(.70,0,.625)]
def piano(p):
    B=bx(p); B(-.75,.75,-.05,.33,0,1.28,m='oak',b=.015); B(-.78,.78,-.09,.34,1.28,1.33,m='oak',b=.012); B(-.75,.75,-.36,-.04,.62,.74,m='oak',b=.012); B(-.66,.66,-.33,-.12,.74,.765,m='cream',b=0); [B(-.64+k*.037,-.622+k*.037,-.25,-.12,.765,.78,m='dark',b=0) for k in range(35) if k%7 not in(2,6)]; [B(*sorted((s*.74,s*.68)),-.34,-.28,0,.62,m='oak') for s in(-1,1)]; pcol(p,-.76,.76,-.34,.34,0,1.33); q=p@V((0,-.75,0)); table(q.x,q.y,p.to_euler().z,.8,.32,.46,'oak'); candle(p,.55,.15,1.33,9,3); return [(-.45,.12,1.335)]
def deer(p): return drawers(p)
ITEM=dict(bed=(1.8,2.1,bed),drawers=(1.3,.54,drawers),books=(1.4,.42,books),wardrobe=(1.4,.64,wardrobe),clock=(.64,.44,gclock),fire=(2.0,.52,fire),sofa=(2.1,.96,couch),desk=(1.5,.72,desk),counter=(2.5,.68,counter),stove=(.96,.70,stove),tub=(1.75,.8,tub),sink=(.64,.5,sink),boxes=(1.9,.8,boxes),piano=(1.6,.72,piano))
WANT=dict(hall=['clock','drawers','sofa','sofa','clock'],library=['books','books','books','books','books','fire','desk','sofa'],gallery=['sofa','clock','drawers','books','drawers'],kitchen=['counter','stove','counter','books','boxes'],bed=['bed','drawers','wardrobe','clock'],foyer=['drawers','sofa','clock','wardrobe'],music=['piano','sofa','books','drawers'],dining=['drawers','fire','books'],sitting=['fire','sofa','drawers','books'],study=['desk','books','books','fire'],store=['boxes','boxes','wardrobe','drawers'],bath=['tub','sink','drawers'],trophy=['fire','drawers','clock','sofa'])
LOOT=[]; taken={}
gates={r:[] for r in R_}
for w,kind,c,wd,hh in OPEN:
    for s,k in((-1,'a'),(1,'b')): lo,hi=sorted((w['at']+s*.05,w['at']+s*1.15)); q=(c-wd/2-.18,c+wd/2+.18); gates[w[k]].append((*q,lo,hi) if w['ax']==0 else (lo,hi,*q))
WIN={}
for k,w in enumerate(WALLS):                          # places for windows, before the furniture takes them
    if not w['hard'] or random.random()<.35: continue
    r=w['a'] or w['b']; L=w['n']*G; s=-1 if w['a'] else 1; c=w['lo']+L*random.uniform(.34,.66); lo,hi=sorted((w['at'],w['at']+s*.42)); q=(c-.85,c+.85,lo,hi) if w['ax']==0 else (lo,hi,c-.85,c+.85); gates[r].append(q); WIN[k]=c
hit=lambda p,q:p[0]<q[1] and p[1]>q[0] and p[2]<q[3] and p[3]>q[2]
for r,(a,b,c,d) in R_.items():
    used=taken[r]=list(gates[r]); mid=((a+b)/2,(c+d)/2); t=TYPE[r]
    if t=='dining': used.append((mid[0]-2.4,mid[0]+2.4,mid[1]-1.5,mid[1]+1.5))
    for name in WANT[t]:
        W_,Dp,fn=ITEM[name]; done=False; tries=[(s,u) for s in range(4) for u in np.linspace(0,1,9)]; random.shuffle(tries)
        if name=='bed': tries.sort(key=lambda q:abs(q[1]-.5))
        for s,u in tries:
            e=.14; lo,hi=((a,b) if s<2 else (c,d)); L0,L1=lo+.22+W_/2,hi-.22-W_/2
            if L1<=L0: continue
            v=L0+(L1-L0)*u; x,y,r_=[(v,d-e-Dp/2,0),(v,c+e+Dp/2,math.pi),(b-e-Dp/2,v,-R),(a+e+Dp/2,v,R)][s]; hw,hd=(W_/2,Dp/2) if s<2 else (Dp/2,W_/2); q=(x-hw-.04,x+hw+.04,y-hd-.04,y+hd+.04)
            if any(hit(q,z) for z in used): continue
            if min(b-a,d-c)<5.2 and Dp>.9 and (hit(q,(mid[0]-.45,mid[0]+.45,mid[1]-.45,mid[1]+.45))): continue
            used.append(q); p=place(x,y,r_); LOOT+=[tuple(p@V(z)) for z in fn(p)]; done=True; break
    # carpets, a table in the middle, light
    if t in('bed','sitting','study','library','music','trophy','gallery'): w_,h_=min(b-a,d-c)*.62,min(b-a,d-c)*.44; rug(*mid,*( (h_*1.8,w_) if b-a>d-c+2 else (w_,h_*1.8) if d-c>b-a+2 else (w_,h_)),random.choice(['rug','velvet']))
    if t=='hall': box(-1.5,1.5,-4.6,4.6,0,.015,'velvet',.004)
    if t=='dining':
        table(*mid,0,3.0,1.15,.78,'oak'); P=place(*mid); [chair(mid[0]+x,mid[1]+s*.95,0 if s>0 else math.pi,'oak') for x in(-1,0,1) for s in(-1,1) if (x,s)!=(1,-1)]; [candle(P,x,0,.83,12,3) for x in(-.8,.8)]; [lathe([(.0,.83),(.11,.835),(.13,.85),(.125,.852),(.0,.84)],'cream',place(mid[0]+x,mid[1]+s*.38),16) for x in(-1,0,1) for s in(-1,1)]; LOOT+=[(mid[0]+.1,mid[1]+.05,.835),(mid[0]-1.3,mid[1],.835)]
def lampon(x,y,z,pw): 
    lathe([(.012,z),(.012,HH)],'dark',place(x,y),6); lathe([(.02,z),(.13,z-.05),(.16,z-.14),(.10,z-.24),(.02,z-.27)],'glowwarm',place(x,y),14); lathe([(.05,z+.03),(.17,z-.045),(.165,z-.06),(.13,z-.05)],'yellow',place(x,y),14); point(x,y,z-.40,pw,(1,.60,.28),.14)
dark=0
for r,(a,b,c,d) in R_.items():
    t=TYPE[r]; x,y=(a+b)/2,(c+d)/2
    if t=='hall':                                     # the big chandelier
        lathe([(.02,3.9),(.02,5.5)],'dark',place(0,0),8)
        for R0,z,n in((1.0,3.55,10),(.55,3.95,6)):
            tube([(R0*math.cos(k*math.tau/24),R0*math.sin(k*math.tau/24),z) for k in range(25)],.028,'yellow',6)
            for k in range(n): q=k*math.tau/n; u,v=R0*math.cos(q),R0*math.sin(q); lathe([(.05,z+.02),(.055,z+.035),(.018,z+.04),(.018,z+.16),(.0,z+.16)],'cream',place(u,v),8); lathe([(.002,z+.16),(.014,z+.185),(.002,z+.225)],'glowwarm',place(u,v),6); k%2 or tube([(u,v,z),(u*.5,v*.5,z+.12),(0,0,3.95 if R0>.9 else 4.3)],.014,'yellow',5)
        for u,v in((0,0),(0,2.6),(0,-2.6)): point(u,v,3.4,46 if not v else 16,(1,.58,.26),.35)
    elif t in('dining','kitchen','foyer','library','music'):
        for u in((x-2.2,x+2.2) if b-a>7 else (x,)): lampon(u,y,2.45,15)
    elif random.random()<.42: lampon(x,y,2.5,random.uniform(7,13))
    elif t not in('study',): dark+=1
# ---- windows on the outside walls: moonlight between the boards
nwin=0
for k,w in enumerate(WALLS):
    if not w['hard']: continue
    r=w['a'] or w['b']; L=w['n']*G; s=-1 if w['a'] else 1; c=WIN.get(k,w['lo']+L*random.uniform(.25,.75)); p=place(*((c,w['at']) if w['ax']==0 else (w['at'],c)),{(0,-1):0,(0,1):math.pi,(1,-1):-R,(1,1):R}[w['ax'],s])
    if k not in WIN:
        q=[p@V((x,y,0)) for x in(-.4,.4) for y in(0,-.3)]; q=(min(v.x for v in q),max(v.x for v in q),min(v.y for v in q),max(v.y for v in q)); high=any(hit(q,z) for z in taken[r][len(gates[r]):]); v=p@V((0,-.03,0)); picture(v.x,v.y,2.45 if high else 1.8,p.to_euler().z,.6 if high else random.uniform(.6,.85),.45 if high else random.uniform(.6,.85),random.choice(['pic1','pic2'])); continue
    nwin+=1; B=bx(p); B(-.55,.55,-.03,-.01,.95,2.45,m='glow',b=0); [B(*z,m='oak',b=.012) for z in((-.65,-.53,-.10,0,.85,2.55),(.53,.65,-.10,0,.85,2.55),(-.65,.65,-.10,0,2.45,2.57),(-.70,.70,-.16,0,.84,.95),(-.02,.02,-.06,-.02,.95,2.45),(-.55,.55,-.06,-.02,1.68,1.72))]
    for z in(1.15,1.62,2.15): box(-.74,.74,-.145,-.115,-.09,.09,'plank',.006,p@M.Translation((0,0,z))@M.Rotation(random.uniform(-.13,.13),4,'Y'))
    for s_ in(-1,1): tube([p@V((s_*(.74+.05*math.sin(k)),-.16,2.72-.24*k)) for k in range(11)],lambda f:.10+.03*math.sin(f*9),'velvet',8)
    l=bpy.data.lights.new('m','AREA'); l.shape='RECTANGLE'; l.size=1.0; l.size_y=1.4; l.energy=9; l.color=(.42,.60,1); o=bpy.data.objects.new('m',l); o.matrix_world=p@M.Translation((0,-.2,1.7))@M.Rotation(-R*.75,4,'X'); sc.collection.objects.link(o)
# ---- what the years left behind
for i in range(150):
    r=random.choice(list(R_)); a,b,c,d=R_[r]; x,y=random.uniform(a+.4,b-.4),random.uniform(c+.4,d-.4); s=random.uniform(.05,.15); bm=bmesh.new(); n=random.choice((4,4,5)); p=place(x,y,random.uniform(0,6),.018+.0004*i%.01); bm.faces.new([bm.verts.new((s*math.cos(j*math.tau/n+.3)*random.uniform(.8,1.1),s*math.sin(j*math.tau/n+.3)*random.uniform(.7,1.3),0)) for j in range(n)]); finish(bm,'paper' if i%3 else 'wood',p)
def splat(x,y,s,z=.02):
    bm=bmesh.new(); n=22; q=random.random()*9; bm.faces.new([bm.verts.new((x+s*math.cos(j*math.tau/n)*(1+.35*math.sin(j*1.9+q)+.2*random.random()),y+s*math.sin(j*math.tau/n)*(1+.3*math.cos(j*1.3+q)+.2*random.random()),z)) for j in range(n)]); finish(bm,'blood')
for r in random.sample(list(R_),9): a,b,c,d=R_[r]; splat(random.uniform(a+1,b-1),random.uniform(c+1,d-1),random.uniform(.3,.8))
def web(x,y,sx,sy):
    for k in range(3): tube([(x+sx*(.12+.18*k),y,HH-.02),(x+sx*(.07+.09*k),y+sy*(.07+.09*k),HH-.10-.05*k),(x,y+sy*(.12+.18*k),HH-.02)],.003,'cream',3)
for r,(a,b,c,d) in R_.items():
    if r!=HALL: web(a+.12,c+.12,1,1); web(b-.12,d-.12,-1,-1)
print('dark rooms',dark,'windows',nwin,'loot',len(LOOT),'cols',len(cols),flush=True)
# ---- ways for the computer players
solid=np.array([c[:6] for c in cols]+[[*( (w['lo']+a*G,w['lo']+b*G,w['at']-.1,w['at']+.1) if w['ax']==0 else (w['at']-.1,w['at']+.1,w['lo']+a*G,w['lo']+b*G) ),0,HH] for w in WALLS if not w['hard'] for a,b in(lambda h:[(0,w['n'])] if not h else [(0,h[0][0]),(h[0][0]+h[0][1],w['n'])])(w['holes'])])
solid=solid[solid[:,4]<1.6]
def ok(x,y,r=.31): return not ((solid[:,0]-r<x)&(x<solid[:,1]+r)&(solid[:,2]-r<y)&(y<solid[:,3]+r)).any()
def way(p,q): n=max(1,int(math.dist(p,q)/.1)); return all(ok(p[0]+(q[0]-p[0])*i/n,p[1]+(q[1]-p[1])*i/n,.28) for i in range(n+1))
N=[]; E=[]; inroom={r:[] for r in R_}
for w,kind,c,wd,hh in OPEN:
    i=len(N)
    for s,k in((-1,'a'),(1,'b')): N.append((c,w['at']+s*.62) if w['ax']==0 else (w['at']+s*.62,c)); inroom[w[k]].append(len(N)-1)
    E.append((i,i+1)); way(N[i],N[i+1]) or print('blocked door',N[i])
for r,(a,b,c,d) in R_.items():
    C_=[((a+b)/2,(c+d)/2)]+[(x,y) for x in np.arange(a+.7,b-.6,.5) for y in np.arange(c+.7,d-.6,.5)]; m=C_[0]; C_.sort(key=lambda q:math.dist(q,m)); mine=[]
    for q in C_:
        if ok(*q,.36) and all(math.dist(q,N[i])>1.75 for i in mine): N.append(tuple(map(float,q))); mine.append(len(N)-1)
    L=inroom[r]+mine
    for x in range(len(L)):
        for y in range(x+1,len(L)):
            if math.dist(N[L[x]],N[L[y]])<5 and way(N[L[x]],N[L[y]]): E.append((L[x],L[y]))
g=list(range(len(N)))
def root(i):
    while g[i]!=i: i=g[i]
    return i
for i,j in E: g[root(i)]=root(j)
from collections import Counter
SPP or print('nav',len(N),len(E),'parts',Counter(root(i) for i in range(len(N))).most_common(5),flush=True); big=Counter(root(i) for i in range(len(N))).most_common(1)[0][0]; keep=[i for i in range(len(N)) if root(i)==big]; at={i:k for k,i in enumerate(keep)}
data=dict(walls=[[w['ax'],w['at'],w['lo'],w['n'],STY[w['a']] if w['a'] else -1,STY[w['b']] if w['b'] else -1,w['ua'] or 0,w['ub'] or 0,w['holes']] for w in WALLS],doors=DOORS,loot=[[round(x,3),round(z,3),round(-y,3)] for x,y,z in LOOT],nav=[[[round(N[i][0],2),round(-N[i][1],2)] for i in keep],[[at[i],at[j]] for i,j in E if i in at and j in at]],rooms=[[a,b,-d,-c] for a,b,c,d in R_.values()],dens=D_/SZ,size=SZ)
def tone(a):                                          # the same finish the other light pictures get
    a=np.log1p(np.minimum(a,8)*8)
    for _ in range(2): a=cv2.bilateralFilter(a.astype(np.float32),7,.35,2.2)
    a=np.expm1(a)/8; s=np.clip(a/2.0,0,1); return np.where(s<.0031308,s*12.92,1.055*s**(1/2.4)-.055)
if SPP:
    im=bpy.data.images.new('vl',SZ,SZ,float_buffer=True)
    for n in('voxr','voxg','voxb'): m=mats.pop(n); t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=im; m.node_tree.nodes.active=t
    sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in vox]; bpy.context.view_layer.objects.active=vox[0]; bpy.ops.object.join(); vo=bpy.context.object
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=2); a=np.empty(SZ*SZ*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(SZ,SZ,4)[::-1,:,:3].copy(); m=(a.sum(2)>0).astype(np.float32); print('walls light',np.percentile(a[m>0],[5,50,95]),flush=True)
    a=np.log1p(np.minimum(a,8)*8)
    for _ in range(3): a=cv2.bilateralFilter(a,9,.4,3)          # smooth the render grain away, keep the edges of the shadows
    a=np.expm1(cv2.medianBlur(a.astype(np.float32),5))/8*m[...,None]
    out=a.copy(); have=m.copy()
    for k in(5,15,41,101):                            # behind doors there is no light yet: borrow it from next to them
        q=cv2.GaussianBlur(out*have[...,None],(k,k),0); z=cv2.GaussianBlur(have,(k,k),0); f=(have<.5)&(z>.02); out[f]=(q/np.maximum(z,1e-4)[...,None])[f]; have[f]=1
    cv2.imwrite(f'{OUT}/mansion_walls.jpg',(np.clip(tone(out),0,1)[...,::-1]*255+.5).astype(np.uint8),[1,92])
else: [mats.pop(n,0) for n in('voxr','voxg','voxb')]
export('mansion'); f=f'{OUT}/mansion{"" if SPP else "_plan"}.json'; q=json.load(open(f)); q.update(data); json.dump(q,open(f,'w'))
