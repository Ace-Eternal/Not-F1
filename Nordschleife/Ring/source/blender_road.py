"""Build the full road in metre coordinates while retaining the original Karussell assets.

The shared ribbon uses 123 columns per station; a section boundary duplicates a
row, never a face. The two coincident T13 stations are handled in the same way.
"""

import itertools
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

BASE = Path(__file__).resolve().parents[1]
WORK = BASE / "work"
STUDIO = WORK / "studio"
KAR = BASE.parent / "Karussell"
ORIGIN = (355000.0, 5580000.0, 480.0)
SHIFT = np.array([1783.2, 1925.4, 75.0])
LAP = 20832.0
M = 123


def log(*text):
    print("[Nordschleife]", *text, flush=True)


def get(data, key, shape, dtype="f"):
    a = np.empty(shape, dtype)
    data.foreach_get(key, a.ravel())
    return a


def put(data, key, a, dtype="f"):
    data.foreach_set(key, np.ascontiguousarray(a, dtype=dtype).ravel())


def group(parent, name):
    coll = bpy.data.collections.new(name)
    parent.children.link(coll)
    return coll


def attribute(mesh, name, kind, domain, data, field="value", fmt="f"):
    attr = mesh.attributes.get(name) or mesh.attributes.new(name, kind, domain)
    put(attr.data, field, data, fmt)


def unit(p):
    return p / np.maximum(1.0e-16, np.linalg.norm(p, axis=-1, keepdims=True))


class Ribbon:
    """All station conversions are derived from the files used by the browser."""

    def __init__(self, src):
        self.src = Path(src)
        with np.load(self.src) as raw:
            self.s = raw["s"].astype(float)
            self.v = raw["v"]
            self.d = raw["d"]
            self.style = raw["style"]
            self.q = raw["q"].astype(float)
            self.metric = float(raw["metric"][-1]) if "metric" in raw else None
            self.joints = raw["joints"]
            self.little = raw["littleJoints"]
            self.ks = raw.get("ks", None)
            self.left, self.right, self.ci, self.co = [raw[k] for k in ("left", "right", "ci", "co")]
        n = len(self.s)
        if self.v.shape != (n, M, 3) or self.style.shape != (n - 1, M - 1, 4):
            raise ValueError("Wrong number of vertices or face colours in the survey ribbon")
        if not (self.s[0] == 0.0 and self.s[-1] == LAP and np.all(np.diff(self.s) > 0)):
            raise ValueError("The ribbon must span 0..20,832 m monotonically")
        if not (np.isfinite(self.v).all() and np.abs(self.v[0] - self.v[-1]).max() < 0.0005):
            raise ValueError("Invalid loop closure at T13")
        if self.style[:, :, 3].max() > 6:
            raise ValueError("Unknown pavement material")
        self.phase = (self.q - self.q[0]) % LAP
        self.phase[-1] = LAP
        if np.any(np.diff(self.phase) <= 0):
            raise ValueError("Unexpected OSM station order")
        self.ways = json.loads((BASE / "source/manifests/segments.json").read_text())["ways"]
        self.basis = unit(self.v[:, -1, :2] - self.v[:, 0, :2]).astype(float)
        self.zero = self.v[:, 0, :2] - self.basis * self.d[:, :1]
        self.k0 = self.k1 = None

    def at_q(self, q):
        return float(np.interp((q - self.q[0]) % LAP, self.phase, self.s))

    def at_k(self, ks):
        rows = slice(self.k0, self.k1 + 1)
        return float(np.interp(ks, self.ks[rows], self.s[rows]))

    def title(self, s):
        q = (np.interp(s % LAP, self.s, self.phase) + self.q[0]) % LAP
        # OSM indexing starts at Breidscheid. route.py uses 12,830 m as q=0.
        length = self.ways[-1]["end"]
        osm = (q * length / LAP + 12830.0) % length
        for f in self.ways:
            if f["begin"] <= osm < f["end"]:
                return f["name"] or ("Brücke" if f["bridge"] else "Nordschleife")
        return "Nordschleife"

    def pose(self, station, offset, height=0.0):
        """Survey interpolation with short extrapolation at trackside camera positions."""
        s = station % LAP
        i = min(len(self.s) - 2, np.searchsorted(self.s, s, side="right") - 1)
        f = (s - self.s[i]) / (self.s[i + 1] - self.s[i])
        xy = (1 - f) * (self.zero[i] + offset * self.basis[i]) + f * (
            self.zero[i + 1] + offset * self.basis[i + 1]
        )
        z = (1 - f) * np.interp(offset, self.d[i], self.v[i, :, 2]) + f * np.interp(
            offset, self.d[i + 1], self.v[i + 1, :, 2]
        )
        return Vector((xy[0], xy[1], z + height))

    def middle(self, s):
        return 0.5 * np.interp(s % LAP, self.s, self.left + self.right)

    def preserve_karussell(self, ob):
        """Retain the local coordinate system and UVs of the approved plate."""
        m = ob.data
        v = get(m.vertices, "co", (len(m.vertices) // M, M, 3))
        if self.ks is None:
            # Only the layout prototype lacks the original station column.
            self.ks = np.full(len(self.s), -1.0)
            start = np.argmin(np.linalg.norm(self.v[:, 22] - v[0, 22] - SHIFT, axis=1))
            self.ks[start : start + len(v)] = get(m.attributes["Station m"].data, "value", v.shape[:2])[:, 0]
        ix = np.where(self.ks >= 0)[0]
        if len(ix) != len(v) or np.any(np.diff(ix) != 1):
            raise ValueError(f"Expected {len(v)} original Karussell rows, received {len(ix)}")
        self.k0 = int(ix[0])
        self.k1 = int(ix[-1])
        err = float(np.abs(self.v[ix] - SHIFT - v).max())
        if err > 0.001:
            raise ValueError(f"The original Karussell survey differs from this ribbon by {err:.6f} m")
        ids = get(m.polygons, "material_index", (len(v) - 1, M - 1), "i")
        if not np.array_equal(ids, self.style[ix[:-1], :, 3]):
            raise ValueError("Material assignments in the local Karussell block differ")
        # The original materials reference local Station m. A second attribute
        # gives every packet the same continuous station coordinate around T13.
        attribute(m, "Lap station m", "FLOAT", "POINT", np.repeat(self.s[ix], M))
        ob["Survey begin"] = self.k0
        ob["Survey end"] = self.k1
        ob["Start m"] = float(self.s[self.k0])
        ob["End m"] = float(self.s[self.k1])
        ob["Segment"] = "Caracciola-Karussell"
        ob["Local station origin"] = "Original survey at 10–516 m. Use Lap station m for the full lap."
        log("Original Karussell", len(ix), "rows", round(err * 1000, 4), "mm source residual")


def image_set(art, draft):
    """The atlas channels are masks, with sRGB conversion disabled."""
    result = {}
    for original, name in [("paint.png", "marks"), ("patina.png", "patina"), ("traffic.png", "traffic")]:
        path = art / (name + ".png")
        if path.exists():
            im = bpy.data.images.load(str(path), check_existing=False)
            im.name = "Nordschleife / " + name
            im.colorspace_settings.name = "Non-Color"
            im.pack()
        elif draft:
            # No old road lettering on the draft outside its surveyed location.
            col = {"marks": (0, 0, 0, 1), "patina": (0, 0, 0, 1), "traffic": (0.04, 0.52, 0.19, 1)}[name]
            im = bpy.data.images.new("Draft / " + name, width=8, height=8)
            im.generated_color = col
            im.colorspace_settings.name = "Non-Color"
            im.pack()
        else:
            raise FileNotFoundError(path)
        assert im.packed_file or (draft and im.source == "GENERATED")
        result[original] = im
    assert all(min(im.size) > 0 for im in result.values())
    return result


def timing_stripe(tree, texture):
    """Blend the surveyed T13 line into the existing worn white paint channel."""
    src = next(link.to_node for link in texture.outputs[0].links if link.to_node.type == "SEPARATE_COLOR")
    red = src.outputs[0]
    targets = [link.to_socket for link in red.links]
    if not targets:
        raise ValueError("T13 paint source has no connection")
    x, y = src.location

    def extra(kind, step):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location = (x - 840.0 + 210 * step, y - 350.0)
        return n

    station = extra("Attribute", 0)
    station.attribute_name = "Lap station m"
    centred = extra("Math", 1)
    centred.operation = "SUBTRACT"
    centred.inputs[1].default_value = LAP / 2
    absolute = extra("Math", 2)
    absolute.operation = "ABSOLUTE"
    stripe = extra("MapRange", 3)
    stripe.interpolation_type = "SMOOTHSTEP"
    stripe.inputs[1].default_value = LAP / 2 - 0.139
    stripe.inputs[2].default_value = LAP / 2 - 0.105
    join = extra("Math", 4)
    join.operation = "MAXIMUM"
    join.label = "T13  /  Timing stripe"
    connect = tree.links.new
    connect(station.outputs["Fac"], centred.inputs[0])
    connect(centred.outputs[0], absolute.inputs[0])
    connect(absolute.outputs[0], stripe.inputs[0])
    connect(stripe.outputs[0], join.inputs[1])
    connect(red, join.inputs[0])
    for socket in targets:
        connect(join.outputs[0], socket)


def palette(template, images):
    # Reuse all material nodes, normal strengths, dielectric parameters and
    # actual high frequency scans from the photographic Blender file.
    mats = []
    for i, old in enumerate(template.data.materials):
        mat = old.copy()
        mat.name = "Nordschleife / " + old.name
        nodes = mat.node_tree.nodes
        links = mat.node_tree.links
        for n in list(nodes):
            if n.type == "TEX_IMAGE" and n.image and n.image.name in images:
                key = n.image.name
                n.image = images[key]
                n.extension = "EXTEND"
                if key == "paint.png" and i == 0:
                    timing_stripe(mat.node_tree, n)
                if key == "traffic.png":
                    uv = next((x for x in nodes if x.type == "UVMAP" and x.uv_map == "Scuffs"), None)
                    if uv is None:
                        uv = nodes.new("ShaderNodeUVMap")
                        uv.uv_map = "Scuffs"
                        uv.location = n.location.x - 340, n.location.y
                    links.new(uv.outputs[0], n.inputs["Vector"])
            if n.type == "ATTRIBUTE" and n.attribute_name == "Station m":
                # The original graph uses 204..345 to fade the concrete bead.
                n.attribute_name = "Concrete zone"
            if n.type == "VERTEX_COLOR" and n.layer_name == "Tint":
                # A single linear tint per polygon is sufficient. Storing the
                # same colour on all four corners would quadruple that memory.
                src = nodes.new("ShaderNodeAttribute")
                src.attribute_name = "Face tint"
                src.location = n.location
                for link in list(n.outputs[0].links):
                    links.new(src.outputs["Color"], link.to_socket)
                nodes.remove(n)
        mats.append(mat)
    return mats


def corner_uv(mesh, name, p):
    layer = mesh.uv_layers.new(name=name, do_init=False)
    put(layer.data, "uv", p)


def normal_frame(r, start, stop):
    """Use the same adjacent stations on either side of a mesh partition."""
    keys = np.arange(start, stop + 1)
    a = r.v[start : stop + 1]
    along = r.v[(keys + 1) % (len(r.s) - 1)] - r.v[(keys - 1) % (len(r.s) - 1)]
    lateral = np.empty_like(a)
    lateral[:, 1:-1] = a[:, 2:] - a[:, :-2]
    lateral[:, 0] = a[:, 1] - a[:, 0]
    lateral[:, -1] = a[:, -1] - a[:, -2]
    return unit(np.cross(lateral, along))


def mesh_packet(r, target, palette, start, stop, ground):
    s = r.s[start : stop + 1]
    d = r.d[start : stop + 1]
    v = r.v[start : stop + 1]
    labels = r.style[start:stop]
    n = len(s)
    indices = np.arange(n * M, dtype="i").reshape(n, M)[:-1, :-1].reshape(-1, 1)
    quad = indices + np.array([0, 1, M + 1, M], dtype="i")
    centre = (s[:-1] + s[1:]) * 0.5
    material = labels[:, :, 3]
    name = f"{s[0] * 0.001:06.3f} km  ·  {r.title(0.5 * (s[0] + s[-1]))}"
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(n * M)
    # Integer origins on a 64 m grid preserve fine offsets within the packet.
    # All world-space shared endpoints round to the identical float coordinate.
    origin = np.rint(v.reshape(-1, 3).mean(axis=0) / 64) * 64
    put(mesh.vertices, "co", v - origin)
    mesh.loops.add(quad.size)
    mesh.polygons.add(len(quad))
    put(mesh.loops, "vertex_index", quad, "i")
    put(mesh.polygons, "loop_start", np.arange(0, quad.size, 4, dtype="i"), "i")
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quad), dtype=bool))
    for mat in palette:
        mesh.materials.append(mat)
    put(mesh.polygons, "material_index", material, "i")
    # Corner interpolation is intentional for the discontinuity at each 1 km.
    S = np.broadcast_to(s[:, None], (len(s), M))
    met = np.stack((S, -d), axis=2).reshape(-1, 2)
    p = met[quad]
    corner_uv(mesh, "Metres", p)
    section = np.repeat(np.floor(centre / 1000), M - 1)[:, None]
    atlas = np.empty_like(p)
    atlas[:, :, 0] = (p[:, :, 0] - section * 1000.0 + 12.0) / 1024.0
    atlas[:, :, 1] = (section + (12.0 - p[:, :, 1]) / 24.0) / 21.0
    if atlas.min() < 0 or atlas.max() > 1:
        raise ValueError(f"Atlas coordinate outside the supplied grid in {name}")
    corner_uv(mesh, "Scuffs", atlas)
    exposure = np.stack((0.5 + 0.45 * np.sin(S * 0.00482), (d + 8.0) / 20.0), axis=2)
    corner_uv(mesh, "Exposure", exposure.reshape(-1, 2)[quad])
    if ground is not None and np.any(material == 6):
        uv = ground(v)
        corner_uv(mesh, "Ground", uv.reshape(-1, 2)[quad])
    mesh.uv_layers["Metres"].active_render = True
    mesh.uv_layers.active = mesh.uv_layers["Metres"]
    attribute(mesh, "Face tint", "FLOAT_VECTOR", "FACE", labels[:, :, :3].astype("f") / 110.0, "vector")
    attribute(mesh, "Lap station m", "FLOAT", "POINT", S)
    attribute(mesh, "Offset m", "FLOAT", "POINT", d)
    rows = np.broadcast_to(np.arange(M, dtype="f"), (len(s), M)).copy()
    little = r.little
    slab = (material == 1) | (material == 4)
    full = slab[:, 53]
    half = slab[:, 37] & ~full
    short = np.r_[half, False] | np.r_[False, half]
    # Keep the original graph's 22..54 band at the correct physical width
    # where the Klein-Karussell narrows from 32 to 16 transverse cells.
    rows[short] = np.interp(rows[short], [0, 22, 38, 91, 122], [0, 22, 54, 91, 122])
    attribute(mesh, "Road column", "FLOAT", "POINT", rows)
    joint = np.abs(s[:, None] - little).min(axis=1)
    attribute(mesh, "Joint distance", "FLOAT", "POINT", np.repeat(np.minimum(joint, 50.0), M))
    ring = np.any(slab, axis=1)
    if ring.any():
        cast = np.searchsorted(little, centre)
        attribute(mesh, "Slab index", "INT", "FACE", np.where(slab, cast[:, None], 0), "value", "i")
        enabled = np.r_[ring, False] | np.r_[False, ring]
        attribute(mesh, "Concrete zone", "FLOAT", "POINT", np.repeat(260.0 * enabled, M))
    mesh.update(calc_edges=True)
    # Blender can compute interior normals. Override only the two boundary rows
    # so the uncut ribbon's tangent is available for both neighbouring objects.
    normals = np.zeros_like(v, dtype="f")
    normals[[0, -1]] = normal_frame(r, start, stop)[[0, -1]]
    mesh.normals_split_custom_set_from_vertices(normals.reshape(-1, 3))
    ob = bpy.data.objects.new(name, mesh)
    target.objects.link(ob)
    ob.location = Vector(origin)
    ob["Survey begin"] = int(start)
    ob["Survey end"] = int(stop)
    ob["Start m"] = float(s[0])
    ob["End m"] = float(s[-1])
    ob["Segment"] = r.title(0.5 * (s[0] + s[-1]))
    ob["shape"] = (n, M)
    return ob


def make_road(scene, r, template, art, draft=False, ground=None):
    if r.k0 is None:
        r.preserve_karussell(template)
    root = group(scene.collection, "11   /   Nordschleife  ·  pavement 0–20,832 m")
    mats = palette(template, image_set(art, draft))
    start = r.k0
    stop = r.k1
    cuts = np.searchsorted(r.s, np.arange(500, LAP, 500))
    # Avoid short slivers on either side of the original survey.
    cuts = [int(i) for i in cuts if r.s[i] < r.s[start] - 120 or r.s[i] > r.s[stop] + 120]
    cuts = sorted({0, *cuts, start, stop, len(r.s) - 1})
    packets = []
    groups = {}
    for a, b in itertools.pairwise(cuts):
        chunk = int(r.s[a] // 2500)
        if chunk not in groups:
            groups[chunk] = group(root, f"Section {chunk + 1:02d}  /  {r.s[a] / 1000:06.3f} km")
        if a == start:
            assert b == stop
            groups[chunk].objects.link(template)
            for c in list(template.users_collection):
                if c != groups[chunk]:
                    c.objects.unlink(template)
            ob = template
        else:
            ob = mesh_packet(r, groups[chunk], mats, a, b, ground)
        packets.append(ob)
        if len(packets) % 8 == 0:
            log("Road packet", len(packets), "ends at", round(float(r.s[b]), 3))
    scene["Pavement sections"] = len(packets)
    scene["Ribbon rows"] = len(r.s)
    scene["Nominal lap m"] = LAP
    scene["Measured Karussell start m"] = float(r.s[start])
    scene["Measured Karussell end m"] = float(r.s[stop])
    return packets
