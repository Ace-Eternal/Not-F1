"""Independent photographic exposures, in the original Cycles colour pipeline."""

import json
import struct
import time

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


def album(scene, args):
    if args.lead == args.detail:
        raise ValueError("Use two different exposures for the opening and detail workspaces")
    cameras = {m.frame: m.camera for m in scene.timeline_markers if m.camera}
    lead = bpy.context.window.screen
    detail = bpy.data.workspaces["路面细节"].screens[0]
    shots = selected(f"{args.lead},{args.detail}", cameras)
    shots.extend(f for f in selected(args.extra, cameras) if f not in shots)
    index = {}
    for f in shots:
        screen = lead if f == args.lead else detail if f == args.detail else None
        c = cameras[f]
        label = f"Nordschleife  /  {f:03d}  ·  {c.get('Lap sector', c.name)}"
        im = pack_plate(photograph(args.plates, f), label, screen)
        index[str(f)] = im.name
        log("Embedded", f, im.name, tuple(im.size))
    scene["Ring photographs"] = json.dumps(index, ensure_ascii=False)
    scene["Opening exposure"] = args.lead
    scene["Detail exposure"] = args.detail
    scene["查看说明"] = (
        "赛道摄影和路面细节使用内嵌 Cycles 成图。全圈俯视展示完整北环，三维场景可切换机位并编辑赛道。"
    )
    scene.frame_set(args.lead)
    scene.camera = cameras[args.lead]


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
        scene.cycles.transparent_max_bounces = 10
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 2
        scene.cycles.adaptive_threshold = 0.035
        preview_cull(scene, {f: cameras[f] for f in frames})
    log("Exposure setup", device, args.width, scene.render.resolution_y, args.samples, "samples")
    records = []
    for f in frames:
        cam = cameras[f]
        file = photograph(args.out, f)
        height = (
            round(args.width * 4 / 5)
            if cam.data.type == "ORTHO"
            else args.height or round(args.width * 2 / 3)
        )
        depth = int(scene.render.image_settings.color_depth)
        if args.skip_existing and complete(file, args.width, height, depth):
            log("Retained", file)
            continue
        scene.frame_set(f)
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
                "frame": f,
                "camera": cam.name,
                "width": args.width,
                "height": scene.render.resolution_y,
                "device": device,
                "samples": args.samples,
                "bits_per_channel": depth,
                "motion_blur": scene.render.use_motion_blur,
                "seconds": round(time.monotonic() - start, 2),
                "path": file.name,
            }
        )
        (args.out / f"Render-{frames[0]:03d}.json").write_text(
            json.dumps(records, ensure_ascii=False, indent=2) + "\n"
        )
        log("Finished", f, records[-1]["seconds"], "s")
