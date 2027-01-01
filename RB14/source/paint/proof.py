"""Render registered material proofs. These inspect paint before all production wheels and hardware are installed."""

import json
import sys

import numpy as np
from lenses import project
from project import sideuv
from studio import ii, ortho, p, render
from survey import art, here, image, work


def proof(tag, variant="new", withtyres=True, proofscale=1.0):
    box = {
        "L": (250, 990, 2350, 1490),
        "R": (300, 245, 2650, 795),
        "F": (1030, 573, 2720, 1810),
        "A": (0, 200, 3800, 1660),
        "Q": (0, 0, 3840, 2120),
        "B": (212, 263, 2521, 1561),
    }
    if tag in ("Top", "Plate", "Nose", "Topbody", "Bridge"):
        camera = {
            "Top": ortho("T", -0.34, 1.97, 0.34, 1.40, 1750),
            "Plate": ortho("L", 1.75, 1, 2.45, 0.4, 1400),
            "Nose": ortho("L", -2.72, 0.58, -1.928, 0.21, 1750),
            "Topbody": ortho("T", -0.86, 0.9, 0.86, -1.9, 620),
            "Bridge": ortho("T", -0.26, -0.15, 0.26, -1.1, 2250),
        }[tag]
        return render(*camera, variant)
    x, y, X, Y = box[tag]
    w = X - x
    h = Y - y
    if tag in ("F", "A", "Q"):
        q = np.array(json.loads((art / "cameras.json").read_text())[tag])
        screen = project(p, q, image(tag).size)
        screen[:, :2] -= [x, y]
    elif tag in ("L", "R"):
        screen = np.c_[sideuv(p, tag, False) - [x, y], 80 + (1 if tag == "L" else -1) * p[:, 0]]
    else:
        d = json.loads((here.parent / "source/cameras.json").read_text())["Wake"]
        B = np.array(d["rotation"])
        pos = (p - d["eye"]) @ B.T
        Z = -pos[:, 2]
        f = d["lens"] * w / 36.0
        screen = np.c_[w * (0.5 - d["sx"]) + f * pos[:, 0] / Z, h * 0.5 + d["sy"] * w - f * pos[:, 1] / Z, Z]
    screen[:, :2] *= proofscale
    return render(
        (round(w * proofscale), round(h * proofscale)),
        screen,
        variant,
        withwheels=withtyres,
        exclude=ii == 58 if variant == "new" else None,
    )


if __name__ == "__main__":
    for tag in sys.argv[1:] or ["L", "R", "F", "Top", "Bridge"]:
        pic = proof(tag)
        pic.save(work / f"{tag}_camo.png")
