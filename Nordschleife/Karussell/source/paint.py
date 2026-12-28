"""Procedural paint, tyre marks and weathering in the track frame. No scene photography is baked into the asphalt."""

from alignment import *
import cv2, json
from scipy.ndimage import gaussian_filter1d
from PIL import Image

rng = np.random.default_rng(553)
road = np.load("work/pavement.npz")
s = road["s"]
R = road["right"]
left = road["left"]
# The atlas is sampled over the central part of the segment to resolve chalk strokes.
rate = 64
x0 = 154
length = 242
w = length * rate
h = rate * 20


def uv(st, ds):
    return np.stack(((st - x0) * rate, (12 - ds) * rate), axis=-1).round().astype("i")


chalk = np.zeros((h, w), np.uint8)
gold = chalk.copy()


def line(points, t, amount, chan=chalk, wrinkle=0.009):
    points = np.asarray(points)
    l = station(points)
    if l[-1] < 0.01:
        return
    fine = np.linspace(0, l[-1], max(6, int(l[-1] / 0.032)))
    out = np.column_stack([np.interp(fine, l, points[:, j]) for j in range(2)])
    out += gaussian_filter1d(rng.normal(0, wrinkle * 2.3, out.shape), 1.9, axis=0)
    cv2.polylines(chan, [uv(*out.T)], False, int(amount), max(1, int(t * rate)), cv2.LINE_AA)


def tag(st, ds, word, width, height, angle, opacity=190, chan=chalk):
    layer = np.zeros((300, 1300), np.uint8)
    font = [cv2.FONT_HERSHEY_SIMPLEX, cv2.FONT_HERSHEY_DUPLEX, cv2.FONT_HERSHEY_COMPLEX_SMALL][
        rng.integers(0, 3)
    ]
    cv2.putText(layer, word, (12, 198), font, 5, opacity, int(rng.uniform(4, 10)), 16)
    x, y, wd, ht = cv2.boundingRect(layer)
    layer = layer[y : y + ht, x : x + wd]
    cx, cy = uv(st, ds)
    A = width * rate
    B = height * rate
    half = int(np.hypot(A, B) * 0.58) + 8
    M = cv2.getRotationMatrix2D((half, half), angle, 1)
    grid = np.indices((2 * half, 2 * half))
    px = (M[0, 0] * grid[1] + M[0, 1] * grid[0] + M[0, 2] - half) / A
    py = (M[1, 0] * grid[1] + M[1, 1] * grid[0] + M[1, 2] - half) / B
    py = -py
    py += 0.024 * np.sin(px * 16) + 0.029 * np.sin(px * 10 + 2)
    px += 0.012 * np.sin(py * 6 + px * 21) + py * 0.026
    mark = cv2.remap(layer, ((px + 0.5) * wd).astype("f"), ((py + 0.5) * ht).astype("f"), cv2.INTER_LINEAR)
    sub = chan[cy - half : cy + half, cx - half : cx + half]
    if sub.shape == mark.shape:
        np.maximum(sub, mark, out=sub)


def heart(st, d, k, amount):
    t = np.linspace(0, np.pi * 2, 90)
    line(
        np.c_[
            st + 0.016 * k * 16 * np.sin(t) ** 3,
            d + 0.016 * k * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)),
        ],
        0.055,
        amount,
    )


# Track outline at the approach, visible on the orthophoto
route = np.array(json.loads(Path("../research/line.geojson").read_text())["geometry"]["coordinates"])
xy = (route - route.mean(axis=0)) * [0.64, 1]
xy = xy / np.ptp(xy[:, 0]) * 4.5
line(xy @ [[-0.6, 0.8], [0.8, 0.6]] + [185.3, 0.59], 0.065, 206)
tag(201.0, 2.27, "13", 1.9, 1.45, -81, 72)
tag(215, 3.04, "24h", 3.2, 1.78, -6, 170)
heart(218.0, 3.4, 3.3, 166)
tag(225, 3.55, "ADENAU", 7.3, 1.0, -3, 198)
tag(224, 2.38, "2025", 3.1, 0.68, 2, 112)
tag(235, 4.25, "EIFEL", 6.2, 1.55, 3, 136)
tag(242, 3.44, "24", 2.7, 1.7, 75, 140)
tag(244, 5.68, "1970", 3.0, 0.78, 4, 178)
tag(250, 5.15, "NORD", 4.9, 1.12, 3, 146)
tag(253, 3.5, "2024", 2.9, 0.66, 5, 126)
tag(256, 5.55, "82", 1.2, 1.43, -14, 185, gold)
heart(246, 3.1, 3.4, 140)
tag(270, 5.83, "RING", 5.3, 1.77, -5, 142)
tag(277, 4.33, "E I F E L", 7.2, 0.96, -1, 64)
tag(287, 7.24, "KARUSSELL", 10.5, 1.25, -1, 60)
tag(316, 4.67, "24H", 3.1, 1.88, -5, 60)
tag(339, 4.01, "GT", 2.24, 1.28, -76, 114)
tag(346, 2.1, "1973", 3.32, 0.8, 89, 166)
tag(350, 2.36, "RING", 3.84, 1.42, -86, 184)
for j in range(60):
    a = rng.uniform(218, 258) if j < 45 else rng.uniform(258, 344)
    b = rng.uniform(2.5, np.interp(a, s, R) - 0.6)
    if rng.random() < 0.54:
        t = np.linspace(0, 2 * np.pi, 26)
        line(np.c_[a + np.sin(t) * 0.28, b + np.cos(t) * 0.22], 0.037, rng.integers(55, 138))
    else:
        line(
            np.c_[a + np.linspace(-0.6, 0.6, 7), b + rng.uniform(-0.28, 0.28, 7)],
            0.036,
            rng.integers(72, 144),
        )
# Arcing entry brake streaks. The worn line passes through the depressed concrete lane.
tyre = chalk.copy()
for i in range(58):
    ls = np.linspace(rng.uniform(162, 236), rng.uniform(312, 391), 500)
    of = rng.normal(0, 0.27) + rng.choice([-0.76, 0.76])
    f = np.interp(ls, s, (road["ci"] + road["co"]) / 2)
    f += np.clip((208 - ls) / 44, 0, 1) ** 1.6 * 2.3 + np.clip((ls - 332) / 48, 0, 1) ** 1.6 * 2.3
    rr = f + of + 0.14 * np.sin(ls * 0.18 + i * 0.43)
    temp = np.zeros_like(chalk)
    cv2.polylines(
        temp, [uv(ls, rr)], False, int(rng.uniform(6, 20)), int(rng.uniform(0.095, 0.25) * rate), cv2.LINE_AA
    )
    tyre = cv2.add(tyre, temp)
tyre = cv2.GaussianBlur(tyre, (0, 0), 2)
for i in range(11):
    start = rng.uniform(176, 188) if i < 5 else rng.uniform(329, 343)
    ls = np.linspace(start, start + rng.uniform(8, 29), 220)
    base = np.interp(ls, s, (road["ci"] + road["co"]) / 2)
    off = rng.uniform(0.4, 2.2)
    rr = base + off + np.linspace(0.3, -0.22, len(ls)) + 0.025 * np.sin(ls)
    for dist in [0, 1.48]:
        line(np.c_[ls, rr + dist], rng.uniform(0.07, 0.19), rng.integers(69, 124), tyre, 0.004)
damage = cv2.resize(rng.random((h // 5, w // 5), dtype=np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
damage = np.clip(0.25 + damage * 0.87 + rng.normal(0, 0.175, (h, w)).astype("f"), 0, 1)
out = np.dstack([chalk * damage, gold * damage, tyre]).astype("uint8")
Image.fromarray(out).save("work/paint.png")
