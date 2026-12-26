# A neutral studio for the editable Blender file. Export meshes and their pivots only.
scene.world=bpy.data.worlds.new('Silverstone | Soft sky')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.58,.63,.73,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.63
def lights():
    rig=collection('Studio  •  Camera and softboxes')
    for name,p,power,sz,szY,col in [
        ('Overhead',(-1,4,0),365,2.1,7,(1,.98,.95)),
        ('Stripbox',(-4.3,1.6,-1.2),210,5.8,1.2,(.85,.92,1)),
        ('Nose',(.3,2,-5.4),380,3.2,2,(1,1,1)),
        ('Rim',(3,2.4,2.6),485,6,2.05,(.87,.96,1))]:
        data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='RECTANGLE'
        data.size=sz;data.size_y=szY;data.color=col
        obj=bpy.data.objects.new(name,data);rig.objects.link(obj)
        obj.location=convert(p);obj.rotation_euler=(V((0,0,.4))-obj.location).to_track_quat('-Z','Y').to_euler()
        obj.hide_set(True)
    cam=bpy.data.cameras.new('Launch portrait');cam.lens=61
    scene.camera=bpy.data.objects.new(cam.name,cam);rig.objects.link(scene.camera)
    scene.camera.location=convert((-6.94,2.05,-7.58))
    scene.camera.rotation_euler=(V(convert((0,.418,-.66)))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
    scene.camera.hide_set(True)
    eye=bpy.data.cameras.new('Cockpit • eye point')
    eye.sensor_fit='VERTICAL';eye.sensor_height=24;eye.lens=24/(2*tan(radians(35)))
    eye.clip_start=.053;eye.clip_end=4800
    onboard=bpy.data.objects.new(eye.name,eye);rig.objects.link(onboard)
    onboard.location=convert((0,.754,-.525))
    onboard.rotation_euler=V(convert((0,-.165,-1))).to_track_quat('-Z','Y').to_euler()
    onboard.hide_set(True)
    onboard.parent=groups['Chassis']
lights()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.shading.type='SOLID';space.shading.color_type='TEXTURE'
            space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
            rv=space.region_3d;rv.view_distance=6.1;rv.view_location=V(convert((0,.39,-.37)))
            rv.view_rotation=scene.camera.rotation_euler.to_quaternion()
out=Path(os.getenv('W11_OUT',str(ROOT)))
out.mkdir(exist_ok=True,parents=True)
bpy.context.view_layer.update()
print('Mesh count',sum(1 for o in scene.objects if o.type=='MESH'),flush=True)
# User-facing pivots are local to the car. Simple drivers survive a standalone
# .blend reload without Python scripts, add-ons or network access.
def prepare_studio():
    import importlib.util
    spec=importlib.util.spec_from_file_location('driver_arms',SRC/'arms.py')
    arms=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(arms)
    ctrl=groups['W11']
    ctrl.empty_display_size=.44
    for prop,bounds,desc in [
        ('Flap',(0.,1.),'DRS opening, closed to fully deployed'),
        ('Rack pull',(0.,1.),'DAS: shift wheel along the column and reduce toe-out'),
        ('Throttle',(0.,1.),'Right ankle extension'),
        ('Brake',(0.,1.),'Left ankle extension'),
        ('Upshift',(0.,1.),'Pull the right paddle and curl the index finger'),
        ('Downshift',(0.,1.),'Pull the left paddle and curl the index finger'),
        ('Steer',(-31.,31.),'Road wheel steering angle, degrees right'),
        ('Roll',(-36000.,36000.),'Forward wheel rotation in degrees')]:
        ctrl[prop]=0.
        ctrl.id_properties_ui(prop).update(min=bounds[0],max=bounds[1],description=desc)
    def drive(node,field,index,expr,**targets):
        target=groups[node] if isinstance(node,str) else node
        d=target.driver_add(field,index).driver
        for symbol,key in targets.items():
            var=d.variables.new();var.name=symbol;var.type='SINGLE_PROP'
            var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]'
        d.expression=expr
    drive('DRSButton','location',1,'-.026+.00123*max(0,(v-.72)/.28)',v='Flap')
    drive('DRS','rotation_euler',0,'.686*f',f='Flap')
    dy='(.048*(1-cos(.686*f))+.076*sin(.686*f))'
    dz='(.168-.048*sin(.686*f)-.076*cos(.686*f))'
    drive('Ram','rotation_euler',0,f'-atan2({dy},{dz})',f='Flap')
    drive('Ram','scale',1,f'sqrt({dy}**2+{dz}**2)/.092',f='Flap')
    drive('Rack','location',1,'.855-.027*p',p='Rack pull')
    drive('Rack','location',2,'.573+.004*p',p='Rack pull')
    drive('Rack','rotation_euler',1,'1.4*atan(6.57*a*pi/180)',a='Steer')
    for s in sides:
        shift='Upshift' if s>0 else 'Downshift'
        drive('Ankle'+side(s),'rotation_euler',0,'-.16*v' if s>0 else '-.178*v',v='Throttle' if s>0 else 'Brake')
        drive('Pedal'+side(s),'rotation_euler',0,'-.079*v' if s>0 else '-.061*v',v='Throttle' if s>0 else 'Brake')
        drive('Paddle'+side(s),'rotation_euler',2,f'-{s}*.23*v',v=shift)
        drive('Index'+side(s),'rotation_euler',2,f'{s}*.15*v',v=shift)
        drive('Thumb'+side(s),'rotation_euler',1,'-.085*v' if s>0 else '-.069*v',v='Flap' if s>0 else 'Rack pull')
        drive('KingF'+side(s),'rotation_euler',2,
              f'-atan(tan(a*pi/180)/(1-{s}*.845*tan(a*pi/180)/3.726))-{s}*.0052*(1-p)',
              a='Steer',p='Rack pull')
        for axle in ('F','R'):drive('Spin'+axle+side(s),'rotation_euler',0,'-b*pi/180',b='Roll')
        arms.install(groups['Sleeve'+side(s)].children,s,drive)
        grip.install(groups["Hand"+side(s)].children,s,drive)
    # Seamless studio sweep. Keep the floor out of GLB and the modeling viewport.
    studio=collection('Studio  •  Camera and softboxes')
    m=bpy.data.materials.new('Studio paper');m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value=(.46,.485,.525,1)
    bs.inputs['Roughness'].default_value=.325
    curve=[(-40,-.001),(-6,-.001),(4.5,-.001),(5.75,-.001),(6,-.001)]+[(6+5*sin(i*pi/64),4.999-5*cos(i*pi/64)) for i in range(1,33)]+[(11,31)]
    pts=[convert((d*.707+a*.707,y,d*.707-a*.707)) for d,y in curve for a in [-50,50]]
    data=bpy.data.meshes.new('Cyclorama');data.from_pydata(pts,[],[(i,i+2,i+3,i+1) for i in range(0,len(pts)-2,2)])
    data.materials.append(m)
    for poly in data.polygons:poly.use_smooth=True
    sweep=bpy.data.objects.new('Studio sweep',data);studio.objects.link(sweep)
    sweep.hide_set(True)
    scene.render.engine='CYCLES';scene.cycles.samples=64;scene.cycles.use_denoising=True
    scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=3
    scene.render.resolution_x=2560;scene.render.resolution_y=1310;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=-.46
    # Workbench texture mode uses the active image, so select base colour
    # explicitly instead of allowing ORM and normal maps to appear as paint.
    for mat in mats.values():
        tree=mat.node_tree
        for node in tree.nodes:
            if node.type=='TEX_IMAGE' and node.image.colorspace_settings.name=='sRGB':
                tree.nodes.active=node;node.select=True
    for obj in scene.objects:obj.select_set(False)
    ctrl.select_set(True);bpy.context.view_layer.objects.active=ctrl
    bpy.context.view_layer.update()
    return sweep

def camera_materials():
    """The cockpit sees through the inside of the helmet. Reflections, shadows
    and views beyond the driver's reach retain the complete race suit."""
    saved={};variants={}
    for key in ['Helmet','SuitTorso','LCD']:
        for obj in groups[key].children:
            if obj.type!='MESH':continue
            old=saved[obj]=obj.data.materials[0]
            tag=('LCD' if key=='LCD' else 'Cabin',old.name)
            if tag not in variants:
                m=old.copy()
                m.name=' • '.join(tag)
                variants[tag]=m
                t=m.node_tree;bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
                if key=='LCD':
                    color=bs.inputs['Base Color'].links[0].from_socket
                    t.links.new(color,bs.inputs['Emission Color'])
                    bs.inputs['Emission Strength'].default_value=1.49
                    bs.inputs['Metallic'].default_value=0.
                    bs.inputs['Roughness'].default_value=.361
                else:
                    def add(kind,x,y):
                        n=t.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
                    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
                    out.location=(1250,198)
                    rays=add('LightPath',-47,860)
                    short=add('Math',274,592);short.operation='LESS_THAN'
                    short.inputs[1].default_value=.328
                    t.links.new(rays.outputs['Ray Length'],short.inputs[0])
                    gate=add('Math',544,659);gate.operation='MULTIPLY'
                    t.links.new(short.outputs[0],gate.inputs[0])
                    t.links.new(rays.outputs['Is Camera Ray'],gate.inputs[1])
                    m1=add('MixShader',891,186)
                    cut=add('BsdfTransparent',531,-187)
                    t.links.new(gate.outputs[0],m1.inputs[0])
                    t.links.new(bs.outputs[0],m1.inputs[1])
                    t.links.new(cut.outputs[0],m1.inputs[2])
                    t.links.new(m1.outputs[0],out.inputs['Surface'])
            obj.data.materials[0]=variants[tag]
    return saved

if FINE:
    sweep=prepare_studio()
    restore=camera_materials()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'W11.blend'),compress=True)
    for obj,m in restore.items():obj.data.materials[0]=m
    bpy.data.objects.remove(sweep,do_unlink=True)
    # GLB carries a neutral model. The engine drives toe and sleeve deformation.
    for s in sides:
        obj=groups['KingF'+side(s)]
        obj.driver_remove('rotation_euler',2)
        obj.rotation_euler.z=0
        for sleeve in groups['Sleeve'+side(s)].children:sleeve.shape_key_clear()
        for hand in groups["Hand"+side(s)].children:hand.shape_key_clear()
    bpy.context.view_layer.update()
if not os.getenv('W11_SKIP_GLTF'):
    # glTF tangent generation requires triangle or quad faces. Preserve the
    # clean source polygons in the .blend before applying export-only modifiers.
    for obj in scene.objects:
        if obj.type=='MESH' and obj.data.uv_layers and any(poly.loop_total>4 for poly in obj.data.polygons):
            obj.modifiers.new('Triangulate for tangent export','TRIANGULATE')
    bpy.ops.export_scene.gltf(filepath=str(out/('W11.glb' if FINE else f'W11-{LOD}.glb')),
         export_format='GLB',export_apply=True,export_yup=True,export_animations=False,
         export_tangents=True,export_cameras=False,export_lights=False,export_extras=True,
         export_image_format='AUTO')
print('Completed LOD',LOD,'after %.1fs'%(time.monotonic()-START),flush=True)
