"""Codex 2026-12-26 · Blender 后台渲染，镜头名用逗号分隔。"""
import bpy,sys,math,os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
shots,w,samples,folder,prefix=sys.argv[sys.argv.index('--')+1:][:5]
if 'gpu' in sys.argv:
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type='OPTIX'
    pref.refresh_devices()
    for d in pref.devices:d.use=d.type=='OPTIX'
    if any(d.use for d in pref.devices):s.cycles.device='GPU'
s.cycles.samples=int(samples)
s.render.resolution_x=int(w)
s.render.resolution_y=round(int(w)*.5625)
bg=s.world.node_tree.nodes.get('Background')
gb=bpy.data.materials['Smoked slate'].node_tree.nodes.get('Principled BSDF')
studio=[o for o in s.objects if o.type=='LIGHT']
sun=bpy.data.lights.new('Afternoon','SUN')
sun.energy=5.45
sun.angle=.037
sun.color=(1,.907,.796)
day=bpy.data.objects.new('Direct sunlight',sun)
s.collection.objects.link(day)
day.rotation_euler=Vector((-.58,.22,-.95)).to_track_quat('-Z','Y').to_euler()
car=bpy.data.objects['AMR26']
wheel_parts=set(bpy.data.objects['steering_wheel'].children_recursive)
if 'pits' in sys.argv or all(x.startswith('Launch+') for x in shots.split(',')):
    exec((root/'source/daylight.py').read_text(encoding='utf8'))
for shot in shots.split(','):
    mode,_,state=shot.partition('+')
    print('Shot',shot,flush=True)
    s.camera=bpy.data.objects[mode]
    if mode=='Eye':
        s.camera.data.lens=11.2 if state in ('Left','Right') else 13.5
    isolated=mode in ('WheelBack','WheelFront','WheelDetail')
    for o in s.objects:
        if o.type not in ('MESH','CURVE') or o.name=='Basalt':continue
        o.hide_render=isolated and o not in wheel_parts
    outdoor=mode in ('shanghai1','shanghai2') or state in ('Sun','Shade')
    for o in studio:o.hide_render=outdoor
    shade=mode=='shanghai1' or state=='Shade'
    day.hide_render=not outdoor or shade
    s.world.node_tree.nodes['Seamless'].inputs[0].default_value=(.41,.51,.68,1) if outdoor else (.038,.047,.061,1)
    mix=s.world.node_tree.nodes['Daylight']
    mix.inputs[0].default_value=(.84 if shade else 1.) if outdoor else .0
    mix.inputs[1].default_value=(.45,.55,.74,1) if outdoor else (.22,.28,.36,1)
    bg.inputs[1].default_value=(1.42 if shade else .75) if outdoor else .42
    gb.inputs[0].default_value=(.175,.185,.20,1) if outdoor else (.038,.047,.061,1)
    gb.inputs['Roughness'].default_value=.76 if outdoor else .335
    if 'Steer' in car:
        car['Steer']={'Left':17.,'Right':-17.}.get(state,0.)
        car['Aero']=float(state=='Open' or (mode=='shanghai2' and state!='Closed'))
        if 'Service' in car:car['Service']=float(isolated or mode in ('Service','shanghai0'))
        car['RPM']=3500. if 'pits' in sys.argv or mode in ('Service','shanghai0','Launch') else 11838.
        car.update_tag()
    bpy.context.view_layer.update()
    s.render.filepath=str(root/folder/(('' if prefix=='-' else prefix)+shot+'.png'))
    bpy.ops.render.render(write_still=True)
