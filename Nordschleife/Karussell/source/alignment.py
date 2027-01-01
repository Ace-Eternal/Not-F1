"""Station and offset frame. Positive lateral coordinates always point to driver's right."""

from pathlib import Path
import os
import numpy as np
from scipy.interpolate import CubicSpline, make_splprep
from scipy.spatial import cKDTree

os.chdir(Path(__file__).resolve().parents[1])


def frompx(p):
    return (np.asarray(p) - [416, 673]) * [0.2, -0.2]


def topx(p):
    return np.asarray(p) * [5, -5] + [416, 673]


def station(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=-1))]


# Seed trace on DOP20, refined against the surveyed strip in section.py
controls = [
    [1240, -79],
    [1150, -31],
    [1064, 24],
    [1000, 76],
    [918, 151],
    [855, 203],
    [778, 251],
    [705, 299],
    [631, 351],
    [550, 408],
    [481, 452],
    [406, 505],
    [363, 524],
    [329, 541],
    [299, 566],
    [277, 605],
    [264, 642],
    [262, 674],
    [266, 710],
    [278, 745],
    [301, 777],
    [335, 804],
    [377, 821],
    [417, 827],
    [458, 821],
    [495, 807],
    [525, 783],
    [549, 750],
    [563, 719],
    [577, 690],
    [598, 636],
    [633, 578],
    [666, 525],
    [708, 476],
    [762, 429],
    [844, 369],
    [927, 308],
    [1003, 261],
    [1073, 226],
    [1150, 205],
    [1270, 187],
]


def curve(pts, smooth):
    p = frompx(pts)
    b, _ = make_splprep(p.T, s=smooth)
    pp = b(np.linspace(0, 1, 4001)).T
    return CubicSpline(station(pp), pp)


spine = curve(controls, 4.5)
L = spine.x[-1]


def frame(s):
    t = spine(s, 1)
    t = t / np.linalg.norm(t, axis=-1, keepdims=True)
    return spine(s), t, t[..., ::-1] * [1, -1]


def pos(s, d):
    p, t, n = frame(s)
    return p + n * np.asarray(d)[..., None]


def project(xy):
    ss = np.linspace(0, L, 2000)
    s = ss[cKDTree(spine(ss)).query(xy)[1]]
    for i in range(3):
        p, t, n = frame(s)
        s = np.clip(s + np.sum((xy - p) * t, axis=-1), 0, L)
    p, t, n = frame(s)
    return s, np.sum((xy - p) * n, axis=-1)


def clouds():
    return np.vstack(
        [
            np.load("work/" + k + "-cloud.npz")["pts"]
            for k in ["south", "north"]
            if os.path.isfile("work/" + k + "-cloud.npz")
        ]
    )


if __name__ == "__main__":
    print(L)
    for i in range(0, int(L), 10):
        print(i, topx(spine(i)).round(1))
