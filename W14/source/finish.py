r=ROOT
print('W14 geometry',sum(len(o.data.loop_triangles) for o in scene.objects if o.type=='MESH'),len(scene.objects))
if os.getenv('EXPORT'):
    for obj in list(scene.objects):
        if obj.type=='MESH' and obj.data.uv_layers and any(poly.loop_total>4 for poly in obj.data.polygons):
            obj.modifiers.new('Triangulate for tangent export','TRIANGULATE')
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'W14.glb'),export_format='GLB',export_apply=True,export_yup=True,export_animations=False,export_tangents=True,export_cameras=False,export_lights=False,export_extras=True,export_copyright='VTX / Not-F1 / CC BY-NC-SA 4.0',export_image_format='AUTO')
if os.getenv('OUT'):part('reference.py')
if os.getenv('SAVE'):part('stage.py')
