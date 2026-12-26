"""The pieces of the play place that break: a net, a foam panel, both with holes, a gash, stuffing and a ball. usage: python softplay.py OUTDIR
Panels are 2.8 wide and 2.28 high, centred, facing Y."""
import bpy,bmesh,sys,math,random
from mathutils import Vector as V, noise
OUT=sys.argv[1]; W,H,T=1.4,1.14,.08; rnd=random.Random(6); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def done(bm,name,mats,smooth=True):
    bm.normal_update(); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); print(name,sum(len(p.vertices)-2 for p in me.polygons)); return o
puff=lambda x,z:T*(.80+.45*(abs(math.sin((x+W)/(2*W)*math.pi*4))*abs(math.sin((z+H)/(2*H)*math.pi*3)))**.5)
def rope(bm,P,r,n=4,mi=0,cap=True):
    R=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); q=d.to_track_quat('Z','Y'); R.append([bm.verts.new(p+q@V((r*math.cos(a*math.tau/n+.78),r*math.sin(a*math.tau/n+.78),0))) for a in range(n)])
    for A,B in zip(R,R[1:]):
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i])).material_index=mi
def tuft(bm,c,s,seed,mi,sub=1):
    q=bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)['verts']
    for v in q: k=1+.55*noise.noise(v.co*1.9+V((seed*3.1,seed,0))); v.co=V((v.co.x*k*s[0]+c[0],v.co.y*k*s[1]+c[1],v.co.z*k*s[2]+c[2]))
    for f in {f for v in q for f in v.link_faces}: f.material_index=mi
# foam panel: quilted on both sides
bm=bmesh.new(); nx,nz=8,6; S={}
for s in(-1,1):
    for i in range(nx+1):
        for k in range(nz+1):
            x,z=-W+2*W*i/nx,-H+2*H*k/nz; e=i in(0,nx) or k in(0,nz); S[s,i,k]=bm.verts.new((x*(1 if e else 1),s*(T*.45 if e else puff(x,z)),z))
    for i in range(nx):
        for k in range(nz): q=[S[s,i,k],S[s,i+1,k],S[s,i+1,k+1],S[s,i,k+1]]; bm.faces.new(q if s<0 else q[::-1])
ring=[(i,0) for i in range(nx)]+[(nx,k) for k in range(nz)]+[(i,nz) for i in range(nx,0,-1)]+[(0,k) for k in range(nz,0,-1)]
for a,b in zip(ring,ring[1:]+ring[:1]): bm.faces.new((S[1,*a],S[1,*b],S[-1,*b],S[-1,*a]))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); done(bm,'pad',['foam'])
# the same panel after five punches: a ragged ring with stuffing hanging out of it
bm=bmesh.new(); n=36; O=[]; I=[]
def rim(t): c,s=math.cos(t),math.sin(t); k=1/max(abs(c)/W,abs(s)/H); return V((c*k,0,s*k))
for j in range(n):
    t=j*math.tau/n; o=rim(t); k=.80+.09*math.sin(j*2.4)+.10*rnd.random(); i_=V((o.x*k,0,o.z*k)); O.append([bm.verts.new(o+V((0,s*T*.45,0))) for s in(-1,1)]); I.append([bm.verts.new(i_+V((0,s*T*(1.0+.5*rnd.random()),0))) for s in(-1,1)])
for j in range(n):
    a,b=j,(j+1)%n; bm.faces.new((O[a][0],O[b][0],I[b][0],I[a][0])); bm.faces.new((O[a][1],I[a][1],I[b][1],O[b][1])); bm.faces.new((O[a][0],O[a][1],O[b][1],O[b][0])); f=bm.faces.new((I[a][0],I[b][0],I[b][1],I[a][1])); f.material_index=1
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
for j in range(n): 
    if j%2==0: p=(I[j][0].co+I[j][1].co)/2*.99; tuft(bm,p,(rnd.uniform(.07,.14),rnd.uniform(.07,.12),rnd.uniform(.07,.15)),j,1)
done(bm,'padhole',['foam','stuffing'])
# the panel a fist can dent: the same shape with many more points
bm=bmesh.new(); nx,nz=26,21; S={}
for s in(-1,1):
    for i in range(nx+1):
        for k in range(nz+1): x,z=-W+2*W*i/nx,-H+2*H*k/nz; e=i in(0,nx) or k in(0,nz); S[s,i,k]=bm.verts.new((x,s*(T*.45 if e else puff(x,z)),z))
    for i in range(nx):
        for k in range(nz): q=[S[s,i,k],S[s,i+1,k],S[s,i+1,k+1],S[s,i,k+1]]; bm.faces.new(q if s<0 else q[::-1])
done(bm,'padsoft',['foam'])
# claw marks: three long slits with stuffing swelling out of them
bm=bmesh.new()
for n_ in(-1,0,1):
    L=[]; ln=.34-.06*abs(n_)
    for j in range(13): u=j/12*2-1; w=.046*(1-u*u)**.7+.002; x=n_*.13+.035*math.sin(u*2+n_); L.append((bm.verts.new((x-w-.008*rnd.random(),-.006,u*ln)),bm.verts.new((x+w+.008*rnd.random(),-.006,u*ln)),bm.verts.new((x,-.022*(1-u*u)-.008,u*ln))))
    for a,b in zip(L,L[1:]):
        bm.faces.new((a[0],a[2],b[2],b[0])).material_index=1; bm.faces.new((a[2],a[1],b[1],b[2])).material_index=0
    for j in range(5): tuft(bm,(n_*.13+.03*math.sin(j),-.022,(j-2)*ln*.36),(.030,.020,.045),j+60+n_*7,0,0)
done(bm,'claw',['stuffing','slit'])
# torn scraps of the cover, for when it bursts
for q in range(2):
    bm=bmesh.new(); R1=[]; 
    for j in range(9): t=j*math.tau/9; r=(.13 if q else .10)*(.65+.55*rnd.random()); R1.append([bm.verts.new((r*math.cos(t),.018*s+.03*math.sin(t*2),r*math.sin(t))) for s in(-1,1)])
    bm.faces.new([a[0] for a in R1]); bm.faces.new([a[1] for a in R1][::-1])
    for a,b in zip(R1,R1[1:]+R1[:1]): bm.faces.new((a[0],a[1],b[1],b[0]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); tuft(bm,(0,.03,0),(.05,.03,.05),q+80,1,0); done(bm,f'scrap{q}',['foam','stuffing'])
# one length of net cord, 1 long
bm=bmesh.new(); rope(bm,[V((0,0,0)),V((0,0,1))],1,4); done(bm,'cord1',['cord'])
# nets
cord=lambda x,z:V((x,.018*math.sin(x*7)*math.sin(z*6),z))
def frame(bm):
    c=[V((-W,0,-H)),V((W,0,-H)),V((W,0,H)),V((-W,0,H))]
    for a,b in zip(c,c[1:]+c[:1]): rope(bm,[a,b],.024,5)
bm=bmesh.new(); frame(bm); nx,nz=12,10
for i in range(1,nx): x=-W+2*W*i/nx; rope(bm,[cord(x,-H),cord(x,H)],.011,3)
for k in range(1,nz): z=-H+2*H*k/nz; rope(bm,[cord(-W,z),cord(W,z)],.011,3)
done(bm,'net',['cord'])
for k in range(3): bm=bmesh.new(); tuft(bm,(0,0,0),[(.075,.055,.06),(.05,.06,.045),(.095,.05,.06)][k],k+9,0,2 if k==0 else 1); done(bm,f'tuft{k}',['stuffing'])
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.07); done(bm,'ball',['ball'])
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.gltf(filepath=OUT+'/soft.glb',export_format='GLB',use_selection=True,export_yup=True)
