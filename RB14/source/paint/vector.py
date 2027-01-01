"""Editable path primitives. Coordinates refer to the identified photograph or an unfolded metric panel."""

from io import BytesIO

import cv2
import numpy as np
import resvg_py
from PIL import Image
from survey import image, refs

# Exposure-independent sRGB paint. The darkest layer is cold graphite.
BASE = "#161925"
NIGHT = "#101424"
PETROL = "#152337"
COBALT = "#1b3e82"
ROYAL = "#1c5095"
LIGHT = "#2361a6"
BLACK = "#11131b"
WHITE = "#f4f6fb"
CARBON = "#181a21"
CAUTION = "#ffbf21"


def fmt(v):
    return (f"{v:.3f}").rstrip("0").rstrip(".") or "0"


def attr(k, v):
    return " " + k + '="' + str(v) + '"' if v is not None else ""


def g(name, body, transform=None, **attrs):
    return (
        "<g"
        + attr("id", name)
        + attr("transform", transform)
        + "".join(attr(k, v) for k, v in attrs.items())
        + ">\n"
        + body
        + "\n</g>\n"
    )


def path(data, color=WHITE, name=None):
    return "<path" + attr("id", name) + ' fill="' + color + '" fill-rule="evenodd" d="' + data + '"/>\n'


def poly(color, points):
    return (
        '<polygon fill="'
        + color
        + '" points="'
        + (points if type(points) is str else " ".join(map(fmt, points)))
        + '"/>\n'
    )


def rect(c, x, y, w, h):
    return f'<rect fill="{c}" x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"/>\n'


def boxes(c, *boxes):
    return "".join(rect(c, *b) for b in boxes)


def transform(x, y, sx, sy=None):
    return f"translate({fmt(x)} {fmt(y)}) scale({fmt(sx)} {fmt(sy if sy is not None else sx)})"


def doc(box, body, name="Disruptobull", w=None, h=None):
    _x, _y, width, height = box
    return '<svg xmlns="http://www.w3.org/2000/svg" width="{}" height="{}" viewBox="{}">\n<title>{}</title>\n{}</svg>\n'.format(
        w or width, h or height, " ".join(map(fmt, box)), name, body
    )


def draw(svg, width=None, height=None):
    return Image.open(
        BytesIO(resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True, width=width, height=height))
    ).convert("RGBA")


def trace(mask, scale=1, x=0, y=0, alpha=0.86, curve=0.24, speck=2):
    import potrace

    m = potrace.Bitmap(~mask.astype(bool))

    def pos(p):
        return fmt(x + p.x / scale) + " " + fmt(y + p.y / scale) + " "

    out = ""
    for loop in m.trace(turdsize=speck, alphamax=alpha, opttolerance=curve):
        out += "M" + pos(loop.start_point)
        for s in loop:
            if s.is_corner:
                out += "L" + pos(s.c) + pos(s.end_point)
            else:
                out += "C" + pos(s.c1) + pos(s.c2) + pos(s.end_point)
        out += "Z "
    return out.strip()


def stencil(
    tag,
    box,
    threshold=130,
    exclude=(),
    outline=None,
    scale=3,
    alpha=0.87,
    speck=8,
    curve=0.32,
    color=WHITE,
    layer=None,
    levels_at=(),
):
    x0, y0, _x1, _y1 = box
    im = np.array(image(tag).crop(box), dtype=np.float32)
    levels = im[:, :, 0] * 0.44 + im[:, :, 1] * 0.41 + im[:, :, 2] * 0.15
    for x, y, X, Y, bias in levels_at:
        levels[y - y0 : Y - y0, x - x0 : X - x0] += bias
    m = levels >= threshold
    if outline is not None:
        hull = np.zeros(m.shape, np.uint8)
        cv2.fillPoly(hull, [np.array(outline, "i").reshape(-1, 2) - [x0, y0]], 1)
        m &= hull > 0
    for ex in exclude:
        a, b, c, d = ex
        m[max(0, b - y0) : d - y0, max(0, a - x0) : c - x0] = False
    levels = np.where(m, levels, np.minimum(levels, threshold - 40))
    levels = cv2.resize(levels, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    mask = levels > threshold
    return path(trace(mask, scale, x0, y0, alpha=alpha, curve=curve, speck=speck), color, layer)


def donor_stencil(box, threshold=0.47, alpha=0.88, curve=0.28, speck=5, mode="alpha"):
    # The donor sheet is 4096px. These marks retain the actual 2018 outlines.
    raw = Image.open(refs.parents[1] / "original/maps/25.png")
    crop = np.array(raw.crop(box), dtype="f") / 255
    a = crop[:, :, 3]
    if mode == "white":
        a = np.minimum(a, crop[:, :, :3].mean(2))
    if mode == "red":
        a = np.minimum(a, crop[:, :, 0] - crop[:, :, 1])
    mask = a > threshold
    ys, xs = np.nonzero(mask)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    return (int(x1 - x0), int(y1 - y0), trace(mask[y0:y1, x0:x1], alpha=alpha, curve=curve, speck=speck))


def stamp(stencil, x, y, w, h, c=WHITE, key=None):
    a, b, data = stencil
    return g(key, path(data, c), transform(x, y, w / a, h / b))
