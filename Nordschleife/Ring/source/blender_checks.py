"""Read back the saved scene and compare geometry, UVs and tyre contacts.

Call through blender_ring.py verify in a fresh background process, preferably
with --disable-autoexec. The checks never write to the scene file.
"""

import hashlib
import json
from pathlib import Path

import bpy
import numpy as np
from blender_road import LAP, M, Ribbon, get, log
from blender_views import PHOTOS, WheelWindow, car


def world_vertices(ob):
    mesh = ob.data
    v = get(mesh.vertices, "co", (len(mesh.vertices), 3))
    matrix = np.asarray(ob.matrix_world)
    return v @ matrix[:3, :3].T + matrix[:3, 3]


def distance(a, b):
    error = float(np.linalg.norm(a - b, axis=-1).max())
    if not np.isfinite(error) or error > 0.0005:
        raise ValueError(f"World-space discrepancy {error * 1000:.5f} mm exceeds 0.5 mm")
    return error


def check_uv(mesh, s, d, style):
    n = len(s)
    ids = get(mesh.loops, "vertex_index", (len(mesh.loops),), "i")
    expected = np.arange(n * M).reshape(n, M)[:-1, :-1].ravel()[:, None] + [0, 1, M + 1, M]
    assert np.array_equal(ids, expected.ravel()), mesh.name
    # Read back the actual corner order to catch interpolation across atlas strips.
    u = s[ids // M]
    v = d.ravel()[ids]
    section = np.repeat(np.floor((s[:-1] + s[1:]) / 2000), 4 * (M - 1))
    tests = {
        "Scuffs": np.c_[(u - section * 1000 + 12) / 1024, (section + (v + 12) / 24) / 21],
        "Metres": np.c_[u, -v],
        "Exposure": np.c_[0.5 + 0.45 * np.sin(0.00482 * u), (v + 8) / 20],
    }
    for key, values in tests.items():
        raw = get(mesh.uv_layers[key].data, "uv", values.shape)
        assert np.array_equal(raw, values.astype("f")), (mesh.name, key, np.max(np.abs(raw - values)))
    tint = get(mesh.attributes["Face tint"].data, "vector", style[:, :, :3].shape)
    assert np.array_equal(tint, style[:, :, :3].astype("f") / 110), mesh.name


def roads(scene, r):
    packets = sorted([o for o in scene.objects if "Survey begin" in o], key=lambda o: o["Survey begin"])
    assert len(packets) == scene["Pavement sections"]
    end = 0
    rows = 0
    faces = 0
    first = last = None
    local = 0
    residual = seam = 0.0
    extra = scene.objects.get("Eifel / DGM1 surveyed ground")
    # Retain the saved world coordinates for independent tyre and edge checks.
    measured = np.empty_like(r.v, dtype=np.float64)
    for o in packets:
        mesh = o.data
        start = o["Survey begin"]
        assert start == end, o.name
        end = o["Survey end"]
        n = end - start + 1
        assert n >= 2 and len(mesh.vertices) == n * M and len(mesh.polygons) == (n - 1) * (M - 1), o.name
        if extra:
            assert mesh.materials[6].name == "Eifel / Ring verge"
        S = slice(start, end + 1)
        world = world_vertices(o).reshape(n, M, 3)
        residual = max(residual, distance(world, r.v[S]))
        if first is None:
            first = world[0].copy()
        else:
            seam = max(seam, distance(world[0], last))
        last = world[-1].copy()
        measured[S] = world
        style = r.style[start:end]
        m = get(mesh.polygons, "material_index", (n - 1, M - 1), "i")
        assert np.array_equal(m, style[:, :, 3]), o.name
        station = get(mesh.attributes["Lap station m"].data, "value", (n, M))
        assert np.array_equal(station, np.broadcast_to(r.s[S, None].astype("f"), station.shape)), o.name
        offsets = get(mesh.attributes["Offset m"].data, "value", (n, M))
        assert np.max(np.abs(offsets - r.d[S])) < 0.0001, o.name
        if "Local station origin" not in o:
            check_uv(mesh, r.s[S], r.d[S], style)
        else:
            local += 1
            ks = get(mesh.attributes["Station m"].data, "value", (n, M))
            if r.ks is not None:
                assert np.max(np.abs(ks - r.ks[S, None])) < 0.0001, o.name
            assert mesh.uv_layers.get("Scuffs") and mesh.uv_layers.get("Metres")
        rows += n
        faces += len(mesh.polygons)
    assert end == len(r.s) - 1 and faces == (len(r.s) - 1) * (M - 1) and local == 1
    seam = max(seam, distance(first, last))
    r.v = measured
    result = {
        "sections": len(packets),
        "nominal_m": LAP,
        "reference_m": scene.get("Reference length m"),
        "survey_rows": len(r.s),
        "road_vertices_including_boundaries": rows * M,
        "road_faces": faces,
        "max_vertex_error_mm": round(1000 * residual, 6),
        "max_joint_error_mm": round(1000 * seam, 6),
        "exact_material_ids": True,
        "atlases_verified": True,
        "original_karussell_instances": local,
    }
    if extra:
        edges = np.vstack((measured[:-1, 0], measured[:-1, -1]))
        ground = world_vertices(extra)
        result.update(
            terrain_vertices=len(ground),
            terrain_faces=len(extra.data.polygons),
            edge_vertices=len(edges),
            max_terrain_seam_mm=round(distance(edges, ground[: len(edges)]) * 1000, 6),
            tree_and_shrub_instances=scene["Eifel / Surveyed crowns"],
            grass_patches=scene["Eifel / Grass patches"],
        )
    if not scene["Draft"]:
        assert extra and scene["Eifel / Surveyed crowns"] and scene["Eifel / Grass patches"]
        assert scene["Safety hardware / preserved Karussell"]
        for prop in ("steel runs", "standards", "signs"):
            assert scene["Safety hardware / " + prop] > 0
    result["safety_hardware"] = {
        k.split(" / ")[1]: value for k, value in scene.items() if k.startswith("Safety hardware / ")
    }
    log(
        "Verified",
        faces,
        "quads, max world deviations in mm",
        result["max_vertex_error_mm"],
        result["max_joint_error_mm"],
    )
    return result


def exposures(scene, r):
    rig = scene.objects["SF26"]
    parts = [o for o in rig.children_recursive if o.type == "MESH"]
    assert len(parts) == 3107
    cameras = {m.frame: m.camera for m in scene.timeline_markers if m.camera}
    assert scene.frame_step == 10 and set(cameras) == set(range(10, 100 + len(PHOTOS) * 10, 10))
    assert scene.camera == cameras[scene.frame_current]
    frames = []
    start = scene.frame_current
    for f in sorted(cameras):
        scene.frame_set(f)
        bpy.context.view_layer.update()
        c = scene.camera
        assert c == cameras[f] and c["Exposure frame"] == f
        station = c.get("Car station m")
        visible = station is not None
        assert all(o.hide_render != visible for o in parts), c.name
        gaps = []
        if visible:
            patch = WheelWindow(r, station)
            for tyre in car.WHEELS:
                world = world_vertices(scene.objects["P Zero • tread " + tyre])
                low = world[world[:, 2] < world[:, 2].min() + 0.28]
                zmin = min(z - patch.height(x, y) for x, y, z in low)
                gaps.append(round(1000 * float(zmin), 5))
            assert max(map(abs, gaps)) < 0.5, (f, gaps)
        frames.append(
            {
                "frame": f,
                "camera": c.name,
                "car_station_m": station,
                "tyre_clearance_mm": gaps,
                "camera_station_m": c.get("Camera station m"),
                "lens_mm": round(c.data.lens, 2) if c.data.type == "PERSP" else None,
            }
        )
        log("Verified camera", f, gaps)
    bad = [
        (o.name, d.data_path)
        for o in rig.children_recursive
        if o.animation_data
        for d in o.animation_data.drivers
        if not d.is_valid
    ]
    assert not bad, bad
    scene.frame_set(start)
    gaps = [abs(x) for f in frames for x in f["tyre_clearance_mm"]]
    return {
        "car_meshes": len(parts),
        "camera_count": len(frames),
        "tyre_contacts": len(gaps),
        "max_abs_tyre_clearance_mm": max(gaps),
        "frames": frames,
    }


def files(scene, args):
    assert scene.unit_settings.scale_length == 1 and not bpy.data.libraries
    model = bpy.data.workspaces["三维场景"]
    plan = bpy.data.workspaces["全圈俯视"]
    assert plan.object_mode == "OBJECT" and any(
        a.type == "VIEW_3D" and a.spaces.active.region_3d.view_perspective == "ORTHO"
        for a in plan.screens[0].areas
    )
    assert model.object_mode == "OBJECT" and any(a.type == "VIEW_3D" for a in model.screens[0].areas)
    assert bpy.context.window.workspace.name == "赛道摄影"
    assert scene.render.engine == "CYCLES" and scene.cycles.samples >= 128
    assert (scene.render.resolution_x, scene.render.resolution_y) == (3840, 2560)
    images = [im for im in bpy.data.images if im.source == "FILE" and im.users]
    missing = [im.name for im in images if not im.packed_file]
    assert not missing, missing
    maps = {}
    for name in ("marks", "patina", "traffic"):
        im = bpy.data.images.get("Nordschleife / " + name)
        if im is None and scene["Draft"]:
            continue
        assert im and im.colorspace_settings.name == "Non-Color" and im.packed_file and min(im.size) > 0, name
        maps[name] = tuple(im.size)
    data = {"packed_images": len(images), "external_libraries": 0, "mask_sizes": maps}
    if args.photos or "Ring photographs" in scene:
        photos = json.loads(scene["Ring photographs"])
        assert scene.frame_current == scene["Opening exposure"]
        for key, screen in [
            ("Opening exposure", bpy.context.window.screen),
            ("Detail exposure", bpy.data.workspaces["路面细节"].screens[0]),
        ]:
            area = max(screen.areas, key=lambda a: a.width * a.height)
            assert area.type == "IMAGE_EDITOR" and area.spaces.active.image.name == photos[str(scene[key])], (
                key
            )
        data["opening_exposure"] = scene["Opening exposure"]
        data["photos"] = {}
        for key, name in photos.items():
            im = bpy.data.images[name]
            assert im.packed_file and min(im.size) > 0
            digest = hashlib.sha256(im.packed_file.data).hexdigest()
            if args.plates:
                file = args.plates / f"Frame-{int(key):03d}.png"
                assert digest == hashlib.sha256(file.read_bytes()).hexdigest(), file
            data["photos"][key] = {"size": tuple(im.size), "sha256": digest, "name": name}
    return data


def verify(scene, args):
    r = Ribbon(args.ribbon)
    report = {
        "scene": Path(bpy.data.filepath).name,
        "source": args.ribbon.name,
        "blender": bpy.app.version_string,
        "draft": scene["Draft"],
        "scale": scene.unit_settings.scale_length,
        "objects": len(scene.objects),
    }
    report.update(files(scene, args))
    report.update(roads(scene, r))
    report.update(exposures(scene, r))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    log("Readback passed", args.report)
