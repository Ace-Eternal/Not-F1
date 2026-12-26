import bpy as b,os
from mathutils import Vector,Matrix
s=b.context.scene
s.render.engine='CYCLES'
p=b.context.preferences.addons['cycles'].preferences
try:
 p.compute_device_type='METAL';p.refresh_devices()
 for d in p.devices:d.use=d.type=='METAL'
 if any(d.use for d in p.devices):s.cycles.device='GPU'
except:pass
s.cycles.samples=int(os.getenv('SPP','12'));s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=16
s.render.resolution_x=int(os.getenv('WIDTH','1100'));s.render.resolution_y=int(s.render.resolution_x*.5625);s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.0003))
m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
for pos,x,y,w in [((-3,3,6),5,3,660),((4,-1,4),5,1.5,770),((-1,-5,4),4,2,470),((2,5,2),3,1,260)]:
 b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=x;a.data.size_y=y;a.data.energy=w
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
shots={'Rim':((-.81,.36,-1.7),(-2,.25,-.12),1.46),'Cockpit':((0,.706,-.38),(-1,.92,.66),1.64),'Plan':((0,.41,-.47),(0,2,-.12),1.43),'Nose':((0,.33,-2.47),(-.45,.54,-1.8),2.42),'Tail':((0,.61,2.12),(-1,.48,1.87),2.2),'Hero':((0,.52,-.19),(-7,3.55,-9),5.95),'Side':((0,.537,-.037),(-8,1.64,-1.8),4.1)}
for name,(point,v,scale) in shots.items():
 if name not in os.getenv('SHOTS',','.join(shots)).split(','):continue
 conv=lambda p:Vector((p[0],-p[2],p[1]))
 b.ops.object.camera_add();cam=s.camera=b.context.object
 cam.name=name;cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=conv(point)+conv(v);cam.rotation_euler=(-conv(v)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(r/os.getenv('FOLDER','work')/(os.getenv('OUT','base')+name+'.png'))
 b.ops.render.render(write_still=True)
