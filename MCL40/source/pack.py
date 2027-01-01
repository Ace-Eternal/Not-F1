"""2026-12-26 · Codex。沿用 W17 的初始视口，打包全部外部图。"""
b.data.texts.new('00 • MCL40 使用说明').write("""2026-12-27 · Codex
选择 MCL40 根对象，在对象属性的自定义属性内调整转向、翼片、轮组与灯光。
摄像机与灯光放在 90–92 号集合中。默认 F12 渲染 Hero。
这里的 0 是赛道姿态。PitLift 设为 1 时，簧上组件回到原件展示高度。
Steer 为角度，Roll 为车轮转角。Aero 从 0 至 1 联动前后翼与执行器。
独立方向盘、拆轮、动力单元及特殊取景由 source/render.py 配置。
前轮 Shield 导流罩与后轮 RearBrake 透气窗固定于 Camber。散热针随卡钳保持静止。
左前盘孔的高细分版本另见 MCL40-Brake.blend，检视时可单独切换卡钳和罩板。
仪表数值、看不见的机械结构与联动行程均含展示性推定。
成片在 film.html，摄影灯光与分镜在 source/cinema.py，独立于本场景。
详见 HANDOFF.md 与 source/BUILD.md。作者及许可见 Credits。
""")
for sc in b.data.screens:
    for ar in sc.areas:
        if ar.type=='VIEW_3D':
            spc=ar.spaces.active;spc.overlay.show_overlays=False
            spc.shading.type='SOLID';spc.shading.color_type='TEXTURE';spc.shading.show_cavity=True
            spc.region_3d.view_location=conv((0,.53,-.272));spc.region_3d.view_distance=6.37;spc.region_3d.view_rotation=s.camera.rotation_euler.to_quaternion()
for m in list(b.data.materials):
    if m.users==0:b.data.materials.remove(m);continue
    if not m.node_tree:continue
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB':m.node_tree.nodes.active=n
for im in list(b.data.images):
    if im.source=='FILE' and not im.users:b.data.images.remove(im)
for obj in s.objects:obj.select_set(False)
root.select_set(True);b.context.view_layer.objects.active=root
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(ROOT/os.getenv('BLEND_PATH','MCL40.blend')),compress=True)
