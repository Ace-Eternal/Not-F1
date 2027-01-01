"""2026-12-26 · Codex。统一前向及地面，保留原外形。"""
bpy.ops.import_scene.gltf(filepath=str(ROOT/'work/donor.glb'),merge_vertices=False)
donor=next(o for o in scene.objects if o.type=='MESH')
donor.matrix_world=Matrix.Translation((0,0,MODEL['source_lift'])) @ Matrix.Rotation(pi,4,'Z') @ donor.matrix_world
for key in (4,15,23,13,19):
    original_mat=donor.data.materials[key]
    mats['Reference'+str(key)]=original_mat
    decal('Reference'+str(key))
part('stage.py')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/Reference.blend'),compress=True)
