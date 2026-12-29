"""Render the packed, reopened scene at each marked exposure, with no scripts needed at load."""

import sys, os, time, json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import bpy, scene as s, base, work, devices, log

devices()
folder = base / "previews/Photo"
folder.mkdir(parents=True, exist_ok=True)
marker = {m.frame: m.camera for m in s.timeline_markers if m.camera is not None}
assert list(sorted(marker)) == list(range(10, 91, 10))
assert not bpy.data.libraries
assert not [i.name for i in bpy.data.images if i.source == "FILE" and i.users and not i.packed_file]
assert s.render.resolution_percentage == 100
assert (s.render.resolution_x, s.render.resolution_y) == (3840, 2560)
assert s.render.engine == "CYCLES"
s.render.use_persistent_data = True
s.render.image_settings.file_format = "PNG"
s.render.image_settings.color_depth = "16"
place = work / "photographic"
for f in map(int, os.getenv("EXPOSURES", "10,20,80,50,30,40,60,70,90").split(",")):
    path = folder / f"Karussell-{f // 10:02d}.png"
    if path.exists() and os.getenv("RESUME"):
        continue
    s.frame_set(f)
    assert s.camera == marker[f]
    present = s.camera.get("Car station m") is not None
    model = [
        o for o in bpy.data.collections["SF-26  /  44  •  Car and driver"].all_objects if o.type == "MESH"
    ]
    assert all((not o.hide_render) == present for o in model)
    settings = s.camera.data
    t0 = time.time()
    log("Print", s.camera.name, present, s.cycles.samples)
    s.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    meta = dict(
        frame=f,
        name=s.camera.name,
        station=s.camera.get("Car station m"),
        lens=round(settings.lens, 2),
        fstop=round(settings.dof.aperture_fstop, 2),
        focus=round(settings.dof.focus_distance, 2),
        shutter=round(s.render.fps / s.render.motion_blur_shutter),
        samples=s.cycles.samples,
        width=s.render.resolution_x,
        height=s.render.resolution_y,
        seconds=round(time.time() - t0, 2),
    )
    (place / f"print-{f}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    log("Complete", f, meta["seconds"])
