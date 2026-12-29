from pathlib import Path
import sys, os

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *

if not bpy.app.background:
    raise RuntimeError("Use a new background Blender session.")
bpy.ops.wm.read_factory_settings(use_empty=True)
import studio

studio.scene = scene = bpy.context.scene
from surfaces import make_site
from cameras import make_cameras

scene.name = "Karussell    /    Nordschleife"
settings()
sun()
road = collection("01   /   Track • concrete, asphalt, kerbs")
land = collection("02   /   Terrain • laser surface")
steelwork = collection("03   /   Crash barriers & fencing")
trees = collection("04   /   Forest • laser canopy")
ground = collection("05   /   Grasses & undergrowth")
cams = collection("06   /   Views • frames 1–12")
make_site(road, land)
from edge import seams, sealant

seams(road)
sealant(road)
parts = os.getenv("K_PARTS", "steel forest grass")
if "steel" in parts:
    import hardware

    hardware.build(steelwork)
if "forest" in parts:
    import woodland

    woodland.build(trees, ground, "grass" in parts)
    if "grass" in parts:
        import understory

        understory.build(trees, ground)
make_cameras(cams)
daylight_air()
# Colour keys keep the native solid viewport navigable even before shader compilation.
for m in bpy.data.materials:
    k = m.name.lower()
    if any(w in k for w in ("leaves", "twig", "sprays", "shrub", "fern", "grass_")):
        m.diffuse_color = (0.065, 0.171, 0.041, 1)
    elif "bark" in k or "trunk" in k or "branch" in k:
        m.diffuse_color = (0.163, 0.097, 0.04, 1)
    elif "steel" in k:
        m.diffuse_color = (0.409, 0.435, 0.446, 1)
    elif "volcanic" in k:
        m.diffuse_color = (0.15, 0.22, 0.066, 1)
    elif "worn kerb" in k:
        m.diffuse_color = (0.57, 0.11, 0.065, 1)
    elif "exposed aggregate" in k:
        m.diffuse_color = (0.5, 0.478, 0.412, 1)
    elif "dense asphalt" in k:
        m.diffuse_color = (0.07, 0.073, 0.078, 1)

if (base / "README.md").exists():
    note = bpy.data.texts.new("READ ME  |  Karussell")
    note.write((base / "README.md").read_text())
log("Packing", len(bpy.data.objects))
bpy.ops.file.pack_all()
dst = base / os.environ.get("K_FILE", "Karussell-HD.blend")
bpy.ops.wm.save_as_mainfile(filepath=str(dst), compress=True)
log("saved", dst)
