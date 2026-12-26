# Standalone studio for R26. Only the car is exported.
import os
world=scene.world=bpy.data.worlds.new('Berlin | vault')
world.use_nodes=True
bg=world.node_tree.nodes.get('Background')
bg.inputs[0].default_value=(.74,.798,.92,1)
bg.inputs[1].default_value=.155
rig=collection('90   /   Photographer   ·   soft boxes')
def light(name,location,target,power,w,h,c=(1.,.99,.97)):
    data=bpy.data.lights.new(name,'AREA');data.shape='RECTANGLE'
    data.energy=power*.57;data.size=w;data.size_y=h;data.color=c
    ob=bpy.data.objects.new(name,data);rig.objects.link(ob)
    ob.location=convert(location);ob.rotation_euler=(V(convert(target))-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.hide_set(True)
def lighting():
    light('Ceiling | silk',(0,4,.07),(0,.36,-.1),275,3.4,6.65)
    light('Edge | ice',(2.75,2.37,1),(0,.4,0),405,5.8,.48,(.85,.91,1))
    light('Slope | key',(-3.3,2.8,-1.32),(0,.4,-1),352,6.1,.71,(.99,.975,.928))
    light('Rear | ribbon',(-1.1,1.84,3.54),(0,.39,.4),187,5.42,.38,(1,.914,.844))
    light('Front | catch',(0,1.5,-4.55),(0,.25,-1.25),144,4.1,.278)
    light('L | silk',(-3.85,.91,.0),(0,.43,0),104,.53,5.28,(.86,.9,1))
    light('R | silk',(3.85,1.23,-1.16),(0,.43,0),118,.38,5.46)
    light('Airbox | strip',(.05,1.97,-1.24),(0,.25,0),24,2.72,.15)
    light('Blade | brush',(.79,.214,-4.84),(0,.2,-1.48),52,3.23,.21)
part('light.py')
dark=os.getenv('STYLE','dark')=='dark'
if dark:berlin_lighting()
else:lighting()
cams=collection('91   /   Photographer   ·   cameras')
cameras={}
def camera(key,loc,look,lens=55,ratio=2.12,ortho=0,clip=.015):
    data=bpy.data.cameras.new(key);data.lens=lens;data.clip_start=clip;data.clip_end=800
    data.sensor_fit='HORIZONTAL';data.sensor_width=36
    ob=bpy.data.objects.new(key,data);cams.objects.link(ob);ob.location=convert(loc)
    ob.rotation_euler=(V(convert(look))-ob.location).to_track_quat('-Z','Y').to_euler()
    ob.hide_set(True)
    if ortho:data.type='ORTHO';data.ortho_scale=ortho
    cameras[key]=(ob,ratio)
    return ob
scene.camera=camera('Berlin',(-4.64,2.43,-6.61),(0,.42,-.62),54,1.88)
camera('Profile',(-12,.586,-.241),(0,.586,-.241),ortho=6.01,ratio=4.06)
camera('Right',(12,.586,-.241),(0,.586,-.241),ortho=6.01,ratio=4.06)
camera('Plan',(0,11,-.241),(0,0,-.241),ortho=6.03,ratio=2.72).rotation_euler=(0,0,-pi/2)
camera('Face',(0,.59,-13),(0,.59,-1),ortho=2.13,ratio=1.6)
camera('Tail',(0,.59,12),(0,.59,1),ortho=2.15,ratio=1.57)
camera('Front',(0,1.28,-7.25),(0,.399,-.9),66,1.72)
camera('High',(0,3.69,-5.91),(0,.32,-.794),51,1.04)
camera('Rear',(-4.2,2.16,5.55),(0,.365,.377),48,1.883)
camera('Apex',(-5.85,1.208,-4.67),(0,.422,-.556),48.6,2.24)
camera('Blade',(.763,.522,-3.505),(.163,.264,-2.613),46,2.13)
camera('Nose',(-.63,1.22,-3.453),(-.024,.364,-2.47),53,1.63)
camera('Inlet',(-1.51,.83,-1.962),(-.405,.582,-.346),62,1.97)
camera('Halo',(-1.421,.89,-1.238),(-.166,.753,-.208),58,1.92)
camera('Intake',(-1.22,1.29,.991),(-.157,.72,.366),51,1.62)
camera('Cockpit',(-.79,1.76,.29),(-.045,.55,-.372),49,1.52)
camera('Pilot',(0,.801,-.118),(0,.602,-.817),19,1.84)
camera('Wheel',(-2.24,.47,-2.023),(-.83,.353,-1.7),52,1.23)
camera('Hub',(-1.48,.49,-1.883),(-.9,.354,-1.7),72,1.54)
camera('Diffuser',(-.56,.44,3.962),(-.034,.34,1.91),49,1.93)
camera('Wing',(.946,1.76,3.888),(0,.732,2.112),52,1.66)
camera('Chase',(1.978,1.85,5.734),(0,.38,.691),52,1.725)
camera('Perspective',(3.91,1.434,-6.344),(0,.395,-.788),54.6,2.145)
camera('Premiere',(3.5361,2.2977,-4.3766),(0,.164,-.632),34.3,1.868)
camera('Stage',(5.262,.6327,-4.1824),(0,.454,-.557),40.39,2.645)
camera('Studio 39',(3.5361,2.2977,-4.3766),(0,.1721,-.3371),26.4763,16/9)
camera('Studio 35',(5.262,.6327,-4.1824),(0,.483,-.3237),30.2672,16/9)
camera('Studio 34',(-.0414,2.3041,-5.0962),(0,1.0954,-2.7543),22.3264,16/9)
camera('HUD',(0,.714,-.252),(0,.65 if RACE else .61,-.595),34,1.714)
camera('Panel',(0,.646,-.359),(0,.629,-.591),50,1.544)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            space=a.spaces.active;space.overlay.show_overlays=False
            space.shading.color_type='TEXTURE'
            space.shading.type='MATERIAL'
            space.shading.studio_light='studio.exr'
            space.shading.studiolight_background_alpha=0
            space.shading.studiolight_intensity=.83
            space.shading.studiolight_rotate_z=.41
            space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
            rv=space.region_3d;rv.view_distance=5.4;rv.view_location=V(convert((0,.41,-.36)))
            rv.view_rotation=cameras['Perspective'][0].rotation_euler.to_quaternion()
            space.lens=53
            rv.view_distance=6.1
            rv.view_perspective='PERSP'
bpy.context.view_layer.update()
print('Meshes:',sum(o.type=='MESH' for o in scene.objects),'Faces:',sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),flush=True)
scene.render.engine='CYCLES'
scene.cycles.samples=128;scene.cycles.max_bounces=6
scene.cycles.use_denoising=True
scene.render.resolution_percentage=100
scene.render.resolution_x=3200;scene.render.resolution_y=1713
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.compression=18
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.07 if dark else -.215
scene.render.film_transparent=False
for m in bpy.data.materials:
    if not m.node_tree:continue
    shader=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if shader and shader.inputs['Base Color'].is_linked:
        n=shader.inputs['Base Color'].links[0].from_node
        if n.type=='TEX_IMAGE':
            m.node_tree.nodes.active=n
out=ROOT/os.getenv('OUT','work')
out.mkdir(exist_ok=True,parents=True)
if os.getenv('GLB'):
    bpy.ops.object.select_all(action='DESELECT')
    for partobj in scene.objects:
        if partobj.type in {'MESH','EMPTY'}:partobj.select_set(True)
    # Triangulate caps only on the export branch so MikkTSpace can
    # construct tangent frames for wells, cylinders and carbon fences.
    tmpmods=[]
    for ob in scene.objects:
        if ob.type=='MESH' and ob.data.uv_layers and (ob.modifiers or any(len(p.vertices)>4 for p in ob.data.polygons)):
            mod=ob.modifiers.new('GLB only   /   n-gon split','TRIANGULATE')
            mod.min_vertices=5
            if hasattr(mod,'keep_custom_normals'):mod.keep_custom_normals=True
            tmpmods.append((ob,mod))
    bpy.ops.export_scene.gltf(filepath=str(out/'R26.glb'),export_format='GLB',export_apply=True,export_tangents=True,use_selection=True,export_animations=False,export_image_format='AUTO',export_cameras=False,export_lights=False,export_extras=True)
    for ob,mod in tmpmods:ob.modifiers.remove(mod)
# Infinite floor. Excluded from GLB.
studio=collection('92   /   Photographer   ·   cyclorama')
data=bpy.data.meshes.new('Matte seamless')
data.from_pydata([(-350,-350,0),(350,-350,0),(350,350,0),(-350,350,0)],[],[(0,1,2,3)])
material('Slate','141622' if dark else '292b30',.125,.478 if dark else .375,coat=.025)
floor=bpy.data.objects.new(data.name,data);studio.objects.link(floor)
data.materials.append(mats['Slate']);floor.hide_set(True)
if dark:
    # Dark, diffuse seamless stage with very low specular reflectance.
    m=mats['Slate']
    shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Specular IOR Level'].default_value=.048
    shader.inputs['Coat Weight'].default_value=0
    shader.inputs['Metallic'].default_value=0
    shader.inputs['Roughness'].default_value=.657
    shader.inputs['Base Color'].default_value=(.013,.014,.021,1)
    nodes=m.node_tree.nodes;ln=m.node_tree.links
    g=nodes.new('ShaderNodeNewGeometry');g.location=(-780,0)
    r=nodes.new('ShaderNodeVectorMath');r.operation='LENGTH';r.location=(-580,0)
    remap=nodes.new('ShaderNodeMapRange');remap.location=(-351,0)
    remap.inputs[1].default_value=2.43;remap.inputs[2].default_value=4.73
    remap.interpolation_type='SMOOTHERSTEP'
    black=nodes.new('ShaderNodeEmission');black.location=(74,-210)
    black.inputs[0].default_value=(.003298,.003492,.007178,1)
    mix=nodes.new('ShaderNodeMixShader');mix.location=(453,100)
    output=next(n for n in nodes if n.type=='OUTPUT_MATERIAL');output.location=(701,122)
    ln.new(g.outputs['Position'],r.inputs[0]);ln.new(r.outputs[1],remap.inputs[0])
    ln.new(remap.outputs[0],mix.inputs[0]);ln.new(shader.outputs[0],mix.inputs[1]);ln.new(black.outputs[0],mix.inputs[2]);ln.new(mix.outputs[0],output.inputs[0])
scene.camera=cameras['Premiere'][0]
for k,(o,ratio) in cameras.items():o['Aspect ratio']=ratio
scene.render.resolution_y=round(scene.render.resolution_x/1.868)
bpy.ops.object.select_all(action='DESELECT')
groups['R26'].select_set(True)
bpy.context.view_layer.objects.active=groups['R26']
if os.getenv('SAVE'):
    bpy.context.preferences.filepaths.save_version=0
    for mat in list(bpy.data.materials):
        if not mat.users:bpy.data.materials.remove(mat)
    for im in list(bpy.data.images):
        if im.source=='FILE' and not im.users:bpy.data.images.remove(im)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'R26.blend'),compress=True)
def render():
    if os.getenv('CPU')!='1':
        p=bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type='METAL';p.refresh_devices()
        for d in p.devices:d.use=d.type=='METAL'
        scene.cycles.device='GPU'
    scene.cycles.samples=int(os.getenv('SPP','6'))
    scene.cycles.max_bounces=int(os.getenv('DEPTH','4'))
    w=int(os.getenv('SIZE','1200'))
    for key in os.getenv('SHOTS','').split(','):
        scene.camera,ratio=cameras[key]
        scene.render.resolution_x=w;scene.render.resolution_y=round(w/ratio)
        scene.render.filepath=str(out/(key+'.png'))
        bpy.ops.render.render(write_still=True)
if os.getenv('SHOTS'):render()
print('R26 | complete in %.1fs'%(time.monotonic()-START),flush=True)
