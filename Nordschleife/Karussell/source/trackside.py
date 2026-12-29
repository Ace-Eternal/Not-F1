"""Trackside photography. Cameras and steel, vegetation and car are all 3D."""

from studio import bpy, scene, np, work, Vector, obj, collection, log
from mathutils.bvhtree import BVHTree


class Track:
    def __init__(self):
        data = np.load(work / "pavement.npz")
        self.s, self.d, self.v = data["s"], data["d"], data["v"]
        mesh = next(o for o in scene.objects if o.name.startswith("Surface  /  Eifel"))
        self.terrain = BVHTree.FromObject(mesh, bpy.context.evaluated_depsgraph_get())

    def point(self, s, d, up):
        """Unlike the tyre contact surface, some camera positions are in the grass."""

        def row(i):
            lateral = (self.v[i, -1, :2] - self.v[i, 0, :2]) / (self.d[i, -1] - self.d[i, 0])
            x, y = self.v[i, 0, :2] + (d - self.d[i, 0]) * lateral
            z = np.interp(d, self.d[i], self.v[i, :, 2])
            if d < self.d[i, 0] or d > self.d[i, -1]:
                p = self.terrain.ray_cast((x, y, 64.0), (0.0, 0.0, -1.0))[0]
                if p is not None:
                    z = p.z
            return Vector((x, y, z + up))

        i = max(0, min(len(self.s) - 2, np.searchsorted(self.s, s) - 1))
        return row(i).lerp(row(i + 1), float((s - self.s[i]) / (self.s[i + 1] - self.s[i])))


# name, car station, spectator s/d/height, horizontal field at focus (m),
# aperture, vertical offset of aim, lag along car heading, proportion of pan.
DRIVE = [
    ("Turn in", 244.0, (263.0, -7.2, 1.04), 8.85, 4.5, 0.61, 0.51, 0.98),
    ("The banking", 272.5, (295.0, -8.3, 1.38), 8.1, 4.0, 0.59, 0.50, 0.96),
    ("Slipstream", 256.0, (231.0, -6.6, 1.54), 9.1, 5.0, 0.65, -0.16, 0.98),
    ("Karussell", 257.0, (289.0, -18.0, 2.56), 16.3, 6.3, 1.02, 0.55, 1.0),
    ("Counterlight", 307.0, (277.0, -8.5, 1.1), 8.1, 4.5, 0.58, -0.44, 0.97),
    ("At the kerb", 230.0, (250.0, -4.94, 0.25), 8.2, 3.5, 0.59, 0.2, 0.99),
    ("Inside left", 287.0, (290.0, -21.0, 0.52), 7.4, 4, 0.53, 0.38, 1.0),
    ("Uphill", 325.0, (351.0, -4.9, 1.87), 10.6, 4, 0.54, 0.37, 0.92),
    ("Looking down", 282.0, (249.0, 7.4, 2.3), 12.75, 6.3, 0.45, 0.07, 0.97),
    ("Low sun", 222.0, (260.0, -5.2, 1.7), 7.5, 5.2, 0.52, 0.48, 0.96),
    ("Head on", 234.0, (254.0, 3.48, 0.40), 5.40, 4.0, 0.58, 0.12, 1.0),
    ("At speed", 247.0, (270.0, 0.62, 0.63), 6.4, 3.5, 0.53, 0.22, 1.0),
    ("Shelf", 235.0, (201.0, 1.06, 1.08), 6.15, 4.8, 0.47, -0.24, 0.99),
    ("Under the trees", 317.0, (344.0, 2.45, 0.39), 6.6, 4.0, 0.60, 0.21, 1.0),
    ("Light through leaves", 265.0, (241.0, -4.53, 0.56), 7.8, 3.5, 0.53, -0.34, 0.96),
    ("Low pass", 244.0, (259.0, -6.74, 0.47), 7.48, 4.0, 0.65, 0.42, 0.99),
    ("Curve", 246.0, (265.0, 6.43, 1.35), 14.35, 6.3, 0.34, 1.08, 0.98),
    ("Sun trap", 259.0, (277.0, -3.16, 1.44), 11.35, 5.6, 0.88, 0.23, 0.97),
    ("Apex", 260.0, (243.0, 5.9, 2.35), 15.2, 6.3, 0.52, -0.27, 0.99),
    ("Spectator", 289.0, (268.0, -4.5, 0.56), 9.15, 4.8, 0.68, -0.33, 0.96),
    ("Up the hill", 320.0, (306.0, -0.6, 0.72), 8.15, 4.5, 0.75, -0.18, 0.98),
    ("Under braking", 227.0, (257.0, 6.3, 1.43), 11.6, 6.3, 0.66, 0.23, 0.99),
]
# name, camera s/d/height, point to look at, focal length mm, aperture, focus distance
STILLS = [
    ("Slabs", (233.0, -2.67, 0.97), (249.0, 0.69, 1.02), 30.0, 7.1, 5.45),
    ("Tyre rubber", (266.0, -2.48, 0.43), (271.0, -0.47, 0.04), 39.0, 4.0, 2.61),
    ("High line", (273.0, 7.1, 1.2), (295.0, -0.84, 0.58), 30.0, 9.0, 10.9),
    ("Over the shoulder", (222.0, -4.88, 1.53), (246.0, 0.2, 0.95), 42.0, 7.1, 17.5),
    ("Valley", (219.0, 1.38, 2.22), (254.0, -0.68, -0.24), 34.0, 9.0, 14.5),
    ("Same lens • HD 03", (243.0, -1.34, 1.39), (257.0, 1.54, 0.42), 23.0, 10.0, 4.5),
]


def install(rig, which):
    import photocar

    track = Track()
    album = collection("07   /   Trackside • full frame cameras")
    for marker in list(scene.timeline_markers):
        scene.timeline_markers.remove(marker)
    cameras = []
    for serial, ident in enumerate(which):
        frame = 10 * (serial + 1)
        car = ident <= len(DRIVE)
        if car:
            name, station, origin, hfield, aperture, height, lead, pan = DRIVE[ident - 1]
            pose = photocar.place(rig, station, frame, speed=19.7)
            eye = track.point(*origin)
            focus = pose.location + pose.rotation @ Vector((0.0, 0.24, 0.62))
            aim = pose.location + pose.rotation @ Vector((0.0, lead, height))
            focal = (eye - focus).length
            lens = 36 * focal / hfield
        else:
            name, origin, direction, lens, aperture, focal = STILLS[ident - len(DRIVE) - 1]
            eye = track.point(*origin)
            aim = track.point(*direction)
        if rig:
            photocar.set_visible(rig, car, frame - 1)
        label = f"{frame:03}   /   {name}   •   {lens:.0f} mm"
        data = bpy.data.cameras.new(label)
        data.lens = lens
        data.sensor_width = 36
        data.display_size = 0.26
        data.clip_end = 2000
        data.clip_start = 0.025
        data.dof.use_dof = True
        data.dof.aperture_fstop = aperture
        data.dof.aperture_blades = 9
        data.dof.focus_distance = focal
        ob = obj(label, data, album)
        ob.location = eye
        ob.rotation_mode = "QUATERNION"
        for delta in [-1, 0, 1] if car else [0]:
            target = aim.copy()
            if car:
                target += pose.velocity * (pan * delta / scene.render.fps)
            ob.rotation_quaternion = (target - eye).to_track_quat("-Z", "Y")
            if car:
                ob.keyframe_insert(data_path="rotation_quaternion", frame=frame + delta)
        ob["Photo number"] = ident
        ob["Exposure frame"] = frame
        ob["Camera station m"] = origin[0]
        if car:
            ob["Car station m"] = station
        marker = scene.timeline_markers.new(label, frame=frame)
        marker.camera = ob
        cameras.append(ob)
        log(label, "D", round(focal, 2), "eye", eye, "target", aim)
    scene.frame_start = 10
    scene.frame_end = len(cameras) * 10
    scene.frame_step = 10
    scene.camera = cameras[0]
    scene.frame_set(10)
    return cameras
