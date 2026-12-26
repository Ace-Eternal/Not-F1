import bpy as b,os
from mathutils import Vector,Matrix
s=b.context.scene
import json
neutral={}
if b.data.objects.get('SF26') is not None:
    neutral={key:float(b.data.objects['SF26'][key]) for key in ('Steer','Roll','Brake','Throttle','Upshift','Downshift','Service','Aero')}
    assert all(v==0 for v in neutral.values()),neutral
pairs={}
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
b.ops.mesh.primitive_plane_add(size=500,location=(0,0,-.0003))
m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
for pos,x,y,w in [((-3,3,6),5,3,660),((4,-1,4),5,1.5,770),((-1,-5,4),4,2,470),((2,5,2),3,1,260)]:
 b.ops.object.light_add(type='AREA',location=pos);a=b.context.object;a.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler();a.data.shape='RECTANGLE';a.data.size=x;a.data.size_y=y;a.data.energy=w
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.26
s.cycles.adaptive_threshold=.009
shots={
 'Rim':((-.804,.36,-1.522),(-2,.37,-.49),1.56),
 'Cockpit':((0,.71,-.446),(-.018,.47,.96),.545),
 'Plan':((0,.467,-.047),(0,7,-.001),10.25),
 'Nose':((0,.286,-2.37),(-.37,.72,-1.84),2.31),
 'Tail':((0,.706,2.33),(-.855,.41,1.87),2.23),
 'Hero':((0,.543,-.011),(-7,3.68,-9),5.72),
 'Side':((0,.548,-.015),(-8,.99,-.90),6.25),
 'Pod':((-.436,.582,.235),(-3.38,1.323,-2.13),2.325)}
for name,(point,v,scale) in shots.items():
 if name not in os.getenv('SHOTS',','.join(shots)).split(','):continue
 conv=lambda p:Vector((p[0],-p[2],p[1]))
 b.ops.object.camera_add();cam=s.camera=b.context.object
 cam.name=name;cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=conv(point)+conv(v);cam.rotation_euler=(-conv(v)).to_track_quat('-Z','Y').to_euler()
 cam.data.clip_end=640
 if name=='Cockpit':
    cam.data.type='PERSP';cam.data.lens=32;cam.data.clip_start=.009
    cam.location=conv((0,.875,-.059))
    cam.rotation_euler=(conv((0,.683,-.444))-cam.location).to_track_quat('-Z','Y').to_euler()
    for o in s.objects:
        if o.type=='MESH' and o.parent and o.parent.name in ['Helmet','SuitTorso']:o.hide_render=True
 s.render.filepath=str(r/os.getenv('FOLDER','work')/(os.getenv('OUT','base')+name+'.png'))
 b.context.view_layer.update()
 pairs[name]=dict(lens=cam.data.lens,projection=cam.data.type,ortho_scale=cam.data.ortho_scale,
    clip=[cam.data.clip_start,cam.data.clip_end],sensor=cam.data.sensor_width,
    matrix=[list(line) for line in cam.matrix_world],
    lights=[dict(matrix=[list(line) for line in x.matrix_world],watts=x.data.energy,box=[x.data.size,x.data.size_y]) for x in s.objects if x.type=='LIGHT'],
    world=list(s.world.node_tree.nodes.get('Background').inputs[0].default_value),
    transform=[s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma],
    size=[s.render.resolution_x,s.render.resolution_y],samples=s.cycles.samples,seed=s.cycles.seed)
 b.ops.render.render(write_still=True)
 if name=='Cockpit':
    for o in s.objects:
        if o.type=='MESH' and o.parent and o.parent.name in ['Helmet','SuitTorso']:o.hide_render=False

if os.getenv('OUT') in ['Before','After'] and not os.getenv('SHOTS'):
 audit_file=r/'checks'/('studio-'+os.getenv('OUT')+'.json')
 if os.getenv('OUT')=='After':
    before=json.loads((r/'checks/studio-Before.json').read_text())
    assert before['views']==pairs,'Camera, exposure or lighting changed'
 audit_file.write_text(json.dumps(dict(neutral=neutral,views=pairs),indent=2))
