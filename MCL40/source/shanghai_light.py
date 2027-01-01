"""2026-12-26 · Codex。单张对照图的日光布置。光线、路面和护墙只供相机比对，不并入车辆。"""
import os,math
from pathlib import Path
import bpy
from mathutils import Vector
scene=bpy.context.scene
mode=os.environ['LIGHT']
assert mode in ('Q','FP1','Rear')
fp=mode=='FP1'
rear=mode=='Rear'
for obj in scene.objects:
    if obj.type=='LIGHT' or obj.name.startswith(('Negative fill','Sweep •')):obj.hide_render=True
def position(p):return Vector((p[0],-p[2],p[1]))
def simple(name,base,rough):
    material=bpy.data.materials.new(name)
    if not material.use_nodes:material.use_nodes=True
    bs=material.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(*base,1.)
    bs.inputs['Roughness'].default_value=rough
    return material
def card(name,material,vertices,reflect_only=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata([position(p) for p in vertices],[],[(0,1,2,3)])
    data.materials.append(material)
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    if reflect_only:
        obj.visible_camera=False
        obj.visible_shadow=False
    return obj
def floor(key,mat,lo,hi,z0,z1,h=-.00019):
    return card(key,mat,[(lo,h,z1),(hi,h,z1),(hi,h,z0),(lo,h,z0)])
def sun(key,strength,tint,direction,angle):
    light=bpy.data.lights.new(key,'SUN')
    light.energy=strength
    light.color=tint
    light.angle=math.radians(angle)
    lamp=bpy.data.objects.new(key,light)
    scene.collection.objects.link(lamp)
    lamp.rotation_euler=position(direction).to_track_quat('Z','Y').to_euler()
    return lamp
scene.world=bpy.data.worlds.new('East grandstand • sky')
scene.world.use_nodes=True
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.588,.683,.913,1) if fp else (.463,.611,.88,1)
sky.inputs[1].default_value=1.43 if fp else (.49 if rear else 1.132)
if fp:
    sun('Cloud edge',1.09,(1.,.9,.827),(-.368,1.,-.252),45.)
    sun('North',1.065,(.85,.9,1.),(-1,.292,.235),14.)
elif rear:
    sun('Low sun',6.,(1.,.829,.642),(.48,.622,-1.),2.05)
else:
    sun('Daylight',10.26,(1.,.966,.918),(-.292,1.,-1.327),1.095)
scene.view_settings.exposure=.88 if fp else (-.344 if rear else 1.027)
if not rear:
    # 赛道机位使用 sRGB 显示变换，避免日光下的高亮橙色向粉色漂移。摄影棚仍用原设置。
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.gamma=.923 if fp else .895
scene.cycles.max_bounces=7
scene.cycles.glossy_bounces=4
scene.cycles.diffuse_bounces=3
scene.cycles.sample_clamp_indirect=6
# 真实几何路肩和反光板。路面纹理在行驶方向拉长以保留少量纵向条痕。
ground=simple('Track • asphalt',(.15,.152,.159),.825)
nodes=ground.node_tree.nodes
links=ground.node_tree.links
bs=nodes['Principled BSDF']
bs.inputs['Specular IOR Level'].default_value=.14
coord=nodes.new('ShaderNodeNewGeometry')
stretch=nodes.new('ShaderNodeVectorMath')
stretch.operation='MULTIPLY'
stretch.inputs[1].default_value=(1.,.178,1.)
links.new(coord.outputs['Position'],stretch.inputs[0])
def road_texture(scale,detail):
    tex=nodes.new('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=scale
    tex.inputs['Detail'].default_value=detail
    links.new(stretch.outputs[0],tex.inputs[0])
    return tex.outputs['Fac']
grain=road_texture(105.,2.5)
patch=road_texture(.784,3.7)
grit=nodes.new('ShaderNodeMath');grit.operation='MULTIPLY_ADD'
links.new(grain,grit.inputs[0])
grit.inputs[1].default_value=.565
links.new(patch,grit.inputs[2])
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[1].position=1.
ramp.color_ramp.elements[0].position=.27
ramp.color_ramp.elements[0].color=(.012,.020,.029,1) if fp else (.033,.032,.031,1)
ramp.color_ramp.elements[1].color=(.041,.063,.096,1) if fp else (.090,.080,.074,1)
links.new(grit.outputs[0],ramp.inputs[0]);links.new(ramp.outputs[0],bs.inputs[0])
bump=nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.158
bump.inputs['Distance'].default_value=.00083
links.new(grain,bump.inputs['Height']);links.new(bump.outputs['Normal'],bs.inputs['Normal'])
floor('Track',ground,-100,100,-250,250)
paint=simple('Track • titanium dioxide',(.68,.685,.674),.5)
wall=simple('Track • concrete',(.324,.305,.286),.55)
slate=simple('Track • midnight',(.015,.052,.115) if fp else (.009,.080,.049),.44)
rail=simple('Terrace',(.014,.015,.018),.579)
if not rear:
    at=5.04 if fp else 1.19
    floor('Line',paint,at,at+.089,-45,75,-.00014)
    edge=6.3 if fp else 5.765
    floor('Shoulder',wall,edge-.38,edge,-60,100,-.00012)
    for i,(low,high,material) in enumerate(((0.,.165,wall),(.165,1.36,slate),(1.36,2.46,rail))):
        card(f'Wall {i}',material,[(edge,low,-40),(edge,low,75),(edge,high,75),(edge,high,-40)])
for i,(x,low,high,mat) in enumerate(((-4.85,.34,1.092,rail),(-4.85,1.093,1.359,paint),(-6.11,2.05,2.68,rail),
                                        (3.88,1.196,1.558,paint),(3.88,1.56,2.45,rail))):
    card('Stand '+str(i),mat,[(x,low,-20),(x,low,20),(x,high,20),(x,high,-20)],True)
# 一练为黄色胎标，排位用红标。仅在一练单帧中替换原件的红色油墨，不影响白字和橡胶。
if fp and 'Sidewall' in bpy.data.materials:
    tree=bpy.data.materials['Sidewall'].node_tree
    bs=tree.nodes['Principled BSDF']
    source=bs.inputs['Base Color'].links[0].from_socket
    split=tree.nodes.new('ShaderNodeSeparateColor')
    tree.links.new(source,split.inputs[0])
    contrast=tree.nodes.new('ShaderNodeMath');contrast.operation='SUBTRACT'
    tree.links.new(split.outputs[0],contrast.inputs[0]);tree.links.new(split.outputs[1],contrast.inputs[1])
    mix=tree.nodes.new('ShaderNodeMath');mix.operation='MULTIPLY_ADD'
    tree.links.new(contrast.outputs[0],mix.inputs[0]);mix.inputs[1].default_value=.693
    tree.links.new(split.outputs[1],mix.inputs[2])
    dest=tree.nodes.new('ShaderNodeCombineColor')
    for idx,x in enumerate((split.outputs[0],mix.outputs[0],split.outputs[2])):tree.links.new(x,dest.inputs[idx])
    tree.links.new(dest.outputs[0],bs.inputs['Base Color'])
print('Outdoor light',mode,flush=True)
