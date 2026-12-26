"""Render the packed car without its optional driver. See ../README.md."""
import bpy,os,math
from mathutils import Vector
from pathlib import Path
if not bpy.app.background:
    raise RuntimeError('Open the saved .blend in Blender background mode.')
scene=bpy.context.scene
if os.getenv('MP421_METAL'):
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='METAL'
    devices=prefs.get_devices_for_type('METAL')
    for device in devices:device.use=device.type=='METAL'
    scene.cycles.device='GPU'
cam=scene.camera
paper=bpy.data.objects['Studio sweep']
for col in bpy.data.collections:
    if col.name.startswith('15  '):col.hide_render=True
def xyz(p):return Vector((p[0],-p[2],p[1]))
# Eye and target in game coordinates, lens in mm, resolution and sample count.
poses={
 'MP421':((-5.85,1.73,-6.25),(0,.418,-.49),61,(3000,1536),48),
 'top':((0,10,-.33),(0,.41,-.36),66,(2400,1110),36),
 'right':((9.2,1.15,-.34),(0,.42,-.38),62,(2560,1024),36),
 'profile':((-10.9,1.35,-.33),(0,.411,-.36),74,(2560,1024),36),
 'aft':((4.12,1.88,6.32),(0,.407,.274),56,(2240,1160),36),
 'front':((0,1.608,-7.61),(0,.499,-1.887),73.6,(2700,1800),56),
 'middle':((-.478,.641,-4.02),(-.523,.282,-2.492),149,(2400,1460),52),
 'plate':((.232,.685,-3.724),(-.486,.351,-2.386),125,(2400,1350),46),
 'plate-outer':((-1.576,.937,-3.463),(-.52,.318,-2.412),91,(2400,1350),46),
 'steering':((-.045,1.323,.169),(0,.552,-.596),73,(1760,940),28)
}
base=Path(os.getenv('MP421_PREVIEW',Path(__file__).resolve().parents[1]/'previews'))
base.mkdir(parents=True,exist_ok=True)
scene.render.threads_mode='FIXED'
scene.render.threads=min(os.cpu_count() or 4,8)
scene.render.image_settings.color_mode='RGB'
for key in os.getenv('MP421_VIEWS',','.join(poses)).split(','):
    pos,aim,lens,(w,h),samples=poses[key]
    cam.location=xyz(pos)
    cam.rotation_euler=(xyz(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    if key=='top':cam.rotation_euler=(0,0,-math.pi/2)
    paper.rotation_euler.z=math.atan2(pos[2]-aim[2],aim[0]-pos[0])+math.pi/4
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.cycles.samples=int(os.getenv('MP421_SAMPLES',samples))
    scene.render.resolution_percentage=int(os.getenv('MP421_SCALE',100))
    scene.render.filepath=str(base/(key+'.png'))
    bpy.ops.render.render(write_still=True)
