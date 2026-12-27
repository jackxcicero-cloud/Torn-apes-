"""The toy grub: sculpted as one soft body, with a stitched face. Shared by every toy in the factory, in a close-up and a shelf version."""
import numpy as np, bpy, bmesh, math
from skimage.measure import marching_cubes
from mathutils import Vector as V, Matrix as M
def ell(P,c,r): d=(P-np.array(c))/np.array(r); a=np.sqrt((d**2).sum(-1)); b=np.sqrt((((P-np.array(c))/np.array(r)**2)**2).sum(-1))+1e-6; return a*(a-1)/b
def cap(P,a,b,ra,rb): a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
def U(a,b,k): q=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-q*q*k/4
def D(a,b,k): return -U(-a,b,k)
def mesh(f,lo,hi,tris,h=.011):
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; P=np.stack(np.meshgrid(*ax,indexing='ij'),-1); v,t,_,_=marching_cubes(np.pad(f(P),1,constant_values=1.),0,spacing=(h,)*3); v=v+np.array(lo)-h
    me=bpy.data.meshes.new('q'); me.from_pydata(v.tolist(),[],t[:,::-1].tolist()); o=bpy.data.objects.new('q',me); bpy.context.scene.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(me); bm.calc_volume(signed=True)<0 and bmesh.ops.reverse_faces(bm,faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; m=o.modifiers.new('s','SMOOTH'); m.iterations=3; m.factor=.5; bpy.ops.object.modifier_apply(modifier='s'); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,tris/len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); r=o.data; bpy.data.objects.remove(o); return r
AB=lambda P:np.stack([np.abs(P[...,0]),P[...,1],P[...,2]],-1)
def trunk(P):                                    # sitting, arms hanging, feet out in front
    Q=AB(P); f=ell(Q,(0,.01,.27),(.185,.150,.225)); f=U(f,ell(Q,(0,.0,.12),(.200,.165,.120)),.06); f=U(f,cap(Q,(.125,.0,.42),(.235,-.045,.27),.058,.060),.045); f=U(f,cap(Q,(.235,-.045,.27),(.215,-.120,.150),.060,.066),.03); f=U(f,cap(Q,(.10,-.06,.085),(.135,-.23,.080),.078,.066),.04); return U(f,ell(Q,(.140,-.255,.095),(.076,.048,.090)),.03)
def skull(P):                                    # around its own middle
    Q=AB(P); f=ell(Q,(0,0,0),(.182,.160,.160)); f=U(f,ell(Q,(.085,-.075,-.055),(.085,.075,.070)),.06); f=U(f,ell(Q,(0,-.105,.055),(.110,.050,.040)),.05); f=U(f,ell(Q,(.195,.012,.030),(.064,.030,.074)),.022); f=D(f,ell(Q,(.200,-.022,.030),(.040,.016,.050)),.012); return U(f,cap(P,(0,.01,.15),(.03,-.02,.215),.026,.006),.03)
def belly(P): return np.maximum(trunk(P)-.007,ell(P,(0,-.155,.255),(.125,.095,.165)))
def pads(P): Q=AB(P); return np.maximum(trunk(P)-.006,ell(Q,(.140,-.310,.098),(.046,.030,.058)))
def muzzle(P): f=ell(P,(0,-.128,-.045),(.108,.078,.076)); f=U(f,ell(P,(0,-.110,-.085),(.080,.060,.045)),.03); Q=AB(P); f=D(f,ell(Q,(.026,-.202,-.022),(.011,.012,.008)),.006); return D(f,cap(P,(-.07,-.215,-.075),(.07,-.215,-.075),.010,.010),.008)
HZ=.585; CACHE={}
def pieces(lod):
    if lod in CACHE: return CACHE[lod]
    n={0:(560,110,44,560,150),1:(1500,300,90,1500,420),2:(0,0,0,7000,1800)}[lod]; q=[None,None,None,None,None]
    if n[0]: q[0]=mesh(trunk,(-.34,-.34,-.02),(.34,.22,.54),n[0]); q[1]=mesh(belly,(-.16,-.24,.05),(.16,.02,.45),n[1],.008); q[2]=mesh(pads,(-.22,-.33,.02),(.22,-.24,.18),n[2]*2,.006)
    q[3]=mesh(skull,(-.30,-.22,-.19),(.30,.20,.24),n[3],.011 if lod<2 else .006); q[4]=mesh(muzzle,(-.14,-.23,-.16),(.14,-.02,.05),n[4],.008 if lod<2 else .005); CACHE[lod]=q; return q
def put(kit,me,m,xf):
    bm=bmesh.new(); bm.from_mesh(me); kit.finish(bm,m,xf,0,True)
def ball(kit,xf,c,r,m,u=12,v=7): bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=u,v_segments=v,radius=1); bm.transform(M.Translation(c)@M.Diagonal((*r,1))); kit.finish(bm,m,xf,0,True)
def face(kit,xf,lod):                            # eyes that do not match, a sewn smile
    u,v=((8,5),(18,10),(30,18))[lod]
    for s,k in((1,1.),(-1,.9)): ball(kit,xf,(s*.066,-.142,.040),(.043*k,.022,.048*k),'white',u,v); ball(kit,xf,(s*.060,-.1615,.036),(.017*k,.006,.019*k),'dark',u,v)
    if not lod: return kit.box(-.055,.055,-.212,-.198,-.078,-.070,'dark',0,xf)
    X=[(-.074+.0185*k) for k in range(9)]; Y=lambda x:-.2005+1.9*x*x; Z=lambda x:-.082+4.0*x*x; kit.tube([xf@V((x,Y(x)-.003,Z(x))) for x in X],.0038*xf.median_scale,'dark',5); [kit.tube([xf@V((x-.004,Y(x)-.007,Z(x)-.012)),xf@V((x+.004,Y(x)-.007,Z(x)+.012))],.0032*xf.median_scale,'dark',5) for x in X[1:-1]]
    kit.tube([xf@V((0,-.115-.02*math.sin(k),.075+.028*k)) if k<2 else xf@V((0,-.155+.032*k,.075+.028*k)) for k in range(4)],.0026*xf.median_scale,'dark',4)
def head(kit,xf,c,lod=1): q=pieces(lod); put(kit,q[3],c,xf); put(kit,q[4],'plushc',xf); face(kit,xf,lod)
def body(kit,xf,c,lod=1):
    q=pieces(lod); put(kit,q[0],c,xf); put(kit,q[1],'plushc',xf); put(kit,q[2],'plushc',xf)
    if lod: [kit.tube([xf@V((-.014,-.262+.45*(z-.25)**2*3,z-.003)),xf@V((.014,-.262+.45*(z-.25)**2*3,z+.004))],.0034*xf.median_scale,'dark',5) for z in[.15+.033*k for k in range(7)]]
def toy(kit,xf,c,lod=0): body(kit,xf,c,lod); head(kit,xf@M.Translation((0,-.005,HZ)),c,lod)
