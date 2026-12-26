# 对照摄影棚。灯光和前五个机位源自 reference.py，旧图单独保留。
import bpy as b,os
from mathutils import Vector,Matrix
s=b.context.scene
s.render.engine='CYCLES'
# 保持相同的 Cycles、灯光、曝光和相机。按本机可用后端选设备。
exec(compile((r/'source/device.py').read_text(encoding='utf8'),'device.py','exec'))
s.cycles.samples=int(os.getenv('SPP','12'));s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=16
s.render.resolution_x=int(os.getenv('WIDTH','1100'));s.render.resolution_y=int(s.render.resolution_x*.5625);s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.0003))
m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
for pos,x,y,w in [((-3,3,6),5,3,660),((4,-1,4),5,1.5,770),((-1,-5,4),4,2,470),((2,5,2),3,1,260)]:
 b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=x;a.data.size_y=y;a.data.energy=w
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
shots={'Hero':((0,.52,-.25),(-7,3.55,-9),6.05),'Right':((0,.52,-.25),(7,3.55,-9),6.05),'Wheel':((-.81,.36,-1.604),(-2,.25,-.12),1.52),'Cockpit':((0,.65,-.38),(-1,1.2,.69),1.75),'Tail':((0,.61,1.98),(-1,.48,1.87),2.58)}
shots.update({
 'LeftSide':((0,.545,-.177),(-10,.47,0),5.99),
 'RightSide':((0,.545,-.177),(10,.47,0),5.99),
 'Top':((0,.51,-.177),(.001,10,-.01),9.98),
 'Nose':((0,.317,-2.47),(-.63,1.85,-3.83),2.26),
 'RearWing':((0,.83,2.167),(-.8,1.66,-2.35),1.68),
 'Flank':((.45,.57,.138),(3,1.42,-1.44),2.69),
 'Hub':((-.78,.36,-1.604),(-3,.31,-.39),.958)
})
for name,(point,v,scale) in shots.items():
 if name not in os.getenv('SHOTS',','.join(shots)).split(','):continue
 conv=lambda p:Vector((p[0],-p[2],p[1]))
 b.ops.object.camera_add();cam=s.camera=b.context.object
 cam.name=name;cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=conv(point)+conv(v);cam.rotation_euler=(-conv(v)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=str(r/os.getenv('FOLDER','previews')/(os.getenv('OUT','Before')+name+'.jpg'))
 b.ops.render.render(write_still=True)
