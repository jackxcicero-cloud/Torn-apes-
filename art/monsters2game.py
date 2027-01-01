"""Makes the Taxidermist and the Butler ready for the game: fewer triangles, one painted picture, four fingers. usage: GAME=1 python monsters2game.py taxi|butler|stray|drown OUTDIR"""
import sys,os; os.environ["GAME"]="1"; ARGS=sys.argv[1:3]; sys.argv=[sys.argv[0],"none","none"]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'monsters2.py')).read()); KIND,OUT=ARGS
if KIND in('stray','drown'): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'monsters3.py')).read())
import re; D=dict(taxi=lambda:taxidermist(),butler=lambda:butler()[0],stray=lambda:stray(),drown=lambda:drowned())[KIND](); sc=C.scene; RAY=dict(taxi=9500,skull=2600,apron=900,butler=12500,stray=12000,drown=15000)
def act(*o): bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in o]; C.view_layer.objects.active=o[0]
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
bone=lambda n:re.sub(r'^f(\d)([ab][LR])$',lambda m:f"f{min(2,int(m[1])) if m[1]!='4' else 3}{m[2]}",n)          # the fourth finger moves with the third one
def smart(o): act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
base=lambda m:next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
soft,hard,metal,glow=[],[],[],[]
for o in list(D.all):
    for m in list(o.modifiers): o.modifiers.remove(m)
    o.parent=None; nm=o.name.split('.')[0]
    if nm in RAY: soft.append(o); continue
    B=base(o.data.materials[0]); c=B.inputs['Base Color'].default_value; k=1
    if tris(o)>40 and o.data.materials[0].name[:4]!='hair': d=o.modifiers.new('d','DECIMATE'); d.ratio=max(.16,min(1,60/tris(o))) if tris(o)>150 else .5; act(o); bpy.ops.object.modifier_apply(modifier='d')
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); n=len(o.data.vertices); q=np.ones((n,4),np.float32); q[:,:3]=np.array(c)[:3]; q[:,:3]*=np.random.default_rng(len(hard)).uniform(.8,1.15,(n,1)); a.data.foreach_set('color',np.clip(q,0,1).ravel()); (glow if B.inputs['Emission Strength'].default_value>.1 and B.inputs['Emission Color'].default_value[0]>.02 else metal if B.inputs['Metallic'].default_value>.5 else hard).append(o)
def one(L,name):
    act(*L); bpy.ops.object.join(); o=C.object; o.name=name; o.data.materials.clear(); m=bpy.data.materials.new(name); m.use_nodes=True; o.data.materials.append(m); B=base(m); B.inputs['Roughness'].default_value=.3 if name=='metal' else .6; B.inputs['Metallic'].default_value=.85 if name=='metal' else 0; a=m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; m.node_tree.links.new(a.outputs[0],B.inputs['Base Color'])
    if name=='glow': B.inputs['Emission Color'].default_value=dict(stray=(1,.62,.20,1),drown=(.70,.93,1,1)).get(KIND,(1,.32,.03,1)); B.inputs['Emission Strength'].default_value=1.4
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    return o
extra=[one(L,n) for L,n in((hard,'bits'),(metal,'metal'),(glow,'glow')) if L]; print({o.name:tris(o) for o in extra},flush=True)
# the painted parts: few triangles on top, the fine sculpture pressed into a picture
lows=[]
for o in soft:
    nm=o.name.split('.')[0]; l=o.copy(); l.data=o.data.copy(); sc.collection.objects.link(l); l.name=nm+'_low'; act(l); d=l.modifiers.new('d','DECIMATE'); d.ratio=min(1,RAY[nm]/tris(l)); bpy.ops.object.modifier_apply(modifier='d')
    while l.data.color_attributes: l.data.color_attributes.remove(l.data.color_attributes[0])
    l.data.materials.clear(); lows.append(l)
act(*lows); 
for i,l in enumerate(lows): l.vertex_groups.new(name=f'_p{i}').add(list(range(len(l.data.vertices))),1,'REPLACE')
if len(lows)>1: bpy.ops.object.join()
low=C.object; low.name=KIND; smart(low); lm=bpy.data.materials.new(KIND); lm.use_nodes=True; low.data.materials.append(lm); LN=lm.node_tree; sc.render.engine='CYCLES'; sc.cycles.samples=8; sc.render.bake.use_clear=False
IM={}
for nm,SZ in(('paint',2048),('normal',1024)):
    im=IM[nm]=bpy.data.images.new('p_'+nm,SZ,SZ); im.generated_color=(.5,.5,1,1) if nm=='normal' else (.05,.03,.02,1)
    if nm=='normal': im.colorspace_settings.name='Non-Color'
P_=[low]
if len(soft)>1:          # one after the other, so that the mask does not get the picture of the head under it
    P_=[]
    for i in range(len(soft)):
        q=low.copy(); q.data=low.data.copy(); sc.collection.objects.link(q); g=q.vertex_groups[f'_p{i}'].index; bm=bmesh.new() if 'bmesh' in globals() else __import__('bmesh').new(); bm.from_mesh(q.data); dl=bm.verts.layers.deform.active; import bmesh; bmesh.ops.delete(bm,geom=[v for v in bm.verts if g not in v[dl]],context='VERTS'); bm.to_mesh(q.data); bm.free(); P_.append(q)
for q,h in zip(P_,soft):
    mt=h.data.materials[0]; nt=mt.node_tree; B=base(mt); O=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); em=nt.nodes.new('ShaderNodeEmission'); nt.links.new(B.inputs['Base Color'].links[0].from_socket,em.inputs[0])
    for nm in('paint','normal'):
        n=LN.nodes.new('ShaderNodeTexImage'); n.image=IM[nm]; LN.nodes.active=n; nt.links.new((em if nm=='paint' else B).outputs[0],O.inputs[0]); act(q,h); [setattr(o,'hide_render',o not in(q,h)) for o in sc.objects]; bpy.ops.object.bake(type='EMIT' if nm=='paint' else 'NORMAL',use_selected_to_active=True,cage_extrusion=.010 if KIND=='drown' else .02,max_ray_distance=.022 if KIND=='drown' else .05,margin=6)
for nm,im in IM.items(): im.file_format='JPEG'; im.filepath_raw=f'{OUT}/{KIND}_{nm}.jpg'; im.save()
print('baked',flush=True); [bpy.data.objects.remove(o) for o in soft+([q for q in P_ if q is not low])]
for n in[n for n in LN.nodes if n.type=='TEX_IMAGE']: LN.nodes.remove(n)
# four fingers
bones={bone(n):D.bones[n] for n in D.bones if not re.match(r'^f3',n)}; bones={n:(p,q,r and bone(r)) for n,(p,q,r) in bones.items()}; R=Doll(bones).rig
for o in[low]+extra:
    names=[g.name for g in o.vertex_groups]; W=[{} for _ in o.data.vertices]
    for v in o.data.vertices:
        for g in v.groups:
            n=bone(names[g.group])
            if n in bones: W[v.index][n]=W[v.index].get(n,0)+g.weight
    o.vertex_groups.clear(); G={n:o.vertex_groups.new(name=n) for n in bones}
    for i,w in enumerate(W):
        w=dict(sorted(w.items(),key=lambda k:-k[1])[:4]); s=sum(w.values()) or 1
        for n,k in w.items(): G[n].add([i],k/s,'REPLACE')
    o.parent=R; o.modifiers.new('a','ARMATURE').object=R; [setattr(o,'hide_render',False)]
print(KIND,{o.name:tris(o) for o in[low]+extra},flush=True); act(R,low,*extra); bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KIND}.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False)
