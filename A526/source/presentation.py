"""2026-12-26 · Codex。按镜头切换摄影棚、工位分解、灯光和机械姿态。"""
import bpy, os
def compose(scene,key):
    allobjects=scene.objects
    rack=allobjects.get('Rack')
    car=allobjects.get('A526')
    parts=key in ('Paddles','OnboardDetail')
    bare=key=='OnboardDetail'
    if car:
        car['Aero']=1. if key=='XMode' else 0.
        car['Service']=1. if key=='Section' else 0.
        car.update_tag()
    wheel=set(rack.children_recursive) if rack and parts else set()
    for obj in allobjects:
        if not obj.users_collection:continue
        col=obj.users_collection[0].name
        if col.startswith('9'):
            if col.startswith('93 '):obj.hide_render=key not in obj.get('Insert','').split()
            if col.startswith('92 '):obj.hide_render=key=='Tray'
            continue
        if obj.type!='MESH':continue
        hide=parts and (obj not in wheel or obj.name.startswith('Column  /  rotating shaft'))
        if key=='Service' and col.endswith(' FL') and col.startswith(('10 ','11B ')):hide=True
        if hide!=obj.hide_render:obj.hide_render=hide
        if obj.name=='Telemetry':
            obj.data.materials[0]=bpy.data.materials['Test glass' if bare else 'Screen']
        if obj.name.startswith('Shift ') and obj.name[6:].isdigit():
            if '_led' not in obj:obj['_led']=obj.data.materials[0].name
            obj.data.materials[0]=bpy.data.materials['LED off' if bare else obj['_led']]
    bpy.context.view_layer.update()
