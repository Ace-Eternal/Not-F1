from studio import *


def make_cameras(col):
    r = np.load(work / "pavement.npz")
    v = r["v"]
    s = r["s"]
    d = r["d"]

    def point(st, dd, up):
        k = np.argmin(abs(st - s))
        return Vector([np.interp(dd, d[k], a) for a in v[k].T]) + Vector((0, 0, up))

    def add(name, eye, aim, lens=40, roll=0, ortho=None, aperture=0.0):
        data = bpy.data.cameras.new(name)
        data.lens = lens
        data.clip_end = 1400
        data.clip_start = 0.035
        ob = obj(name, data, col)
        ob.location = eye
        if ortho:
            data.type = "ORTHO"
            data.ortho_scale = ortho
        if aperture:
            data.dof.use_dof = True
            data.dof.aperture_fstop = aperture
            data.dof.aperture_blades = 9
            data.dof.focus_distance = (Vector(aim) - ob.location).length
        q = (Vector(aim) - ob.location).to_track_quat("-Z", "Y")
        ob.rotation_euler = (q.to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_euler()
        return ob

    def rail_lens(st):
        path = np.load(work / "rails.npz")["outer"]
        p = np.asarray(point(st, np.interp(st, s, r["right"]), 0))
        from hardware import frame

        _, path, _, _ = frame(path, 2.0)
        k = int(np.linalg.norm(path[::2, :2] - p[:2], axis=1).argmin()) * 2
        t = Vector(path[k + 1] - path[k - 1]).normalized()
        normal = Vector((-t.y, t.x, 0.0))
        if normal.dot(Vector(p - path[k])) < 0:
            normal.negate()
        target = Vector(path[k]) + Vector((0, 0, -0.40))
        return target - t * 1.52 + normal * 1.12 + Vector((0, 0, 0.216)), target

    cams = [
        add("01  •  Caracciola   |   overview", (4, -105, 96), (5, 1, 2), 31),
        add(
            "02  •  Entry   |   approaching the concrete", point(200, 1.32, 1.22), point(227, 0.48, 1.24), 24
        ),
        add("03  •  Banking   |   inside the bowl", point(243, -1.34, 1.39), point(257, 1.54, 0.42), 23, 0),
        add("04  •  Infield   |   across the apex", (37, 62, 34), (-18, -9, 1.5), 38),
        add("05  •  Exit   |   uphill shoulder", point(322, -0.08, 1.5), point(348, 2.15, 1.83), 25),
        add("06  •  Plan   |   north up", (6.4, 3, 168), (6.4, 3, 0), ortho=204.8),
        add("07  •  Trackside   |   lower lip", point(221, -2.91, 0.57), point(238, -0.34, 1.16), 26),
        add("08  •  Approach   |   red and white", point(162, -1.35, 1.28), point(198, 0.2, 1.9), 32),
        add(
            "09  •  Section 17/18   |   bitumen & aggregate",
            point(268.17, -2.35, 0.48),
            point(268.93, -1.69, 0.002),
            39,
            aperture=10,
        ),
        add("10  •  Steel   |   folded profiles", *rail_lens(224), 43, aperture=6.3),
        add(
            "11  •  Asphalt   |   approach & chalk", point(179.3, -2.35, 1.94), point(188.4, -0.55, 0.07), 30
        ),
        add("12  •  Apex   |   from the high side", point(269, 7.4, 1.3), point(291, -1.35, 0.82), 30),
    ]
    scene.camera = cams[0]
    for i, cam in enumerate(cams):
        marker = scene.timeline_markers.new(cam.name, frame=i + 1)
        marker.camera = cam
    scene.frame_start = 1
    scene.frame_end = len(cams)
    scene.frame_set(1)
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            view = area.spaces.active
            view.clip_end = 1600
            view.region_3d.view_distance = 106
            view.region_3d.view_location = (1, 3, 2)
            view.region_3d.view_perspective = "CAMERA"
            view.region_3d.view_camera_zoom = 10
            view.overlay.show_overlays = False
            view.shading.color_type = "MATERIAL"
            view.shading.show_cavity = True
            view.shading.cavity_type = "WORLD"
            view.shading.show_shadows = True
    return cams
