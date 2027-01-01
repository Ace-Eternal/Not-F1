"""Pack key photographs into the Blender file and retain a dedicated 3D workspace."""

import os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import bpy, scene, base, log

album = base / "previews/Photo"
windows = bpy.context.window_manager.windows
window = bpy.context.window
window.workspace.name = "赛道摄影"
spaces = bpy.data.workspaces
model = spaces["Modeling"]
model.name = "三维场景"
model.object_mode = "OBJECT"


def image_editor(screen, photo, title):
    img = bpy.data.images.load(str(photo), check_existing=False)
    img.name = title
    img.use_fake_user = True
    img.use_view_as_render = False
    img.pack()
    assert img.packed_file and img.size[0] > 0
    area = max(screen.areas, key=lambda x: x.width * x.height)
    area.type = "IMAGE_EDITOR"
    space = area.spaces.active
    space.ui_mode = "VIEW"
    space.image = img
    space.show_region_toolbar = False
    space.show_region_ui = False
    space.overlay.show_overlays = False
    space.use_image_pin = True
    region = next(r for r in area.regions if r.type == "WINDOW")
    if screen == window.screen:
        with bpy.context.temp_override(window=window, area=area, region=region):
            bpy.ops.image.view_all(fit_view=True)
    log("Packed plate", img.name, tuple(img.size))
    return img


first, second = [album / f"Karussell-{i:02d}.png" for i in (1, 2)]
if os.getenv("TEST_LAYOUT"):
    first = base / "work/photographic/finalLens/Shot-11.png"
    second = base / "work/photographic/finalLens/Shot-28.png"
lead = image_editor(window.screen, first, "010   /   迎面入弯  •  Cycles")
rendering = spaces["Rendering"]
rendering.name = "路面细节"
second_photo = image_editor(rendering.screens[0], second, "020   /   混凝土槽  •  Cycles")
# Keep camera inspection independent of the image editor. Workbench is used
# only for editability. The saved images are the actual full-res Cycles files.
for area in model.screens[0].areas:
    if area.type == "VIEW_3D":
        view = area.spaces.active
        view.use_local_camera = False
        view.camera = scene.camera
        view.clip_start = 0.035
        view.clip_end = 2200.0
        view.shading.type = "SOLID"
        view.shading.color_type = "TEXTURE"
        view.shading.show_cavity = True
        view.overlay.show_overlays = False
        view.region_3d.view_perspective = "CAMERA"
        view.region_3d.view_camera_zoom = 4
scene.frame_set(10)
scene.render.filepath = "//previews/Photo/Manual-"
scene.render.use_persistent_data = False
scene["查看说明"] = (
    "赛道摄影和路面细节显示工程内嵌的两张 Cycles 成图。三维场景可编辑。第 10、20 至 90 帧为九个独立机位，F12 渲染当前机位。"
)
info = bpy.data.texts.new("Karussell  ·  使用说明")
info.write(scene["查看说明"] + "\n\n")
for marker in sorted(scene.timeline_markers, key=lambda x: x.frame):
    info.write(marker.name + "\n")
info.write("\n1 Blender unit = 1 metre\n\n")
info.write((base / "README.md").read_text())
info.write("\n\n")
info.write((base.parents[1] / "SF26/CREDITS.md").read_text())
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version = 0
dst = base / ("work/photographic/screens.blend" if os.getenv("TEST_LAYOUT") else "Karussell-Photo.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
