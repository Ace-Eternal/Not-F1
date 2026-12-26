"""Render the packed car without its optional driver. See ../README.md."""
import bpy,os,math
from mathutils import Vector
from pathlib import Path
if not bpy.app.background:
    raise RuntimeError('Open the saved .blend in Blender background mode.')
scene=bpy.context.scene
if os.getenv('RB20_METAL'):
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
wheelZ=-1.9 if 'RB20' in bpy.data.objects else -2.0
wheelY=.36 if 'RB20' in bpy.data.objects else .335
poses={
 'tyre':((-2.57,1.076,wheelZ-1.83),(-.826,wheelY+.031,wheelZ-.082),70,(2560,1640),72),
 'tyre-macro':((-1.872,1.28,wheelZ-1.46),(-.816,wheelY+.177,wheelZ-.135),85,(2560,1440),80),
 'RB20':((-6.94,2.05,-7.58),(0,.418,-.66),61,(3000,1536),48),
 'top':((0,12,-.36),(0,.41,-.36),66,(2400,1110),36),
 'right':((11,1.3,-.38),(0,.42,-.38),62,(2560,1024),36),
 'profile':((-13,1.65,-.36),(0,.411,-.36),74,(2560,1024),36),
 'aft':((4.95,2.24,7.55),(0,.407,.274),56,(2240,1160),36),
 'front':((0,1.387,-6.54),(0,.401,-1.917),46.1,(2752,1800),52),
 'front-high':((0,2.44,-6.97),(0,.448,-1.592),42,(2352,1888),48),
 'wing-front':((0,1.55,-6.75),(0,.2809,-2.78),70.5,(2860,1016),80),
 'wing-angle':((-2.785,1.429,-4.955),(-.181,.244,-2.588),53,(2600,1392),64),
 'launch':((-4.67064,2.23893,-3.82929),(0,.21455,-.63391),36.25,(3040,1632),60),
 'steering':((-.045,1.38,-.106),(0,.584,-.831),83,(1760,940),28)
}
base=Path(os.getenv('STUDIO_OUTPUT',str(Path(__file__).resolve().parents[1]/'previews')))
base.mkdir(parents=True,exist_ok=True)
scene.render.threads_mode='FIXED'
scene.render.threads=min(os.cpu_count() or 4,8)
scene.render.image_settings.color_mode='RGB'
for key in os.getenv('RB20_VIEWS',','.join(poses)).split(','):
    pos,aim,lens,(w,h),samples=poses[key]
    cam.location=xyz(pos)
    cam.rotation_euler=(xyz(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    if key=='top':cam.rotation_euler=(0,0,-math.pi/2)
    paper.rotation_euler.z=math.atan2(pos[2]-aim[2],aim[0]-pos[0])+math.pi/4
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.cycles.samples=int(os.getenv('RB20_SAMPLES',samples))
    scene.render.resolution_percentage=int(os.getenv('RB20_SCALE',100))
    scene.render.filepath=str(base/(key+'.png'))
    bpy.ops.render.render(write_still=True)
