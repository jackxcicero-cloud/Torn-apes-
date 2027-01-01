"""Shared building tools: textured parts, walls, furniture, light baking and export."""
import bpy, bmesh, sys, json, math, random
import numpy as np, cv2
from mathutils import Vector as V, Matrix as M
TEX,OUT,SPP=sys.argv[1],sys.argv[2],int(sys.argv[3]); R=math.pi/2
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
SEG,TINY=2,0                                    # big maps use simpler edges: SEG 1, and none on edges up to TINY
H=4.2; ROOMS=[]; MAIN=0; RAILS=[(0,.14,'dark',.025)]; anchors={}; solos=[]
def setup(h,rooms,main,rails=None):
    global H,MAIN,RAILS
    H=h; ROOMS[:]=rooms; MAIN=main
    if rails: RAILS=rails
ALIAS={}                                          # swap one material for another across all furniture
SCALE=dict(padw=2.0,padf=2.4,wallp=1.6,carp=2.2,tile=1.24,crust=.5,sky=2.6,corkb=1.2,atomic=2.0,velvet=3.0,shag=1.2,white=1.6,vanw=2,vanr=1.4,schw=3.2,tentr=1.2,tentg=1.2,tentp=1.2,mud=3.4,plush=.6,plushr=.6,plushb=.6,plushg=.6,plushy=.6,plushn=.6,plushc=.6,drift=1.4,lake=6,scale=.35,glass2=1,frost=2.4,cookie=1.6,cane=.5,choc=1.6,gump=1.2,gumb=1.2,gumy=1.2,gumg=1.2,lolly=1,wafer=.8,blood=1,grime=1.6,flesh=1,sage=1.6,butter=1.6,slate=1.2,moss=1.4,walk=2,red2=1.4,blue2=1.4,yellow2=1.4,honey=.6,oak=1.8,siding=1.6,sidb=1.6,sidy=1.6,sidr=1.6,brick=1.1,shingle=2,road=3,lawn=3,navy=1.0,wall=3,floor=2,ceil=3,stone=2.4,bark=1.6,leaf=.9,plank=1.5,paper=1.5,teal=1.6,cream=1.6,check=1.6,sofa=1.0,rug=1.6,pic1=1,pic2=1,grass=3,quilt=1.2,metal=1.6,dark=1.2,blue=1.4,yellow=1.4,red=1.4,green=1.4,hazard=.8,wood=.55,card=1)
mats={}
def mat(n):
    if n in mats: return mats[n]
    m=mats[n]=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
    if n.startswith('glow'):
        c=dict(glowred=(1,.03,.015,1),glowwarm=(1,.55,.22,1),glowfire=(1,.28,.05,1)).get(n,(.8,.92,1,1))
        b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=c; b.inputs['Emission Strength'].default_value=1
    else:
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{TEX}/{n}.jpg'); u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='uv'
        nt.links.new(u.outputs[0],t.inputs[0]); nt.links.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.8
    return m
objs=[]; cols=[]
def far(n):                                        # objects made since n are scenery: give them less of the light map
    for o in objs[n:]: a=o.data.attributes.new('far','FLOAT','POINT'); a.data.foreach_set('value',[1.]*len(o.data.vertices))
def finish(bm,m,xf=None,bev=0,smooth=False):
    m=ALIAS.get(m,m)
    if xf: bm.transform(xf)
    bev=bev if bev>TINY else 0
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=SEG,profile=.6,affect='EDGES')
    bm.normal_update(); uv=bm.loops.layers.uv.new('uv'); s=SCALE.get(m,1)
    inv=xf.inverted() if xf else M()
    for f in bm.faces:
        f.smooth=smooth or bev>0; n=(inv.to_3x3()@f.normal); a=[abs(q) for q in n]
        for l in f.loops:
            p=inv@l.vert.co if xf else l.vert.co
            c=(p.x,p.y) if a[2]>=max(a[:2]) else ((p.y,p.z) if a[0]>a[1] else (p.x,p.z))
            l[uv].uv=(c[0]/s,c[1]/s)
    me=bpy.data.meshes.new(m); bm.to_mesh(me); bm.free(); me.materials.append(mat(m))
    o=bpy.data.objects.new(m,me); sc.collection.objects.link(o); objs.append(o)
    if bev:
        w=o.modifiers.new('n','WEIGHTED_NORMAL'); w.keep_sharp=True
    return o
def box(x0,x1,y0,y1,z0,z1,m,bev=.006,xf=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    bm.transform(M.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@M.Diagonal((x1-x0,y1-y0,z1-z0,1)))
    return finish(bm,m,xf,bev)
def col(x0,x1,y0,y1,z0,z1): cols.append([x0,x1,y0,y1,z0,z1])
def slab(x0,x1,y0,y1,z0,z1): cols.append([x0,x1,y0,y1,z0,z1,1])          # something people walk on: a floor or a step
import contextlib
@contextlib.contextmanager
def up(z):                                         # everything made inside stands on the floor at height z
    n,c=len(objs),len(cols); yield
    for o in objs[n:]: o.data.transform(M.Translation((0,0,z)))
    for q in cols[c:]: q[4]+=z; q[5]+=z
navr,navd,navs=[],[],[]                             # rooms, doors and stairs, for tools/nav
def minus(r,holes):                                # a rectangle with rectangles cut out of it
    out=[r]
    for a,b,c,d in holes:
        new=[]
        for p,q,u,v in out:
            if a>=q or b<=p or c>=v or d<=u: new.append((p,q,u,v)); continue
            A,B=max(a,p),min(b,q)
            if A>p: new.append((p,A,u,v))
            if B<q: new.append((B,q,u,v))
            if c>u: new.append((A,B,u,c))
            if d<v: new.append((A,B,d,v))
        out=new
    return out
def sheet(r,z,m,down=False):
    a,b,c,d=r; bm=bmesh.new(); vs=[bm.verts.new(p) for p in((a,c,z),(b,c,z),(b,d,z),(a,d,z))]; bm.faces.new(vs[::-1] if down else vs); finish(bm,m)
def walls(rooms,doors,z0,z1,lintel,m='wall',G=.1,keep=None):        # solid walls around rooms, in as few boxes as possible
    old=ROOMS[:]; ROOMS[:]=rooms+doors; X0=min(r[0] for r in ROOMS)-.6; Y0=min(r[2] for r in ROOMS)-.6; nx=round((max(r[1] for r in ROOMS)+.6-X0)/G); ny=round((max(r[3] for r in ROOMS)+.6-Y0)/G)
    op=np.zeros((nx,ny),bool); near=op.copy(); I=lambda v,o:int(round((v-o)/G))
    for a,b,c,d in ROOMS: op[I(a,X0):I(b,X0),I(c,Y0):I(d,Y0)]=True; near[max(0,I(a,X0)-3):I(b,X0)+3,max(0,I(c,Y0)-3):I(d,Y0)+3]=True
    left=near&~op
    while left.any():
        i,j=np.argwhere(left)[0]; best=None
        for order in((0,1),(1,0)):
            i1,j1=i+1,j+1
            for ax in order:
                if ax==0:
                    while i1<nx and left[i1,j:j1].all(): i1+=1
                else:
                    while j1<ny and left[i:i1,j1].all(): j1+=1
            if not best or (i1-i)*(j1-j)>best[0]: best=((i1-i)*(j1-j),i1,j1)
        _,i1,j1=best; left[i:i1,j:j1]=False; w=[round(v,2) for v in(X0+i*G,X0+i1*G,Y0+j*G,Y0+j1*G)]; wall(*w,z0,z1,m=keep(w) if keep else m)
    for d in doors: wall(*d,lintel,z1,m=m)
    ROOMS[:]=old
def stairs(axis,at0,at1,lo,hi,z0,z1,m='floor',side='dark'):          # from lo (bottom) to hi (top) along the axis, solid underneath
    n=round((z1-z0)/.125); s=(hi-lo)/n
    for k in range(n):
        u=sorted((lo+k*s,lo+(k+1)*s)); z=z0+(k+1)*(z1-z0)/n; q=(at0,at1,*u) if axis=='y' else (*u,at0,at1); box(*q,z-.125 if k else z0,z,m,0); slab(*q,z0,z)
    for a in(at0,at1):                              # solid sides
        pts=[(lo,z0),(hi,z0),(hi,z1),(lo,z0+.125)]; bm=bmesh.new(); f=bm.faces.new([bm.verts.new((a,u,z) if axis=='y' else (u,a,z)) for u,z in pts]); bm.normal_update()
        if (f.normal.x if axis=='y' else f.normal.y)*(1 if a==at1 else -1)<0: f.normal_flip()
        finish(bm,side)
    c=(at0+at1)/2; P=lambda u,z:(c,u,z) if axis=='y' else (u,c,z); e=.55*(1 if hi>lo else -1); navs.append([P(lo-e,z0)]+[P(lo+(hi-lo)*t,z0+(z1-z0)*t) for t in(.34,.67)]+[P(hi+e,z1)])
def rail(x0,y0,x1,y1,z,m='yellow'):
    L=math.dist((x0,y0),(x1,y1)); n=max(1,round(L/1.6)); t=.025
    for k in range(n+1): x,y=x0+(x1-x0)*k/n,y0+(y1-y0)*k/n; box(x-t,x+t,y-t,y+t,z,z+1,m,0)
    for h in(.5,.98): box(min(x0,x1)-t,max(x0,x1)+t,min(y0,y1)-t,max(y0,y1)+t,z+h-.03,z+h+.03,m,0)
    col(min(x0,x1)-t,max(x0,x1)+t,min(y0,y1)-t,max(y0,y1)+t,z,z+1)
def lathe(prof,m,xf,seg=28):
    bm=bmesh.new(); rings=[[bm.verts.new((r*math.cos(a*math.tau/seg),r*math.sin(a*math.tau/seg),z)) for a in range(seg)] for r,z in prof]
    for A,B in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    o=finish(bm,m,xf,0,True); e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=.7; return o
inside=lambda p:any(a-1e-4<p.x<b+1e-4 and c-1e-4<p.y<d+1e-4 for a,b,c,d in ROOMS)
def wall(x0,x1,y0,y1,z0=0,z1=None,m='wall'):
    z1=H if z1 is None else z1
    col(x0,x1,y0,y1,z0,z1); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    bm.transform(M.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))@M.Diagonal((x1-x0,y1-y0,z1-z0,1))); bm.normal_update(); kill=[]
    for f in bm.faces:
        pts=[f.calc_center_median().lerp(v.co,t)+f.normal*.05 for v in f.verts for t in (0,.5,.95)]
        if f.normal.z>.5 or (f.normal.z<-.5 and z0==0) or not any(map(inside,pts)): kill.append(f)
    bmesh.ops.delete(bm,geom=kill,context='FACES'); finish(bm,m)
    if z0==0:                                   # skirting, only where the room can see it
        for nx,ny in ((1,0),(-1,0),(0,1),(0,-1)):
            for a,b,c,d in ROOMS[:MAIN]:
                if nx: X=x1 if nx>0 else x0; ok=abs((a if nx>0 else b)-X)<.01; lo,hi=max(c,y0),min(d,y1)
                else: X=y1 if ny>0 else y0; ok=abs((c if ny>0 else d)-X)<.01; lo,hi=max(a,x0),min(b,x1)
                if ok and hi-lo>.1:
                    
                    for r0,r1,rm,rt in RAILS:
                        t=sorted((X-.01,X+rt*(nx or ny)))
                        box(*( (t[0],t[1],lo,hi) if nx else (lo,hi,t[0],t[1]) ),r0,r1,rm,.004)
def floors(fm='floor',cm='ceil',special={}):
    for a,b,c,d in ROOMS:
        for z,m in ((0,fm),(H,cm)):
            if z and (b-a<.4 or d-c<.4): continue
            bm=bmesh.new(); vs=[bm.verts.new(p) for p in ((a,c,z),(b,c,z),(b,d,z),(a,d,z))]; bm.faces.new(vs if not z else vs[::-1]); finish(bm,special.get((a,c),m) if not z else m)
    # door frames with hazard tape
def frame(axis,at,lo,hi):
    for s in (-1,1):
        e=at+s*.15
        def b(u0,u1,z0,z1,m,t=.05):
            q=sorted((e-s*.02,e+s*t)); box(*((u0,u1,*q) if axis=='y' else (*q,u0,u1)),z0,z1,m,.008)
        b(lo-.14,lo,0,2.9,'metal'); b(hi,hi+.14,0,2.9,'metal'); b(lo-.14,hi+.14,2.9,3.2,'hazard',.07)
def place(x,y,r=0,z=0): return M.Translation((x,y,z))@M.Rotation(r,4,'Z')
def pcol(xf,x0,x1,y0,y1,z0,z1):
    c=[xf@V((x,y,z)) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]; col(*[f(p[i] for p in c) for i in range(3) for f in(min,max)])
def locker(x,y,r):                                # double-door steel cabinet, front = -Y
    p=place(x,y,r); B=lambda *a,m='metal',b=.008:box(*a,m,b,p)
    B(-.6,.6,-.26,.28,.08,2.1); B(-.56,.56,-.22,.24,0,.09,m='dark'); B(-.63,.63,-.3,.3,2.1,2.15)
    for s in(-1,1):
        q=sorted((s*.012,s*.585)); B(*q,-.285,-.25,.12,2.07); q=sorted((s*.07,s*.53))
        B(*q,-.293,-.28,.2,1.1); B(*q,-.293,-.28,1.2,1.72)
        for k in range(5): B(*sorted((s*.14,s*.46)),-.30,-.28,1.78+k*.05,1.80+k*.05,m='dark',b=.003)
        B(*sorted((s*.035,s*.06)),-.33,-.28,1.0,1.3,m='dark',b=.006)
    pcol(p,-.6,.6,-.3,.3,0,2.15)
def barrel(x,y,m,tip=False):
    pr=[(.0,0),(.285,0),(.295,.02),(.28,.04),(.28,.27),(.297,.29),(.297,.31),(.28,.33),(.28,.57),(.297,.59),(.297,.61),(.28,.63),(.28,.86),(.295,.88),(.29,.9),(.27,.9),(.265,.875),(.01,.875)][1:]
    xf=place(x,y,random.random()*6)
    if tip: xf=M.Translation((x,y,.295))@M.Rotation(.7,4,'Z')@M.Rotation(math.pi/2,4,'X')
    lathe(pr,m,xf); lathe([(.04,.87),(.04,.895),(.03,.9)],'dark',xf@M.Translation((.17,0,0)),12)
    if tip: col(x-.45,x+.45,y-.45,y+.45,0,.59)
    else: col(x-.27,x+.27,y-.27,y+.27,0,.9)
def pallet(x,y,r,n=1):
    for k in range(n):
        p=place(x,y,r+random.uniform(-.06,.06),k*.145)
        for i in range(7): box(-.6,.6,-.5+i*.15,-.4+i*.15,.115,.14,'wood',.004,p)
        for yy in(-.45,0,.45): box(-.6,.6,yy-.045,yy+.045,.02,.115,'wood',.004,p)
        for i in(-.5,0,.5): box(i-.05,i+.05,-.5,.5,0,.022,'wood',.003,p)
    pcol(place(x,y,r),-.6,.6,-.5,.5,0,n*.145)
def crate(x,y,s,r,z=0):
    p=place(x,y,r,z); h=s/2; t=.03*s+.02; w=.13*s; box(-h+t,h-t,-h+t,h-t,.02,s-t,'wood',.004,p)
    for a in(-1,1):
        for b in(-1,1): box(*sorted((a*h,a*(h-w))),*sorted((b*h,b*(h-w))),0,s,'wood',.006,p)
        for z0 in(0,s-w):
            box(-h+w,h-w,*sorted((a*h,a*(h-t))),z0,z0+w,'wood',.005,p); box(*sorted((a*h,a*(h-t))),-h+w,h-w,z0,z0+w,'wood',.005,p)
    pcol(p,-h,h,-h,h,0,s)
def carton(x,y,z,a,b,c,r): box(-a/2,a/2,-b/2,b/2,0,c,'card',.006,place(x,y,r,z)); 
def rack(x,y,r,L=2.6):
    p=place(x,y,r)
    for a in(-L/2,L/2):
        for b in(-.4,.4): box(a-.035,a+.035,b-.035,b+.035,0,2.7,'blue',.005,p)
        for k in range(3): box(a-.015,a+.015,-.4,.4,.3+k*.85,.35+k*.85,'blue',.004,p)
    for z in(.35,1.2,2.05):
        for b in(-.42,.42): box(-L/2,L/2,b-.02,b+.02,z-.1,z,'yellow',.005,p)
        box(-L/2+.03,L/2-.03,-.4,.4,z-.01,z+.025,'wood',.004,p); u=-L/2+.4
        while u<L/2-.3:
            w=random.uniform(.3,.55); q=p@V((u,random.uniform(-.06,.06),0))
            if random.random()<.78: carton(q.x,q.y,z+.025,w,random.uniform(.4,.6),random.uniform(.25,.5),r+random.uniform(-.12,.12))
            u+=w+.12
    pcol(p,-L/2,L/2,-.45,.45,0,2.7)
def pipe(a,b,r,m='metal'):
    a,b=V(a),V(b); d=b-a; xf=M.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); L=d.length
    lathe([(r,0),(r,L)],m,xf,18); k=.6
    while k<L: lathe([(r,k-.04),(r*1.35,k-.04),(r*1.35,k+.04),(r,k+.04)],'dark',xf,18); k+=2.4
def forklift(x,y,r):
    p=place(x,y,r); B=lambda *a,m='yellow',b=.03:box(*a,m,b,p)
    B(-.5,.5,-.35,1.15,.3,.75,b=.05); B(-.5,.5,.55,1.2,.7,1.12,b=.09); B(-.27,.27,.2,.65,.75,.9,m='dark',b=.05); B(-.27,.27,.6,.72,.85,1.35,m='dark',b=.05)
    for a in(-.44,.44):
        B(a-.03,a+.03,-.32,-.26,.7,2.1,m='dark',b=.01); B(a-.03,a+.03,.85,.91,1.05,2.1,m='dark',b=.01)
        B(a*.7-.045,a*.7+.045,-.52,-.42,.08,2.3,m='dark',b=.01)
        B(a*.55-.055,a*.55+.055,-1.65,-.55,.07,.11,m='dark',b=.01); B(a*.55-.055,a*.55+.055,-.6,-.55,.07,.65,m='dark',b=.01)
    B(-.48,.48,-.32,.92,2.08,2.14,m='dark',b=.02)
    for z in(.25,.55,1.3,2.2): B(-.36,.36,-.55,-.47,z,z+.08,m='dark',b=.01)
    lathe([(.17,-.015),(.19,0),(.17,.015)],'dark',p@M.Translation((0,.05,1.1))@M.Rotation(.6,4,'X'),20); pipe(p@V((0,-.08,.7)),p@V((0,.05,1.1)),.02,'dark')
    for a in(-.46,.46):
        for yy,rr in((-.12,.27),(.88,.23)): lathe([(rr-.05,-.1),(rr,-.07),(rr,.07),(rr-.05,.1),(rr*.5,.1),(rr*.45,.06)],'dark',p@M.Translation((a,yy,rr))@M.Rotation(math.pi/2*(1 if a>0 else -1),4,'Y'),24)
    pcol(p,-.55,.55,-.6,1.2,0,2.1); pcol(p,-.35,.35,-1.6,-.6,0,.15)
def vent(x,z,y,s):
    box(x-.45,x+.45,*sorted((y,y+s*.04)),z,z+.45,'dark',.008)
    for k in range(6): box(x-.4,x+.4,*sorted((y+s*.03,y+s*.06)),z+.05+k*.065,z+.075+k*.065,'metal',.003)
def lamp(x,y,power,rot=0,w=1.3):
    p=place(x,y,rot,H); box(-w/2,w/2,-.2,.2,-.09,0,'dark',.012,p)
    for s in(-.09,.09): box(-w/2+.05,w/2-.05,s-.05,s+.05,-.1,-.088,'glow',0,p)
    if power:
        l=bpy.data.lights.new('l','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=.35; l.energy=power; l.color=(.78,.9,1)
        o=bpy.data.objects.new('l',l); o.matrix_world=p@M.Translation((0,0,-.12)); sc.collection.objects.link(o)
def alarm(x,y,z,nx,ny,power):
    t=.06; box(*sorted((x-(.13 if ny else 0),x+(.13 if ny else nx*t))),*sorted((y-(.13 if nx else 0),y+(.13 if nx else ny*t))),z-.13,z+.13,'glowred',.01)
    l=bpy.data.lights.new('r','POINT'); l.energy=power; l.color=(1,.05,.03); l.shadow_soft_size=.12; o=bpy.data.objects.new('r',l); o.location=(x+nx*.25,y+ny*.25,z); sc.collection.objects.link(o)
C=M(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
def anchor(name,xf):                              # a named spot the game can look up (converted to y-up, column order)
    m=C@xf@C.inverted(); anchors[name]=[round(m[r][c],5) for c in range(4) for r in range(4)]
def solo(name,fn):                                # a separate moving part, modelled around its own origin
    n=len(objs); fn(); new=objs[n:]; del objs[n:]; bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active=new[0]; bpy.ops.object.convert(target='MESH')
    if len(new)>1: bpy.ops.object.join()
    o=bpy.context.object; o.name=name; o.hide_render=True; solos.append(o)
def point(x,y,z,power,color,size=.15):
    l=bpy.data.lights.new('p','POINT'); l.energy=power; l.color=color; l.shadow_soft_size=size; o=bpy.data.objects.new('p',l); o.location=(x,y,z); sc.collection.objects.link(o)
def tube(pts,rad,m,seg=12):                       # organic tapered tube through points
    pts=[V(p) for p in pts]; bm=bmesh.new(); rings=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); q=d.to_track_quat('Z','Y'); r=rad(i/(len(pts)-1)) if callable(rad) else rad
        rings.append([bm.verts.new(p+q@V((r*math.cos(a*math.tau/seg),r*math.sin(a*math.tau/seg),0))) for a in range(seg)])
    for A,B in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); return finish(bm,m,None,0,True)
def blob(c,s,m,rough=.18,sub=3,seed=0):           # lumpy organic mass
    from mathutils import noise
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in bm.verts: v.co*=1+rough*noise.noise(v.co*2.1+V((seed,seed*2,0)))*1.6+rough*.5*noise.noise(v.co*5+V((seed,0,3))); v.co=V((v.co.x*s[0]+c[0],v.co.y*s[1]+c[1],v.co.z*s[2]+c[2]))
    return finish(bm,m,None,0,True)
# ---- furniture (front = -Y) ----
def bx(p): return lambda *a,m='wood',b=.01:box(*a,m,b,p)
def table(x,y,r,w,d,h,m='wood'):
    p=place(x,y,r); B=bx(p); B(-w/2,w/2,-d/2,d/2,h,h+.05,m=m,b=.015); B(-w/2+.08,w/2-.08,-d/2+.08,d/2-.08,h-.07,h,m=m); pcol(p,-w/2,w/2,-d/2,d/2,h,h+.05)
    for s in(-1,1):
        for t in(-1,1):
            q=(s*(w/2-.1),t*(d/2-.1)); lathe([(.035,0),(.045,.05),(.028,.12),(.042,h*.5),(.030,h*.75),(.045,h-.06)],m,p@M.Translation((*q,0)),14); pcol(p,q[0]-.04,q[0]+.04,q[1]-.04,q[1]+.04,0,h)
def chair(x,y,r,m='wood'):
    p=place(x,y,r); B=bx(p); B(-.22,.22,-.22,.22,.46,.50,m=m)
    for s in(-1,1): B(*sorted((s*.21,s*.17)),-.21,-.17,0,.46,m=m); B(*sorted((s*.21,s*.17)),.17,.21,0,1.0,m=m)
    for z in(.62,.76,.90): B(-.17,.17,.175,.2,z,z+.07,m=m)
    pcol(p,-.22,.22,-.22,.22,0,.5); pcol(p,-.22,.22,.15,.22,.5,1.0)
def sofa(x,y,r,m='sofa',w=2.1):
    p=place(x,y,r); B=bx(p); B(-w/2+.04,w/2-.04,-.41,.40,.1,.36,m=m,b=.012); B(-w/2+.03,w/2-.03,.18,.45,.2,.95,m=m,b=.014)          # nothing flush with the arms: flush faces bake black
    for s in(-1,1): B(*sorted((s*w/2,s*(w/2-.24))),-.46,.42,.1,.64,m=m,b=.016); B(*sorted((s*.003,s*(w/2-.235))),-.44,.2,.33,.5,m=m,b=.014); B(*sorted((s*.003,s*(w/2-.235))),.08,.24,.48,.86,m=m,b=.014); lathe([(.03,0),(.045,.1)],'wood',p@M.Translation((s*(w/2-.1),-.36,0)),10)
    pcol(p,-w/2,w/2,-.46,.45,0,.5); pcol(p,-w/2,w/2,.12,.45,.5,.95)
def floorlamp(x,y,h=1.5,power=18,color=(1,.62,.3)):
    p=place(x,y); lathe([(.15,0),(.15,.02),(.03,.05),(.018,.1),(.018,h-.1),(.03,h-.08)],'dark',p,18); lathe([(.21,h-.12),(.13,h+.16)],'glowwarm',p,22); point(x,y,h+.35,power*.5,color); point(x,y,h-.3,power*.6,color); pcol(p,-.12,.12,-.12,.12,0,h)
def rug(x,y,w,d,m='rug',r=0): box(-w/2,w/2,-d/2,d/2,0,.015,m,.004,place(x,y,r))
def picture(x,y,z,r,w,h,m):
    p=place(x,y,r,z); B=bx(p); B(-w/2,w/2,-.03,0,-h/2,h/2,m='wood'); o=B(-w/2+.05,w/2-.05,-.036,-.028,-h/2+.05,h/2-.05,m=m,b=.002)
    for l in o.data.uv_layers['uv'].data: l.uv=(l.uv[0]/w+.5,l.uv[1]/h+.5)

def export(name):
    if not SPP: json.dump(dict(cols=[[round(v,3) for v in c] for c in cols],navr=navr,navd=navd,navs=navs),open(f'{OUT}/{name}_plan.json','w')); return print('plan',len(cols))
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.join(); ob=bpy.context.object; ob.name=name
    me=ob.data; me.uv_layers.new(name='light'); me.uv_layers.active=me.uv_layers['light']
    co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co)
    if 'far' in me.attributes: f=np.empty(len(me.vertices),np.float32); me.attributes['far'].data.foreach_get('value',f); me.vertices.foreach_set('co',(co.reshape(-1,3)*np.where(f>.5,.22,1)[:,None]).ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0006,scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); me.vertices.foreach_set('co',co); me.update()
    if 'far' in me.attributes: me.attributes.remove(me.attributes['far'])
    print('tris',sum(len(p.vertices)-2 for p in me.polygons),flush=True)
    LM=int(__import__('os').environ.get('LM',0)); SZ=LM or (4096 if SPP>64 else 2048); im=bpy.data.images.new('lm',SZ,SZ,float_buffer=True)
    for m in me.materials:
        n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; u=m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map='light'; m.node_tree.links.new(u.outputs[0],n.inputs[0]); m.node_tree.nodes.active=n
    sc.render.engine='CYCLES'; sc.cycles.samples=SPP; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; sc.render.bake.margin=4
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4)
    pass
    a=np.empty(SZ*SZ*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(SZ,SZ,4)[::-1,:,:3].copy()
    print('light pct',np.percentile(a[a.sum(2)>0],[5,50,95,99]))
    a=np.log1p(np.minimum(a,8)*8); 
    for _ in range(2): a=cv2.bilateralFilter(a,7,.35,2.2)
    a=np.expm1(a)/8; a=cv2.resize(a,(2048,2048),interpolation=cv2.INTER_AREA) if SZ>2048 and not LM else a
    MAX=2.0; s=np.clip(a/MAX,0,1); s=np.where(s<.0031308,s*12.92,1.055*s**(1/2.4)-.055)
    a=(s[...,::-1]*255).astype(np.float32); m=cv2.medianBlur((a+.5).astype(np.uint8),5).astype(np.float32)   # remove render speckles
    w=np.clip((np.abs(a-m).max(2)-5)/8,0,1)[...,None]; a=a*(1-w)+m*w
    for _ in range(2): a=cv2.bilateralFilter(a,9,14,3)
    cv2.imwrite(f'{OUT}/{name}_light.jpg',(a+.5).astype(np.uint8),[1,93])
    for m in mats.values():                       # export plain named materials; the game attaches textures
        for n in [n for n in m.node_tree.nodes if n.type=='TEX_IMAGE']: m.node_tree.nodes.remove(n)
    for o in solos: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',use_selection=True,export_yup=True)
    json.dump(dict(cols=[[round(v,3) for v in c] for c in cols],anchors=anchors),open(f'{OUT}/{name}.json','w'))
