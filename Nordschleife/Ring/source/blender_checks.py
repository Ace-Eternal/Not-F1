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
        if "Album cameras" in scene:
            views = json.loads(scene["Album cameras"])
            assert views.keys() == photos.keys()
            for number, name in views.items():
                cam = scene.objects[name]
                assert cam.type == "CAMERA"
                assert cam.get("Pavement exposure", cam.get("Exposure frame")) == int(number)
            data["photo_cameras"] = views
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
        galleries = [("photos", photos, "Frame-{:03d}.png")]
        if "Driver photographs" in scene:
            driving = json.loads(scene["Driver photographs"])
            assert driving and set(map(int, driving)) <= set(scene["Driver stations"])
            galleries.append(("driver_photos", driving, "Driver-{:05d}.png"))
            screen = bpy.data.workspaces["驾驶图集"].screens[0]
            area = max(screen.areas, key=lambda a: a.width * a.height)
            assert area.type == "IMAGE_EDITOR"
            assert area.spaces.active.image.name == driving[str(scene["Driver opening station"])]
            drive = bpy.data.scenes[scene["Driver timeline"]]
            assert len(drive.timeline_markers) == len(scene["Driver stations"])
            assert drive.camera["Driver station m"] == scene["Driver opening station"]
            assert drive.render.resolution_y * 16 == drive.render.resolution_x * 9
            assert "SF26" not in drive.objects and not drive.render.use_motion_blur
            assert drive.world == scene.world
            assert drive.objects["Eifel / DGM1 surveyed ground"] == scene.objects["Eifel / DGM1 surveyed ground"]
            order = sorted(drive.timeline_markers, key=lambda marker: marker.frame)
            for i, station in enumerate(scene["Driver stations"]):
                assert order[i].frame == i + 1 and order[i].camera["Driver station m"] == station
            data["driving_scene"] = drive.name
            if "Pavement timeline" in scene:
                study = bpy.data.scenes[scene["Pavement timeline"]]
                assert study.objects["SF26"] == scene.objects["SF26"] and study.world == scene.world
                assert study.camera.name == views[str(scene["Opening exposure"])]
                album_cameras = {str(m.frame): m.camera for m in study.timeline_markers if m.camera}
                assert all(album_cameras[k].name == name for k, name in views.items())
                data["pavement_scene"] = study.name
        for gallery, index, pattern in galleries:
            data[gallery] = {}
            for key, name in index.items():
                im = bpy.data.images[name]
                assert im.packed_file and min(im.size) > 0
                digest = hashlib.sha256(im.packed_file.data).hexdigest()
                if args.plates:
                    file = args.plates / pattern.format(int(key))
                    assert digest == hashlib.sha256(file.read_bytes()).hexdigest(), file
                data[gallery][key] = {"size": tuple(im.size), "sha256": digest, "name": name}
    return data


def check_finish(scene):
    """干燥路面版独立读回，检查图集、两套材质与相机，不依赖生成目录。"""
    from blender_finish import DETAILS, INK, INK_UV, RUBBER

    meta = json.loads(scene["Spectator paint"])
    atlas = bpy.data.images[INK]
    track = bpy.data.images[RUBBER]
    rate = meta["pixels_per_metre"]
    assert atlas.size[:] == (
        meta["columns"] * (meta["span"] + 2 * meta["pad"]) * rate,
        meta["rows"] * 2 * meta["half"] * rate,
    )
    assert track.size[:] == (1024 * 12, 21 * 24 * 24)
    assert all(im.packed_file and im.colorspace_settings.name == "Non-Color" for im in (atlas, track))
    details = [o for o in scene.objects if "Pavement exposure" in o]
    expected = [row[0] for row in DETAILS] + list(scene.get("Landscape exposures", []))
    assert sorted(o["Pavement exposure"] for o in details) == sorted(expected)
    assert all(o.type == "CAMERA" and o.data.dof.focus_distance > 0 for o in details)
    # 从实际灯光变换反推太阳方向，再把同一方向投到环境纹理的太阳中心。
    sun = next(o for o in scene.objects if o.type == "LIGHT" and o.data.type == "SUN")
    light = np.asarray(sun.matrix_world)[:3, 2]
    light = light / np.linalg.norm(light)
    azimuth = np.degrees(np.arctan2(light[0], light[1])) % 360
    elevation = np.degrees(np.arcsin(light[2]))
    assert np.allclose([azimuth, elevation], scene["Sun azimuth / elevation"], atol=0.001, rtol=0)
    mapping = next(n for n in scene.world.node_tree.nodes if n.type == "MAPPING")
    rotated = np.asarray(mapping.inputs["Rotation"].default_value.to_matrix())
    direction = rotated @ (light * np.asarray(mapping.inputs["Scale"].default_value))
    direction /= np.linalg.norm(direction)
    x = (0.5 - np.arctan2(direction[1], direction[0]) / (2 * np.pi)) * 4096
    y = (0.5 - np.arcsin(direction[2]) / np.pi) * 2048
    sky_error = float(np.hypot(x - 2458.5, y - 356.5))
    assert sky_error < 1.0 and sun.data.energy > 0 and not sun.hide_render
    assigned = 0
    hits = set()
    for ob in scene.objects:
        if "Survey begin" not in ob:
            continue
        me = ob.data
        assert all(me.materials[j].get("Finish") for j in (0, 1, 2, 3, 5))
        nodes = me.materials[0].node_tree.nodes
        images = {n.image for n in nodes if n.type == "TEX_IMAGE" and n.outputs[0].is_linked}
        if "Local station origin" in ob:
            assert bpy.data.images["paint.png"] in images and atlas not in images
            continue
        assert {atlas, track}.issubset(images)
        assert me.uv_layers["Metres"].active_render
        uv = get(me.uv_layers[INK_UV].data, "uv", (len(me.polygons), 4, 2))
        assert np.isfinite(uv).all() and uv.min() >= 0 and uv.max() <= 1
        metres = get(me.uv_layers["Metres"].data, "uv", uv.shape)
        block = (metres[:, :, 0].mean(1) // meta["span"]).astype(int)
        # 从 UV 反推每个分区面在道路上的实际里程与横向位置，误差须小于 1 毫米。
        for k in np.intersect1d(block, meta["indices"]):
            row, col = divmod(meta["indices"].index(k), meta["columns"])
            a = block == k
            rel = uv[a] * [meta["columns"], meta["rows"]] - [col, row]
            u = rel[:, :, 0] * (meta["span"] + 2 * meta["pad"]) - meta["pad"]
            v = (rel[:, :, 1] - 0.5) * (-2 * meta["half"])
            limit = 0.996 * meta["half"]
            assert np.max(np.abs(u - (metres[a, :, 0] - int(k) * meta["span"]))) < 0.001
            assert np.max(np.abs(v - np.clip(metres[a, :, 1], -limit, limit))) < 0.001
            hits.add(int(k))
        assigned += 1
    assert assigned + 1 == scene["Pavement sections"] and hits == set(meta["indices"])
    return {
        "ink_atlas_size": tuple(atlas.size),
        "rubber_atlas_size": tuple(track.size),
        "ink_tiles": len(hits),
        "extra_cameras": len(details),
        "rubber_fragments": scene["Loose rubber count"],
        "kerb_tufts": scene["Kerb tufts"],
        "sun_azimuth_elevation": list(scene["Sun azimuth / elevation"]),
        "sun_environment_error_px": round(sky_error, 5),
    }


def check_scenery(scene, r):
    """读回路径不需要任何装配缓存，逐机位检查眼高、视向和集合内的实际几何。"""
    from blender_verge import DECK, FIELD, GRIT, LANE
    from blender_views import GLANCES

    by_station = {o["Driver station m"]: o for o in scene.objects if "Driver station m" in o}
    assert sorted(by_station) == list(scene["Driver stations"])
    assert len(by_station) == sum("Driver station m" in o for o in scene.objects)
    gaps = np.diff(np.r_[sorted(by_station), LAP])
    assert min(by_station) == 0 and min(gaps) > 0 and max(gaps) < 750
    errors = []
    observations = []
    for s, cam in by_station.items():
        assert cam.type == "CAMERA" and cam.data.lens == 21.5
        foot = r.pose(s, r.middle(s))
        # 离线图集用道路上的标定距离和高程。纵坡按前方 30 米内的端点计算。
        target = r.pose(s + 30., r.middle(s + 30.))
        grade = 100. * (target.z - foot.z) / (target - foot).xy.length
        observations.append({
            "s": int(s),
            "sector": cam["Lap sector"],
            "altitude_m": round(480. + foot.z, 2),
            "grade_pct": round(grade, 2),
            "glance": cam["Look right degrees"],
        })
        length = cam.matrix_world.translation - foot
        forward = r.pose(s + 1.6, r.middle(s + 1.6)) - r.pose(s - 1.6, r.middle(s - 1.6))
        direction = -cam.matrix_world.to_3x3().col[2]
        errors.append(abs(length.length - .846) * 1000)
        assert length.z > .58 and abs(length.dot(forward.normalized())) < .001
        assert cam["Look right degrees"] == GLANCES.get(s, 0)
        assert direction.dot(forward.normalized()) > (.64 if s in GLANCES else .93), s
    assert max(errors) < .3
    assert any(m.camera and m.frame == scene["Driver still frame"] and "Car station m" not in m.camera
               for m in scene.timeline_markers)
    groups = {}
    for prefix in ("19", "20", "21", "22", "23", "24", "25", "26", "26B", "26C", "27"):
        roots = [c for c in scene.collection.children if c.name.startswith(prefix + "   /")]
        assert roots
        for col in roots:
            objects = list(col.all_objects)
            assert objects, col.name
            groups[col.name] = len(objects)
            for ob in objects:
                if ob.type != "MESH":
                    continue
                assert len(ob.data.vertices) > 0
                if ob.data.polygons:
                    assert ob.data.materials and all(ob.data.materials), ob.name
    ground = scene.objects["Eifel / DGM1 surveyed ground"]
    field_objects = [ground] + [
        o for o in scene.objects if "Survey begin" in o and "Local station origin" not in o
    ]
    for ob in field_objects:
        attr = ob.data.attributes[FIELD]
        assert attr.domain == "POINT" and len(attr.data) == len(ob.data.vertices)
    meadow = dict(scene["Meadow specimens"].items())
    woodland = [o for o in scene.objects if o.type == "MESH" and "Woodland index" in o.data.attributes]
    changed = sum(o.get("Woodland accents", 0) for o in woodland)
    total = sum(o.get("Woodland accents", 0) for o in scene.objects)
    assert 0 < changed <= total == scene["Eifel / Woodland accents"]
    assert all(o.modifiers and any(m.type == "NODES" and m.node_group for m in o.modifiers) for o in woodland)
    assert len(meadow) == 5 and all(meadow.values())
    banks = dict(scene["Wooded banks"].items())
    assert len(banks) == 5 and all(banks.values()) and banks["Eifel Ryegrass"] > 0
    assert sum(banks.values()) == sum(o.get("Bank plants", 0) for o in scene.objects)
    assert ground.data.attributes["Bank cover"].domain == "POINT"
    hills = [obj for obj in scene.objects if obj.type == "MESH" and "Hill tint" in obj.data.attributes]
    assert len(hills) == 4
    assert sum(len(o.data.polygons) for o in hills) == scene["Eifel / Skyline faces"]
    for hill in hills:
        assert hill.visible_camera and not hill.visible_shadow and not hill.visible_glossy
        assert hill.data.attributes["Hill tint"].domain == "POINT"
        assert hill["Survey"] and len(hill.data.polygons) > 0
    assert any(n.label == "Eifel / surveyed skyline" or n.name == "Eifel / surveyed skyline"
               for n in scene.world.node_tree.nodes)
    assert ground.data.attributes[GRIT].domain == "POINT"
    stones = [o for o in scene.objects if o.name.startswith("Eifel / Runoff pebble")]
    assert len(stones) == 3 and sum(o["Population"] for o in stones) == scene["Loose gravel"] > 0
    assert len([o for o in scene.objects if o.type == "MESH" and o.name.startswith("Service lane / ")
                and o.data.materials[0].name == "Ring / T13 · worn service lane"]) == 3
    assert set(scene["Landscape exposures"]) == {100, 110, 140, 150, 180, 190, 210, 270, 280, 290}
    for frame, station in [(100, 19252), (180, 7884), (270, 18350), (290, 19341)]:
        tele = next(c for c in scene.objects if c.get("Pavement exposure") == frame)
        assert (tele.location - by_station[station].location).length < .001
        assert tele["Camera station m"] == station
    assert scene["Gates / solar modules"] == 510 and scene["Gates / dated units removed"] > 0
    assert scene["Gates / apron surfaces"] == 2
    forecourt = [o for o in scene.objects if o.type == "MESH" and o.name.startswith("Service lane / ")
                 and LANE in o.data.uv_layers]
    assert len(forecourt) == scene["Visitors / measured pavement"] == 2
    assert forecourt[0].data.materials[0] == forecourt[1].data.materials[0]
    assert scene["Visitors / tufts"] > 5000
    assert DECK in ground.data.attributes
    deck = get(ground.data.attributes[DECK].data, "value", (len(ground.data.vertices),))
    assert 0. <= deck.min() < deck.max() <= 1. and deck.max() > .99
    lot = next(c for c in scene.collection.children if c.name.startswith("26   /"))
    bank = next(c for c in scene.collection.children if c.name.startswith("26C   /"))
    assert bank["Posts"] == 33 and bank["Tufts"] == sum(o.get("Population", 0) for o in bank.objects)
    assert lot["Median strips"] == 2 and lot["Fence sections"] >= 3 and lot["Low shrubs"] > 0
    assert lot["Concrete seats"] > 0 and lot["Welded panels"] > 0
    ids = get(ground.data.polygons, "material_index", (len(ground.data.polygons),), "i")
    assert set(ids) == {0, 1, 2, 3}
    patches = {}
    sites = [("Brünnchen", (1040, 940)), ("Pflanzgarten", (860, 1500)), ("T13", (600, 340))]
    for i, (site, dims) in enumerate(sites, start=1):
        label = site + " / DOP20 ground classes"
        assert scene[label] == np.count_nonzero(ids == i)
        im = bpy.data.images[label]
        assert im.packed_file and im.size[:] == dims and im.colorspace_settings.name == "Non-Color"
        field = np.empty(dims[0]*dims[1]*4, "f")
        im.pixels.foreach_get(field)
        mask = field.reshape(-1, 4)[:, :3]
        assert np.isfinite(mask).all() and np.all(np.ptp(mask, axis=0) > .85)
        patches[site] = {"mapped_faces": scene[label], "pixels": dims}
    signs = next(c for c in scene.collection.children if c.name.startswith("25   /"))
    titles = [ob.data.body for ob in signs.all_objects if ob.type == "FONT"]
    assert signs["Sections"] == titles.count("FALKEN") == titles.count("TYRES") == 31
    assert signs["Distance boards"] == titles.count("km") == 20
    assert all(str(i) in titles for i in range(1, 21)) and "Breidscheid" in titles
    assert len(titles) == 133 and signs["Board hardware"] == 308
    assert signs["Panel to net m"] > .17 and signs["Panel to rail m"] > .11
    assert signs["Panel to arm m"] > .09
    village = next(c for c in scene.collection.children if c.name.startswith("22   /"))
    assert village["Replaced shell parts"] == 750
    assert scene["Eifel / Woodland slope"] > 0 and scene["Eifel / Woodland hidden inside rail"] == 55
    assert scene.cycles.transparent_max_bounces >= 96
    for ob in scene.objects:
        if "Survey begin" not in ob:
            continue
        assert ob.data.materials[0]["Aggregate polish"] and ob.data.materials[5]["Enamel wear"]
        depth = get(ob.data.attributes["Stripe edge m"].data, "value", (len(ob.data.vertices) // M, M))
        assert np.isfinite(depth).all() and np.min(depth) >= 0.
        assert np.max(np.abs(depth[:, 13] - .076)) < .001, ob.name
    assert bpy.data.materials["Ring / diamond catch mesh"]["Diamond wire mm"] > 0
    west = next(c for c in scene.collection.children if c.name.startswith("24   /"))
    assert {c["Survey ID"] for c in west.children} == {"DERPLP03000044CZ", "DERPLP0300005i3I"}
    assert abs(max(o.bound_box[6][2] for o in west.children["Kallenhard / Adenau 1025"].objects) - 44.56) < .002
    return {
        "cameras": len(by_station),
        "stations_m": sorted(by_station),
        "driver_views": sorted(observations, key=lambda view: view["s"]),
        "max_eye_error_mm": round(max(errors), 5),
        "static_frame": scene["Driver still frame"],
        "groups": groups,
        "meadow": meadow,
        "bank_cover": banks,
        "loose_gravel": int(scene["Loose gravel"]),
        "horizon_faces": scene["Eifel / Skyline faces"],
        "service_bank": dict(bank.items()),
        "distant_canopy_swaps": scene["Eifel / Woodland distant crowns"],
        "woodland_markers": scene["Eifel / Woodland candidates"],
        "understorey_additions": total,
        "distant_crowns": scene["Eifel / Woodland slope"],
        "hidden_inside_rail": scene["Eifel / Woodland hidden inside rail"],
        "replaced_village_parts": village["Replaced shell parts"],
        "transparency_depth": scene.cycles.transparent_max_bounces,
        "woodland_prototypes": scene["Eifel / Woodland prototypes"],
        "photovoltaic_modules": scene["Gates / solar modules"],
        "apron_surfaces": scene["Gates / apron surfaces"],
        "visitor_tufts": scene["Visitors / tufts"],
        "spectator_access": patches,
        "parking": {k: v for k, v in lot.items() if k != "_RNA_UI"},
        "enamel_boards": {k: v for k, v in signs.items() if k != "_RNA_UI"},
        "bridge_and_pit_quads": scene["Gates / detail quads"],
        "replaced_structures": scene["Gates / dated units removed"],
    }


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
    if "Road finish" in scene:
        report["finish"] = check_finish(scene)
    if "Driver stations" in scene:
        report["scenery"] = check_scenery(scene, r)
    report.update(exposures(scene, r))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    log("Readback passed", args.report)
