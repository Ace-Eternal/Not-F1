"""Extend the HD guardrail material in-place, preserving all surveyed positions."""

import numpy as np
from studio import bpy, work, make, plug, uvmap, channels, op, bump, mult, remap, tidy, log


def apply(scene):
    m = bpy.data.materials["Karussell / weathered hot-dip zinc"]
    nt = m.node_tree
    if "Thermal zinc • wear" in nt.nodes:
        return
    count = 0
    for ob in scene.objects:
        if ob.type != "MESH" or not ob.name[-1:].isdigit() or " • beam " not in ob.name:
            continue
        geo = ob.data
        orig = geo.uv_layers.get("Rolled")
        if orig is None:
            continue
        coords = np.zeros((len(orig.data), 2), "f")
        orig.data.foreach_get("uv", coords.ravel())
        coords[:, 0] /= 16
        coords[:, 1] = (int(ob.name[-1]) - 1 + 0.014 + 0.972 * coords[:, 1]) / 3.0
        uv = geo.uv_layers.new(name="Oxidation • 16m")
        uv.data.foreach_set("uv", coords.ravel())
        count += 1
    assert count == 9, count
    tex = make(nt, "ShaderNodeTexImage", name="Thermal zinc • wear")
    tex.image = bpy.data.images.load(str(work / "photographic/steel/zinc.png"), check_existing=True)
    tex.image.colorspace_settings.name = "Non-Color"
    tex.image.alpha_mode = "CHANNEL_PACKED"
    tex.image.pack()
    plug(nt, uvmap(nt, "Oxidation • 16m"), tex.inputs[0])
    value, oxide, pits = channels(nt, tex.outputs[0])
    p = next(a for a in nt.nodes if a.type == "BSDF_PRINCIPLED")
    color, rough, metal, normal = [
        p.inputs[name].links[0].from_socket for name in ["Base Color", "Roughness", "Metallic", "Normal"]
    ]
    color = mult(nt, color, remap(nt, value, 0.04, 0.87, 0.13, 1.40))
    color = mult(nt, color, (0.584, 0.334, 0.128), remap(nt, oxide, 0.08, 0.84, 0, 0.84))
    plug(nt, color, p.inputs["Base Color"])
    plug(nt, op(nt, "ADD", rough, remap(nt, pits, 0.035, 0.945, -0.115, 0.181)), p.inputs["Roughness"])
    plug(nt, op(nt, "MULTIPLY", metal, remap(nt, oxide, 0.01, 0.69, 1.0, 0.25)), p.inputs["Metallic"])
    plug(nt, bump(nt, tex.outputs["Alpha"], 0.55, 0.00175, normal), p.inputs["Normal"])
    tidy(nt)
    log("Steel", count, "courses")
