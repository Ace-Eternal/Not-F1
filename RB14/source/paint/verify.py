"""Inspect the final UV arrays, colour exclusions and image-plane registration.

These checks use the photographs for which the artwork was calibrated. Intersection
over union (IoU) describes agreement in that camera and crop only. It does not
establish the accuracy of hidden surfaces, lighting or suspension geometry.
"""

import base64
import json
from hashlib import sha256
from io import BytesIO
from urllib.parse import unquote

import numpy as np
from lenses import front, oblique, project, raised
from PIL import Image, ImageDraw
from project import sideuv
from studio import ii, mt, p, render, t
from survey import REF, art, here, image

root = here.parent
cameras = json.loads((art / "cameras.json").read_text())
measurements = {
    "L": [
        ("engine bull", (1420, 1037, 1833, 1170), 136),
        ("sidepod word", (1295, 1242, 1709, 1375), 123),
        ("number", (1834, 1092, 1942, 1173), 135),
        ("upper sidepod cobalt", (1373, 1184, 1687, 1273), -70),
    ],
    "R": [
        ("engine bull", (856, 310, 1308, 465), 127),
        ("sidepod word", (962, 548, 1400, 695), 113),
        ("number", (746, 385, 861, 469), 127),
        ("upper sidepod cobalt", (918, 480, 1237, 562), -52),
    ],
    "F": [
        ("number", (1788, 986, 1972, 1066), 139),
        ("nose cobalt", (1779, 1181, 1960, 1514), -44),
    ],
    "A": [
        ("sidepod word", (2110, 750, 2730, 1063), 125),
        ("number", (2841, 382, 2999, 535), 126),
        ("left inlet lip cobalt", (1863, 755, 2112, 863), -40),
    ],
    "Q": [
        ("number", (1470, 705, 1798, 843), 135),
        ("nose bull", (1133, 1096, 1520, 1413), 124),
    ],
}

# Light grey flooring is brighter than the ink threshold in the oblique shot.
# Exclude only the visible strip outside the car. Coordinates are relative to
# the stated crop. Keep the rectangular result too, to expose sensitivity.
floor_polygons = {
    ("Q", "number"): [(0, 0), (142, 0), (69, 32), (0, 83)],
    ("Q", "nose bull"): [
        (0, 316),
        (65, 275),
        (133, 235),
        (219, 188),
        (270, 160),
        (344, 135),
        (387, 117),
        (387, 317),
    ],
}


def check_pages():
    a = np.load(root / "work/camo.npz")
    page = a["page"]
    uv = a["uv"]
    assert uv.shape == (149629, 3, 2) and np.isfinite(uv).all()
    assert len(t) == len(page) == 149629
    assert np.all(page[(mt == 1) | (mt == 11)] == 0)
    assert np.all(np.isin(page[(mt == 28) | (mt == 29)], (-2, 1)))
    assert np.array_equal(np.unique(page), [-2, -1, 0, 1])
    assert np.all((uv[page == 0] >= 0) & (uv[page == 0] <= 1))
    assert np.ptp(uv[page == 1], axis=1).max() <= 0.97
    assert np.all(page[np.isin(ii, [887, 888, 889, 892, 893])] == -2)
    rr = {
        "source_triangles": len(page),
        "page_counts": {str(i): int(np.sum(page == i)) for i in np.unique(page)},
        "images": [],
    }
    for j, path in enumerate(a["paths"]):
        f = root / path
        with Image.open(f) as pic:
            assert pic.size == [(8192, 4096), (4096, 4096)][j]
            assert pic.mode == ["RGB", "RGBA"][j]
            x = np.asarray(pic)
            red = (x[..., 0] > 116) & (x[..., 1] < 106) & (x[..., 2] < 105)
            yellow = (x[..., 0] > 150) & (x[..., 1] > 120) & (x[..., 2] < 100)
            if j == 0:
                # Two high-voltage warning triangles adjacent to the T-camera.
                # Use chart transforms instead of assuming the historical packing.
                charts = json.loads((art / "charts.json").read_text())
                permitted = []
                for side, X, Y in [("L", 1391, 1059), ("R", 1340, 334)]:
                    c = charts["Body-" + side]
                    x0, y0, w, h = c["box"]
                    left, top, W, H = c["atlas"]
                    u = round(left + W * (X - x0) / w)
                    v = round(top + H * (Y - y0) / h)
                    permitted.append((u - 32, v - 25, u + 32, v + 25))
            else:
                red &= x[..., 3] >= 80
                yellow &= x[..., 3] >= 80
                # E or N safety graphics, electrical caution, and the national flag only.
                permitted = [
                    (3610, 127, 3981, 492),
                    (3582, 664, 3992, 1088),
                    (3188, 168, 3445, 407),
                    (2510, 2705, 2723, 2805),
                ]
            unexpected = red | yellow
            for x1, y1, x2, y2 in permitted:
                unexpected[y1:y2, x1:x2] = False
            item = {
                "path": str(path),
                "dimensions": list(pic.size),
                "mode": pic.mode,
                "red_pixels": int(red.sum()),
                "yellow_pixels": int(yellow.sum()),
                "outside_warning_and_flag": int(unexpected.sum()),
                "sha256": sha256(f.read_bytes()).hexdigest(),
            }
            rr["images"].append(item)
            assert not unexpected.any(), item
    return rr


def verify_models():
    # Compare the embedded GLB bytes with the edit masters. Leave the mesh
    # and driver assets outside this check so that a later rebuild can vary them.
    names = {"Disruptobull", "Disruptobull_Film"}
    regular = {"Race4", "Race25", "Race26"}
    result = {}
    for name, expected, excluded in [("RB14D", names, regular), ("RB14", regular, names)]:
        f = root / (name + ".glb")
        if not f.exists():
            continue
        with f.open("rb") as stream:
            header = stream.read(20)
            assert header[:4] == b"glTF"
            size = int.from_bytes(header[12:16], "little")
            doc = json.loads(stream.read(size))
            all_names = {im.get("name", "") for im in doc["images"]}
            assert expected.issubset(all_names)
            assert not (excluded & all_names)
            hashes = {}
            for src in doc["images"]:
                title = src.get("name", "")
                if title not in expected:
                    continue
                buf = doc["bufferViews"][src["bufferView"]]
                stream.seek(size + 28 + buf.get("byteOffset", 0))
                actual = sha256(stream.read(buf["byteLength"])).hexdigest()
                hashes[title] = actual
                if title in names:
                    digest = sha256((here / (title + ".png")).read_bytes()).hexdigest()
                    assert actual == digest, (title, digest, actual)
            result[name] = {"embedded_pngs": hashes, "other_livery_images": []}
    return result


def png_uri(rgb):
    store = BytesIO()
    Image.fromarray(np.asarray(rgb, dtype="uint8")).save(store, format="PNG", compress_level=7)
    return "data:image/png;base64," + base64.b64encode(store.getvalue()).decode()


def registration(artifacts):
    report = {}
    for tag, areas in measurements.items():
        frame = image(tag)
        x0 = min(a[1][0] for a in areas) - 5
        y0 = min(a[1][1] for a in areas) - 5
        x1 = max(a[1][2] for a in areas) + 5
        y1 = max(a[1][3] for a in areas) + 5
        if tag in ("L", "R"):
            # The longitudinal projective charts compensate for the available side-view angle.
            xy = sideuv(p, tag, False) - [x0, y0]
            screen = np.c_[xy, 90 + (1 if tag == "L" else -1) * p[:, 0]]
        else:
            screen = project(p, np.asarray(cameras[tag]), frame.size)
            screen[:, :2] -= [x0, y0]
        car = render((x1 - x0, y1 - y0), screen, "new", exclude=ii == 58, shade=False)
        rep = {"file": REF[tag], "dimensions": list(frame.size), "marks": []}
        if tag in ("A", "Q", "F"):
            pts = np.array({"F": front, "A": raised, "Q": oblique}[tag])
            e = project(pts[:, :3], np.asarray(cameras[tag]), frame.size)[:, :2] - pts[:, 3:5]
            rep["landmarks"] = len(pts)
            rep["rms_xy_px"] = np.sqrt(np.mean(e * e, axis=0)).round(3).tolist()
        artifacts[tag] = []
        for name, box, threshold in areas:
            u, v, U, V = box
            obs = np.array(frame.crop(box), "i")
            synth = np.array(car.crop((u - x0, v - y0, U - x0, V - y0)), "i")
            if threshold >= 0:
                a = obs.min(2) >= threshold
                b = synth.min(2) > 186
                criterion = f"min RGB >= {threshold} in photo; > 186 in render"
            else:
                a = (obs[..., 2] - obs[..., 0]) > -threshold
                b = (synth[..., 2] - synth[..., 0]) > 66
                criterion = f"blue minus red > {-threshold} in photo; > 66 in render"
            raw = round(int((a & b).sum()) / int((a | b).sum()), 4)
            mask = floor_polygons.get((tag, name))
            if mask:
                allowed = Image.new("L", (U - u, V - v), 255)
                ImageDraw.Draw(allowed).polygon(mask, fill=0)
                a &= np.array(allowed) > 0
            inter = int(np.count_nonzero(a & b))
            union = int(np.count_nonzero(a | b))
            offset = (np.argwhere(b).mean(0) - np.argwhere(a).mean(0))[::-1]
            assert inter and union
            rep["marks"].append(
                {
                    "feature": name,
                    "box": box,
                    "mask": criterion,
                    "before_floor_exclusion": raw,
                    "excluded_photo_floor_polygon": mask,
                    "intersection_px": inter,
                    "union_px": union,
                    "iou": round(inter / union, 4),
                    "centroid_difference_xy_px": offset.round(2).tolist(),
                }
            )
            diagnostic = np.array([[13, 18, 30], [255, 165, 100], [99, 206, 255], [229, 237, 247]], "uint8")
            difference = diagnostic[a.astype(int) + 2 * b.astype(int)]
            artifacts[tag].append({"render": png_uri(synth), "difference": png_uri(difference)})
            print(tag, name, round(inter / union, 4))
        report[tag] = rep
    return report


if __name__ == "__main__":
    artifacts = {}
    report = {
        "purpose": "Image-plane registration diagnostics on calibration photographs. Do not interpret as an overall fidelity score.",
        "coverage": check_pages(),
        "registration": registration(artifacts),
        "glb": verify_models(),
    }
    (here / "registration.json").write_text(json.dumps(report, indent=2) + "\n")

    urls = {unquote(url.rsplit("/", 1)[-1]): url for url in json.loads((here / "photos.json").read_text())}
    panels = report["registration"]
    for tag, entry in panels.items():
        entry["url"] = urls[entry["file"]]
        for item, data in zip(entry["marks"], artifacts[tag], strict=True):
            item.update(data)
    (here / "registration.js").write_text(
        "window.rb14Registration=" + json.dumps(panels, separators=(",", ":")) + ";\n"
    )
