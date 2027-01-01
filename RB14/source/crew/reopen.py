"""Confirm the actual packed Blender files, then sweep the driver controls.
Use Blender --disable-autoexec -b RB14/RB14.blend -P RB14/source/crew/reopen.py
"""
import bpy, os, numpy as np, json
from pathlib import Path
from hashlib import sha256
from math import atan, radians, degrees
from mathutils import Vector as V

ROOT=Path(__file__).resolve().parents[2]
variant=Path(bpy.data.filepath).stem
assert variant in ("RB14","RB14D")
scene=bpy.context.scene
groups={o.name:o for o in scene.objects if o.type=="EMPTY"}
root=groups["RB14"]
def convert(p):return p[0],-p[2],p[1]
def shader(key):
    return next(n for n in bpy.data.materials[key].node_tree.nodes if n.type=="BSDF_PRINCIPLED")
num="03" if variant=="RB14D" else "33"
result={"car":variant,"files":{},"groups":{},"drivers":0,"shape_keys":0,"triangles":0,"meshes":0}
for k in ["Glove","Glove_N","Glove_R",f"Arai-{num}",f"Suit-{num}",f"Suit-{num}_N",f"Suit-{num}_R","RB14-controls",f"lcd-{num}"]:
    name=k+".png"
    source=ROOT/"crew/maps"/name
    key=bpy.data.images[name]
    assert key.packed_file is not None,name
    digest=sha256(bytes(key.packed_file.data)).hexdigest()
    assert digest==sha256(source.read_bytes()).hexdigest(),name
    result["files"][name]={"width":key.size[0],"height":key.size[1],"sha256":digest}
opposite="33" if num=="03" else "03"
assert f"Arai-{opposite}.png" not in bpy.data.images
for name in ("Rack","LCD","Helmet","Pilot","HandL","HandR","SleeveL","SleeveR","PaddleL","PaddleR","ClutchL","ClutchR","DRSPaddleL","DRSPaddleR","PedalL","PedalR","AnkleL","AnkleR",*[f"Rev{i:02d}" for i in range(15)]):
    result["groups"][name]=groups[name].parent.name
for obj in scene.objects:
    owner=obj.parent
    while owner and owner.name!="SeatFrame":owner=owner.parent
    if not owner:continue
    if obj.animation_data:result["drivers"]+=len(obj.animation_data.drivers)
    if obj.type!="MESH":continue
    result["meshes"]+=1
    result["triangles"]+=len(obj.data.loop_triangles)
    if obj.data.shape_keys:
        assert obj.data.shape_keys.animation_data is not None
        result["shape_keys"]+=len(obj.data.shape_keys.key_blocks)-1
        result["drivers"]+=len(obj.data.shape_keys.animation_data.drivers)
    if any(n.type=="TEX_IMAGE" for m in obj.data.materials if m.node_tree for n in m.node_tree.nodes):
        assert obj.data.uv_layers.active,obj.name
assert result["shape_keys"]>=400
assert len([o for o in scene.objects if o.name.startswith("Clutch • leather contact")])==2
(ROOT/"crew/checks"/(variant+"-packed.json")).write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
print("COCKPIT ARCHIVE",variant,result["meshes"],result["shape_keys"],result["triangles"],flush=True)
f=Path(__file__).with_name("clearance.py")
exec(compile(f.read_text(),str(f),"exec"),globals())

