r=ROOT
print('SF26 geometry',sum(len(o.data.loop_triangles) for o in scene.objects if o.type=='MESH'),len(scene.objects))
if os.getenv('EXPORT'):
    np.savez(ROOT/'work/vectors.npz',**vectors)
    # The imported objects contain only triangles with one material. glTF
    # reorders vertices across UV seams but emits the original corner stream.
    order={}
    for name in vectors:
        data=bpy.data.objects[name].data
        ids=np.empty((len(data.loop_triangles),3),'i')
        data.loop_triangles.foreach_get('vertices',ids.reshape(-1))
        original_ids=np.empty(len(ids),'i')
        data.attributes['source_triangle'].data.foreach_get('value',original_ids)
        order[name]=np.column_stack((original_ids,ids))
    np.savez(ROOT/'work/corner_order.npz',**order)
    for obj in list(scene.objects):
        if obj.type=='MESH' and obj.data.uv_layers and any(poly.loop_total>4 for poly in obj.data.polygons):
            obj.modifiers.new('Triangulate for tangent export','TRIANGULATE')
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'SF26.glb'),export_format='GLB',export_apply=True,export_yup=True,export_animations=False,export_tangents=True,export_cameras=False,export_lights=False,export_extras=True,export_image_format='AUTO')
if os.getenv('OUT'):part('studio.py')
if os.getenv('SAVE'):part('stage.py')
