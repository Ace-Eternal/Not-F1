"""Keep measured ground, low obstacle returns and two-metre and half-metre canopy samples."""

from pathlib import Path
import numpy as np, laspy, os, sys
import rasterio
from PIL import Image

os.chdir(Path(__file__).resolve().parents[1])
w = Path("work")
# Origin 356783.2 E, 5581925.4 N, 555.00 m, EPSG:25832. North is +Y.
for tile in sys.argv[1:] or ("south", "north"):
    name = w / f"{tile}-cloud.npz"
    if not name.exists():
        pts = []
        treetops = np.zeros((640, 640), np.float32) - 100.0
        with laspy.open(w / f"{tile}.laz") as f:
            for p in f.chunk_iterator(1600000):
                X = (p.X * f.header.scales[0] + (f.header.offsets[0] - 356783.2)).astype("f")
                Y = (p.Y * f.header.scales[1] + (f.header.offsets[1] - 5581925.4)).astype("f")
                m = (X >= -140) & (X < 180) & (Y >= -140) & (Y < 180)
                x = X[m]
                y = Y[m]
                z = np.asarray(p.z)[m].astype(float) - 555
                q = p[m]
                np.maximum.at(treetops, (((y + 140) * 2).astype(int), ((x + 140) * 2).astype(int)), z)
                pts.append(
                    np.column_stack((x, y, z, q.classification, q.point_source_id, q.intensity)).astype("f")
                )
        pts = np.vstack(pts)
        print(tile, len(pts), flush=True)
        np.savez(name, pts=pts, top=treetops)


def getortho():
    # bounds 356700..356930, 5581840..5582060
    layers = []
    for key, rows in [("north", (9700, 10000)), ("south", (0, 800))]:
        with rasterio.open(w / f"{key}.jp2") as r:
            print(key, r.bounds, r.res)
            layers.append(r.read(window=(rows, (3500, 4650))).transpose(1, 2, 0))
    Image.fromarray(np.vstack(layers)).save(w / "ortho.png")


if (w / "north.jp2").exists():
    getortho()
