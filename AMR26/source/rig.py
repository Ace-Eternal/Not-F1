"""Codex 2026-12-26 · 沿用 R26 的单变量 Blender 驱动与属性约定。"""
for prop,low,high,val,desc in [
        ('Steer',-17.,17.,0.,'正值左转，前轮角度'),
        ('Roll',-36000.,36000.,0.,'向前滚动，度'),
        ('Aero',0.,1.,0.,'弯道到直道的演示位置'),
        ('Service',0.,1.,0.,'车库检查。隐藏两前轮，保留轴头和制动件'),
        ('RPM',0.,15000.,11838.,'换挡灯，低于 5000 转时显示车库仪表'),
        ('Rain',0.,1.,.68,'尾部雨灯亮度')]:
    car[prop]=val
    car.id_properties_ui(prop).update(min=low,max=high,default=val,description=desc)
def drive(ob,key,axis,prop,expr):
    d=(ob.driver_add(key,axis) if axis is not None else ob.driver_add(key)).driver
    var=d.variables.new()
    var.name='value'
    var.type='SINGLE_PROP'
    var.targets[0].id=car
    var.targets[0].data_path='["'+prop+'"]'
    d.expression=expr
def dial(name,prop,expression):
    m=bpy.data.materials.get(name)
    if not m:return
    bs=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if bs:drive(bs.inputs['Emission Strength'],'default_value',None,prop,expression)
for corner in ['fl','fr','rl','rr']:
    drive(groups['wheel_'+corner],'rotation_euler',0,'Roll','value*0.01745329252')
    for part in groups['wheel_'+corner].children:
        retained=part.get('source_index')==11 or any(piece in part.name for piece in ('Spindle','BrakeBell','RotorVanes'))
        part['wheel_role']='hub' if retained else 'rim_tyre'
        if corner[0]=='f' and not retained:
            for prop in ('hide_render','hide_viewport'):
                drive(part,prop,None,'Service','value>=0.5')
    if corner[0]=='f':
        drive(groups['steer_'+corner],'rotation_euler',2,'Steer','value*0.01745329252*(1+value*'+str(.0034 if corner=='fl' else -.0034)+')')
drive(groups['steering_wheel'],'rotation_euler',1,'Steer','value*0.127058823529')
drive(groups['front_flap'],'rotation_euler',0,'Aero','-value*.15')
drive(groups['drs_flap'],'rotation_euler',0,'Aero','-value*.25')
for group in ['front_linkage','rear_linkage','suspension']:
    for o in groups[group].children:
        for target in o.data.shape_keys.key_blocks[1:]:
            if target.name=='Travel':
                drive(target,'value',None,'Aero','value')
            else:
                drive(target,'value',None,'Steer','max(0,value/17)' if target.name=='Left' else 'max(0,-value/17)')
for k in range(1,16):
    dial('LED_%02d'%k,'RPM','3.2 if value>='+str(8500+k*265)+' else .012')
dial('Rain • ruby','Rain','value*4.5')
car['cockpit_eye_gltf']=[0.,.78,.10]
car['source']='Dave Love / Tyler_Dave | Sketchfab a50d1c7bc086455c9412470d93fc3fc7 | CC BY 4.0'
bpy.data.texts.new('00  AMR26  •  14').write("""Aston Martin  /  Fernando Alonso  /  14
2026-12-26  ·  Codex
选择 AMR26 空节点，在物体属性的自定义属性中操作 Steer、Roll、Aero、RPM、Rain、Service。
按小键盘 0 查看相机，F12 渲染。90 至 92 集合为摄影棚。
机械行程为演示值，实时仪表与后视镜请打开 index.html。
作者原件 Dave Love (Tyler_Dave) · CC BY 4.0
https://sketchfab.com/3d-models/a50d1c7bc086455c9412470d93fc3fc7
https://creativecommons.org/licenses/by/4.0/
改造内容及其余来源详见 CREDITS.md 与 HANDOFF.md。
""")
car.update_tag()
bpy.context.view_layer.update()
