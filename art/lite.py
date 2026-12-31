"""Makes a lighter copy of the player ape for crowds. usage: python lite.py assets [toon|sock]"""
import bpy, sys
K=sys.argv[2] if len(sys.argv)>2 else ''
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]+f'/{K or "ape"}.glb')
for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
    if not o.find_armature(): bpy.data.objects.remove(o); continue
    bpy.context.view_layer.objects.active=o; d=o.modifiers.new('d','DECIMATE'); d.ratio=.24; o.modifiers.move(len(o.modifiers)-1,0); bpy.ops.object.modifier_apply(modifier='d')
for i in bpy.data.images: i.size[0]>1024 and i.scale(1024,1024)
bpy.ops.export_scene.gltf(filepath=sys.argv[1]+f'/{K or "ape"}_lite.glb',export_format='GLB',export_yup=True,export_image_format='NONE' if K else 'JPEG',export_animations=False)
