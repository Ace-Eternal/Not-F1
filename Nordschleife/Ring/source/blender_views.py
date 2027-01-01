"""Photographic exposures for the full Nordschleife using the original SF-26 rig."""

import importlib.util
from types import SimpleNamespace

import bpy
import numpy as np
from blender_road import KAR, LAP, SHIFT, M, group, log, unit
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# Import the actual vehicle rig and tread-placement code without loading K's
# gallery or executing its assembly script. The car is already in the source.
spec = importlib.util.spec_from_file_location("ring_car_rig", KAR / "source" / "photocar.py")
car = importlib.util.module_from_spec(spec)
spec.loader.exec_module(car)


def smooth(a, b, x):
    v = np.clip((x - a) / (b - a), 0.0, 1.0)
    return v * v * (3 - 2 * v)


# 只有指定的回看机位转头，余下视线按车辆正向。在相机属性内记录实际向右转角。
GLANCES = {31: 29, 105: -23, 7786: 19, 7884: -24, 19252: 34, 19341: 26, 20818: 20}


def driver_views(scene, r, stations):
    """在指定里程创建可复用的驾驶视线。取 SF-26 眼高，避开任何车辆遮挡。"""
    eyes = {o["Driver station m"]: o for o in scene.objects if "Driver station m" in o}
    label = "20   /   Nordschleife  ·  driver views"
    where = scene.collection.children.get(label) or group(scene.collection, label)
    for s in stations:
        if not 0 <= s < LAP:
            raise ValueError(f"车手视线里程不在环内 {s}")
        if s in eyes:
            continue
        # 取横坡法线，在入弯处将目光稍微转向下一段，减弱头部跟随车身的横滚。
        mid = r.middle(s)
        ground = r.pose(s, mid)
        fore = r.pose(s + 1.6, r.middle(s + 1.6)) - r.pose(s - 1.6, r.middle(s - 1.6))
        across = r.pose(s, mid + 0.86) - r.pose(s, mid - 0.86)
        up = across.cross(fore).normalized()
        assert up.z > 0.70
        eye = ground + 0.846 * up
        aim = fore.normalized().lerp((r.pose(s + 16, r.middle(s + 16)) - ground).normalized(), 0.54)
        aim = (aim - 0.054 * up).normalized()
        right = aim.cross(up.lerp(Vector((0, 0, 1)), 0.36)).normalized()
        ceiling = right.cross(aim).normalized()
        if s in GLANCES:
            angle = np.deg2rad(GLANCES[s])
            aim = (aim * np.cos(angle) + right * np.sin(angle)).normalized()
            right = aim.cross(ceiling).normalized()
        name = f"Drive {s:05d}  /  {r.title(s)}"
        data = bpy.data.cameras.new(name)
        data.sensor_width, data.lens = 36, 21.5
        data.clip_start, data.clip_end = 0.035, 12000
        data.dof.use_dof = True
        data.dof.focus_distance, data.dof.aperture_fstop = 13.0, 9.0
        ob = bpy.data.objects.new(name, data)
        where.objects.link(ob)
        ob.location = eye
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = Matrix((right, ceiling, -aim)).transposed().to_quaternion()
        ob["Driver station m"] = s
        ob["Look right degrees"] = GLANCES.get(s, 0)
        ob["Eye above pavement m"] = 0.846
        ob["Lap sector"] = r.title(s)
        eyes[s] = ob
    return {s: eyes[s] for s in stations}


class WheelWindow:
    """A small metric patch of the exact ribbon for ray tests at the four tyres.

    Region centred coordinates avoid quantising tyre height at the far corners
    of the 6 x 5 km scene. The first and last windows cross T13 seamlessly.
    """

    route = car._Road.route

    def __init__(self, r, s, bias=0.0):
        step = np.arange(-320, 321) * 0.125
        self.s = step + s
        position = self.s % LAP
        lateral = np.column_stack([np.interp(position, r.s, q) for q in r.basis.T])
        self.right = unit(lateral)
        self.zero = np.column_stack([np.interp(position, r.s, q) for q in r.zero.T])
        left, right, ci, co = [np.interp(position, r.s, u) for u in (r.left, r.right, r.ci, r.co)]
        mid = (left + right) * 0.5
        for markers in [r.joints, r.little]:
            a, b = markers[0], markers[-1]
            mix = smooth(a - 47, a + 5, position) * (1 - smooth(b - 5, b + 48, position))
            mid += ((ci + co) * 0.5 - mid) * mix
        centre = self.zero + self.right * (mid + bias)[:, None]
        kernel = np.exp(-0.5 * (np.arange(-64, 65) / 21.0) ** 2)
        line = np.column_stack([np.convolve(x, kernel, "same") for x in centre.T])
        line /= np.convolve(np.ones(len(step)), kernel, "same")[:, None]
        self.line = np.clip(np.sum((line - self.zero) * self.right, axis=1), left + 1.20, right - 1.20)
        # Raycast only against the original surface. Furniture and gravel are
        # intentionally excluded, exactly as they are in the driving model.
        rel = (r.s[:-1] - s + LAP * 0.5) % LAP - LAP * 0.5
        ix = np.flatnonzero(np.abs(rel) < 25)
        ix = ix[np.argsort(rel[ix])]
        self.origin = r.v[ix[len(ix) // 2], 40].astype(float)
        grid = r.v[ix] - self.origin
        a = np.arange(len(ix) * M, dtype="i").reshape(-1, M)[:-1, :-1].ravel()[:, None]
        faces = (a + np.array([0, 1, M + 1, 0, M + 1, M])).reshape(-1, 3)
        self.bvh = BVHTree.FromPolygons(grid.reshape(-1, 3).tolist(), faces.tolist(), all_triangles=True)

    def height(self, x, y):
        v = self.bvh.ray_cast((x - self.origin[0], y - self.origin[1], 24.0), (0.0, 0.0, -1.0), 48.0)[0]
        if v is None:
            raise ValueError(f"Tyre missed the survey ribbon at {x:.4f}, {y:.4f}")
        return v.z + self.origin[2]


def rig_from_scene(scene):
    root = scene.objects["SF26"]
    objs = {o.name: o for o in [root, *root.children_recursive]}
    wheels = [car._wheel(objs, n) for n in car.WHEELS]
    # The source scene opens with the front wheels already turned. Undo
    # the rack offset which the original agreement with KingFL/FR re-applies.
    wheels[0].origin[:2] = [-0.800125, 1.521979]
    wheels[1].origin[:2] = [0.800125, 1.521979]
    owner = next(
        o for o in objs.values() if o.type == "MESH" and o.animation_data and o.animation_data.action
    )
    assert owner.animation_data.action.users >= 3000
    keys = {m.frame: None for m in scene.timeline_markers if m.camera and "Car station m" in m.camera}
    for layer in root.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    if curve.data_path != "location":
                        continue
                    step = SHIFT[curve.array_index]
                    for point in curve.keyframe_points:
                        point.co.y += step
                    curve.update()
    return SimpleNamespace(
        scene=scene, root=root, objects=objs, wheels=wheels, road=None, visibility=owner, shots=keys
    )


# q values refer to the survey layout, not the calibrated lap station. The
# station conversion follows ribbon.npz. Each record is one exposure with two
# shutter handles, never an attempt to animate a lap in the skipped frames.
# name, q of subject, q of camera, camera offset from the lane middle, height,
# horizontal field at subject, focus height, aperture, speed in m/s, line bias.
PHOTOS = [
    ("T13  ·  timing line", -57.8, -39.4, -4.21, 1.05, 9.82, 0.77, 5.6, 37.0, 1.22),
    ("T13  ·  test centre", -8.0, -70.0, -3.67, 2.47, 63.0, 3.84, 9.0, 0.0, 15.6),
    ("Hatzenbach  ·  linking bends", 985.0, 1006.0, 3.86, 0.54, 8.25, 0.62, 4.0, 27.0, 0.68),
    ("Flugplatz  ·  over the crest", 2275.0, 2247.0, -3.18, 0.78, 10.9, 0.63, 5.0, 51.0, -0.52),
    ("Schwedenkreuz  ·  falling away", 3540.0, 3452.0, -1.12, 2.94, 46.5, 1.1, 8.0, 0.0, 0.0),
    ("Aremberg  ·  bridge", 3968.0, 3944.0, 2.70, 0.91, 13.1, 1.16, 7.1, 43.0, -0.69),
    ("Fuchsröhre  ·  descent", 4741.0, 4604.0, -1.33, 4.7, 58.0, 2.3, 9.0, 0.0, 0.0),
    ("Adenauer Forst  ·  change of direction", 5212.0, 5226.0, -3.88, 0.64, 7.4, 0.62, 4.5, 22.0, -0.78),
    ("Wehrseifen  ·  hairpin", 7432.0, 7447.0, -2.75, 6.6, 13.2, 0.52, 6.3, 16.0, -0.27),
    ("Breidscheid  ·  valley floor", 8003.0, 7971.0, 3.1, 1.57, 20.5, 0.82, 8.0, 30.0, 0.20),
    ("Ex-Mühle  ·  climbing out", 8147.0, 8127.0, 3.40, 1.27, 10.5, 0.85, 5.0, 24.0, 0.65),
    ("Bergwerk  ·  turn in", 8955.0, 8976.0, 3.49, 0.47, 6.91, 0.51, 4.5, 26.0, 0.52),
    ("Kesselchen  ·  deep forest", 10563.0, 10504.0, -2.84, 1.55, 32.0, 0.82, 9.0, 0.0, 0.0),
    ("Hohe Acht  ·  climb", 12793.0, 12769.0, -2.34, 0.58, 9.86, 0.7, 5.6, 26.0, -0.33),
    ("Brünnchen  ·  spectator bend", 14471.0, 14493.0, -10.3, 7.58, 22.1, 1.08, 8.0, 27.0, 1.41),
    ("Pflanzgarten  ·  compression", 15325.0, 15346.0, 3.38, 0.81, 9.1, 0.63, 5.6, 32.0, 0.45),
    ("Kleines Karussell  ·  concrete", 16970.0, 16987.0, -3.45, 0.81, 9.2, 0.58, 6.3, 21.0, 0.0),
    ("Döttinger Höhe  ·  long straight", 18011.0, 17987.0, -2.89, 0.62, 13.8, 1.27, 8.0, 61.0, 0.72),
    ("Antoniusbuche  ·  overhead bridge", 19743.0, 19715.0, 3.32, 1.19, 18.77, 1.62, 8.0, 64.0, -0.28),
    ("Hohenrain  ·  towards T13", 20741.0, 20687.0, 0.98, 1.62, 36.0, 1.73, 8.0, 0.0, 0.0),
    ("Nordschleife  ·  survey plan", None, None, 0, 0, 0, 0, 0, 0, 0),
    ("T13  ·  aerial", 0.0, -98.0, -21.0, 43.0, 148.0, 1.9, 9.0, 0.0, 6.5),
    ("Breidscheid  ·  bridge aerial", 7981.0, 7929.0, -46.0, 56.0, 145.0, 1.0, 9.0, 0.0, 0.0),
]


def camera(scene, parent, f, name, eye, aim, lens, focus, stop, velocity=None, ortho=False):
    label = f"{f:03}   /   {name}"
    lensdata = bpy.data.cameras.new(label)
    lensdata.sensor_width = 36.0
    lensdata.display_size = 0.31
    lensdata.clip_start = 0.025
    lensdata.clip_end = 20000.0
    if ortho:
        lensdata.type = "ORTHO"
        lensdata.ortho_scale = lens
        lensdata.clip_start = 5.0
    else:
        lensdata.lens = max(9.0, lens)
        lensdata.dof.use_dof = True
        lensdata.dof.aperture_fstop = stop
        lensdata.dof.aperture_blades = 9
        lensdata.dof.focus_distance = focus
    c = bpy.data.objects.new(label, lensdata)
    parent.objects.link(c)
    c.rotation_mode = "QUATERNION"
    c.location = eye
    if not ortho:
        for i in [-1, 0, 1] if velocity is not None else [0]:
            target = aim.copy()
            if velocity is not None:
                target += velocity * (0.99 * i / scene.render.fps)
            c.rotation_quaternion = (target - eye).to_track_quat("-Z", "Y")
            if velocity is not None:
                c.keyframe_insert(data_path="rotation_quaternion", frame=f + i)
    else:
        c.rotation_quaternion = (1, 0, 0, 0)
    c["Exposure frame"] = f
    marker = scene.timeline_markers.new(label, frame=f)
    marker.camera = c
    return c


def install(scene, r, rig):
    album = group(scene.collection, "14   /   Nordschleife  ·  full-frame cameras")
    for mark in scene.timeline_markers:
        cam = mark.camera
        if not cam:
            continue
        for role in ("Car", "Camera"):
            k = role + " station m"
            if k in cam:
                if role + " Karussell m" not in cam:
                    cam[role + " Karussell m"] = cam[k]
                cam[k] = r.at_k(cam[role + " Karussell m"])
        cam["Lap sector"] = "Caracciola-Karussell"
    scene.frame_end = 90 + len(PHOTOS) * 10
    scene.frame_step = 10
    for i, (title, subject, anchor, lateral, z, width, height, stop, speed, bias) in enumerate(PHOTOS):
        f = 100 + i * 10
        car.set_visible(rig, bool(speed), f - 1)
        if subject is None:
            # Orthographic, north up. The camera is centred on the actual mesh.
            lo = r.v[:, 0, :2].min(axis=0)
            hi = r.v[:, 0, :2].max(axis=0)
            x, y = (hi + lo) * 0.5
            a = Vector((x, y, 7300.0))
            b = Vector((x, y, 0.0))
            scale = max(hi[0] - lo[0], 1.5 * (hi[1] - lo[1])) * 1.069
            c = camera(scene, album, f, title, a, b, scale, 0.0, 0.0, ortho=True)
            c["Lap sector"] = "Full survey"
            continue
        st = r.at_q(subject)
        cs = r.at_q(anchor)
        eye = r.pose(cs, r.middle(cs) + lateral, z)
        if speed:
            rig.road = WheelWindow(r, st, bias)
            pose = car.place(rig, st, f, speed=speed)
            back = anchor < subject
            aim = pose.location + pose.rotation @ Vector((0.0, -0.32 if back else 0.38, height))
            focal = (pose.location + pose.rotation @ Vector((0.0, 0.22, 0.61)) - eye).length
            velocity = pose.velocity
        else:
            aim = r.pose(st, r.middle(st) + bias, height)
            focal = (aim - eye).length
            velocity = None
        c = camera(scene, album, f, title, eye, aim, 36.0 * focal / width, focal, stop, velocity)
        c["Lap sector"] = title.split("  ·")[0]
        c["Camera station m"] = cs
        c["View target station m"] = st
        if speed:
            c["Car station m"] = st
            c["Speed km/h"] = speed * 3.6
            c["Car offset m"] = pose.offset
            c["Steering deg"] = pose.steer
            c["Roll deg"] = pose.bank
        log("Camera", f, title, round(st, 1), round(c.data.lens, 1), "mm")
    scene.frame_set(100)
    scene.camera = next(m.camera for m in scene.timeline_markers if m.frame == 100)
    scene.render.resolution_x = 3840
    scene.render.resolution_y = 2560
    scene.render.resolution_percentage = 100
    scene.render.filepath = "//previews/Frame-"
    scene.render.use_persistent_data = False
    return album
