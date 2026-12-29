"""Measure visible texture contrast on paired, aligned game captures.
This is a screen-space metric, not an estimate of physical surface roughness.
"""

import json
from pathlib import Path
import cv2
import numpy as np

base = Path(__file__).resolve().parents[1]
work = base / "work"
folder = work / "photographic/texture-check"
survey = np.load(work / "pavement.npz")


def project(station, matrix, fov, width, height):
    # Mask the concrete, excluding the seams, both lips and the longitudinal
    # extent of the car. Use the original metres and the recorded camera.
    view = np.asarray(matrix).reshape((4, 4), order="F")
    pos = survey["v"][:, :, [0, 2, 1]] * [1, 1, -1]
    q = (pos - view[None, None, :3, 3]) @ view[:3, :3]
    frame = height * 0.5 / np.tan(np.radians(fov * 0.5))
    xy = np.array([width / 2, height / 2]) + q[:, :, :2] * np.array([-frame, frame]) / q[:, :, 2:3]
    mask = np.zeros((height, width), "uint8")
    rows = survey["s"]
    for i, m in enumerate((rows[:-1] + rows[1:]) * 0.5):
        if not (-4.7 < m - station < -3.15 or 3.1 < m - station < 16):
            continue
        if np.min(np.abs(survey["joints"] - m)) < 0.19:
            continue
        if q[i : i + 2, 25:52, 2].max() > -0.65:
            continue
        corners = np.vstack((xy[i, 25:52], xy[i + 1, 51:24:-1]))
        cv2.fillPoly(mask, [np.rint(corners).astype("i")], 1)
    mask = cv2.erode(mask, np.ones((3, 3), "uint8")).astype(bool)
    assert mask.sum() > 8000, mask.sum()
    return mask


def layers(name):
    a, b = [
        cv2.imread(str(folder / k / f"{name}.png"), cv2.IMREAD_GRAYSCALE) for k in ("raw", "finished")
    ]
    assert a.shape == b.shape
    return [a, b]


def measure(a, mask):
    v = a.astype("f")
    # A robust percentile rejects isolated highlights and a few pixels from
    # the car silhouette. Luminance is in 8-bit display units.
    delta = np.abs(v - cv2.GaussianBlur(v, (0, 0), 1.45))[mask]
    return dict(
        pixels=int(mask.sum()),
        mean_luma=round(float(v[mask].mean()), 2),
        contrast_p75=round(float(np.percentile(delta, 75)), 3),
        contrast_p90=round(float(np.percentile(delta, 90)), 3),
    )


def compare(name, mask):
    pre, post = [measure(p, mask) for p in layers(name)]
    return dict(
        before=pre,
        after=post,
        change_p75_pct=round((post["contrast_p75"] / pre["contrast_p75"] - 1) * 100, 1),
    )


if __name__ == "__main__":
    report = {
        "units": "8-bit luma. P75 of absolute residual at Gaussian sigma=1.45 px. Not a physical measurement."
    }
    cameras = json.loads((folder / "camera.json").read_text())
    for key, data in cameras.items():
        station, mat, fov = data[-3:]
        path = "view-" + key
        images = layers(path)
        mask = project(station, mat, fov, *images[0].shape[::-1])
        report[path] = dict(station=station, transform=mat, vertical_fov=fov, **compare(path, mask))
    print({k: v.get("change_p75_pct") for k, v in report.items() if isinstance(v, dict)})
    (base / "checks/road-finish.json").write_text(json.dumps(report, indent=2) + "\n")
