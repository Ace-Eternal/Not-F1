"""Pose the native SF-26 in a photographic copy of the surveyed Karussell scene.

The model uses +X right, +Y forward and +Z up. Stations and lateral offsets
are in metres, as stored on the HD road mesh. All imported data is local.
No source file is saved and no camera, exposure or scene timing is changed.
"""

from math import asin, atan2, cos, degrees, pi, sin, tan
from pathlib import Path
from types import SimpleNamespace

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


MODEL = Path(__file__).resolve().parents[3] / "SF26" / "SF26.blend"
WHEELS = ("FL", "FR", "RL", "RR")


def _values(data, key, shape):
    v = np.empty(shape, np.float32)
    data.foreach_get(key, v.ravel())
    return v.astype(float)


def _normal(v):
    return v / np.linalg.norm(v)


def _smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def _rotate(axis, angle):
    return np.asarray(Matrix.Rotation(float(angle), 3, axis))


class _Road:
    def __init__(self, road):
        m = road.data
        n, width = road["shape"]
        if width != 123 or not np.allclose(np.asarray(road.matrix_world), np.eye(4)):
            raise ValueError("Expected the original 123-column Karussell road in survey coordinates")
        s = _values(m.attributes["Station m"].data, "value", (n, width))[:, 0]
        d = _values(m.attributes["Offset m"].data, "value", (n, width))
        v = _values(m.vertices, "co", (n, width, 3))
        # Re-sample by station before smoothing so the extra mortar vertices
        # at panel ends do not pull the tangent towards any particular joint.
        self.s = np.linspace(s[0], s[-1], round((s[-1] - s[0]) * 8) + 1)
        interp = lambda x: np.interp(self.s, s, x)
        right = (v[:, -1, :2] - v[:, 0, :2]) / (d[:, -1] - d[:, 0])[:, None]
        zero = v[:, 0, :2] - right * d[:, :1]
        self.zero = np.column_stack([interp(x) for x in zero.T])
        self.right = np.column_stack([interp(x) for x in right.T])
        # The same approach and departure as the game's driving reference.
        middle = interp((d[:, 13] + d[:, 110]) * 0.5)
        slab = interp((d[:, 22] + d[:, 54]) * 0.5)
        weight = _smooth((self.s - 151) / 57) * (1 - _smooth((self.s - 339) / 64))
        route = self.zero + self.right * (middle + (slab - middle) * weight)[:, None]
        kernel = np.exp(-(np.arange(-64, 65) ** 2) / (66 * 16))
        smoothed = np.column_stack([np.convolve(x, kernel, "same") for x in route.T])
        smoothed /= np.convolve(np.ones(len(route)), kernel, "same")[:, None]
        self.line = ((smoothed - self.zero) * self.right).sum(axis=1)
        self.bvh = BVHTree.FromObject(road, bpy.context.evaluated_depsgraph_get())

    def height(self, x, y):
        point = self.bvh.ray_cast((x, y, 100), (0, 0, -1), 200)[0]
        if point is None:
            raise ValueError(f"Tyre or path outside surveyed road at ({x:.3f}, {y:.3f})")
        return point.z

    def route(self, station, offset):
        if station < self.s[0] + 4 or station > self.s[-1] - 4:
            raise ValueError("Leave space for the complete vehicle at each end of the road")
        xy = self.zero + self.right * (self.line[:, None] if offset is None else float(offset))
        # A driver's line can be shorter than the survey alignment. Integrate
        # its arc length before advancing along it in metres per second.
        distances = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        centre = np.interp(station, self.s, distances)

        def state(step):
            length = centre + step
            if not distances[0] + 3 < length < distances[-1] - 3:
                raise ValueError("Shutter interval extends past the survey")
            pos = lambda u: np.stack([np.interp(u, distances, k) for k in xy.T], axis=-1)
            x, y = pos(length)
            z = self.height(x, y)
            # Fit the heading and horizontal curvature independently of the
            # groove texture. Use the actual road below each tyre for height.
            t = np.linspace(-4, 4, 33)
            coeff = np.polynomial.polynomial.polyfit(t, pos(length + t), 3)
            dx, dy = coeff[1]
            curvature = 2 * (dx * coeff[2, 1] - dy * coeff[2, 0]) / (dx * dx + dy * dy) ** 1.5
            rx, ry = _normal(np.array([dy, -dx]))
            lateral = self.height(x + rx * 0.75, y + ry * 0.75) - self.height(
                x - rx * 0.75, y - ry * 0.75
            )
            slope = self.height(*pos(length + 1.5)) - self.height(*pos(length - 1.5))
            forward = _normal(np.array([dx, dy, slope / 3]))
            up = _normal(np.cross([rx, ry, lateral / 1.5], forward))
            frame = np.column_stack([np.cross(forward, up), forward, up])
            s = np.interp(length, distances, self.s)
            d = np.interp(s, self.s, self.line) if offset is None else float(offset)
            return np.array([x, y, z]), frame, curvature, s, d

        return state, centre


def _wheel(objs, name):
    king = objs["King" + name]
    tread = objs["P Zero • tread " + name]
    v = _values(tread.data.vertices, "co", (len(tread.data.vertices), 3))
    local = np.asarray(objs["Spin" + name].matrix_world.inverted() @ tread.matrix_world)
    v = v @ local[:3, :3].T + local[:3, 3]
    return SimpleNamespace(
        name=name,
        king=king,
        spin=objs["Spin" + name],
        camber=np.asarray(objs["Camber" + name].matrix_local.to_3x3()),
        origin=np.array(king.location),
        radius=np.hypot(v[:, 1], v[:, 2]).max(),
        tread=v,
    )


def attach(scene):
    """Append just the car, returning a handle with .root and .collection."""
    if scene != bpy.context.scene or scene.unit_settings.scale_length != 1:
        raise ValueError("Make the metric Karussell scene active before attaching the car")
    if scene.objects.get("SF26"):
        raise ValueError("An SF26 is already present")
    mesh = next(o for o in scene.objects if o.name.startswith("Karussell  /  surveyed road"))
    road = _Road(mesh)
    before = set(bpy.data.images)
    with bpy.data.libraries.load(str(MODEL), link=False) as (src, dst):
        # 90--92 are studio lights, cameras and the turntable floor.
        dst.collections = [c for c in src.collections if c[:2].isdigit() and int(c[:2]) <= 16]
    collection = bpy.data.collections.new("SF-26  /  44  •  Car and driver")
    scene.collection.children.link(collection)
    for group in dst.collections:
        collection.children.link(group)
    objs = {o.name: o for o in collection.all_objects}
    root = objs["SF26"]
    if set(objs.values()) != {root, *root.children_recursive} or any(
        o.type not in {"MESH", "EMPTY"} for o in objs.values()
    ):
        raise ValueError("Unexpected non-vehicle object in the SF-26 collection")
    images = tuple(set(bpy.data.images) - before)
    for image in images:
        if image.source == "FILE" and not image.packed_file:
            image.pack()
            if not image.packed_file:
                raise RuntimeError(f"Unpacked SF-26 texture {image.name}")
    root.rotation_mode = "QUATERNION"
    bpy.context.view_layer.update()
    wheels = [_wheel(objs, name) for name in WHEELS]
    for wheel in wheels:
        # The spokes, sidewalls, hubs and vented rotors spin too. Cycles
        # evaluates rigid motion at subframes along the wheel's curved arc.
        for o in wheel.spin.children_recursive:
            if o.type == "MESH":
                o.cycles.motion_steps = 4
    return SimpleNamespace(
        scene=scene,
        collection=collection,
        root=root,
        objects=objs,
        road=road,
        wheels=wheels,
        images=images,
        shots={},
        visibility=None,
    )


def set_visible(rig, visible, frame=None):
    """Toggle the collection or key one shared mesh visibility action at frame.

    For a shutter-centred cut, put visibility keys one frame before the shot.
    Key both the visible and hidden shots when using the animated form.
    """
    if frame is None:
        rig.collection.hide_render = rig.collection.hide_viewport = not visible
        return
    # Collection visibility cannot be keyed in Blender. All car meshes use
    # the same two curves. Their original shape keys and drivers stay intact.
    if rig.visibility is None:
        meshes = [o for o in rig.objects.values() if o.type == "MESH"]
        owner = meshes[0]
        for key in ("hide_render", "hide_viewport"):
            setattr(owner, key, not visible)
            owner.keyframe_insert(data_path=key, frame=frame)
        for o in meshes[1:]:
            anim = o.animation_data_create()
            if anim.action is not None:
                raise ValueError(f"Unexpected existing action on {o.name}")
            anim.action = owner.animation_data.action
            anim.action_slot = owner.animation_data.action_slot
        rig.visibility = owner
    else:
        for key in ("hide_render", "hide_viewport"):
            setattr(rig.visibility, key, not visible)
            rig.visibility.keyframe_insert(data_path=key, frame=frame)


def _pose(rig, state, rolls):
    xyz, basis, curvature, station, offset = state
    front, rear = rig.wheels[0].origin[1], -rig.wheels[2].origin[1]
    wheelbase = front + rear
    # Only the component of curvature in the road plane needs steering.
    # The rear axle follows a tangent while the body origin sits ahead of it.
    k = curvature * basis[2, 2]
    slip = asin(np.clip(rear * k, -0.3, 0.3))
    rot = basis @ _rotate("Z", -slip)
    steer = np.clip(-atan2(wheelbase * k, cos(slip)), -pi / 10, pi / 10)
    centres, patches = [], []
    for wheel, roll in zip(rig.wheels, rolls):
        c = wheel.origin.copy()
        a = 0.0
        if wheel.name[0] == "F":
            # Match the native rig's steering offset and Ackermann drivers.
            a = atan2(tan(steer), 1 - c[0] * tan(steer) / wheelbase)
            c += [0.081 * sin(a), -0.081 * (1 - cos(a)), 0]
        centres.append(c)
        tread = wheel.tread @ (_rotate("Z", -a) @ wheel.camber @ _rotate("X", -roll)).T
        patches.append(tread[tread[:, 2] < -wheel.radius + 0.048] + c)
    centres = np.asarray(centres)
    # World-space vertical clearance at the lowest point on each actual
    # rotated tread. Fit a plane, then let each corner take up the remaining
    # non-planarity on its own upright. Do not deform the surveyed road.
    height = rig.road.height
    travel = np.zeros(4)

    def clearance():
        result = []
        for v, h in zip(patches, travel):
            points = v @ rot.T + xyz + h * rot[:, 2]
            ground = np.fromiter((height(x, y) for x, y in points[:, :2]), float, len(points))
            result.append(np.min(points[:, 2] - ground))
        return np.array(result)

    design = np.column_stack([np.ones(4), centres[:, 1], -centres[:, 0]])
    for _ in range(4):
        dz, pitch, roll = np.linalg.lstsq(design, -clearance(), rcond=None)[0]
        xyz[2] += dz
        rot = rot @ _rotate("X", pitch * rot[2, 2]) @ _rotate("Y", roll * rot[2, 2])
        if max(abs(dz), abs(pitch), abs(roll)) < 0.00001:
            break
    for _ in range(3):
        diff = clearance() * rot[2, 2]
        travel -= diff
        if max(abs(diff)) < 0.00001:
            break
    return SimpleNamespace(
        station=float(station),
        offset=float(offset),
        location=Vector(xyz),
        rotation=Matrix(rot).to_quaternion().normalized(),
        steer=float(degrees(steer)),
        curvature=float(curvature),
        pitch=float(degrees(asin(rot[2, 1]))),
        bank=float(degrees(atan2(rot[2, 0], rot[2, 2]))),
        travel=travel,
        rolls=rolls,
    )


def _key(obj, path, frame, index=-1):
    obj.keyframe_insert(data_path=path, frame=frame, index=index)


def _key_pose(rig, pose, frame, speed):
    root = rig.root
    root.location, root.rotation_quaternion = pose.location, pose.rotation
    _key(root, "location", frame)
    _key(root, "rotation_quaternion", frame)
    root["Steer"] = pose.steer
    root["Roll"] = degrees(pose.rolls[0])
    _key(root, '["Steer"]', frame)
    _key(root, '["Roll"]', frame)
    for wheel, roll, height in zip(rig.wheels, pose.rolls, pose.travel):
        wheel.king.delta_location.z = height
        wheel.spin.delta_rotation_euler.x = pose.rolls[0] - roll
        _key(wheel.king, "delta_location", frame, 2)
        _key(wheel.spin, "delta_rotation_euler", frame, 0)
    # The face and visor turn slightly towards the exit. Retain the model's
    # own rack, wrist, glove and steering-wheel drivers.
    helmet = rig.objects["Helmet"]
    helmet.rotation_euler.z = np.clip(pose.curvature * min(3.4, speed * 0.18), -0.13, 0.13)
    _key(helmet, "rotation_euler", frame, 2)


def _linearise(rig):
    objects = [rig.root, rig.objects["Helmet"]]
    objects.extend(o for w in rig.wheels for o in (w.king, w.spin))
    ends = {f + 1 for f in rig.shots}
    for obj in objects:
        for layer in obj.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for point in curve.keyframe_points:
                            point.interpolation = "CONSTANT" if point.co.x in ends else "LINEAR"


def place(rig, station, frame, speed=19.7, offset=None):
    """Key the shot at frame and its two shutter handles, returning its pose.

    Speed is in m/s. The default route uses the concrete trough in the bend.
    Explicit offset is the absolute survey d, positive to the driver's right.
    Set the scene FPS before calling and space separate shots at least 4 frames
    apart. A shot's .location and .rotation are the model's local origin and
    orientation in Blender world coordinates. The frame is left at the centre.
    """
    frame = int(frame)
    if any(0 < abs(k - frame) < 4 for k in rig.shots):
        raise ValueError("Overlapping SF-26 shutter intervals")
    if speed < 0 or not np.isfinite(speed):
        raise ValueError("Speed must be finite and nonnegative")
    scene = rig.scene
    fps = scene.render.fps / scene.render.fps_base
    route, arc = rig.road.route(float(station), offset)
    centre = route(0)
    # The path length for each wheel differs in the bend. Keep the phase
    # continuous across the entire shutter, even across a full revolution.
    _, basis, curvature, _, _ = centre
    k = curvature * basis[2, 2]
    rear = -rig.wheels[2].origin[1]
    factor = []
    for wheel in rig.wheels:
        x, y, _ = wheel.origin
        longitudinal = np.sqrt(max(0, 1 - (rear * k) ** 2)) + k * x
        factor.append(np.hypot(longitudinal, k * (rear + y)) / wheel.radius)
    factor = np.array(factor)
    phase = (arc * factor) % (2 * pi)
    step = float(speed) / fps
    poses = [_pose(rig, route(i * step), phase + i * step * factor) for i in (-1, 0, 1)]
    for p in (poses[0], poses[2]):
        if p.rotation.dot(poses[1].rotation) < 0:
            p.rotation.negate()
    for delta, pose in zip((-1, 0, 1), poses):
        _key_pose(rig, pose, frame + delta, speed)
    result = poses[1]
    result.velocity = (poses[2].location - poses[0].location) * (fps / 2)
    result.speed = speed
    rig.shots[frame] = result
    _linearise(rig)
    scene.frame_set(frame)
    return result
