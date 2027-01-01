"""北环 Blender 工程组装、摄影、内嵌和复核

在 Nordschleife/Ring 目录运行。所有脚本参数中的相对路径均以此目录为基准。
准备同一批次的 work/ribbon.npz、work/rails.npz、work/landscape 下的 terrain.npz
和 vegetation.npz，以及 work/surface 下的 marks.png、patina.png、traffic.png。
使用打包后的 Karussell-Photo.blend 作为原始工程，保留测绘弯道和 SF-26 车辆模型。

macOS 终端命令

    B=/Applications/Blender.app/Contents/MacOS/Blender
    ring_studio() {
        local input="$1"
        shift
        "$B" -b "$input" --disable-autoexec --python-exit-code 1 -P source/blender_ring.py -- "$@"
    }
    template=../Karussell/Karussell-Photo.blend
    studio=work/studio/Ring.blend
    photos=previews/Photo
    output=Nordschleife.blend
    ring_studio "$template" build --file "$studio"
    ring_studio "$studio" render --frames 100,110,150,160,170,180,190,240,260,270,280,290 --width 2400 --samples 64 --out "$photos"
    ring_studio "$studio" album --plates "$photos" --lead 100 --detail 260 --extra 170,240,270 --file "$output"
    ring_studio "$output" verify --photos --plates "$photos" --report checks/studio.json

build 默认打开机位 100，可用 --start 指定其他标记。自定义道路须给 build 与 verify 传入
相同的 --ribbon，并在组装时以环境变量 RING_RAILS 指定对应的护栏数据。
render 的 --frames 接受单帧、逗号分隔的列表、100-290 这样的整十帧区间和 all。
10–90 为保留的回旋弯机位，100–290 沿驾驶方向排列，300 为正射总览，310、320 为航拍。
默认画幅 3:2，正射总览固定 5:4。--device AUTO 优先使用可用的图形设备，也可指定 CPU 或 METAL。
正式成图使用 16 位 PNG。--preview 关闭快门模糊、降低反弹次数，用于巡看、对照和构图检查。
--persistent 可在多张照片间保留渲染数据，会增加内存占用。--skip-existing 核对源工程时间、
拍摄参数和 PNG 的 SHA-256。中断后请使用相同的分组和输出目录。

干燥路面版（Codex，2026-12-29）：先用外部 Python 在 Ring 下运行 source/wear.py --ink
和 source/wear.py --rubber。用原版 work/studio/edge.blend 执行 finish，输出 Eifel.blend。
render --road-cameras 启用 020、160、240 和 250 号副机位。
scenery 增加 100、110、140、150、180、190、210、270、280、290 号路面与地标镜头。
album 打包相同的副机位画面时也传 --road-cameras，时间线仍保留主机位。
render --drivers 0,4000,8000,18100 使用指定全圈里程的驾驶视点，可传 --height 指定画幅。
驾驶视点默认取 0.846 米眼高和 21.5 mm 中央视野，按实测横坡和前方道路对准，不显示座舱。
scenery 以已完成 finish 的工程为输入，增加林缘、驾驶视线可见的建筑和常用驾驶机位。
album --drivers 会把同一目录内与机位匹配的 Driver-xxxxx.png 也嵌入工程。

album 将 --lead 和 --detail 对应的 Frame-XXX.png 内嵌至两个独立工作区。
--extra 可选，其余成图可从图像编辑器选取。--file 须与输入工程不同。
verify 在独立进程中复核道路位置、材质编号、纹理坐标、地表接缝、相机和轮胎接触。
--photos 验证内嵌成图和工作区，--plates 另将每张内嵌成图与原始 PNG 逐一比对。
"""

import argparse
import importlib
import os
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

SRC = Path(__file__).resolve().parent
sys.path.insert(0, str(SRC))
from blender_road import BASE, KAR, SHIFT, STUDIO, WORK, Ribbon, log, make_road
from blender_views import install, rig_from_scene


def path(value):
    return (BASE / value).resolve()


def arguments():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode", required=True)
    b = sub.add_parser("build")
    b.add_argument("--file", type=path, default=STUDIO / "Ring.blend")
    b.add_argument("--ribbon", type=path, default=path(os.getenv("RING_ROAD", "work/ribbon.npz")))
    b.add_argument("--art", type=path, default=WORK / "surface")
    b.add_argument(
        "--draft",
        action="store_true",
        help="Allow draft data, unsurveyed texture placeholders and absent furniture",
    )
    b.add_argument("--omit", choices=["grove", "furniture"], action="append", default=[])
    b.add_argument("--start", type=int, default=100)
    f = sub.add_parser("finish")
    f.add_argument("--file", type=path, default=STUDIO / "Eifel.blend")
    f.add_argument("--ribbon", type=path, default=WORK / "edge.npz")
    c = sub.add_parser("scenery")
    c.add_argument("--file", type=path, default=STUDIO / "Eifel-Track.blend")
    c.add_argument("--ribbon", type=path, default=WORK / "edge.npz")
    v = sub.add_parser("verify")
    v.add_argument("--ribbon", type=path, default=path(os.getenv("RING_ROAD", "work/ribbon.npz")))
    v.add_argument("--report", type=path, default=STUDIO / "verification.json")
    v.add_argument("--photos", action="store_true")
    v.add_argument("--plates", type=path, help="Compare all embedded photographs with the original PNGs")
    d = sub.add_parser("render")
    d.add_argument("--frames", default="100,120,150,160,180,200,210,240,260,270,280,290")
    d.add_argument("--out", type=path, default=STUDIO / "photos")
    d.add_argument("--width", type=int, default=2400)
    d.add_argument("--height", type=int, default=0)
    d.add_argument("--samples", type=int, default=64)
    d.add_argument("--device", choices=["AUTO", "CPU", "METAL", "CUDA", "OPTIX", "HIP"], default="AUTO")
    d.add_argument("--preview", action="store_true")
    d.add_argument("--persistent", action="store_true")
    d.add_argument("--skip-existing", action="store_true")
    views = d.add_mutually_exclusive_group()
    views.add_argument("--road-cameras", action="store_true", help="切换到路面摄影副机位")
    views.add_argument("--drivers", help="驾驶视线的整数米里程，逗号分隔，取代帧号")
    d.add_argument("--ribbon", type=path, default=WORK / "edge.npz")
    a = sub.add_parser("album")
    a.add_argument("--file", type=path, default=STUDIO / "Nordschleife.blend")
    a.add_argument("--plates", type=path, default=STUDIO / "photos")
    a.add_argument("--lead", type=int, default=100)
    a.add_argument("--detail", type=int, default=260)
    a.add_argument("--extra", default="")
    a.add_argument("--road-cameras", action="store_true", help="标注由路面副机位生成的图集")
    a.add_argument("--drivers", action="store_true", help="同时打包同目录的车手视线成图")
    return p.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])


def markers(s):
    return {m.frame: m.camera for m in sorted(s.timeline_markers, key=lambda m: m.frame) if m.camera}


def write_guide(scene):
    note = bpy.data.texts.get("000   /   北环摄影与场景") or bpy.data.texts.new("000   /   北环摄影与场景")
    note.clear()
    note.write("Nürburgring Nordschleife • T13\n\n")
    note.write(
        "选择「全圈俯视」工作区浏览北环，正北朝上。选择「三维场景」工作区，按小键盘 0 切换相机和自由视角。\n"
    )
    note.write(
        "选择时间线的整十帧标记并按 F12，可渲染对应机位。每个机位是独立曝光，相邻帧记录快门开合时的姿态。\n"
    )
    note.write(
        "赛道纵向按标定里程分区，相邻网格共享截面坐标。横向以驾驶员右侧为正。单位为米，世界原点对应 ETRS89 / UTM 32N，东 355000、北 5580000、高程 480。\n"
    )
    note.write("计时里程为 20,832 米，参考线按标称全长换算，测绘几何使用原始公制坐标。\n")
    if "Reference length m" in scene:
        note.write(f"当前参考折线的三维积分长度约 {scene['Reference length m']:.2f} 米。\n")
    note.write(
        "道路位于 11 号集合，属性 Lap station m 记录全圈里程，Offset m 记录横向距离。大回旋弯另保留局部 Station m。\n"
    )
    note.write(
        "镜头 300 通过正射投影展示全圈，镜头 310 和 320 显示发车区及山谷。近景显示对应位置的乔木、灌木和草丛。\n"
    )
    note.write("材料和道路细节沿用 Karussell 摄影工程。橡胶、剥落、植被外观、标牌和车辆速度包含视觉估计。\n")
    if "Road finish" in scene:
        note.write("2026-12-30 · Codex · 北环实景摄影。内嵌图像按 Home 适配窗口。F12 重新渲染场景，原图作为参考保留。\n")
        note.write("干燥路面版 · 近景涂鸦按航片密度与可见大轮廓手绘，文字、附加胎痕与补缝为艺术复原。\n")
        note.write("15 号集合为路面摄影副机位，先切到同编号帧再选择相机。原有时间线机位保留。\n")
        note.write("Rubber marbles 集合控制附加橡胶粒，Mown kerb edges 集合控制路肩草。选择渲染预览或 F12 查看材质与光照。\n")
        if "Driver stations" in scene:
            if "Driver timeline" in scene:
                note.write("打开「驾驶图集」看内嵌成图。在「三维场景」中通过右上角场景菜单选择「驾驶视线」，用左右箭头逐帧选机位并按 F12。\n")
                note.write("场景「路面摄影」可用原时间线帧号直接重渲副机位。所有场景都共享材质、地形和建筑，修改会同步。\n")
            note.write("驾驶视线位于 20 号集合，按赛道里程索引。在原场景也可以先切换到无车的 020 帧，再选择 Drive 相机。\n")
            note.write("驾驶图片按 0.846 米眼高和 21.5 mm 镜头拍摄，16:9 画幅，不含车身。侧视机位记录转头角度。\n")
            note.write("19 号集合是修剪草带、野花及林下的蕨、落叶和越橘，按原有地表坡度散布。\n")
            note.write("18 号集合含路边地标特写。100、180、270、290 分别由路上原眼位取餐厅、村庄、城堡、游客闸口的长焦或中焦画面。\n")
            note.write("140、210 靠近路面拍摄漆膜、石料和橡胶。副机位独立取景，相同帧号的主机位有时位于另一段赛道。\n")
            note.write("21 号集合包含林缘补植，22 至 24 号集合为驾驶视角能看到的建筑和设施。\n")
            note.write("25 号集合按围网可用间距布置 31 处弯名牌和 20 块公里牌。\n")
            note.write("26、26B 和 26C 对应 Brünnchen 观众区、游客入口草带、T13 接口草坡与侧网。\n")
            note.write("27 号集合为四处缓冲区的近景碎石。细砾与耙痕另在 Ring verge 材质内随里程分布。\n")
            note.write("21 号集合中的 Eifel skyline 补足远处山脊和林冠。相机低空背景已避让测绘地形，日照和反射不受影响。\n")
            note.write("https://www.falkentyre.com/de/presse/article/falken-ab-2025-offizieller-sponsor-der-streckenabschnittsschilder-an-der-nordschleife\n")
            note.write("草丛、树梢和低灌丛使用活动相机距离控制可见度，编辑视口会稀疏显示。用 Cycles 渲染观察密度。\n")
            note.write("林木与地被含 Tevy 的 CC0 植物。原始标高、树位、屋顶和占地取自工程测绘，枝叶、立面细部和栏杆为视觉复原。\n")
            note.write("https://tevy.dev/models/european-beech   https://tevy.dev/models/norway-spruce\n")
        if "Album cameras" in scene:
            import json

            note.write("\n内嵌摄影图与机位对照。进入三维场景，切到对应帧，在大纲中选中以下相机，")
            note.write("按 Ctrl + 小键盘 0 切换到选中相机。不要重设时间线标记。\n")
            for number, camera in json.loads(scene["Album cameras"]).items():
                note.write(f"{int(number):03d}  /  {camera}\n")
            if "Driver photographs" in scene:
                photos = json.loads(scene["Driver photographs"])
                eyes = {o["Driver station m"]: o for o in scene.objects if "Driver station m" in o}
                note.write("\n驾驶视线时间线按里程逐帧排列。标有 Driver 的照片可在图像编辑器中搜索。\n")
                note.write("转头角以行车方向为基准。无标注的机位沿道路看向弯心或前方。\n")
                for frame, s in enumerate(scene["Driver stations"], 1):
                    cam = eyes[s]
                    turn = cam["Look right degrees"]
                    glance = f"  {'向右' if turn > 0 else '向左'} {abs(turn):g}°" if turn else ""
                    view = photos.get(str(s), cam["Lap sector"])
                    note.write(f"{frame:03d} 帧  /  {s:05d} m  /  {view}{glance}\n")
            note.write("\n")
    note.write("\n帧号    拍摄区域    相机里程    车辆\n")
    for frame, c in markers(scene).items():
        place = f"{c['Camera station m'] / 1000:.3f} km" if "Camera station m" in c else "全场"
        car = "SF-26" if "Car station m" in c else ""
        note.write(f"{frame:03d}   {c.get('Lap sector', c.name)}   {place}   {car}\n")
    note.write("\n© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]\n")
    note.write("© OpenStreetMap contributors • ODbL 1.0 • https://www.openstreetmap.org/copyright\n")
    note.write("© Dave Love SketchFab / Tyler_Dave • Ferrari SF-26 • CC BY 4.0\n")
    note.write("https://sketchfab.com/3d-models/2026-ferrari-sf-26-e5ca6cecdc42449283f4bed27360f2a7\n")
    note.write("https://creativecommons.org/licenses/by/4.0/\n")
    note.write("赛车沿用本项目的车手、轮胎和驾驶姿态，增加按实测路面设置的车身姿态、转向与轮胎接触。\n")
    note.write("Poly Haven • CC0 • https://polyhaven.com/license\n")
    note.write(
        "Gravel Embedded Concrete 02 and Cracked Concrete 02 by Charlotte Baglioni. Concrete Floor 01 by Rob Tuytel.\n"
    )
    note.write(
        "Concrete Floor Worn 02 and Asphalt Pit Lane by Dimitrios Savva. Worn Asphalt by Amal Kumar.\n"
    )
    note.write("Metal Plate 02 by Rob Tuytel. Plant models and Kloppenheim 03 retained from Karussell.\n")
    note.write("\n" + __doc__ + "\n")
    if (BASE / "README.md").exists():
        note.write("\n" + (BASE / "README.md").read_text())
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == "TEXT_EDITOR":
                area.spaces.active.text = note


def viewport(scene):
    model = bpy.data.workspaces.get("三维场景")
    if model is None:
        raise RuntimeError("Open the packed Karussell-Photo.blend template before building")
    model.object_mode = "OBJECT"
    for screen in model.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            view = area.spaces.active
            view.clip_start = 0.025
            view.clip_end = 20000.0
            view.use_local_camera = False
            view.camera = scene.camera
            view.shading.type = "SOLID"
            view.shading.light = "STUDIO"
            view.shading.color_type = "MATERIAL"
            view.shading.show_cavity = False
            view.overlay.show_overlays = False
            view.region_3d.view_perspective = "CAMERA"
            view.region_3d.view_camera_zoom = 1
            view.region_3d.view_location = (0, 520, 0)
            view.region_3d.view_distance = 5220
    # Use an existing single-view layout in the output file. No active window
    # is opened or switched and the user's application preferences are untouched.
    overview = bpy.data.workspaces.get("全圈俯视") or bpy.data.workspaces["Sculpting"]
    overview.name = "全圈俯视"
    overview.object_mode = "OBJECT"
    plan = markers(scene)[300]
    for screen in overview.screens:
        for area in screen.areas:
            if area.type != "VIEW_3D":
                continue
            view = area.spaces.active
            view.clip_start = 0.2
            view.clip_end = 24000.0
            view.lens = 50.0
            view.use_local_camera = False
            view.shading.type = "SOLID"
            view.shading.light = "STUDIO"
            view.shading.color_type = "MATERIAL"
            view.shading.show_cavity = False
            view.overlay.show_overlays = False
            region = view.region_3d
            region.view_perspective = "ORTHO"
            region.view_rotation = (1.0, 0.0, 0.0, 0.0)
            region.view_location = (plan.location.x, plan.location.y, 0.0)
            # Leave margin around the 6.1 × 4.8 km survey in a landscape editor.
            region.view_distance = 6340.0
    scene.render.filepath = "//previews/Frame-"
    scene.render.use_persistent_data = False


def save(scene, file):
    if (
        file.suffix != ".blend"
        or file.resolve().is_relative_to(KAR.resolve())
        or file == Path(bpy.data.filepath).resolve()
    ):
        raise ValueError("Provide a new .blend destination outside the original Karussell project")
    file.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.file.pack_all()
    missing = [im.name for im in bpy.data.images if im.source == "FILE" and im.users and not im.packed_file]
    if missing or bpy.data.libraries:
        raise RuntimeError(f"Non-portable assets: {missing} / linked libraries {len(bpy.data.libraries)}")
    write_guide(scene)
    viewport(scene)
    log("Saving", file, len(scene.objects), "objects")
    bpy.ops.wm.save_as_mainfile(filepath=str(file), compress=True)
    log("Saved", file, file.stat().st_size, "bytes")


def translate(scene):
    # Keep all local meshes small and preserve the node-group object references.
    # Only the placed objects are translated; source meshes 09 and 10 stay at 0.
    root = scene.collection
    template = next(o for o in scene.objects if o.name.startswith("Karussell  /  surveyed road"))
    for c in list(root.children):
        code = c.name[:2]
        if code == "02":
            for ob in list(c.objects):
                if ob.name.startswith("Surface  /  Eifel"):
                    bpy.data.objects.remove(ob, do_unlink=True)
            if not c.objects and not c.children:
                bpy.data.collections.remove(c)
            continue
        if code == "04":
            for old in list(c.children):
                if old.name.startswith("Eifel • distant slopes"):
                    for ob in list(old.objects):
                        bpy.data.objects.remove(ob, do_unlink=True)
                    bpy.data.collections.remove(old)
        if code not in ("01", "03", "04", "05", "06", "07"):
            continue
        for o in list(c.all_objects):
            if o.parent is None:
                o.location += Vector(SHIFT)
                if o.type == "CAMERA":
                    o.data.clip_end = 16000.0
        if code == "06":
            c.name = "06   /   Karussell  ·  detail cameras"
        elif code == "07":
            c.name = "07   /   Karussell  ·  trackside photographs"
        else:
            c.name = code + "   /   Karussell  ·  " + c.name.split("/")[-1].strip()
    return template


def build(scene, args):
    if scene.get("Pavement sections") or not any(
        o.name.startswith("Karussell  /  surveyed road") for o in scene.objects
    ):
        raise ValueError("Use the original Karussell-Photo.blend as input")
    if not args.draft and args.omit:
        raise ValueError("--omit is for geometry previews, use --draft")
    os.environ["RING_ROAD"] = str(args.ribbon)
    r = Ribbon(args.ribbon)
    scene.name = "Nordschleife   /   T13  ·  20.832 km"
    scene["Origin / ETRS89 UTM 32N"] = "355000 E • 5580000 N • 480.00 m"
    scene["Local offset of Karussell"] = SHIFT.tolist()
    scene["Source ribbon"] = args.ribbon.name
    scene["Draft"] = bool(args.draft)
    if r.metric is not None:
        scene["Reference length m"] = r.metric
    # Key all camera/vehicle exposures before linking the full field of plants.
    rig = rig_from_scene(scene)
    template = translate(scene)
    r.preserve_karussell(template)
    install(scene, r, rig)
    packets = make_road(scene, r, template, args.art, draft=args.draft)
    scene["Retained local vegetation"] = sum(bool(o.get("Population")) for o in scene.objects)
    bpy.context.view_layer.update()
    for modname in ("grove", "furniture"):
        if modname in args.omit:
            continue
        if args.draft and not (SRC / (modname + ".py")).is_file():
            log("Draft, missing", modname)
            continue
        module = importlib.import_module(modname)
        log("Assembling", modname)
        if modname == "grove":
            module.apply(scene)
            mat = bpy.data.materials["Eifel / Ring verge"]
            for ob in packets:
                ob.data.materials[6] = mat
        else:
            module.apply(scene, keep_karussell=True)
    scene["Photography"] = (
        "Independent trackside exposures on T13 and Nordschleife. Select one timeline marker and press F12."
    )
    scene["查看说明"] = "时间线包含 32 个独立机位。三维场景可切换相机并编辑道路、车辆、护栏和植被。"
    scene.frame_set(args.start)
    scene.camera = markers(scene)[args.start]
    bpy.context.view_layer.update()
    save(scene, args.file)


if __name__ == "__main__":
    if not bpy.app.background:
        raise RuntimeError("Run in background mode")
    start = time.monotonic()
    STUDIO.mkdir(parents=True, exist_ok=True)
    args = arguments()
    scene = bpy.context.scene
    if args.mode == "build":
        build(scene, args)
    elif args.mode == "finish":
        from blender_finish import apply

        apply(scene, args.ribbon)
        save(scene, args.file)
    elif args.mode == "scenery":
        from blender_finish import apply_scenery

        apply_scenery(scene, args.ribbon)
        save(scene, args.file)
    elif args.mode == "verify":
        from blender_checks import verify

        verify(scene, args)
    elif args.mode == "render":
        from blender_render import render

        if args.road_cameras:
            from blender_finish import select_details

            select_details(scene)

        render(scene, args)
    elif args.mode == "album":
        from blender_render import album

        album(scene, args)
        save(scene, args.file)
    log(args.mode, "seconds", round(time.monotonic() - start, 2))
