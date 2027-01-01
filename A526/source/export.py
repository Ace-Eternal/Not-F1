"""2026-12-26 · Codex。打包原生工程，隔离摄影棚，导出米制中立姿态 GLB。"""
OUT=ROOT/os.getenv('DEST','.')
OUT.mkdir(exist_ok=True,parents=True)
(OUT/'game').mkdir(exist_ok=True)
MODEL['cameras']={}
for key,o in CAMERAS.items():
    xyz=list(o.location)
    MODEL['cameras'][key]=dict(position=[xyz[0],xyz[2],-xyz[1]],aim=list(o['Aim']),lens=o.data.lens,aspect=o['Aspect ratio'],
             ortho=o.data.ortho_scale if o.data.type=='ORTHO' else 0,
             up=list((lambda v:(v.x,v.z,-v.y))(o.rotation_euler.to_matrix()@V((0,1,0)))))
MODEL['controls']=['Steer','Roll','Aero','Brake','Upshift','Downshift','Clutch','Service','Display']
MODEL['credits']=[groups['A526']['Source'],groups['A526']['Adaptation']]
(OUT/'game/model.json').write_text(json.dumps(MODEL,indent=2,ensure_ascii=False),encoding='utf8')
def save():
    bpy.ops.object.select_all(action='DESELECT')
    groups['A526'].select_set(True)
    bpy.context.view_layer.objects.active=groups['A526']
    bpy.context.preferences.filepaths.save_version=0
    scene.render.filepath='//previews/'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                view=area.spaces.active
                view.overlay.show_overlays=False
                view.shading.type='MATERIAL'
                view.shading.use_scene_world=False
                view.shading.use_scene_lights=False
                view.shading.studio_light='studio.exr'
                view.shading.studiolight_intensity=.81
                view.shading.studiolight_rotate_z=-.49
                view.shading.studiolight_background_alpha=0.
                view.shading.background_type='VIEWPORT'
                view.shading.background_color=(.008,.014,.025)
                view.lens=52.
                reg=view.region_3d
                reg.view_location=convert((0,.516,-.23))
                reg.view_distance=6.64
                reg.view_rotation=CAMERAS['Hero'].rotation_euler.to_quaternion()
                reg.view_perspective='PERSP'
                view.clip_start=.008
                view.clip_end=180.
            elif area.type=='PROPERTIES':
                area.spaces.active.context='OBJECT'
    for m in list(bpy.data.materials):
        if not m.users:bpy.data.materials.remove(m)
    for i in list(bpy.data.images):
        if i.source=='FILE' and not i.users:bpy.data.images.remove(i)
    note=bpy.data.texts.new('READ ME  •  Pierre Gasly 10')
    note.write('BWT ALPINE F1 TEAM  /  A526    •    GASLY 10\n2026-12-26 · Codex\n\n'+root['Source']+'\n'+root['Adaptation']+
               '\n\n在大纲视图选择 A526，调整自定义属性 Steer、Roll、Aero、制动、换挡、离合、拆轮和显示亮度。\n'+
               '米制。车头为 Blender +Y，导出 GLB 后为 −Z。相机的 Aspect ratio 是目标画幅比例。\n'+
               '通过右上角场景选择器打开 01 到 07 的发布照机位。车身与主场景共享，布景和灯光独立。\n'+
               '以 TWJB 的 2026-01-23 定妆原图为基准，右侧采用左后 10 号。赛季初照片仅补机械与座舱。隐藏结构和行程为视觉拟合。\n'+
               'https://www.formula1.com/en/latest/article/gallery-see-all-the-angles-of-alpines-2026-f1-car.29Ovl5O6FJcTNQgwE4Fuwx\n')
    for k in ['build.py','assembly.py','nose.py','cell.py','pods.py','engine.py','aero.py',
              'rearwing.py','floor.py','suspension.py','wheels.py','brakes.py','controls.py',
              'trim.py','finish.py','rig.py','studio.py','presentation.py','render.py','silk.py',
              'hangar.py','export.py','cameras.json','tyre_profile.py']:
        if (SRC/k).exists():
            text=bpy.data.texts.new('Source  •  '+k)
            text.write((SRC/k).read_text(encoding='utf8'))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'A526.blend'),compress=True)
def exchange():
    bpy.ops.object.select_all(action='DESELECT')
    mods=[]
    exportables=[root]+list(root.children_recursive)
    for o in exportables:
        o.select_set(True)
        if o.type=='MESH' and o.data.uv_layers and (o.modifiers or any(len(p.vertices)>4 for p in o.data.polygons)):
            m=o.modifiers.new('GLB only • triangulate cap','TRIANGULATE')
            m.min_vertices=5
            if hasattr(m,'keep_custom_normals'):m.keep_custom_normals=True
            mods.append((o,m))
    print(len(exportables),'vehicle nodes',flush=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/'A526.glb'),export_format='GLB',export_apply=True,export_tangents=True,
        use_selection=True,export_animations=False,export_image_format='AUTO',export_cameras=False,
        export_lights=False,export_extras=True,export_yup=True,export_materials='EXPORT')
    for o,m in mods:o.modifiers.remove(m)
if os.getenv('SAVE','1')=='1':save()
if os.getenv('GLB','1')=='1':exchange()
