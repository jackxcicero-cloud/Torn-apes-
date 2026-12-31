"""Shared tools for sculpting two-armed monsters: soft shapes melted together, painted per point, with bones so they can be posed. Eyes at z=0, facing -Y, arms out. Used by monsters2.py"""
import bpy, math, random, numpy as np
from mathutils import Vector as V, Matrix as M
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter, map_coordinates
sm=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
hexc=lambda s:np.array([(int(s[i:i+2],16)/255)**2.2 for i in(0,2,4)])
mix=lambda c,h,m:c*(1-m[:,None])+hexc(h)*m[:,None]
class Clay:
    def __init__(s,lo,hi,h,seed=1): s.h=h; s.lo=np.array(lo,float); ax=[np.arange(lo[i],hi[i],h,dtype=np.float32) for i in range(3)]; s.X,s.Y,s.Z=np.meshgrid(*ax,indexing='ij'); s.A=np.abs(s.X); s.f=np.full(s.X.shape,9.,np.float32); s.rng=np.random.default_rng(seed)
    def ell(s,c,r,one=False): x,y,z=(s.X if one else s.A)-c[0],s.Y-c[1],s.Z-c[2]; a=np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b=np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-6; return a*(a-1)/b
    def cap(s,a,b,ra,rb,one=False): x=s.X if one else s.A; a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((x-a[0])*d[0]+(s.Y-a[1])*d[1]+(s.Z-a[2])*d[2])/(d@d),0,1); return np.sqrt((x-a[0]-t*d[0])**2+(s.Y-a[1]-t*d[1])**2+(s.Z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
    def add(s,g,k=.03): q=np.maximum(k-np.abs(s.f-g),0)/k; s.f=np.minimum(s.f,g)-q*q*k/4
    def cut(s,g,k=.01): a=-s.f; q=np.maximum(k-np.abs(a-g),0)/k; s.f=-(np.minimum(a,g)-q*q*k/4)
    def noise(s,size): n=gaussian_filter(s.rng.standard_normal(s.f.shape).astype(np.float32),size/s.h); return n/n.std()
    def done(s):
        full=np.pad(s.f,1,constant_values=1.); v,t,_,_=marching_cubes(full,0,spacing=(s.h,)*3); v=v+s.lo-s.h; t=t[:,::-1].astype(np.int64); e=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1); k,inv=np.unique(e[:,0]*len(v)+e[:,1],return_inverse=True); m=len(v)+inv.reshape(3,-1); a,b=k//len(v),k%len(v); v=np.concatenate([v,(v[a]+v[b])/2]); s.t=np.concatenate([np.stack(q,1) for q in((t[:,0],m[0],m[2]),(m[0],t[:,1],m[1]),(m[2],m[1],t[:,2]),(m[0],m[1],m[2]))]); s.v=v
        s.at=lambda F:map_coordinates(F,((s.v-s.lo)/s.h).T,order=1,mode='nearest'); g=np.stack(np.gradient(gaussian_filter(s.f,1.2)),-1); N=np.stack([s.at(g[...,i]) for i in range(3)],1); s.N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-6); return s.v.T
MATS={}
def mat(n,c,r=.5,m=0,emit=0,coat=0):
    if n in MATS: return MATS[n]
    q=MATS[n]=bpy.data.materials.new(n); q.use_nodes=True; b=next(k for k in q.node_tree.nodes if k.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*hexc(c),1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m; b.inputs['Coat Weight'].default_value=coat
    if emit: b.inputs['Emission Color'].default_value=(*hexc(c),1); b.inputs['Emission Strength'].default_value=emit
    return q
def skin(name='paint',bump=.6,scale=1.):          # colour per point, rougher where the paint says so (alpha), fine grain in the light
    q=bpy.data.materials.new(name); q.use_nodes=True; nt=q.node_tree; N,L=nt.nodes,nt.links; B=next(n for n in N if n.type=='BSDF_PRINCIPLED'); a=N.new('ShaderNodeAttribute'); a.attribute_name='paint'; ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.10; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8; L.new(a.outputs['Color'],mx.inputs[6]); L.new(ao.outputs['Color'],mx.inputs[7]); L.new(mx.outputs[2],B.inputs['Base Color']); L.new(a.outputs['Alpha'],B.inputs['Roughness'])
    tc=N.new('ShaderNodeTexCoord'); hs=[]
    for f,w in((14,.5),(70,.4),(210,.25)): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=f*scale; n.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],n.inputs['Vector']); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=w; L.new(n.outputs[0],k.inputs[0]); hs.append(k.outputs[0])
    s=hs[0]
    for o in hs[1:]: k=N.new('ShaderNodeMath'); L.new(s,k.inputs[0]); L.new(o,k.inputs[1]); s=k.outputs[0]
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.007; L.new(s,bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal']); return q
def mesh(n,v,t,c=None,rough=None,m=None):
    me=bpy.data.meshes.new(n); me.vertices.add(len(v)); me.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); t=np.asarray(t); me.loops.add(t.size); me.loops.foreach_set('vertex_index',t.ravel().astype(np.int32)); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,t.size,t.shape[1],dtype=np.int32)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o)
    if c is not None: me.color_attributes.new('paint','FLOAT_COLOR','POINT').data.foreach_set('color',np.column_stack([np.clip(c,0,1),np.full(len(v),.7) if rough is None else rough]).astype(np.float32).ravel())
    if m: me.materials.append(m)
    return o
class Doll:
    """bones: {name: (head, tail, parent)}. body gets soft weights from weigh(name, points, distance), everything else sticks to one bone"""
    def __init__(s,bones):
        s.bones=bones; ar=bpy.data.armatures.new('rig'); s.rig=bpy.data.objects.new('rig',ar); bpy.context.scene.collection.objects.link(s.rig); bpy.ops.object.select_all(action='DESELECT'); s.rig.select_set(True); bpy.context.view_layer.objects.active=s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for n,(p,q,r) in bones.items():
            e=ar.edit_bones.new(n); e.head=p; e.tail=q
            if r: e.parent=ar.edit_bones[r]
        bpy.ops.object.mode_set(mode='OBJECT'); s.all=[]
    def hook(s,o): o.parent=s.rig; o.modifiers.new('a','ARMATURE').object=s.rig; s.all.append(o); return o
    def body(s,o,weigh):
        P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3); W=[]
        for n,(p,q,_) in s.bones.items(): p,q=np.array(p),np.array(q); d=q-p; t=np.clip((P-p)@d/(d@d),0,1); W.append(1/np.maximum(weigh(n,P,np.linalg.norm(P-p-t[:,None]*d,axis=1)),.003)**4)
        W=np.array(W).T; keep=np.argsort(-W,1)[:,:4]; m=np.zeros_like(W); np.put_along_axis(m,keep,1,1); W*=m; W/=W.sum(1,keepdims=True); W=np.round(W*50)/50
        for j,n in enumerate(s.bones):
            g=o.vertex_groups.new(name=n)
            for w in np.unique(W[:,j]):
                if w>0: g.add(np.nonzero(W[:,j]==w)[0].tolist(),float(w),'REPLACE')
        return s.hook(o)
    def stick(s,o,bone,m=None,flat=False):
        if m: o.data.materials.clear(); o.data.materials.append(m)
        o.data.transform(o.matrix_basis); o.matrix_basis=M(); o.data.polygons.foreach_set('use_smooth',np.full(len(o.data.polygons),not flat)); o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))),1,'REPLACE'); return s.hook(o)
    def ball(s,p,r,m,bone,k=(1,1,1),seg=20): bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2+2,radius=r,location=p); o=bpy.context.object; o.scale=k; bpy.context.view_layer.update(); return s.stick(o,bone,m)
    def tube(s,pts,rad,m,bone,n=10,smooth=4,flat=1.):          # a soft tube through the points; rad: one per point
        P=[V(p) for p in pts]; R=list(rad) if hasattr(rad,'__len__') else [rad]*len(P); Q=[];K=[]
        for i in range(len(P)-1):
            a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for j in range(smooth): t=j/smooth; Q.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)); K.append(R[i]+(R[i+1]-R[i])*t)
        Q.append(P[-1]); K.append(R[-1]); v=[];f=[]; u=None
        for i,(p,r) in enumerate(zip(Q,K)):
            d=(Q[min(i+1,len(Q)-1)]-Q[max(0,i-1)]).normalized(); u=(d.cross(V((.31,.2,.93))) if u is None else u-d*u.dot(d)).normalized(); w=d.cross(u); v+=[p+(u*math.cos(k*math.tau/n)+w*math.sin(k*math.tau/n)*flat)*r for k in range(n)]
        for i in range(len(Q)-1): f+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
        f+=[tuple(range(n))[::-1],tuple(range(len(v)-n,len(v)))]; me=bpy.data.meshes.new('t'); me.from_pydata([tuple(q) for q in v],[],f); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o); return s.stick(o,bone,m)
    def sheet(s,fn,nu,nv,m,bone,thick=.006):          # a piece of cloth: fn(u,v) says where it hangs
        v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; f=[(j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]; me=bpy.data.meshes.new('s'); me.from_pydata([tuple(q) for q in v],[],f); o=bpy.data.objects.new('s',me); bpy.context.scene.collection.objects.link(o); d=o.modifiers.new('k','SOLIDIFY'); d.thickness=thick; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='k'); o.select_set(False); return s.stick(o,bone,m)
    def aim(s,bone,d,roll=0):          # turn one bone so that it points along d
        pb=s.rig.pose.bones[bone]; r=pb.bone.matrix_local; a=(pb.bone.tail_local-pb.bone.head_local).normalized(); d=V(d).normalized(); q=a.rotation_difference(d); pb.matrix=M.Translation(pb.head)@(M.Rotation(roll,4,d)@q.to_matrix().to_4x4()@r.to_3x3().to_4x4()); bpy.context.view_layer.update()
    def turn(s,bone,rot): pb=s.rig.pose.bones[bone]; pb.matrix=M.Translation(pb.head)@(rot.to_4x4()@pb.bone.matrix_local.to_3x3().to_4x4()); bpy.context.view_layer.update()          # rot: from standing up straight
    def place(s,at,yaw=0,size=1.):          # feet on the floor
        dg=bpy.context.evaluated_depsgraph_get(); lo=9
        for o in s.all: e=o.evaluated_get(dg).data; a=np.empty(len(e.vertices)*3,np.float32); e.vertices.foreach_get('co',a); lo=min(lo,a.reshape(-1,3)[:,2].min())
        s.rig.matrix_world=M.Translation(V(at)+V((0,0,-lo*size)))@M.Rotation(yaw,4,'Z')@M.Scale(size,4); return -lo*size
