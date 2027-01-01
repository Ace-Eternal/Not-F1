"""2026-12-26 · Codex。仅在原生文件中演示静态车高与行驶姿态的差别。"""
root['PitLift']=0.
root.id_properties_ui('PitLift').update(min=0.,max=1.,default=0.,
    description='摄影参考姿态。0 为赛道行驶，1 为静态抬升，保持接地点与悬挂外端位置')
drive('Chassis','location',2,f'v*{RIDE}',v='PitLift')
for name,xyz in pit_offsets.items():
    item=bpy.data.objects[name]
    item.shape_key_add(name='Track')
    pose=item.shape_key_add(name='Pits')
    pose.data.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
    drive(pose,'value',None,'v',v='PitLift')
root.update_tag()
bpy.context.view_layer.update()
