"""Turns every Shatterworld piece into a few solid boxes, so hands and feet can touch it. usage: python herocols.py hero_shatter.glb out.json"""
import bpy, sys, json, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); out={}; R=np.random.default_rng(1)
for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
    me=o.data; me.calc_loop_triangles(); v=np.array([o.matrix_world@q.co for q in me.vertices]); v=np.stack([v[:,0],v[:,2],-v[:,1]],1); t=np.array([q.vertices[:] for q in me.loop_triangles]); A,B,C=v[t[:,0]],v[t[:,1]],v[t[:,2]]
    size=np.ptp(v,0); g=float(np.clip(size.max()/(20 if o.name in('school_','hut','tent') else 14),.28,1.0)); area=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; n=np.maximum(2,(area/(g*g)*14).astype(int)); i=np.repeat(np.arange(len(t)),n); a,b=R.random(len(i)),R.random(len(i)); f=a+b>1; a[f],b[f]=1-a[f],1-b[f]
    p=A[i]+(B[i]-A[i])*a[:,None]+(C[i]-A[i])*b[:,None]; lo=v.min(0); c=np.floor((p-lo)/g*.9999).astype(int); shape=c.max(0)+1; cnt=np.zeros(shape); np.add.at(cnt,tuple(c.T),1); G=cnt>4; L=[]
    G[:, 0 if False else slice(None)]=G
    while G.any():                                    # the biggest box that starts at the first full cell
        x,y,z=np.argwhere(G)[0]; x1,y1,z1=x+1,y+1,z+1; grow=True
        while grow:
            grow=False
            if y1<shape[1] and G[x:x1,y1,z:z1].all(): y1+=1; grow=True
            if x1<shape[0] and G[x1,y:y1,z:z1].all(): x1+=1; grow=True
            if z1<shape[2] and G[x:x1,y:y1,z1].all(): z1+=1; grow=True
        G[x:x1,y:y1,z:z1]=False; q=c[(c[:,0]>=x)&(c[:,0]<x1)&(c[:,1]>=y)&(c[:,1]<y1)&(c[:,2]>=z)&(c[:,2]<z1)]; m=(c[:,0]>=x)&(c[:,0]<x1)&(c[:,1]>=y)&(c[:,1]<y1)&(c[:,2]>=z)&(c[:,2]<z1); a,b=p[m].min(0),p[m].max(0); L.append([round(float(k),2) for k in(a[0],b[0],a[1],b[1],a[2],b[2])])
    out[o.name]=L; print(o.name,round(g,2),len(L),end=' | ')
json.dump(out,open(sys.argv[2],'w'),separators=(',',':'))
