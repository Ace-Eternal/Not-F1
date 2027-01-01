"""RLP 2025 DGM1/DOM1, 2023 DOP20 and LoD2 samplers for the Ring's local ENU frame.

© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet].
The shared fetcher authenticates all source tiles against its official manifest.
All arrays use south-to-north row order in memory and pixel centres at n+0.5.
"""

import csv
import hashlib
import json
import os
from pathlib import Path
from xml.etree import ElementTree

import cv2
import numpy as np
import rasterio
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
LAND = WORK / "landscape"
LAND.mkdir(parents=True, exist_ok=True)
SURVEY = WORK / "survey"
TABLE = list(csv.DictReader((ROOT / "source/manifests/rlp.csv").open()))
ORIGIN = np.array([355000.0, 5580000.0, 480.0])
LOW = np.array([-4000.0, -3000.0])
NX, NY = 8000, 7000
CX, CY, CW, CH = -3200, -2048, 6528, 5248
VOID = -32768


def log(*a):
    print("[Eifel]", *a, flush=True)


def files(kind):
    return [row for row in TABLE if row["kind"] == kind and row["name"].endswith((".tif", ".jp2", ".gml"))]


def complete(row):
    path = SURVEY / row["name"]
    return path.is_file() and path.stat().st_size == int(row["size"])


def require(kinds=("dgm1", "dom1", "dop20", "geb3dlo")):
    missing = [r["name"] for k in kinds for r in files(k) if not complete(r)]
    if missing:
        raise FileNotFoundError(
            f"{len(missing)} survey tiles missing in {SURVEY}. Run survey_fetch.py. First: {missing[0]}"
        )


def temporary(dest):
    return dest.with_name(f".{dest.stem}.{os.getpid()}{dest.suffix}")


def save_arrays(path, **tables):
    tmp = temporary(path)
    with tmp.open("wb") as out:
        np.savez(out, **tables)
    tmp.replace(path)


def stamp(*paths):
    h = hashlib.sha256()
    for f in paths:
        h.update(Path(f).name.encode())
        with Path(f).open("rb") as stream:
            for chunk in iter(lambda source=stream: source.read(1 << 20), b""):
                h.update(chunk)
    return h.hexdigest()


def read_npy(dest, dtype, shape, action):
    tmp = temporary(dest)
    a = np.lib.format.open_memmap(tmp, "w+", dtype=dtype, shape=shape)
    action(a)
    a.flush()
    del a
    tmp.replace(dest)


def tile_at(src):
    ll = np.rint(np.array([src.bounds.left, src.bounds.bottom]) - ORIGIN[:2] - LOW).astype(int)
    w = round(src.bounds.right - src.bounds.left)
    h = round(src.bounds.top - src.bounds.bottom)
    x, y = ll
    assert src.transform.e < 0 and w == h and w in (1000, 2000)
    x0, x1 = max(0, x), min(x + w, NX)
    y0, y1 = max(0, y), min(y + h, NY)
    return np.s_[y0:y1, x0:x1], np.s_[y0 - y : y1 - y, x0 - x : x1 - x], w


def dgm(out):
    out.fill(VOID)
    for row in files("dgm1"):
        with rasterio.open(SURVEY / row["name"]) as src:
            to, fr, _ = tile_at(src)
            z = src.read(1)[::-1][fr]
            assert np.min(z) > 150 and np.max(z) < 800
            out[to] = np.round((z - ORIGIN[2]) * 100).astype("i2")
    # The 700-m survey belt leaves some unsampled corners and distant
    # interiors. Fill those out-of-view areas with low-pass terrain only.
    small = out[25::50, 25::50].copy()
    valid = small != VOID
    nearest = distance_transform_edt(~valid, return_indices=True, return_distances=False)
    far = gaussian_filter(small[tuple(nearest)].astype("f"), 1.6)
    for y in range(0, NY, 200):
        patch = out[y : y + 200]
        yy, xx = np.where(patch == VOID)
        if len(xx):
            patch[yy, xx] = np.rint(
                map_coordinates(far, ((yy + y - 25) / 50.0, (xx - 25) / 50.0), order=1, mode="nearest")
            ).astype("i2")


def dom(out, ground):
    out.fill(0)
    for row in files("dom1"):
        with rasterio.open(SURVEY / row["name"]) as src:
            to, fr, _ = tile_at(src)
            z = src.read(1)[::-1][fr]
            assert np.min(z) > 150 and np.max(z) < 850
            rise = z - ORIGIN[2] - ground[to].astype("f") * 0.01
            out[to] = np.rint(np.clip(rise, 0, 49.0) * 5).astype("u1")


def photo(out, strict=True):
    out.fill(0)
    # Most of the memory in JPEG2000 decoding is the internal wavelet
    # buffers. Decode one reduced level and only one colour tile at a time.
    with rasterio.Env(GDAL_CACHEMAX=64 * 1024**2, GDAL_NUM_THREADS="1", OPJ_NUM_THREADS="1"):
        for row in files("dop20"):
            if not complete(row):
                if strict:
                    raise FileNotFoundError(row["name"])
                continue
            with rasterio.open(SURVEY / row["name"]) as src:
                to, fr, w = tile_at(src)
                tex = src.read((1, 2, 3), out_shape=(3, w, w), resampling=rasterio.enums.Resampling.bilinear)
                out[to] = tex[:, ::-1].transpose(1, 2, 0)[fr]
                del tex


def structures(out):
    # Roof/ground footprints are only used to exclude plants. Building meshes
    # and their elevations are produced by the independent trackside pipeline.
    out.fill(0)
    for row in files("geb3dlo"):
        for _, node in ElementTree.iterparse(SURVEY / row["name"], events=("end",)):
            if node.tag.endswith("}posList") and node.text:
                numbers = np.fromstring(node.text.strip(), sep=" ")
                if numbers.size > 8 and not numbers.size % 3:
                    xy = numbers.reshape(-1, 3)[:, :2] - ORIGIN[:2] - LOW - 0.5
                    if (
                        xy[:, 0].max() >= 0
                        and xy[:, 0].min() < NX
                        and xy[:, 1].max() >= 0
                        and xy[:, 1].min() < NY
                    ):
                        cv2.fillPoly(out, [np.rint(xy).astype("i")], 1)
            node.clear()
    cv2.dilate(out, np.ones((3, 3), "u1"), dst=out)


def guide():
    """OSM is the provisional survey corridor, never a replacement road."""
    from pyproj import Transformer

    coords = json.loads((ROOT.parent / "research/line.geojson").read_text())["geometry"]["coordinates"]
    pr = Transformer.from_crs(4326, 25832, always_xy=True)
    return np.column_stack(pr.transform(*np.asarray(coords).T)) - ORIGIN[:2]


def path_distance(xy):
    # Approximate distance for sampling density only. All final root and mesh
    # clearances are checked against the supplied ribbon in metric coordinates.
    pixels = np.rint((xy - LOW) / 2.0 - 0.5).astype("i")
    image = np.ones((NY // 2, NX // 2), "u1")
    cv2.polylines(image, [pixels], True, 0, 1)
    return cv2.distanceTransform(image, cv2.DIST_L2, 5) * 2


def sample(image, xy, scale=1.0, offset=0.0):
    shape = xy.shape[:-1]
    co = ((xy.reshape(-1, 2) - LOW) / scale - 0.5).T[::-1]
    if image.ndim == 2:
        return (map_coordinates(image, co, order=1, mode="nearest", output="f") + offset).reshape(shape)
    return np.stack(
        [
            map_coordinates(image[:, :, k], co, order=1, mode="nearest", output="f")
            for k in range(image.shape[-1])
        ],
        axis=1,
    ).reshape((*shape, image.shape[-1]))


class Survey:
    def __init__(self, preview=False):
        require(("dgm1", "dom1") if preview else ("dgm1", "dom1", "dop20", "geb3dlo"))
        manifest = stamp(ROOT / "source/manifests/rlp.csv")[:10]

        def read(tag, dtype, shape, fn):
            f = LAND / (tag + "-" + manifest + ".npy")
            if not f.exists():
                log("Sampling", tag)
                read_npy(f, dtype, shape, fn)
            return np.load(f, mmap_mode="r")

        self.ground = read("ground-v1", "i2", (NY, NX), dgm)
        self.top = read("crown-v1", "u1", (NY, NX), lambda out: dom(out, self.ground))
        if preview:
            self.photo = None
            self.buildings = None
        else:
            self.photo = read("ortho-v1", "u1", (NY, NX, 3), photo)
            self.buildings = read("built-v1", "u1", (NY, NX), structures)

    def height(self, xy):
        return sample(self.ground, xy) * 0.01

    def cover(self, xy):
        return sample(self.top, xy) * 0.2

    def rgb(self, xy):
        if self.photo is None:
            return np.broadcast_to(np.array([78.0, 94.0, 63.0]), (*xy.shape[:-1], 3)).copy()
        return sample(self.photo, xy)


if __name__ == "__main__":
    import sys

    Survey(preview="--partial" in sys.argv)
