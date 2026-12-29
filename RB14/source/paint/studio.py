"""Fast lighting-neutral UV registration proof and body datum finder, independent from Blender."""

import ctypes
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

here = Path(__file__).resolve().parents[2]
work = here / "livery/work"
work.mkdir(exist_ok=True, parents=True)
d = np.load(here / "work/body.npz")
p, t, mt, ii, norm, ot = (d[k] for k in ("pos", "faces", "mat", "island", "normal", "uv"))
m = json.loads((here / "work/model.json").read_text())
imgids = np.array(
    [
        m["textures"][e.get("pbrMetallicRoughness", {}).get("baseColorTexture", {"index": 0})["index"]][
            "source"
        ]
        for e in m["materials"]
    ]
)


def raster(size, tri):
    so = work / "surface.dylib"
    src = Path(__file__).with_name("raster.cpp")
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        subprocess.check_call(["c++", "-O3", "-std=c++17", "-shared", "-fPIC", str(src), "-o", str(so)])
    f = ctypes.CDLL(str(so)).raster
    f.restype = None
    f.argtypes = [ctypes.c_int] * 3 + [ctypes.c_void_p] * 4
    w, h = size
    face = np.full((h, w), -1, "i")
    z = np.full((h, w), 1e8, "f")
    bary = np.zeros((h, w, 3), "f")
    tri = np.ascontiguousarray(tri, "f")
    f(w, h, len(tri), *(ctypes.c_void_p(x.ctypes.data) for x in (tri, face, bary, z)))
    return face, bary, z


def ortho(view="L", left=-3.05, top=1.2, right=2.5, bottom=-0.06, density=400):
    Nx = {"L": [0, 0, 1], "R": [0, 0, -1], "F": [-1, 0, 0], "B": [1, 0, 0], "T": [1, 0, 0]}[view]
    Ny = [0, 1, 0] if view != "T" else [0, 0, -1]
    Nz = np.cross(Nx, Ny)
    mat = np.array([Nx, Ny, Nz])
    uvw = p @ mat.T
    uvw[:, 0] = (uvw[:, 0] - left) * density
    uvw[:, 1] = (top - uvw[:, 1]) * density
    uvw[:, 2] = 1000.0 - uvw[:, 2]
    return (round((right - left) * density), round((top - bottom) * density)), uvw


def render(size, screen, kind="donor", exclude=None, shade=True, withwheels=False, surface=None):
    idx = np.ones(len(t), bool)
    if not withwheels:
        idx &= ~np.isin(mt, [4, 5, 6, 7])
    if exclude is not None:
        idx &= ~exclude
    bg = np.zeros((size[1], size[0], 3), "uint8")
    bg[:] = [164, 168, 183]
    uv = ot[t]
    tex = imgids[mt]
    if kind == "new":
        n = surface if surface is not None else np.load(here / "work/camo.npz")
        idx &= n["page"] != -2
        ok = n["page"] >= 0
        uv[ok] = n["uv"][ok]
        tex[ok] = n["page"][ok] + 100

    def texfile(k):
        if k >= 100:
            return here / n["paths"][k - 100]
        return here / f"original/maps/{k:02d}.png"

    for selection in (idx & (mt < 28), idx & (mt >= 28)):
        ids = np.flatnonzero(selection)
        if not len(ids):
            continue
        faces, bary, dep = raster(size, screen[t[ids]])
        row, col = np.where(faces >= 0)
        it = ids[faces[row, col]]
        b = bary[row, col]
        if kind == "id":
            c = ii[it]
            bg[row, col] = (c[:, None] * np.array([37, 139, 247])) % 170 + 30
            continue

        normals = np.einsum("ij,ijk->ik", b, norm[t[it]])
        st = np.einsum("ij,ijk->ik", b, uv[it])
        colormaps = tex[it].astype(int)
        pix = np.full((len(it), 4), 255, "uint8")
        for k in np.unique(colormaps):
            sel = colormaps == k
            file = texfile(k)
            if k in [0, 1, 2, 13, 16, 21] or not file.exists():
                pix[sel, :3] = [24, 28, 34] if k != 16 else [125, 141, 154]
                continue
            img = cv2.imread(str(file), cv2.IMREAD_UNCHANGED)
            if img.ndim < 3:
                continue
            h, w = img.shape[:2]
            coords = (st[sel] % 1) * np.array([w, h], "f") - 0.5
            rows = (len(coords) + 1023) // 1024
            a = cv2.remap(
                img,
                np.pad(coords, ((0, rows * 1024 - len(coords)), (0, 0))).reshape(rows, 1024, 2),
                None,
                cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_WRAP,
            )
            colors = a.reshape(-1, img.shape[2])[: len(coords)]
            pix[sel, :3] = colors[:, 2::-1]
            if colors.shape[1] == 4 and (k in (25, 26) or k >= 100):
                pix[sel, 3] = colors[:, 3]
        rgb = pix[:, :3].astype("f")
        if shade:
            rgb *= 0.76 + 0.30 * np.abs(normals[:, 0:1]) + 0.26 * normals[:, 1:2]
            rgb += 10 * np.abs(normals[:, 1:2]) ** 2
        alpha = pix[:, 3:4].astype("f") / 255
        if not np.all(alpha == 1):
            _, _, base = raster(size, screen[t[idx & (mt < 28)]])
            alpha[dep[row, col] > base[row, col] + 0.001] = 0
        bg[row, col] = np.clip(bg[row, col] * (1 - alpha) + rgb * alpha, 0, 255).astype("uint8")
    return Image.fromarray(bg)


if __name__ == "__main__":
    for v in sys.argv[1:] or ["L", "T"]:
        camera = (
            ortho(v)
            if v == "L"
            else ortho(v, -2.5, 1.2, 3.05, -0.06)
            if v == "R"
            else ortho("T", -1.04, 3.05, 1.04, -2.5)
            if v == "T"
            else ortho(v, -1.05, 1.25, 1.05, -0.06, 660)
        )
        for variant in ("donor", "new") if (here / "work/camo.npz").exists() else ("donor",):
            render(*camera, variant).save(work / f"{v}_{variant}.png")
