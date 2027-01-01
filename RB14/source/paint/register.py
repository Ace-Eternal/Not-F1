"""Inspect car-space coordinates at a pixel in the registered reference."""

import json

import numpy as np
from lenses import project
from studio import ii, mt, p, raster, t
from survey import art, here, image


class Correspondence:
    def __init__(self, tag, selection=None):
        self.tag = tag
        q = np.array(json.loads((art / "cameras.json").read_text())[tag])
        w, h = image(tag).size
        if selection is None:
            selection = np.isin(mt, [1, 11])
        self.screen = project(p, q, (w, h))
        ids = np.flatnonzero(selection)
        self.face, self.bary, _z = raster((w, h), self.screen[t[ids]])
        self.ids = ids
        self.texture = np.load(here.parent / "work/camo.npz")
        self.uv = self.texture["uv"]
        self.page = self.texture["page"]
        self.slots = json.loads((art / "charts.json").read_text())

    def lookup(self, u, v):
        ix = self.face[v, u]
        if ix < 0:
            return None
        orig = self.ids[ix]
        i = ii[orig]
        b = self.bary[v, u]
        xyz = p[t[orig]].T @ b
        tex = self.uv[orig].T @ b * [8192, 4096]
        chart = None
        for k, d in self.slots.items():
            x0, y0, w, h = d["box"]
            x, y, W, H = d["atlas"]
            if x <= tex[0] < x + W and y <= tex[1] < y + H:
                tx = (tex[0] - x) / W * w + x0
                ty = (tex[1] - y) / H * h + y0
                chart = (k, round(tx, 2), round(ty, 2))
        return int(i), np.round(xyz * 1000).astype("i").tolist(), chart

    def inspect(self, points):
        for pair in points:
            print(pair, self.lookup(*pair))
