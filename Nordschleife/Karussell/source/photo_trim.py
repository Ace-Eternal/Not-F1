"""In-scene material finishes for the locally appended SF-26.

Use apply(rig) after photocar.attach. The original paint, transfer and fibre
maps remain connected. The auxiliary rubber data is procedural and packed
in this Blender scene, and requires no files or Python scripts on reopening.
"""

import bpy
import numpy as np


def _smooth(a):
    a = np.clip(a, 0, 1)
    return a * a * (3 - 2 * a)


def _pickup(rng, scores, count, short=False):
    """Deposit curved, tapered rubber fragments in the high-shear regions."""
    h, w = scores.shape
    result = np.zeros_like(scores)
    # Offer points to a deposition mask. A patch that already holds rubber
    # catches further fragments. Sparse flecks remain in the swept centre.
    i = rng.integers(0, w, count)
    j = rng.integers(0, h, count)
    keep = rng.random(count) < scores[j, i]
    i, j = i[keep], j[keep]
    dx = np.arange(-6 if short else -19, 7 if short else 20, dtype="f")[None, None, :]
    dy = np.arange(-5 if short else -14, 6 if short else 15, dtype="f")[None, :, None]
    for a in range(0, len(i), 240):
        x = i[a : a + 240, None, None]
        y = j[a : a + 240, None, None]
        rnd = lambda lo, hi: rng.uniform(lo, hi, x.shape).astype("f")
        length = rnd(1, 5) if short else 3 + 14 * rnd(0, 1) ** 2
        breadth = rnd(0.55, 1.8) if short else rnd(1.1, 3.7)
        s = np.sin(x * (np.pi * 6 / w)).astype("f")
        slope = np.sign(y - h / 2) * rnd(0.05, 0.5) + 0.15 * s + rnd(-0.19, 0.19)
        t = dx / length
        arc = slope * dx + rnd(-0.6, 0.6) * breadth * (1 - t * t)
        v = (dy - arc) / (breadth * (1 + t * 0.28).clip(0.4, 2))
        blob = np.maximum(0, 1 - t * t - v * v)
        stamps = blob * rnd(0.45, 1) * (1 + 0.24 * np.sin(rnd(0, 6) + dx * rnd(0.5, 2)))
        sel = stamps > 0
        n, b, c = np.nonzero(sel)
        np.maximum.at(
            result,
            ((y[n, 0, 0] + b - dy.size // 2) % h, (x[n, 0, 0] + c - dx.size // 2) % w),
            stamps[sel],
        )
    return result


def _rubber_data():
    # Existing tyre UVs measure U around the 2.247 m circumference and V
    # across the meridian. All scars run in this moving wheel coordinate system.
    h, w = 512, 4096
    rng = np.random.default_rng(14826)
    u = np.arange(w, dtype="f")[None, :] / w
    v = (np.arange(h, dtype="f")[:, None] + 0.5) / h

    def field(nx, ny, bend=0):
        x, y = u * nx, (v + bend) * ny
        grid = rng.random((ny, nx), dtype=np.float32) * 2 - 1
        ix, iy = np.floor(x).astype("i"), np.floor(y).astype("i")
        a, b = _smooth(x - ix), _smooth(y - iy)

        def line(row):
            return grid[row % ny, ix] * (1 - a) + grid[row % ny, (ix + 1) % nx] * a

        return (line(iy) * (1 - b) + line(iy + 1) * b).astype("f")

    # A swept centre, slightly skewed load bands, and two rough shoulders.
    # The same maps wrap all four wheels with the native SF-26 UV offsets.
    warp = 0.016 * field(7, 4) + 0.004 * field(41, 11)
    width = np.abs(v * 2 - 1 + warp)
    shoulder = _smooth((width - 0.53) / 0.34)
    edge = _smooth((width - 0.93) / 0.07)
    belt = field(3, 33, warp * 0.65) * 0.63 + field(8, 78, warp * 0.37) * 0.37
    rub = field(18, 10, warp) * 0.68 + field(52, 27, warp) * 0.32
    streak = field(37, 175, warp * 0.24) * 0.6 + field(93, 330, warp * 0.19) * 0.4
    stipple = field(810, 154, warp * 0.14) * 0.69 + field(1450, 295) * 0.31
    # Occasional torn ridges and balls of hot rubber embedded in rough patches.
    deposits = _smooth(0.33 + 0.66 * shoulder + 0.52 * rub + 0.32 * belt - 0.42 * edge)
    curls = _pickup(rng, 0.034 + 0.57 * deposits**2, 15700)
    crumb = _pickup(rng, 0.11 + 0.77 * deposits, 48900, short=True)
    tear = np.maximum(curls, crumb * 0.76)
    scuff = _smooth((streak + 0.33 * belt - 0.27) * 2.3) * (0.15 + 0.85 * deposits)
    grain = rng.random((h, w), dtype=np.float32) - 0.5
    # R gives the micro-profile, G the roughness and B the reflectance scale.
    rgb = np.empty((h, w, 4), dtype="f")
    rgb[:, :, 0] = 0.29 + 0.037 * grain + 0.07 * stipple + 0.06 * streak + 0.59 * tear - 0.10 * scuff
    rgb[:, :, 1] = (
        0.408 + 0.09 * belt + 0.08 * rub + 0.10 * streak + 0.102 * shoulder + 0.17 * scuff + 0.23 * tear
    )
    rgb[:, :, 2] = (
        0.44
        + 0.16 * belt
        + 0.095 * rub
        + 0.099 * streak
        + 0.079 * stipple
        + 0.139 * shoulder
        + 0.32 * scuff
        - 0.31 * tear
    )
    rgb[:, :, 3] = 1
    np.clip(rgb, 0, 1, out=rgb)
    image = bpy.data.images.new(
        "Tyres  /  hot pickup and swept belt", width=w, height=h, alpha=False, is_data=True
    )
    image.colorspace_settings.name = "Non-Color"
    image.pixels.foreach_set(rgb.ravel())
    image.update()
    image.pack()
    if not image.packed_file:
        raise RuntimeError("Cannot embed the tyre wear data")
    return image


class _Finish:
    """Keep the factory shaders and their linked maps under the new finish."""

    def __init__(self, material):
        self.t = material.node_tree
        self.bs = next(n for n in self.t.nodes if n.type == "BSDF_PRINCIPLED")
        self.i = self.bs.inputs
        self.n = 0
        self.origin = self.bs.location.copy()
        for node in self.t.nodes:
            if node.type in {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL"}:
                node.location.x += 1790
        self.uv = self.node("TexCoord")
        self.xyz = self.uv.outputs["Object"]

    def node(self, key):
        n = self.t.nodes.new("ShaderNode" + key)
        n.location = self.origin.x + 205 * (self.n % 8), self.origin.y - 355 * (self.n // 8)
        n.hide = key not in ("TexCoord", "TexImage")
        self.n += 1
        return n

    def plug(self, target, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.t.links.new(value, target)
        else:
            target.default_value = (
                (value, value, value, 1)
                if target.type == "RGBA" and isinstance(value, (int, float))
                else value
            )

    def old(self, k):
        s = self.i[k]
        return s.links[0].from_socket if s.is_linked else s.default_value

    def math(self, op, x, y, z=None):
        n = self.node("Math")
        n.operation = op
        self.plug(n.inputs[0], x)
        self.plug(n.inputs[1], y)
        if z is not None:
            self.plug(n.inputs[2], z)
        return n.outputs[0]

    def scale(self, x, gain, bias=0):
        return self.math("MULTIPLY_ADD", x, gain, bias)

    def range(self, x, a, b):
        n = self.node("MapRange")
        n.interpolation_type = "SMOOTHSTEP"
        self.plug(n.inputs[0], x)
        n.inputs[1].default_value, n.inputs[2].default_value = a, b
        return n.outputs[0]

    def noise(self, freq, vector=None, detail=2):
        n = self.node("TexNoise")
        self.plug(n.inputs["Vector"], self.xyz if vector is None else vector)
        n.inputs["Scale"].default_value = freq
        n.inputs["Detail"].default_value = detail
        return n.outputs["Fac"]

    def mix(self, key, amount, colour, mode="MIX"):
        n = self.node("MixRGB")
        n.blend_type = mode
        self.plug(n.inputs[0], amount)
        self.plug(n.inputs[1], self.old(key))
        self.plug(n.inputs[2], colour)
        self.plug(self.i[key], n.outputs[0])

    def bump(self, height, distance, strength, key="Normal"):
        n = self.node("Bump")
        self.plug(n.inputs["Height"], height)
        n.inputs["Distance"].default_value = distance
        n.inputs["Strength"].default_value = strength
        if self.i[key].is_linked:
            self.plug(n.inputs["Normal"], self.old(key))
        self.plug(self.i[key], n.outputs[0])

    def rubber(self, image, wall):
        tex = self.node("TexImage")
        tex.image = image
        tex.extension = "REPEAT"
        tex.interpolation = "Linear"
        mask = 1.0
        if wall:
            # Convert the circular sidewall layout back to angle and radius.
            # Restrict tread pickup to the shoulder outside the printed ring.
            n = self.node("VectorMath")
            n.operation = "SUBTRACT"
            self.plug(n.inputs[0], self.uv.outputs["UV"])
            n.inputs[1].default_value = (0.5, 0.5, 0)
            xy = self.node("SeparateXYZ")
            self.plug(xy.inputs[0], n.outputs[0])
            radial = self.node("VectorMath")
            radial.operation = "LENGTH"
            self.plug(radial.inputs[0], n.outputs[0])
            r = radial.outputs["Value"]
            polar = self.node("CombineXYZ")
            theta = self.math("ARCTAN2", xy.outputs[1], xy.outputs[0])
            self.plug(polar.inputs[0], self.scale(theta, 0.159154943, 0.5))
            self.plug(polar.inputs[1], self.scale(r, 3, -0.54))
            self.plug(tex.inputs[0], polar.outputs[0])
            mask = self.range(r, 0.448, 0.482)
        layers = self.node("SeparateXYZ")
        self.plug(layers.inputs[0], tex.outputs[0])
        h, rough, tone = layers.outputs
        if wall:
            self.mix("Base Color", self.scale(mask, 0.72), self.scale(tone, 1.32), "MULTIPLY")
            self.mix("Roughness", self.scale(mask, 0.81), rough)
            self.bump(self.math("MULTIPLY", mask, h), 0.0019, 0.78)
            self.mix("Base Color", self.scale(self.noise(35), 0.055), (0.081, 0.065, 0.043, 1))
        else:
            self.mix("Base Color", 0.94, self.scale(tone, 2.48), "MULTIPLY")
            self.mix("Roughness", 0.80, rough)
            self.bump(h, 0.0023, 0.85)

    def trim(self, kind, chassis):
        rim, paint = kind == "rim", kind == "paint"
        if not rim:
            self.uv.object = chassis
        # Dust collects on low panels and where the rim meets the barrel.
        n = self.node("SeparateXYZ")
        self.plug(n.inputs[0], self.xyz)
        if rim:
            yz = self.node("VectorMath")
            yz.operation = "MULTIPLY"
            self.plug(yz.inputs[0], self.xyz)
            yz.inputs[1].default_value = (0, 1, 1)
            length = self.node("VectorMath")
            length.operation = "LENGTH"
            self.plug(length.inputs[0], yz.outputs[0])
            gradient = self.range(length.outputs["Value"], 0.125, 0.227)
        else:
            gradient = self.range(n.outputs[2], 0.76, 0.136)
        low = self.scale(gradient, 0.8, 0.2)
        dirt = self.math("MULTIPLY", low, self.range(self.noise(13, detail=4), 0.25, 0.74))
        grain = self.noise(480)
        flecks = self.range(grain, 0.696, 0.79)
        dust = self.scale(flecks, 0.38, self.scale(dirt, 0.24 if rim else 0.057))
        self.mix("Base Color", dust, (0.075, 0.056, 0.037, 1))
        self.mix("Roughness", self.scale(dust, 1.9), (0.585, 0.585, 0.585, 1))
        # Short fine scuffs in the direction of travel in the lacquer.
        # Preserve all original texture normals, including woven composites.
        axis = self.node("VectorMath")
        axis.operation = "MULTIPLY"
        self.plug(axis.inputs[0], self.xyz)
        axis.inputs[1].default_value = (1, 0.025, 1)
        scratches = self.range(self.noise(1900, axis.outputs[0], 1.0), 0.687, 0.781)
        scratch = self.math("MULTIPLY", scratches, self.range(self.noise(59), 0.51, 0.75))
        coat = self.scale(scratch, 0.36, self.scale(dust, 0.39, self.old("Coat Roughness")))
        self.plug(self.i["Coat Roughness"], coat)
        height = self.scale(grain, 0.18, self.scale(scratch, -0.39, flecks))
        self.bump(height, 0.00024, 0.47, "Coat Normal" if paint else "Normal")


def apply(rig):
    """Add the photographic material layers once, with no change to geometry."""
    if rig.root.get("Photo trim"):
        return
    targets = {
        "slick": ("Slick",),
        "wall": ("Sidewall",),
        "paint": ("sf25_paints_22",),
        "rim": ("Rim gloss", "sf25_wheel_hub_05", "Forged"),
        "carbon": ("Carbon", "Woven", "Twill mist", "Resin"),
    }
    mats = {m.name: m for o in rig.objects.values() if o.type == "MESH" for m in o.data.materials}
    rubber = _rubber_data()
    for kind, names in targets.items():
        for name in names:
            finish = _Finish(mats[name])
            if kind in ("slick", "wall"):
                finish.rubber(rubber, kind == "wall")
            else:
                finish.trim(kind, rig.objects["Chassis"])
    rig.root["Photo trim"] = rubber.name
