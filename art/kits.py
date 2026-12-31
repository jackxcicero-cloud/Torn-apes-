"""What comes out of the Cartoon Grub and the Sock Monkey: the same pieces as gore.py, each in its own art style.
usage: python kits.py OUTDIR toon|sock|bolt      Flat colours from one tiny palette, so every piece is a single draw."""
import bpy, bmesh, sys, math, random
from mathutils import Vector as V, Matrix as M, Euler, noise
OUT,KIND=sys.argv[1:3]; random.seed(5); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; T=KIND=='toon'
PAL=dict(red='ff2f3c',ink='0d0b0b',white='fff6ea',pink='ff93a6',dark='a80f22',gold='ffc93a',grey='8d93a0',brown='7a4a28') if T else dict(steel='a9b0b8',dark='17130f',oil='1b130c',brass='d6a02c',red='c02a22',rust='8a4a22',white='fbf6e2',blue='1f5f9e',shine='6b5a44') if KIND=='bolt' else dict(fluff='fbf3e2',fluff2='e9dcc3',red='cf3b36',dark='7c1f1f',brown='9c6236',wood='d8b07a',thread='3a2219',button='5a2d16')
N=list(PAL); im=bpy.data.images.new('pal',len(N)*8,8,alpha=False); im.pixels=[v for _ in range(8) for n in N for _ in range(8) for v in(*[int(PAL[n][i:i+2],16)/255 for i in(0,2,4)],1)]; im.pack()
mt=bpy.data.materials.new('kit'); mt.use_nodes=True; mt.use_backface_culling=True; nt=mt.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.42 if T else .30 if KIND=='bolt' else 1.; ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=im; ti.interpolation='Closest'; nt.links.new(ti.outputs[0],b.inputs['Base Color'])
class P:                                             # one piece, built up out of parts
    def __init__(s,name): s.n=name; s.b=bmesh.new(); s.uv=s.b.loops.layers.uv.new('UVMap')
    def put(s,b2,c,smooth=True):
        me=bpy.data.meshes.new('t'); b2.to_mesh(me); b2.free(); k=len(s.b.faces); s.b.from_mesh(me); s.b.faces.ensure_lookup_table(); u=((N.index(c)+.5)/len(N),.5)
        for f in s.b.faces[k:]:
            f.smooth=smooth
            for l in f.loops: l[s.uv].uv=u
        return s
    def ball(s,c,p,r,sub=2,rough=0,seed=0):
        q=bmesh.new(); bmesh.ops.create_icosphere(q,subdivisions=sub,radius=1); r=V((r,)*3) if isinstance(r,(int,float)) else V(r)
        for v in q.verts: k=1+rough*noise.noise(v.co*2.3+V((seed*7.1,0,0))); v.co=V(p)+V((v.co.x*r.x,v.co.y*r.y,v.co.z*r.z))*k
        return s.put(q,c)
    def cyl(s,c,a,b2,r,r2=None,seg=14):
        a,b2=V(a),V(b2); d=b2-a; q=bmesh.new(); bmesh.ops.create_cone(q,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=d.length,matrix=M.Translation((a+b2)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4()); s.put(q,c); return s
    def tube(s,c,pts,r,seg=7):
        for i,(a,b2) in enumerate(zip(pts,pts[1:])): s.cyl(c,a,b2,r,seg=seg)
        for p in pts: s.ball(c,p,r,1)
        return s
    def flat(s,c,pts,z0,z1,m=M()):                  # a cut-out shape with thickness
        q=bmesh.new(); f=q.faces.new([q.verts.new((x,y,z0)) for x,y in pts]); e=bmesh.ops.extrude_face_region(q,geom=[f])['geom']; [setattr(v.co,'z',z1) for v in e if isinstance(v,bmesh.types.BMVert)]; bmesh.ops.recalc_face_normals(q,faces=q.faces[:]); bmesh.ops.triangulate(q,faces=[f for f in q.faces if len(f.verts)>4]); bmesh.ops.transform(q,matrix=m,verts=q.verts[:]); return s.put(q,c,False)
    def outline(s,w):                                # cartoon ink: a slightly bigger copy, inside out
        me=bpy.data.meshes.new('o'); s.b.to_mesh(me); q=bmesh.new(); q.from_mesh(me); q.loops.layers.uv.active and None; bmesh.ops.remove_doubles(q,verts=q.verts[:],dist=1e-5); q.normal_update()
        for v,n in[(v,v.normal.copy()) for v in q.verts]: v.co+=n*w
        bmesh.ops.reverse_faces(q,faces=q.faces[:]); [q.loops.layers.uv.remove(l) for l in list(q.loops.layers.uv)]; return s.put(q,'ink')
    def done(s):
        me=bpy.data.meshes.new(s.n); s.b.to_mesh(me); me.materials.append(mt); o=bpy.data.objects.new(s.n,me); sc.collection.objects.link(o); print(s.n,len(me.polygons)); return o
def blob(n,r,am,seed,ry=1): R=random.Random(seed); ph=[R.uniform(0,6.3) for _ in range(3)]; return [((r*(1+am*math.sin(5*a+ph[0])+am*.6*math.sin(3*a+ph[1])+am*.4*math.sin(8*a+ph[2])))*math.cos(a),(r*ry*(1+am*math.sin(5*a+ph[0])+am*.6*math.sin(3*a+ph[1])+am*.4*math.sin(8*a+ph[2])))*math.sin(a)) for a in(i/n*math.tau for i in range(n))]
scale=lambda L,k:[(x*k,y*k) for x,y in L]
circ=lambda r,n=24,ry=1:[(r*math.cos(i/n*math.tau),r*ry*math.sin(i/n*math.tau)) for i in range(n)]
heart=lambda r:[(r*.062*16*math.sin(a)**3,r*.062*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in(i/28*math.tau for i in range(28))]
def fluff(p,c,r,n,seed,col='fluff'):                  # a tuft of stuffing
    R=random.Random(seed)
    for i in range(n): d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*(r*.55 if n>1 else 0); p.ball(col if i%4 else 'fluff2' if col=='fluff' else col,V(c)+d,r*R.uniform(.5,.78),1 if p.n=='drop' else 2,.5,seed+i)
    return p
def squiggle(n,L,am,seed): R=random.Random(seed); return [V((-L/2+L*i/n,am*math.sin(i*1.35+seed),am*.6*math.cos(i*1.1+seed*2))) for i in range(n+1)]
E=M.Rotation(math.pi/2,4,'Y')                          # z of a flat shape -> +x
if T:
    def bone(name,L,r): p=P(name); p.cyl('white',(-L,0,0),(L,0,0),r*.62); [p.ball('white',(s*L,k*r*.72,0),r) for s in(1,-1) for k in(1,-1)]; return p.outline(.0028)
    bone('bone0',.050,.0165).done(); bone('bone1',.030,.0115).done()
    def ham(p,R,m,ry=1): p.flat('red',circ(R,28,ry),-.012,.004,m); p.flat('pink',circ(R*.80,24,ry),.0,.0062,m); p.flat('red',circ(R*.70,24,ry),.0,.0074,m); p.flat('white',circ(R*.30,18),.0,.013,m); p.flat('dark',circ(R*.13,12),.0,.0142,m); return p
    ham(P('meat0'),.048,M.Translation((0,0,0)),.8).outline(.003).done()
    q=P('meat1'); q.tube('red',[V((.036*math.sin(a),-.036*math.cos(a)+.012,0)) for a in(-1.1,-.7,-.3,.1,.5,.9,1.1)],.0145,10); [q.ball('pink',(.040*s,-.003,0),.007) for s in(1,-1)]; q.outline(.0028).done()          # a sausage
    q=P('meat2'); q.flat('red',scale(blob(22,.044,.10,3),1),-.012,.010); q.flat('white',scale(blob(22,.044,.10,3),.34),.0,.0125); q.outline(.003).done()
    q=P('meat3'); q.flat('red',heart(.036),-.010,.010); q.ball('white',(-.013,.012,.010),(.005,.007,.002),1); q.outline(.003).done()
    q=P('drop'); q.ball('red',(0,0,0),.0095); q.cyl('red',(0,0,.004),(0,0,.021),.0082,.0008,10); q.outline(.0016).done()
    for i in range(3): S=blob(40,.074,.17,i+1); q=P(f'splat{i}'); q.flat('ink',scale(S,1.10),0,.0016); q.flat('red',S,.0,.0032); [q.flat('ink',circ(r*1.3),0,.0016,M.Translation((x,y,0))) and q.flat('red',circ(r),0,.0032,M.Translation((x,y,0))) for x,y,r in((.088*math.cos(i*2+1),.088*math.sin(i*2+1),.010),(.092*math.cos(i*2+3.6),.092*math.sin(i*2+3.6),.007))]; q.flat('white',circ(.009,12,.6),.0,.0040,M.Translation((-.022,.026,0))@M.Rotation(.6,4,'Z')); q.done()
    S=blob(56,.225,.10,9); q=P('pool0'); q.flat('ink',scale(S,1.04),0,.0030); q.flat('red',S,0,.0052); q.flat('white',circ(.022,14,.5),0,.0062,M.Translation((-.07,.08,0))@M.Rotation(.6,4,'Z')); q.done()
    q=P('gut'); q.tube('pink',[(-.021,0,0),(0,.002,0),(.021,0,0)],.0125,10); q.outline(.0026).done()          # links of sausage
    ham(P('stump'),.052,E@M.Translation((0,0,.004))).outline(.0036).done(); ham(P('neck'),.074,E@M.Translation((0,0,.004)),1.05).outline(.004).done()
    for n,a,b2 in(('wound0',.066,.070),('wound1',.060,.032),('wound2',.080,.078)): S=blob(32,a,.07,len(n)+int(a*900),b2/a); q=P(n); q.flat('ink',scale(S,1.14),-.030,.0030); q.flat('red',S,-.02,.0052); q.flat('dark',scale(S,.62),-.01,.0066); q.done()
    q=P('xeye'); [q.flat('ink',[(-.034,-.0065),(.034,-.0065),(.034,.0065),(-.034,.0065)],-.012,.004,M.Rotation(a,4,'Z')) for a in(.85,-.85)]; q.done()
    q=P('eyeball'); q.ball('white',(0,0,0),.034,3); F=M.Translation((0,-.0335,0))@M.Rotation(math.pi/2,4,'X'); q.flat('ink',[(0,0)]+[(.017*math.cos(a),.017*math.sin(a)) for a in(.75+i/18*5.1 for i in range(19))],-.008,.0016,F); q.outline(.0032).done()
    q=P('inside')                                     # a cartoon's insides: ribs, a heart, a string of sausages
    q.cyl('white',(-.006,.055,-.20),(-.006,.060,-.62),.011)
    for k in range(5): z=-.25-k*.052; q.tube('white',[V((-.008,.05-.115*t,z-.030*math.sin(t*2.6))) for t in(0,.25,.5,.75,1)],.0082)
    q.flat('red',heart(.040),-.006,.012,M.Translation((-.010,-.012,-.315))@M.Rotation(-math.pi/2,4,'Y')@M.Rotation(-math.pi/2,4,'Z'))
    q.tube('pink',[V((-.012,-.02+.055*math.sin(i*1.25),-.50-.017*i)) for i in range(13)],.016,9); q.outline(.0030).done()
elif KIND=='bolt':                                    # a machine's insides: gears, springs, wires and black oil
    def gear(p,c,R,n,m=M(),th=.007):
        pts=[]
        for i in range(n):
            for a,k in((-.30,.80),(-.20,1),(.20,1),(.30,.80)): q=(i+a)/n*math.tau; pts.append((R*k*math.cos(q),R*k*math.sin(q)))
        p.flat(c,pts,-th,th,m); p.flat('dark',circ(R*.34,16),0,th+.0008,m); p.flat('dark',circ(R*.34,16),0,-th-.0008,m); p.flat('steel',circ(R*.20,12),-th*1.8,th*1.8,m); return p
    def coil(p,c,a,b2,R,n,r=.0022): a,b2=V(a),V(b2); d=(b2-a); q=d.to_track_quat('Z','Y'); return p.tube(c,[a+d*(i/(n*8))+q@V((R*math.cos(i/8*math.tau),R*math.sin(i/8*math.tau),0)) for i in range(n*8+1)],r,5)
    wires=lambda p,at,sg=1:[p.tube(c,[V(at)+V((sg*(.010+.011*i),.030*math.cos(k*2.1)*(.5+.22*i)+.004*math.sin(i*2+k),.030*math.sin(k*2.1)*(.5+.22*i)-.004*i*i*.6)) for i in range(5)],.0032,6) and p.ball('brass',V(at)+V((sg*.056,.030*math.cos(k*2.1)*1.38,.030*math.sin(k*2.1)*1.38-.038)),.0040,1) for k,c in enumerate(('red','blue','brass'))]
    gear(P('meat0'),'brass',.044,11).done(); coil(P('meat1'),'steel',(-.036,0,0),(.036,0,0),.018,5,.0034).done(); gear(P('meat2'),'steel',.032,8).done()
    q=P('meat3'); q.cyl('steel',(-.030,0,0),(.020,0,0),.0085,seg=12); q.cyl('brass',(.018,0,0),(.034,0,0),.019,seg=6); [q.cyl('dark',(-.028+i*.008,0,0),(-.025+i*.008,0,0),.0098,seg=12) for i in range(5)]; q.done()
    q=P('bone0'); q.cyl('steel',(-.055,0,0),(.050,0,0),.0095); q.cyl('brass',(-.062,0,0),(-.046,0,0),.0165,seg=6); q.cyl('rust',(.0,0,0),(.052,0,0),.0125); q.done(); q=P('bone1'); q.cyl('steel',(-.032,0,0),(.032,0,0),.0068); [q.ball('brass',(s*.032,0,0),.0115) for s in(1,-1)]; q.done()
    q=P('drop'); q.ball('oil',(0,0,0),.0100); q.cyl('oil',(0,0,.004),(0,0,.022),.0086,.0008,10); q.done()
    for i in range(3): S=blob(40,.074,.17,i+21); q=P(f'splat{i}'); q.flat('oil',S,0,.0030); q.flat('shine',circ(.012,12,.35),0,.0036,M.Translation((-.022,.026,0))@M.Rotation(.6,4,'Z')); [q.flat('oil',circ(r_),0,.003,M.Translation((x,y,0))) for x,y,r_ in((.088*math.cos(i*2+1),.088*math.sin(i*2+1),.010),(.093*math.cos(i*2+3.6),.093*math.sin(i*2+3.6),.007))]; q.done()
    q=P('pool0'); q.flat('oil',blob(56,.235,.09,19),0,.0048); q.flat('shine',circ(.045,16,.22),0,.0054,M.Translation((-.07,.08,0))@M.Rotation(.6,4,'Z')); q.done()
    q=P('gut'); [q.tube(c,[V((-.026+.052*k,.0055*math.cos(k*4+j*2.1),.0055*math.sin(k*4+j*2.1))) for k in(0,.25,.5,.75,1)],.0040,6) for j,c in enumerate(('red','blue','brass'))]; q.done()
    for n,R in(('stump',.050),('neck',.066)):
        q=P(n); q.cyl('dark',(-.018,0,0),(.002,0,0),R*.90,seg=22)
        for i in range(16): a=i/16*math.tau; c=V((0,R*math.cos(a),R*math.sin(a))); q.cyl('rust' if i%3 else 'steel',c-V((.02,0,0)),c+V((random.uniform(.004,.020),0,0)),.0110,.0030,5)
        gear(q,'brass',R*.55,9,E@M.Translation((0,R*.2,.005)),.004); coil(q,'steel',(.002,-R*.30,-R*.2),(.052,-R*.42,-R*.1),.011,4); wires(q,(0,0,0)); q.done()
    for n,a,b2 in(('wound0',.050,.050),('wound1',.040,.032),('wound2',.070,.068)): q=P(n); q.flat('rust',blob(26,a*1.12,.08,3,b2/a),-.026,.0022); q.flat('dark',blob(26,a*.92,.08,3,b2/a),-.02,.0040); gear(q,'brass',b2*.50,8,M.Translation((-a*.22,0,.004)),.003); coil(q,'steel',(a*.35,.004,0),(a*.55,.010,.040),.0085,3); q.done()
    q=P('eyeball'); q.ball('white',(0,0,0),.036,3); F=M.Rotation(math.pi/2,4,'X'); q.ball('dark',(0,-.026,0),.0150); q.ball('white',(-.006,-.0385,.007),.0040,1); coil(q,'steel',(0,.030,0),(.012,.075,-.02),.012,4); q.done()
    q=P('inside'); q.cyl('steel',(-.006,.055,-.20),(-.006,.060,-.62),.014)
    for z,y,R,c in((-.27,.02,.052,'brass'),(-.36,.075,.044,'steel'),(-.42,.0,.050,'brass'),(-.52,.06,.056,'red'),(-.60,.0,.036,'steel')): gear(q,c,R,10,M.Translation((-.010,y,z))@E.inverted(),.006)
    coil(q,'steel',(-.012,-.03,-.30),(-.012,-.04,-.40),.013,6); coil(q,'brass',(-.014,.11,-.42),(-.014,.11,-.56),.015,6); [q.tube(c,[V((-.022,-.045+.03*k+.018*math.sin(i*1.1+k),-.26-.035*i)) for i in range(11)],.0040,6) for k,c in enumerate(('red','blue'))]; q.done()
else:
    for i,(n,r,k) in enumerate((('meat0',.036,7),('meat1',.031,6),('meat2',.027,5))): q=fluff(P(n),(0,0,0),r,k,i*11+1); i==1 and q.tube('red',squiggle(7,.09,.012,3),.0032,6); q.done()
    def button(p,m,r=.028): p.flat('button',circ(r,22),-.004,.004,m); [p.flat('button',[(math.cos(a)*x,math.sin(a)*x) for a in(j/22*math.tau for j in range(22)) for x in(r,)],.0,.0066,m)]; p.flat('red',circ(r*.72,20),0,.0070,m); [p.flat('thread',circ(r*.12,8),0,.0084,m@M.Translation((x*r*.27,y*r*.27,0))) for x in(1,-1) for y in(1,-1)]; return p
    button(P('meat3'),M()).done()
    q=P('bone0'); q.flat('wood',[(-.060,-.010),(.060,-.010),(.066,0),(.060,.010),(-.060,.010),(-.066,0)],-.0028,.0028); fluff(q,(-.055,0,.002),.013,3,7); q.done()          # a craft stick, some of the stuffing still on it
    q=P('bone1'); q.cyl('red',(-.016,0,0),(.016,0,0),.0100); [q.cyl('wood',(s*.016,0,0),(s*.022,0,0),.0150) for s in(1,-1)]; q.tube('red',[(.010,.010,0),(.022,.022,.004),(.034,.018,-.004)],.0016,5); q.done()          # a spool
    fluff(P('drop'),(0,0,.003),.0125,3,3).done()
    for i in range(3):
        q=P(f'splat{i}'); R=random.Random(i+4)
        for k in range(6): a=R.uniform(0,6.3); d=R.uniform(.0,.078); q.ball('fluff' if k%3 else 'fluff2',(d*math.cos(a),d*math.sin(a),.002),(R.uniform(.012,.026),R.uniform(.012,.022),.0075),1,.4,k+i*9)
        q.tube('red',[V((p.x,p.y+.02*(i-1),.0035)) for p in squiggle(9,.15,.018,i)],.0026,5); q.done()
    q=P('pool0'); R=random.Random(2)
    for k in range(20): a=R.uniform(0,6.3); d=.235*math.sqrt(R.random()); q.ball('fluff' if k%4 else 'fluff2',(d*math.cos(a),d*math.sin(a),.004),(R.uniform(.035,.070),R.uniform(.035,.065),.018*(1.2-d*3)),2,.35,k)
    for k in range(3): q.tube('red',[M.Rotation(k*1.1,4,'Z')@V((p.x,p.y+.06*(k-1),.016)) for p in squiggle(14,.40,.030,k)],.0034,5)
    button(q,M.Translation((.13,-.10,.016)),.024); q.done()
    q=P('gut'); [q.tube('red',[V((-.026+.052*t,.0062*math.cos(t*4+k*math.pi),.0062*math.sin(t*4+k*math.pi))) for t in(0,.25,.5,.75,1)],.0066,6) for k in(0,1)]; q.done()          # twisted yarn
    def torn(p,r,ry,sg):                              # a ragged sock edge with the stuffing pushing out, towards +x
        for i in range(sg): a=i/sg*math.tau; c=V((0,r*math.cos(a),r*ry*math.sin(a))); o=V((0,math.cos(a),math.sin(a))); p.cyl('brown' if i%2 else 'red',c-V((.020,0,0)),c+V((random.uniform(.008,.024),0,0))+o*.006,.0135,.0040,6)
        for i in range(9): a=random.uniform(0,6.3); d=r*.62*math.sqrt(random.random()); p.ball('fluff' if i%3 else 'fluff2',(.006+random.uniform(0,.016),d*math.cos(a),d*ry*math.sin(a)),random.uniform(.020,.030)*r/.05,2,.5,i)
        for i in range(3): p.tube('red',[V((.015+.016*t,.02*(i-1)+.006*math.sin(t*2+i),-.004*t*t)) for t in range(4)],.0020,5)
        return p
    torn(P('stump'),.050,1.,14).done(); torn(P('neck'),.078,1.,18).done()
    for n,a,b2 in(('wound0',.060,.064),('wound1',.056,.030),('wound2',.074,.072)):
        q=P(n); q.flat('dark',blob(26,a*1.05,.07,3,b2/a),-.025,.0030)
        for i in range(8): t=random.uniform(0,6.3); d=.62*math.sqrt(random.random()); q.ball('fluff' if i%3 else 'fluff2',(a*d*math.cos(t),b2*d*math.sin(t),.004),min(a,b2)*random.uniform(.32,.48),2,.5,i)
        for i in range(12): t=i/12*math.tau; c=V((a*1.05*math.cos(t),b2*1.05*math.sin(t),.003)); o=V((math.cos(t),math.sin(t),0)); q.tube('thread',[c-o*.007,c+V((0,0,.005)),c+o*.010],.0018,5)          # stitches that have come undone
        q.done()
    q=P('eyeball'); F=M.Rotation(math.pi/2,4,'X'); q.flat('fluff',circ(.044,26),-.006,.004,F); button(q,F@M.Translation((0,0,.007)),.031); q.tube('thread',[(.004,.004,.0),(.012,.020,-.02),(.006,.030,-.045)],.0022,5); q.done()
    q=P('inside'); R=random.Random(6)
    for k in range(26): z=-.20-.46*k/26; w=.085 if z<-.36 else .070; q.ball('fluff' if k%4 else 'fluff2',(-.004+R.uniform(-.012,.006),.040+R.uniform(-w,w),z+R.uniform(-.02,.02)),R.uniform(.026,.044),2,.5,k)
    q.flat('red',heart(.044),-.006,.026,M.Translation((-.016,-.005,-.325))@M.Rotation(-math.pi/2,4,'Y')@M.Rotation(-math.pi/2,4,'Z'))
    q.tube('red',[V((-.034,.03+.050*math.sin(i*1.25),-.45-.016*i)) for i in range(14)],.0070,6); q.done()
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=f'{OUT}/gore_{KIND}.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
