"""Single 1 m sunlight / ambient sky / local contact atlas in metric ENU coordinates."""

import ctypes as ct
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from scipy.spatial import cKDTree

from ring_survey import (
    CH,
    CW,
    CX,
    CY,
    LAND,
    LOW,
    NX,
    Survey,
    guide,
    log,
    path_distance,
    temporary,
)


def kernel():
    source = Path(__file__).with_name("ring_light.cpp")
    out = LAND / "illumination.so"
    if not out.is_file() or source.stat().st_mtime_ns > out.stat().st_mtime_ns:
        tmp = temporary(out)
        subprocess.run(
            ["c++", "-std=c++17", "-O3", "-fPIC", "-shared", str(source), "-o", str(tmp)], check=True
        )
        tmp.replace(out)
    fn = ct.CDLL(str(out)).illuminate
    fn.argtypes = [ct.c_void_p] * 4 + [ct.c_int] * 7 + [ct.c_void_p]
    fn.restype = None
    return fn


def road_surface(base, road):
    """Match drivable deck altitude at overpasses and banked turns inside the strip."""
    path = temporary(LAND / "shade-ground.npy")
    data = np.lib.format.open_memmap(path, "w+", dtype="<i2", shape=base.shape)
    data[:] = base
    # Project each 1 m pixel centre to its station and interpolate across
    # that measured section. This does not alter the terrain under bridges.
    roots = road[:, 61, :2]
    y0 = path_distance(roots)
    iy, ix = np.nonzero(y0 < 16)
    centres = (np.c_[ix, iy][:, None, :] * 2 + np.array([[0, 0], [0, 1], [1, 0], [1, 1]])).reshape(-1, 2)
    xy = LOW + centres + 0.5
    row = cKDTree(roots).query(xy, workers=3)[1]
    edge = road[row, 0, :2]
    ray = road[row, -1, :2] - edge
    side = np.sum((xy - edge) * ray, axis=1) / np.sum(ray * ray, axis=1)
    inside = (side >= 0) & (side <= 1)
    xy, row, centres = xy[inside], row[inside], centres[inside]
    for first in range(0, len(row), 12000):
        sub = slice(first, first + 12000)
        sections = road[row[sub]]
        d = np.sum((xy[sub, None, :] - sections[:, :, :2]) ** 2, axis=2)
        z = sections[np.arange(len(sections)), np.argmin(d, axis=1), 2]
        data[tuple(centres[sub].T[::-1])] = np.rint(z * 100).astype("i2")
    return data, y0


def root_shadows(image, growth):
    """Short contact footprint under each planted trunk and low shrub.

    The shadow radius is clipped by available ground clearance. The actual
    moving direction and long shadows are entirely from the DGM/DOM pass.
    """
    rows = growth["trees"].astype("f")
    shrubs = rows[:, 6] >= 12
    valid = rows[:, 6] < 16
    x = rows[:, 0] * 0.125 - CX - 0.5
    y = -rows[:, 2] * 0.125 - CY - 0.5
    radius = np.clip(rows[:, 3] * 0.002 * np.where(shrubs, 0.342, 0.173), 0.385, 1.83)
    gap = np.where(growth["old"], 99.0, growth["offset"])
    radius = np.minimum(radius, 0.36 * gap + 0.18)
    cap = np.minimum(gap - 0.12, radius * 2.42)
    contact = np.zeros((CH, CW), "u1")
    dy, dx = np.mgrid[-4:5, -4:5].reshape(2, -1)
    which = np.flatnonzero(valid & (x >= 4) & (x < CW - 5) & (y >= 4) & (y < CH - 5))
    for start in range(0, len(which), 8192):
        take = which[start : start + 8192]
        px = x[take, None]
        py = y[take, None]
        xx = np.rint(px).astype("i") + dx
        yy = np.rint(py).astype("i") + dy
        dist = (xx - px) ** 2 + (yy - py) ** 2
        mask = dist < cap[take, None] ** 2
        occ = np.exp(-0.5 * dist / radius[take, None] ** 2) * np.where(shrubs[take, None], 233.0, 198.0)
        np.maximum.at(contact, (yy[mask], xx[mask]), np.rint(occ[mask]).astype("u1"))
    for y0 in range(0, CH, 176):
        patch = image[y0 : y0 + 176]
        fall = contact[y0 : y0 + len(patch), :, None].astype("f") / 255.0
        patch[:] = np.rint(patch * (1 - fall * np.array([0.63, 0.35, 0.46], "f"))).astype("u1")


def render(grid, road=None, preview=False, growth=None):
    cv2.setNumThreads(2)
    fn = kernel()
    if road is None:
        heights = grid.ground
        dist = path_distance(guide())
    else:
        heights, dist = road_surface(grid.ground, road)
    buildings = grid.buildings if grid.buildings is not None else np.zeros(heights.shape, "u1")
    x0, y0 = (np.array([CX, CY]) - LOW).astype(int)
    buffers = [m.ctypes.data for m in (heights, grid.top, buildings, dist)]

    def layer(step):
        image = np.zeros((CH // step, CW // step, 3), "u1")
        args = [*buffers, NX, int(x0 + step // 2), int(y0 + step // 2), int(CW // step), step]

        def draw(i):
            fn(*args, i, min(len(image), i + 112), image.ctypes.data)

        with ThreadPoolExecutor(3) as workers:
            list(workers.map(draw, range(0, len(image), 112)))
        return image

    log("Casting DGM / DOM solar rays", CW, CH)
    far = layer(4)
    far = cv2.GaussianBlur(far, (5, 5), 0.93)
    near = layer(1)
    # Blur only a fraction of a solar texel to retain dapples. Background
    # values are sampled more sparsely and transition well outside the route.
    final = cv2.resize(far, (CW, CH), interpolation=cv2.INTER_LINEAR)
    near = cv2.GaussianBlur(near, (3, 3), 0.505)
    for y in range(0, CH, 192):
        a = final[y : y + 192]
        n = near[y : y + 192]
        q = dist[(y0 + y) // 2 : (y0 + y + len(a)) // 2, x0 // 2 : (x0 + CW) // 2]
        t = cv2.resize(q, (CW, len(a)), interpolation=cv2.INTER_LINEAR)
        f = np.clip((t - 62.0) / 24.0, 0, 1)[:, :, None]
        step = np.where(t[:, :, None] < 70, 2, 12)
        values = n * (1.0 - f) + a * f
        a[:] = np.clip(np.rint(values / step) * step, 0, 255).astype("u1")
    if growth is not None:
        root_shadows(final, growth)
    if road is not None:
        filename = Path(heights.filename)
        del heights
        filename.unlink(missing_ok=True)
    dst = LAND / ("sunlight-preview.png" if preview else "sunlight.png")
    temp = temporary(dst)
    if not cv2.imwrite(str(temp), final[::-1, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 3]):
        raise OSError(dst)
    temp.replace(dst)
    log("Illumination", round(dst.stat().st_size / 1024**2, 2), "MiB")
    return dst


if __name__ == "__main__":
    import sys

    preview = "--partial" in sys.argv
    grid = Survey(preview)
    render(grid, preview=preview)
