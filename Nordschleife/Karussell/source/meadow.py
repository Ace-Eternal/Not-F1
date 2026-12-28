"""Tapered dry and green verge blades, built in four independently instanced clusters."""

from studio import *


def sod(src):
    groups = []
    for i, rgb in enumerate([(0.133, 0.18, 0.028), (0.195, 0.237, 0.053), (0.32, 0.268, 0.116)]):
        m, t, b = shader("Fescue / " + str(i), rgb, 0.86)
        tex = make(t, "ShaderNodeAttribute", -660, 200)
        tex.attribute_type = "INSTANCER"
        tex.attribute_name = "variation"
        basecol = mult(t, rgb, tex.outputs["Color"])
        plug(t, basecol, b.inputs["Base Color"])
        plug(t, basecol, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.115
        b.inputs["Specular IOR Level"].default_value = 0.13
        tidy(t)
        groups.append(m)
    rng = np.random.default_rng(19121)
    out = []
    for k in range(4):
        verts = []
        fs = []
        mids = []
        for j in range(88):
            ang = rng.random() * 6.28318
            centre = np.array([np.cos(ang), np.sin(ang), 0]) * rng.random() ** 0.5 * 0.167
            ang += rng.uniform(-2.3, 2.3)
            side = np.array([np.cos(ang), np.sin(ang), 0])
            direction = np.array([-np.sin(ang), np.cos(ang), 0])
            width = rng.uniform(0.0025, 0.0054)
            tip = rng.uniform(0.045, 0.133)
            bend = rng.uniform(0.018, 0.072)
            off = len(verts)
            for t, w in [(0, 1), (0.5, 0.88), (1, 0.025)]:
                mid = centre + direction * (bend * t * t) + [0, 0, tip * t - 0.016]
                verts.extend([mid - width * w * side, mid + width * w * side])
            fs.extend([[off, off + 1, off + 3, off + 2], [off + 2, off + 3, off + 5, off + 4]])
            mids.extend([rng.choice(3, p=[0.57, 0.285, 0.145])] * 2)
        out.append(geo("Source / Fine fescue " + str(k + 1), src, verts, fs, groups, mids))
    return out
