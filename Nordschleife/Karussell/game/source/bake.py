"""Pack measured geometry and local PBR maps. Blender axes (east,north,up) -> (east,up,south)."""

import base64
import sys, os
import json
import gzip
import io
import numpy as np
from PIL import Image
from share import GAME, KAR, WORK, ASSETS, write

sys.path.insert(0, str(KAR / "source"))
from daylight import ROTATION, VERTICAL_SCALE
from edge_relief import generate as edge_geometry


def game_data():
    mesh = np.load(WORK / "extracted.npz")
    ref = np.load(KAR / "work/pavement.npz")
    geo = {key: mesh[key] for key in ("s", "d", "road", "land", "landIndex")}
    for key in ("left", "right", "co", "ci", "joints"):
        geo[key] = ref[key].astype("f")
    assert np.max(abs(geo["s"] - ref["s"])) < 0.0001
    assert np.max(abs(geo["d"] - ref["d"])) < 0.0001
    for k, a in np.load(KAR / "work/rails.npz").items():
        geo[k] = (a[:, [0, 2, 1]] * [1, 1, -1]).astype("f")
    H = np.load(KAR / "work/ground.npz")["H"]
    geo["ground"] = H.astype("f")
    # One uniform texel per face in the Blender road. Keep perpendicular joint recesses.
    tint = mesh["tint"]
    id = mesh["material"]
    style = np.dstack((np.clip(tint * 110, 0, 255), id)).astype("u1")
    geo["style"] = style
    edge = edge_geometry(KAR)
    for key in ("blocks", "gravel"):
        edge[key] = (edge[key][:, [0, 2, 1]] * [1, 1, -1]).astype("f")
    for name in ("blockTint", "gravelTint"):
        edge[name] = np.uint8(np.clip(edge[name] * 186 + 0.5, 0, 255))
    del edge["courseCount"]
    geo.update(edge)
    for key, v in geo.items():
        assert np.isfinite(v).all(), key
    return geo


def pack_arrays(data, key):
    chunks = bytearray()
    table = {}
    for k, a in data.items():
        a = np.ascontiguousarray(a)
        assert a.dtype.name in ("float32", "int16", "uint16", "uint8", "uint32"), (k, a.dtype)
        chunks.extend(b"\0" * (-len(chunks) % 4))
        table[k] = [a.dtype.name, len(chunks), a.size]
        chunks.extend(a.tobytes())
    raw = base64.b64encode(gzip.compress(chunks, compresslevel=3, mtime=0))
    js = (
        f"window.krRuntime[{json.dumps(key)}]=[".encode()
        + json.dumps(table).encode()
        + b',"'
        + raw
        + b'"];'
    )
    write(ASSETS / (key + ".js"), js)
    print(key, len(data), "fields", len(js) // 1024, "KiB")


def webp(a, quality=90, lossless=False):
    buf = io.BytesIO()
    Image.fromarray(a).save(buf, "WEBP", quality=quality, method=4, lossless=lossless)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def maps():
    a = KAR / "work"
    from radiance import lighting, visibility

    sky, probe = lighting(a, ROTATION, VERTICAL_SCALE)
    out = {"sky": webp(sky, 95), "probe": webp(probe, 96), "sunlight": webp(visibility(a), lossless=True)}
    out["zinc"] = webp(
        np.array(Image.open(a / "photographic/steel/zinc.png").convert("RGBA")), lossless=True
    )
    scans = a / "photographic/surface"
    art = a / os.getenv("KAR_ART", "")
    # Data channels must stay independent. Lossless WebP avoids chroma
    # subsampling between packed surface masks and tangent coordinates.
    for key, file, size, precise in [
        ("paint", art / "paint.png", (8064, 666), True),
        ("patina", art / "patina.png", (8064, 666), True),
        ("lane", a / "lane.png", (8096, 320), True),
        ("land", a / "meadow.png", (2048, 2048), True),
        ("meadow", a / "aerial_grass_rock_Diffuse.jpg", (1024, 1024), False),
        ("stone", scans / "stone.png", (2048, 2048), True),
        ("stoneNR", scans / "stoneNR.png", (2048, 2048), True),
        ("tyre", scans / "tyre.png", (4096, 512), True),
        ("traffic", scans / "traffic.png", (8192, 512), True),
        ("sand", a / "grass_path_2_Diffuse.jpg", (1024, 1024), False),
    ]:
        im = Image.open(file).convert("RGB")
        if im.size != size:
            im = im.resize(size, Image.Resampling.LANCZOS)
        arr = np.array(im)
        if key in ("land", "lane", "stone", "stoneNR", "traffic"):
            # Omit the bottom two noisy bits: colour precision is ample even at close range.
            arr = (arr & 252) + 2
        out[key] = webp(arr, 91, lossless=precise)
        print("Texture", key, size, len(out[key]) // 1024, "KiB", flush=True)
    write(ASSETS / "kar-maps.js", "window.krRuntime.maps=" + json.dumps(out, separators=(",", ":")) + ";")


if __name__ == "__main__":
    import sys

    if "--forest-only" not in sys.argv:
        pack_arrays(game_data(), "kar-terrain")
        maps()
    if "--site-only" not in sys.argv and (GAME / "source/forest.py").exists():
        from forest import forest_data

        pack_arrays(forest_data(), "kar-trees")
