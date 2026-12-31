"""The hand of the Owner of Everything: one real model with bones and a finger animation for every sign.
usage: python godhand.py assets/hero_hand.glb [PREVIEW_DIR]       three.js: fingers +Y, palm +Z, thumb +X, wrist at 0, about 1 tall"""
import bpy, bmesh, sys, math, os
from mathutils import Vector as V, Quaternion, Euler
bpy.ops.wm.read_factory_settings(use_empty=True); C=bpy.context
FX=[-.175,-.062,.055,.165]; LEN=[(.15,.105,.085),(.18,.125,.095),(.19,.13,.10),(.17,.12,.09)]; Z0=[.44,.475,.485,.46]; SPL=[-.13,-.045,.03,.11]; BR=[]      # little finger .. pointing finger
BR.append(('root',None,V((0,0,-.35)),V((0,0,0)),.125,.115)); BR.append(('palm','root',V((0,0,0)),V((0,0,.40)),.115,.13))
for i in range(4):
    p=V((FX[i],0,Z0[i])); d=V((math.sin(SPL[i]),0,math.cos(SPL[i]))); par='palm'; r=.058+.004*(i==2)-.008*(i==0)
    for j,l in enumerate(LEN[i]): q=p+d*l; n=f'f{i}{"abc"[j]}'; BR.append((n,par,p,q,r*(1-.09*j),r*(1-.09*(j+1)))); par=n; p=q
p=V((.10,-.02,.13)); par='palm'
for j,(d,l) in enumerate(((V((.80,-.32,.50)),.17),(V((.62,-.22,.78)),.135),(V((.45,-.15,.88)),.10))): q=p+d.normalized()*l; n='t'+'abc'[j]; BR.append((n,par,p,q,.074-.007*j,.067-.006*j)); par=n; p=q
bm=bmesh.new()
def cap(a,b,r0,r1,sx=1.):                                # a rounded stick
    d=b-a; q=V((0,0,1)).rotation_difference(d.normalized()) if d.length>1e-6 else Quaternion(); R=[]; n=20
    prof=[(r0*math.cos(t),-r0*math.sin(t)) for t in [math.pi/2*(1-k/5) for k in range(5)]]+[(r0,0),(r1,d.length)]+[(r1*math.cos(t),d.length+r1*math.sin(t)) for t in [math.pi/2*k/5 for k in range(1,6)]]
    for rr,z in prof: R.append([bm.verts.new(a+q@V((max(rr,1e-4)*math.cos(i/n*math.tau)*sx,max(rr,1e-4)*math.sin(i/n*math.tau),z))) for i in range(n)])
    for A,B in zip(R,R[1:]):
        for i in range(n): bm.faces.new((A[i],A[(i+1)%n],B[(i+1)%n],B[i]))
for n,par,a,b,r0,r1 in BR:
    if n=='root': cap(a,b,.12,.105)
    elif n!='palm': cap(a,b,r0,r1); cap(b,b+V((0,0,1e-5)),r1*1.07,r1*1.07)
for i in range(4): cap(V((FX[i]*.55,0,.05)),V((FX[i],0,Z0[i])),.095,.072)
cap(V((.06,-.03,.10)),V((.13,-.05,.22)),.10,.085); cap(V((-.12,-.02,.08)),V((-.15,-.015,.30)),.085,.075); cap(V((-.11,.0,.40)),V((.13,.0,.42)),.068,.068)
for i in range(4): cap(V((FX[i],.055,Z0[i]+.005)),V((FX[i],.056,Z0[i]+.006)),.034,.034)     # knuckles
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]); me=bpy.data.meshes.new('hand'); bm.to_mesh(me); o=bpy.data.objects.new('hand',me); C.collection.objects.link(o); C.view_layer.objects.active=o; o.select_set(True)
def mod(t,**k):
    m=o.modifiers.new(t,t); [setattr(m,a,b) for a,b in k.items()]; bpy.ops.object.modifier_apply(modifier=m.name)
mod('REMESH',mode='VOXEL',voxel_size=.0125); mod('SMOOTH',factor=.6,iterations=5); mod('DECIMATE',ratio=min(1,3600/len(o.data.polygons)/2)); bpy.ops.object.shade_smooth()
arm=bpy.data.armatures.new('arm'); A=bpy.data.objects.new('arm',arm); C.collection.objects.link(A); C.view_layer.objects.active=A; bpy.ops.object.mode_set(mode='EDIT')
for n,par,a,b,_,_ in BR:
    e=arm.edit_bones.new(n); e.head=a; e.tail=b; e.align_roll(V((0,-1,0))); e.parent=arm.edit_bones.get(par) if par else None
bpy.ops.object.mode_set(mode='OBJECT'); GR={b[0]:o.vertex_groups.new(name=b[0]) for b in BR}
def seg(p,a,b): d=b-a; t=max(0,min(1,(p-a).dot(d)/d.length_squared)); return (p-a-d*t).length
for v in o.data.vertices:
    w=[]
    for n,par,a,b,r0,r1 in BR: s=seg(v.co,a,b)/(.24 if n=='palm' else .16 if n=='root' else r0); w.append((math.exp(-(s**2)*3.2),n))
    w=sorted(w,reverse=True)[:3]; t=sum(x for x,_ in w)
    for x,n in w:
        if x/t>.03: GR[n].add([v.index],x/t,'REPLACE')
o.parent=A; m=o.modifiers.new('a','ARMATURE'); m.object=A; mt=bpy.data.materials.new('hand'); o.data.materials.append(mt); A.animation_data_create(); C.scene.render.fps=30
B=A.pose.bones
for b in B: b.rotation_mode='QUATERNION'
# a pose: how far every finger is closed (little .. pointing), then the thumb (across, closed), then spread
OPEN=((.08,.06,.06,.08),(0,.05),1.); REST=((.45,.38,.32,.25),(.15,.2),.6); FIST=((1.62,1.62,1.62,1.62),(1.0,1.0),0.); POINT=((1.55,1.5,1.45,.0),(.95,.9),.2); PRE=((1.15,1.05,.92,.45),(.95,.18),.1); SNAP=((1.5,1.4,1.62,.12),(.72,.30),.2); FLK0=((.35,.30,.35,1.42),(.80,.75),.2); FLK1=((.35,.30,.28,-.12),(.25,.1),.6); CLAW=((.85,.8,.8,.85),(.25,.7),1.3); THUMB=((1.6,1.6,1.6,1.6),(-.55,-.15),0.); FLAT=((-.05,-.05,-.05,-.05),(.1,.0),.15); CUP=((.35,.30,.28,.30),(-.1,.15),.9); PINCH=((.55,.6,.72,.98),(.85,.45),.2); STR=((.9,.4,.75,.3),(.4,.3),1.1); STR2=((.35,.95,.25,.8),(.6,.2),1.1)
def pose(p,f):
    c,(ta,tb),sp=p
    for i in range(4):
        for j,k in enumerate((.95,1.08,.72)):
            q=Euler((c[i]*k if c[i]>0 else c[i]*(1 if j==0 else .6),0,(-(SPL[i])*(1-sp)*-1 if j==0 else 0)*-1)).to_quaternion(); b=B[f'f{i}{"abc"[j]}']; b.rotation_quaternion=q; b.keyframe_insert('rotation_quaternion',frame=f)
    ax=B['ta'].bone.matrix_local.to_3x3().inverted()
    q=Quaternion(ax@V((0,0,1)),-(-ta)*-1*-.95) ; q=Quaternion(ax@V((-.35,.35,1)).normalized(),-ta*1.05); B['ta'].rotation_quaternion=q; B['ta'].keyframe_insert('rotation_quaternion',frame=f)
    for n,k in(('tb',.9),('tc',1.)): x=B[n].bone.matrix_local.to_3x3().inverted(); B[n].rotation_quaternion=Quaternion(x@V((-.55,.1,.75)).normalized(),-tb*k); B[n].keyframe_insert('rotation_quaternion',frame=f)
CL=dict(open=[(0,FIST),(8,OPEN),(60,OPEN)],stop=[(0,FIST),(6,OPEN),(60,FLAT)],snap=[(0,REST),(7,PRE),(14,PRE),(16,SNAP),(30,SNAP),(45,REST)],flick=[(0,REST),(8,FLK0),(15,FLK0),(17,FLK1),(32,FLK1),(45,REST)],fist=[(0,OPEN),(7,FIST),(60,FIST)],point=[(0,REST),(6,POINT),(60,POINT)],grab=[(0,OPEN),(5,CLAW),(12,FIST),(60,FIST)],throw=[(0,FIST),(8,FIST),(13,OPEN),(60,OPEN)],thumb=[(0,FIST),(9,THUMB),(60,THUMB)],flat=[(0,REST),(6,FLAT),(60,FLAT)],rise=[(0,CUP),(30,CUP),(60,OPEN)],claw=[(0,OPEN),(8,CLAW),(60,CLAW)],pinch=[(0,OPEN),(8,PINCH),(60,PINCH)],strings=[(0,STR),(10,STR2),(20,STR),(30,STR2),(40,STR)])
for n,ks in CL.items():
    A.animation_data.action=bpy.data.actions.new(n)
    for f,p in ks: pose(p,f)
    t=A.animation_data.nla_tracks.new(); t.name=n; t.strips.new(n,0,A.animation_data.action); A.animation_data.action=None
    for tr in A.animation_data.nla_tracks: tr.mute=True
for tr in A.animation_data.nla_tracks: tr.mute=False
bpy.ops.export_scene.gltf(filepath=os.path.abspath(sys.argv[1]),export_format='GLB',export_animation_mode='NLA_TRACKS',export_yup=True,export_materials='NONE',export_force_sampling=False,export_texcoords=False); print('tris',sum(len(p.vertices)-2 for p in o.data.polygons),os.path.getsize(sys.argv[1]))
if len(sys.argv)>2:
    for tr in A.animation_data.nla_tracks: tr.mute=True
    sc=C.scene; sc.render.engine='CYCLES'; sc.cycles.samples=6; sc.cycles.use_denoising=False; sc.world=bpy.data.worlds.new('w'); sc.world.color=(.25,.25,.3); L=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); L.data.energy=3; L.rotation_euler=(.7,.5,0); C.collection.objects.link(L); sc.render.resolution_x=sc.render.resolution_y=230; cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); C.collection.objects.link(co); co.location=(.9,-2.6,.75); co.rotation_euler=(V((0,0,.38))-co.location).to_track_quat('-Z','Y').to_euler(); sc.camera=co; cam.lens=52
    for i,(n,p) in enumerate((('open',OPEN),('fist',FIST),('point',POINT),('pre',PRE),('snap',SNAP),('fl0',FLK0),('fl1',FLK1),('thumb',THUMB),('claw',CLAW),('pinch',PINCH),('cup',CUP),('str',STR))): A.animation_data.action=bpy.data.actions.new('v'+n); pose(p,1); sc.frame_set(1); sc.render.filepath=f'{sys.argv[2]}/h_{i:02d}.png'; bpy.ops.render.render(write_still=True)
