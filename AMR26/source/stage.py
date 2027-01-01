"""Codex 2026-12-26 · 沿用 W17 条形棚灯、R26 的 AgX 摄影工作流。"""
s.render.engine='CYCLES'
# GLB 保持标准的单屏 PBR。另为 Blender 工程提供停车、下压力和直道三套显示示例。
if 'rig' in args and 'interior' in args:
    lcd=bpy.data.materials['LCD_14'].node_tree
    shader=next(n for n in lcd.nodes if n.type=='BSDF_PRINCIPLED')
    signal=shader.inputs['Base Color'].links[0].from_socket
    for i,(sheet,prop,gate) in enumerate([('lcd_open','Aero','value>=0.999'),('lcd_pit','RPM','value<5000')]):
        node=lcd.nodes.new('ShaderNodeTexImage')
        node.image=bpy.data.images.load(str(root/'interior'/(sheet+'.png')))
        node.location=(-765,-20-i*340)
        m=lcd.nodes.new('ShaderNodeMixRGB')
        m.location=(-470+205*i,240-145*i)
        lcd.links.new(signal,m.inputs[1])
        lcd.links.new(node.outputs['Color'],m.inputs[2])
        drive(m.inputs[0],'default_value',None,prop,gate)
        signal=m.outputs[0]
    lcd.links.new(signal,shader.inputs['Base Color'])
    lcd.links.new(signal,shader.inputs['Emission Color'])
s.render.resolution_percentage=100
s.render.resolution_x=2400
s.render.resolution_y=1350
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.cycles.samples=48
s.cycles.use_denoising=True
s.cycles.max_bounces=6
s.cycles.diffuse_bounces=2
s.cycles.glossy_bounces=4
s.cycles.transparent_max_bounces=24
s.cycles.adaptive_threshold=.015
s.cycles.sample_clamp_indirect=8
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Silverstone  /  Skylight')
s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.22,.28,.36,1)
bg.inputs[1].default_value=.45
tree=s.world.node_tree
env=tree.nodes.new('ShaderNodeTexEnvironment')
env.name='Airfield'
env.location=(-825,155)
env.image=bpy.data.images.load(str(root/'reference/airfield.hdr'))
mix=tree.nodes.new('ShaderNodeMixRGB')
mix.name='Daylight'
mix.location=(-525,155)
mix.inputs[0].default_value=.0
mix.inputs[1].default_value=(.22,.28,.36,1)
tree.links.new(env.outputs[0],mix.inputs[2])
tree.links.new(mix.outputs[0],bg.inputs[0])
eye=tree.nodes.new('ShaderNodeLightPath')
eye.location=(-280,-220)
back=tree.nodes.new('ShaderNodeBackground')
back.name='Seamless'
back.location=(-65,-130)
back.inputs[0].default_value=(.038,.047,.061,1)
sw=tree.nodes.new('ShaderNodeMixShader')
sw.location=(220,0)
tree.links.new(eye.outputs['Is Camera Ray'],sw.inputs[0])
tree.links.new(bg.outputs[0],sw.inputs[1])
tree.links.new(back.outputs[0],sw.inputs[2])
tree.links.new(sw.outputs[0],tree.nodes.get('World Output').inputs['Surface'])
tree.nodes.get('World Output').location=(465,0)
def stageob(name,data,loc,section):
    o=obj(name,data,None,loc,section)
    o.hide_set(True)
    return o
def softbox(name,pos,target,length,width,power,color,along=(0,1,0)):
    d=bpy.data.lights.new(name,'AREA')
    d.energy=power*.58
    d.color=color
    d.shape='RECTANGLE'
    d.size=length
    d.size_y=width
    o=stageob(name,d,pos,'90   /   Light')
    z=(Vector(pos)-Vector(target)).normalized()
    y=z.cross(Vector(along)).normalized()
    x=y.cross(z).normalized()
    o.rotation_euler=Matrix((x,y,z)).transposed().to_euler()
pearl=(.95,.98,1)
ice=(.58,.77,1)
ivory=(1,.9,.76)
softbox('01   Silk',(.85,-.2,4.6),(0,0,.32),6.85,.94,496,pearl)
softbox('02   Edge',(-2.8,.75,1.55),(0,0,.54),6,.315,260,ice)
softbox('03   Sweep',(4.25,-.4,1.68),(0,0,.41),6.4,1,298,pearl)
softbox('04   Sill',(3.2,.65,.58),(0,0,.41),4.2,.073,34,ice)
softbox('05   Engine',(.18,4.7,2.11),(0,1.26,.57),4.1,.19,125,ivory,(1,0,0))
softbox('06   Tip',(.18,-4.9,2.36),(0,-1.6,.48),4.2,.52,232,ivory,(1,0,0))
softbox('07   Blade',(-2.4,-3.3,1.1),(0,-1.3,.42),2.2,.29,138,pearl,(0,0,1))
softbox('08   Fill',(-1.82,1.6,4.6),(0,.5,.6),3.16,2.7,122,pearl)
floor=bpy.data.meshes.new('Basalt')
floor.from_pydata([(-250,-250,-.0002),(250,-250,-.0002),(250,250,-.0002),(-250,250,-.0002)],[],[(0,1,2,3)])
stageob('Basalt',floor,(0,0,0),'91   /   Floor')
ground=bpy.data.materials.new('Smoked slate')
ground.use_nodes=True
floor.materials.append(ground)
gb=ground.node_tree.nodes.get('Principled BSDF')
gb.inputs[0].default_value=(.038,.047,.061,1)
gb.inputs['Roughness'].default_value=.335
gb.inputs['Specular IOR Level'].default_value=.25
def camera(name,loc,target,lens,ortho=False):
    d=bpy.data.cameras.new(name)
    o=stageob(name,d,loc,'92   /   Optics')
    d.clip_start=.008
    d.clip_end=600
    d.lens=lens
    if ortho:
        d.type='ORTHO'
        d.ortho_scale=lens
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
s.camera=camera('Hero',(6.6,-6.9,3.69),(0,-.19,.46),62)
camera('RearThreeQuarter',(-6.85,7.6,2.82),(0,.02,.51),65)
camera('Front',(0,-10,.62),(0,0,.62),2.58,True)
camera('Side',(10,0,.59),(0,0,.59),6.1,True)
camera('Rear',(0,10,.62),(0,0,.62),2.58,True)
camera('Top',(0,0,10),(0,0,0),6.1,True).rotation_euler=(0,0,-math.pi/2)
camera('Eye',(0,-.100,.78),(0,-1.5,.605),13.5)
camera('EyeWide',(0,-.100,.78),(0,-1.5,.625),7.6)
camera('WheelDetail',(.01,.10,.862),(0,-.407,.644),54)
camera('Cockpit',(.64,.71,1.23),(0,-.225,.63),44)
camera('Seat',(-.135,-.035,1.69),(0,.006,.43),37)
camera('Nose',(.58,-3.67,1.88),(0,-1.827,.55),49)
camera('Launch',(7.85,-5.38,1.51),(0,-.15,.43),57)
camera('Beauty',(-5.0,-8.18,3.67),(0,-.34,.418),70)
for name,entry in json.loads(Path('reference/onboard.json').read_text()).items():
    o=camera(name,(0,0,0),(0,-1,0),entry['lens'])
    o.matrix_world=Matrix(entry['matrix_world'])
camera('UnderLights',(5.4,-7.95,2.26),(0,-.265,.48),68)
camera('Livery',(5.6,-6.7,5.3),(0,-.28,.40),54)
camera('Apex',(4.2,-6.26,1.6),(0,-.35,.511),52)
camera('WheelFront',(0,-.04,.646),(0,-.417,.646),38)
camera('WheelBack',(0,-.91,.646),(0,-.437,.646),46)
camera('Pod',(2.45,-1.53,1.22),(.455,.35,.614),44)
camera('Pushrod',(1.42,-2.94,1.29),(.25,-1.42,.47),48)
camera('Diffuser',(1.22,4.82,.71),(0,2.36,.385),54)
camera('Rim',(2.46,-2.1,.58),(.8,-1.48,.357),40)
camera('Service',(1.55,-2.09,.567),(.796,-1.459,.357),51)
camera('Fin',(2.845,1.63,1.215),(.015,1.20,.83),54)
camera('Wing',(-1.3,-4.7,1.19),(0,-2.28,.30),48)
camera('Tail',(-1.72,4.81,1.65),(0,2.42,.83),55)
camera('FrontHinge',(.443,-1.919,.363),(.192,-2.302,.203),34)
camera('RearHinge',(.912,1.637,1.282),(.018,2.44,.951),62)
camera('Joint',(.547,-2.207,.354),(.201,-2.30,.195),38)
camera('Beam',(-.49,2.033,1.056),(0,2.381,.934),54)
camera('Shoulder',(2.38,2.16,1.28),(.31,.60,.67),53)
for name,entry in json.loads(Path('reference/camera.json').read_text()).items():
    o=camera(name,entry['observer'],entry['target'],entry['lens'])
    o.matrix_world=Matrix(entry['matrix_world'])
s.render.filepath='//renders/Hero.png'
bpy.context.view_layer.update()
car.select_set(True)
bpy.context.view_layer.objects.active=car
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.clip_start=.005
            space.clip_end=500
            space.shading.type='MATERIAL'
            space.shading.use_scene_world=False
            space.shading.use_scene_lights=False
            space.region_3d.view_location=(0,-.12,.49)
            space.region_3d.view_distance=6.2
            space.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
            space.region_3d.view_perspective='PERSP'
        elif area.type=='PROPERTIES':
            area.spaces.active.context='OBJECT'
