"""Compare selected print surfaces at native capture scale, excluding wheel/driver differences."""

import json

import numpy as np
from lenses import project
from PIL import Image
from project import sideuv
from studio import ii, p, render
from survey import art, image, work


def extract(tag, rect, scale=1):
    x, y, X, Y = rect
    w = X - x
    h = Y - y
    ref = image(tag).crop(rect)
    if tag in ("F", "Q", "A"):
        q = np.array(json.loads((art / "cameras.json").read_text())[tag])
        screen = project(p, q, image(tag).size)
        screen[:, :2] -= [x, y]
    else:
        screen = np.c_[sideuv(p, tag, False) - [x, y], 100 + (1 if tag == "L" else -1) * p[:, 0]]
    screen[:, :2] *= scale
    w, h = round(w * scale), round(h * scale)
    pic = render((w, h), screen, "new", withwheels=True, exclude=ii == 58)
    pair = Image.new("RGB", (w, 2 * h))
    pair.paste(ref.resize((w, h)))
    pair.paste(pic, (0, h))
    return pair


areas = {
    "shoulder": ("A", (1730, 468, 2430, 929), 1.25),
    "tower": ("Q", (2414, 92, 3134, 493), 1.5),
    "nose": ("Q", (700, 625, 1820, 1486), 0.8),
    "front3": ("F", (1660, 886, 2090, 1146), 2),
    "leftpartners": ("L", (1660, 1180, 1970, 1350), 2.5),
    "rightpartners": ("R", (687, 461, 1046, 668), 2.5),
    "wing": ("F", (1110, 1320, 2600, 1760), 1),
    "side": ("A", (2170, 540, 3090, 1050), 1),
    "sill": ("A", (1140, 550, 2030, 945), 1.2),
    "logos": ("A", (3144, 340, 3690, 760), 1.25),
    "plate": ("A", (100, 1320, 666, 1610), 1.25),
    "neck": ("A", (2034, 310, 2425, 628), 2),
}
if __name__ == "__main__":
    import sys

    for name in sys.argv[1:]:
        extract(*areas[name]).save(work / (name + "-pair.png"))
