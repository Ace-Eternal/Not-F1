"""Independent photographic exposures, in the original Cycles colour pipeline."""

import hashlib
import json
import struct
import time
from pathlib import Path

import bpy
from blender_road import log
from mathutils import Vector


def lights(scene, requested):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    if requested == "CPU":
        return "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ["METAL", "OPTIX", "CUDA", "HIP"] if requested == "AUTO" else [requested]:
        try:
            prefs.compute_device_type = backend
            devices = prefs.get_devices_for_type(backend)
        except (RuntimeError, TypeError):
            continue
        if not any(x.type == backend for x in devices):
            continue
        for x in devices:
            x.use = x.type == backend
        scene.cycles.device = "GPU"
        return backend
    if requested != "AUTO":
        raise RuntimeError("Unavailable Cycles device: " + requested)
    return "CPU"


def selected(text, cameras):
    if text.lower() == "all":
        return sorted(cameras)
    result = []
    for word in text.split(","):
        word = word.strip()
        if not word:
            continue
        if "-" in word:
            low, high = map(int, word.split("-"))
            result.extend(range(low, high + 1, 10))
        else:
            result.append(int(word))
    invalid = set(result) - set(cameras)
    if invalid:
        raise ValueError(f"No camera at frame {sorted(invalid)}")
    return list(dict.fromkeys(result))


def photograph(out, f):
    return out / f"Frame-{f:03d}.png"


def complete(file, width, height, depth):
    """A preview or interrupted render must not count as a finished photograph."""
    if not file.is_file() or file.stat().st_size < 45:
        return False
    with file.open("rb") as stream:
        header = stream.read(25)
        stream.seek(-12, 2)
        trailer = stream.read(12)
    return (
        header[:8] == b"\x89PNG\r\n\x1a\n"
        and header[12:16] == b"IHDR"
        and struct.unpack(">IIB", header[16:]) == (width, height, depth)
        and trailer[4:8] == b"IEND"
    )


def pack_plate(photo, label, screen=None):
    # Embed the final pixels in the .blend; no dependency on image folders.
    if not photo.is_file():
        raise FileNotFoundError(photo)
    im = bpy.data.images.load(str(photo), check_existing=False)
    im.use_fake_user = True
    im.name = label
    im.use_view_as_render = False
    im.pack()
    if not im.packed_file or min(im.size) <= 0:
        raise RuntimeError(f"Could not pack {photo}")
    if screen:
        area = max(screen.areas, key=lambda a: a.width * a.height)
        area.type = "IMAGE_EDITOR"
        sp = area.spaces.active
        sp.ui_mode = "VIEW"
        sp.image = im
        sp.show_region_toolbar = False
        sp.show_region_ui = False
        sp.overlay.show_overlays = False
        sp.use_image_pin = True
        if screen == bpy.context.window.screen:
            region = next(reg for reg in area.regions if reg.type == "WINDOW")
            with bpy.context.temp_override(window=bpy.context.window, area=area, region=region):
                bpy.ops.image.view_all(fit_view=True)
    return im


def shoot_scenes(scene, eyes, pick, road):
    """使用 Blender 共享集合，让驾驶机位和路面相机可以直接从时间线选择。"""
    drive = scene.copy()
    # 后台创建的副场景没有窗口用户，保存时必须显式保留。
    drive.use_fake_user = True
    drive.name = "驾驶视线   /   16×9"
    # 只从驾驶副场景移除整车集合。主工程的可见性动画和追焦继续生效。
    car = next(c for c in drive.collection.children if "SF26" in c.all_objects)
    drive.collection.children.unlink(car)
    drive.timeline_markers.clear()
    drive.frame_start, drive.frame_end, drive.frame_step = 1, len(eyes), 1
    drive.use_preview_range = False
    drive.render.use_motion_blur = False
    drive.render.resolution_y = round(drive.render.resolution_x * 9 / 16)
    drive.render.filepath = "//previews/Driver-"
    drive["查看说明"] = "第 1 帧起沿里程排序，每一帧是一处独立驾驶视角。按方向键逐帧选景，按 F12 渲染。"
    for frame, s in enumerate(sorted(eyes), 1):
        marker = drive.timeline_markers.new(eyes[s].name, frame=frame)
        marker.camera = eyes[s]
        if s == pick:
            drive.frame_current = frame
            drive.camera = eyes[s]
    scene["Driver timeline"] = drive.name
    if road:
        study = scene.copy()
        study.use_fake_user = True
        study.name = "路面摄影   /   3×2"
        study.render.filepath = "//previews/Road-"
        for marker in study.timeline_markers:
            if marker.frame in road:
                marker.camera = road[marker.frame]
                marker.name = marker.camera.name
        study.camera = road.get(scene.frame_current, scene.camera)
        frames = "、".join(f"{int(f):03d}" for f in sorted(road))
        study["查看说明"] = f"时间线中 {frames} 已绑定到路面或地标摄影副机位。车辆姿态与主场景一致。"
        scene["Pavement timeline"] = study.name
    log("Driver timeline", drive.name, len(eyes), "shots, default", pick)


def album(scene, args):
    if args.lead == args.detail:
        raise ValueError("Use two different exposures for the opening and detail workspaces")
    cameras = {m.frame: m.camera for m in scene.timeline_markers if m.camera}
    lead = bpy.context.window.screen
    detail = bpy.data.workspaces["路面细节"].screens[0]
    shots = selected(f"{args.lead},{args.detail}", cameras)
    shots.extend(f for f in selected(args.extra, cameras) if f not in shots)
    # 路面特写与原机位共享车辆姿态，图集单独记录镜头，避免改变原来的时间线绑定。
    detail_views = {}
    if args.road_cameras:
        detail_views = {o["Pavement exposure"]: o for o in scene.objects if "Pavement exposure" in o}
        if not detail_views:
            raise ValueError("当前工程没有路面副机位")
    index = {}
    for f in shots:
        screen = lead if f == args.lead else detail if f == args.detail else None
        c = detail_views.get(f, cameras[f])
        label = f"Nordschleife  /  {f:03d}  ·  {c.get('Lap sector', c.name)}"
        im = pack_plate(photograph(args.plates, f), label, screen)
        index[str(f)] = im.name
        log("Embedded", f, im.name, tuple(im.size))
    scene["Ring photographs"] = json.dumps(index, ensure_ascii=False)
    scene["Album cameras"] = json.dumps(
        {str(f): detail_views.get(f, cameras[f]).name for f in shots}, ensure_ascii=False
    )
    if args.drivers:
        eyes = {o["Driver station m"]: o for o in scene.objects if "Driver station m" in o}
        driver_index = {}
        shots = sorted(args.plates.glob("Driver-?????.png"))
        if not shots:
            raise FileNotFoundError(f"{args.plates} 中未找到驾驶照片")
        before = set(bpy.data.workspaces)
        bpy.ops.workspace.duplicate()
        (drive_space,) = set(bpy.data.workspaces) - before
        drive_space.name = "驾驶图集"
        focus = min(shots, key=lambda p: abs(int(p.stem[7:]) - 4029))
        for photo in shots:
            s = int(photo.stem[7:])
            if s not in eyes:
                raise ValueError(f"驾驶照片缺少对应机位 {s} m")
            label = f"Driver  /  {s:05d} m  ·  {eyes[s]['Lap sector']}"
            im = pack_plate(photo, label, drive_space.screens[0] if photo == focus else None)
            driver_index[str(s)] = im.name
            log("Embedded driver", s, im.name, tuple(im.size))
        scene["Driver photographs"] = json.dumps(driver_index, ensure_ascii=False)
        scene["Driver opening station"] = int(focus.stem[7:])
    scene["Opening exposure"] = args.lead
    scene["Detail exposure"] = args.detail
    scene["查看说明"] = (
        "赛道摄影和路面细节使用内嵌 Cycles 成图。全圈俯视展示完整北环，三维场景可切换机位并编辑赛道。"
    )
    scene.frame_set(args.lead)
    scene.camera = cameras[args.lead]
    if args.drivers:
        shoot_scenes(scene, eyes, scene["Driver opening station"], detail_views)


def preview_cull(scene, frames):
    # Temporary only. Do not evaluate unrelated geometry outside the neighbourhood
    # of every test exposure; no edit to the open or saved scene is persisted.
    if 300 in frames:
        return
    for ob in scene.objects:
        if "Survey begin" not in ob:
            continue
        c = ob.matrix_world @ Vector(
            tuple(0.5 * (lo + hi) for lo, hi in zip(ob.bound_box[0], ob.bound_box[6]))
        )
        radius = max((ob.matrix_world @ Vector(k) - c).length for k in ob.bound_box)
        if all((cam.location - c).length > radius + 1550.0 for cam in frames.values()):
            ob.hide_render = True
    for c in list(scene.collection.children):
        if (
            "Karussell" in c.name
            and c.name[:2] in ("01", "03", "04", "05")
            and all((cam.location - Vector((1783.2, 1925.4, 75))).length > 1450.0 for cam in frames.values())
        ):
            c.hide_render = True


def render(scene, args):
    cameras = {m.frame: m.camera for m in scene.timeline_markers if m.camera}
    drive = args.drivers is not None
    if drive:
        from blender_road import Ribbon
        from blender_views import driver_views

        frames = list(dict.fromkeys(int(t.strip()) for t in args.drivers.split(",") if t.strip()))
        # 借用工程本身没有车辆的静态帧，避免车辆动画和附加相机互相干扰。
        still = next(m for m in scene.timeline_markers if m.camera and "Car station m" not in m.camera)
        cameras = driver_views(scene, Ribbon(args.ribbon), frames)
        scene.render.use_motion_blur = False
    else:
        frames = selected(args.frames, cameras)
    if not frames:
        raise ValueError("No exposures selected")
    args.out.mkdir(parents=True, exist_ok=True)
    device = lights(scene, args.device)
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = args.width
    scene.render.resolution_y = args.height or round(args.width * 2 / 3)
    scene.cycles.samples = args.samples
    scene.cycles.adaptive_min_samples = min(max(1, args.samples // 4), 12)
    scene.cycles.use_denoising = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.image_settings.color_depth = "8" if args.preview else "16"
    scene.render.use_persistent_data = args.persistent
    if args.preview:
        scene.render.use_motion_blur = False
        scene.cycles.max_bounces = 3
        # 旧工程和改造后的同机位对比使用相同的透射深度预算。
        scene.cycles.transparent_max_bounces = 96
        scene.cycles.min_transparent_bounces = 12
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 2
        scene.cycles.adaptive_threshold = 0.035
        preview_cull(scene, {f: cameras[f] for f in frames})
    log("Exposure setup", device, args.width, scene.render.resolution_y, args.samples, "samples")
    name = f"Drive-{frames[0]:05d}.json" if drive else f"Render-{frames[0]:03d}.json"
    report = args.out / name
    previous = {}
    if args.skip_existing and report.is_file():
        previous = {r["path"]: r for r in json.loads(report.read_text(encoding="utf-8"))}
    source = Path(bpy.data.filepath)
    records = []
    for f in frames:
        cam = cameras[f]
        file = args.out / f"Driver-{f:05d}.png" if drive else photograph(args.out, f)
        height = (
            round(args.width * 4 / 5)
            if cam.data.type == "ORTHO"
            else args.height or round(args.width * 2 / 3)
        )
        depth = int(scene.render.image_settings.color_depth)
        # 同尺寸的试片、旧装配和中断时的文件均不能当作本次成图。
        setup = {
            ("station_m" if drive else "frame"): f,
            "camera": cam.name,
            "width": args.width,
            "height": height,
            "device": device,
            "samples": args.samples,
            "bits_per_channel": depth,
            "motion_blur": scene.render.use_motion_blur,
            "path": file.name,
            "project": source.name,
            "saved_ns": source.stat().st_mtime_ns,
        }
        old = previous.get(file.name)
        if (
            old and all(old.get(k) == v for k, v in setup.items())
            and complete(file, args.width, height, depth)
            and hashlib.sha256(file.read_bytes()).hexdigest() == old.get("sha256")
        ):
            records.append(old)
            log("Retained", file)
            continue
        if drive:
            still.camera = cam
        scene.frame_set(still.frame if drive else f)
        scene.camera = cam
        bpy.context.view_layer.update()
        scene.render.resolution_y = height
        scene.render.use_compositing = cam.data.type != "ORTHO"
        if cam.data.type == "ORTHO":
            cam.data.ortho_scale = 6450.0
        scene.render.filepath = str(file)
        log("Rendering", f, cam.name)
        start = time.monotonic()
        bpy.ops.render.render(write_still=True)
        if not complete(file, args.width, height, depth):
            raise RuntimeError(f"Failed to write a complete {depth}-bit PNG to {file}")
        records.append(
            {
                **setup,
                "seconds": round(time.monotonic() - start, 2),
                "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
                "lens_mm": round(cam.data.lens, 4),
                "focus_m": round(cam.data.dof.focus_distance, 4),
                "f_stop": round(cam.data.dof.aperture_fstop, 3),
                "world_matrix": [[round(v, 8) for v in row] for row in cam.matrix_world],
                "shift_xy": [round(cam.data.shift_x, 6), round(cam.data.shift_y, 6)],
            }
        )
        tmp = report.with_suffix(".json.part")
        tmp.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        tmp.replace(report)
        log("Finished", f, records[-1]["seconds"], "s")
