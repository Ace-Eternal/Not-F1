"""Import the game model in Blender 5, pack it and light it in real metres.
Run with blender -b --factory-startup -P X01/source/workshop.py [-- --render]."""
import bpy, math, sys
from mathutils import Vector
from pathlib import Path
home=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
bpy.ops.import_scene.gltf(filepath=str(home/'UNO-X01.glb'),merge_vertices=False)
vehicle=bpy.data.objects['UNO X-01 Unlimited • 01']
bpy.context.view_layer.update()
points=[o.matrix_world@Vector(c) for o in scene.objects if o.type=='MESH' for c in o.bound_box]
dims=[max(p[i] for p in points)-min(p[i] for p in points) for i in range(3)]
print('Imported',dims,len(scene.objects),flush=True)
assert 2.02<dims[0]<2.16 and 4.69<dims[1]<4.79 and 1.08<dims[2]<1.17
vehicle['Mass (kg)']=780
vehicle['Wheelbase (m)']=3.04
vehicle['Peak output (kW)']=1342
vehicle['Design']='UNO X-01 Unlimited / 01'
for obj in scene.objects:
    if obj.type=='EMPTY':
        obj.empty_display_type='PLAIN_AXES'
        obj.empty_display_size=.035
for material in bpy.data.materials:
    if not material.use_nodes:continue
    node=next((v for v in material.node_tree.nodes if v.type=='BSDF_PRINCIPLED'),None)
    if not node:continue
    if material.name.startswith('Canopy'):
        node.inputs['Alpha'].default_value=1.
        node.inputs['Transmission Weight'].default_value=.978
        node.inputs['IOR'].default_value=1.48
        node.inputs['Base Color'].default_value=(.87,.905,.965,1)
        node.inputs['Roughness'].default_value=.029
        node.inputs['Metallic'].default_value=.0
        node.inputs['Coat Weight'].default_value=.13
        tree=material.node_tree
        output=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        transparent=tree.nodes.new('ShaderNodeBsdfTransparent')
        transparent.inputs[0].default_value=(.886,.908,.943,1)
        mix=tree.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.41
        transparent.location=(70,-505);mix.location=(350,105);output.location=(619,105)
        tree.links.new(transparent.outputs[0],mix.inputs[1])
        tree.links.new(node.outputs['BSDF'],mix.inputs[2])
        tree.links.new(mix.outputs[0],output.inputs['Surface'])
        # Geometrical thickness closes the laminate for refractive rendering.
        for obj in scene.objects:
            if obj.type=='MESH' and obj.active_material==material:
                mod=obj.modifiers.new('Laminated windscreen','SOLIDIFY')
                mod.thickness=.003
                obj.visible_shadow=False
    if 'Oxblood' in material.name:
        node.inputs['Coat Weight'].default_value=.96
        node.inputs['Coat Roughness'].default_value=.083
    if 'satin resin' in material.name:
        node.inputs['Coat Weight'].default_value=.38
        node.inputs['Coat Roughness'].default_value=.22
# Blender 5.2 leaves EXT_materials_bump to the author. Reconnect the
# original height maps directly from their GLB buffer views.
import json,struct,tempfile
with (home/'UNO-X01.glb').open('rb') as src:
    size=struct.unpack('<5I',src.read(20))[3]
    gltf=json.loads(src.read(size))
    src.read(8)
    start=src.tell()
    cache={}
    for spec in gltf['materials']:
        bump=spec.get('extensions',{}).get('EXT_materials_bump')
        if not bump:continue
        material=bpy.data.materials.get(spec['name'])
        if not material:continue
        tree=material.node_tree;nodes=tree.nodes
        shader=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
        if shader.inputs['Normal'].is_linked:continue
        texture=bump['bumpTexture']
        ix=gltf['textures'][texture['index']]['source']
        if ix not in cache:
            view=gltf['bufferViews'][gltf['images'][ix]['bufferView']]
            src.seek(start+view.get('byteOffset',0))
            with tempfile.TemporaryDirectory() as tmp:
                buf=Path(tmp)/('height_%s.png'%ix)
                buf.write_bytes(src.read(view['byteLength']))
                img=bpy.data.images.load(str(buf))
                img.pack();img.colorspace_settings.name='Non-Color'
                img.filepath='//'+buf.name;cache[ix]=img
        uv=nodes.new('ShaderNodeTexCoord');scale=nodes.new('ShaderNodeMapping')
        tex=nodes.new('ShaderNodeTexImage');tex.image=cache[ix]
        height=nodes.new('ShaderNodeBump')
        height.inputs['Distance'].default_value=bump['bumpFactor']
        height.inputs['Strength'].default_value=.34
        xy=texture.get('extensions',{}).get('KHR_texture_transform',{}).get('scale',[1,1])
        scale.inputs['Scale'].default_value=(*xy,1)
        for nd,x in zip([uv,scale,tex,height],[-1360,-1130,-867,-505]):nd.location=(x,-840)
        tree.links.new(uv.outputs['UV'],scale.inputs['Vector'])
        tree.links.new(scale.outputs[0],tex.inputs[0])
        tree.links.new(tex.outputs[0],height.inputs['Height'])
        tree.links.new(height.outputs['Normal'],shader.inputs['Normal'])
for img in bpy.data.images:
    if img.has_data and img.source=='FILE' and not img.packed_file:img.pack()
studio=bpy.data.collections.new('Studio | softboxes, backdrop, lenses')
scene.collection.children.link(studio)
def put(obj):
    for c in list(obj.users_collection):c.objects.unlink(obj)
    studio.objects.link(obj)
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,pos,target,color,power,w,h):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size=w;data.size_y=h
    data.energy=power;data.color=color
    lamp=bpy.data.objects.new(name,data);studio.objects.link(lamp)
    lamp.location=pos;aim(lamp,target)
def camera(name,pos,target,lens):
    data=bpy.data.cameras.new(name)
    data.lens=lens;data.clip_start=.02;data.clip_end=300
    lens=bpy.data.objects.new(name,data);studio.objects.link(lens)
    lens.location=pos;aim(lens,target)
    return lens
a,b,d=2.77956,.10284,10.30763
p=Vector((0,.85318,.3531))
offset=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))*d
scene.camera=camera('01 | Front three-quarter',p+offset,p,93.2)
camera('02 | Rear three-quarter',(-4.8,-7.6,2.26),(0,-.08,.451),63)
camera('03 | Side profile',(10,.22,1.13),(0,.22,.49),67)
camera('04 | Cockpit',(0,.442,.75),(0,1.5,.59),18.5)
camera('05 | Paddles and telemetry',(0,.442,.75),(0,.84,.561),35)
camera('06 | Double extractor',(.31,-4,.64),(0,-1.97,.46),31)
camera('07 | Front wheel',(2.48,2.44,.666),(.94,1.55,.38),48)
light('Top diffusion',(0,0,5.5),(0,0,0),(.88,.931,1),385,3.6,6.2)
light('Port strip',(-2.86,-.321,2.4),(0,0,.45),(1,.796,.571),385,.38,5.75)
light('Starboard strip',(3.48,1,2.69),(0,0,.29),(1,.92,.805),394,.43,5.94)
light('Rim',(.72,-3.86,1.53),(0,.5,.62),(1,.49,.198),450,3.72,.255)
light('Lens fill',(-2.6,4.6,2.9),(0,1.3,.338),(.81,.916,1),105,.42,3.41)
light('Side fill',(3.41,-.053,.751),(0,0,.34),(.69,.785,1),101,2.9,.715)
world=bpy.data.worlds.new('Studio | neutral');scene.world=world;world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.059,.063,.075,1)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
surface=bpy.context.object;surface.name='Graphite studio floor';put(surface)
m=bpy.data.materials.new('Slate');m.use_nodes=True
base=m.node_tree.nodes.get('Principled BSDF')
base.inputs['Base Color'].default_value=(.024,.025,.031,1);base.inputs['Roughness'].default_value=.427
surface.data.materials.append(m)
# Continuous sweep beyond the turntable to avoid a hard floor horizon.
verts=[];faces=[]
for j in range(42):
    t=math.pi*.5*min(1,j/40)
    for x in (-75.,75.):
        verts.append((x,-6.-5*math.sin(t),-.002+5*(1-math.cos(t))+(30 if j==41 else 0)))
    if j:
        k=2*j;faces.append((k-2,k,k+1,k-1))
back=bpy.data.meshes.new('Backdrop sweep');back.from_pydata(verts,[],faces);back.update()
for p in back.polygons:p.use_smooth=True
back.materials.append(m)
studio.objects.link(bpy.data.objects.new('Cyclorama',back))
bpy.data.objects['Lens fill'].visible_glossy=False
bpy.data.objects['Top diffusion'].visible_glossy=False
scene.render.engine='CYCLES';scene.cycles.samples=56;scene.cycles.use_denoising=True
scene.cycles.max_bounces=7;scene.cycles.transparent_max_bounces=8
scene.render.resolution_x=2088;scene.render.resolution_y=1392;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.render.filepath='//previews/Studio.png'
bpy.ops.object.select_all(action='DESELECT');vehicle.select_set(True);bpy.context.view_layer.objects.active=vehicle
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.overlay.show_overlays=False
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
            v.shading.color_type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(home/'UNO-X01.blend'),compress=True)
if '--render' in sys.argv:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    try:
        prefs.compute_device_type='METAL';prefs.get_devices()
        gpu=[d for d in prefs.devices if d.type=='METAL']
        if gpu:
            for device in prefs.devices:device.use=device in gpu
            scene.cycles.device='GPU'
    except (TypeError,RuntimeError):pass
    bpy.ops.render.render(write_still=True)
