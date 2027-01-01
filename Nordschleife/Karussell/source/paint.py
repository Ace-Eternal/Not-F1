"""Deterministic masks for the Karussell mesh, in metres along/across the road.

No aerial pixels or track photos are copied to either image. The lane coordinates,
the position of the outline at the approach and the distribution of markings come
from the DOP20 and laser survey. Small text and paint strokes are interpretations.
The channels are data, not sRGB:
    paint.png   white road art / ochre road art / deposited rubber
    patina.png  crack and tar / asphalt repair / exposed pale aggregate
Both use the Scuffs UV on the Blender mesh and its matching coordinates in WebGL.
"""

import argparse
import itertools
import json
from pathlib import Path

import cv2
import numpy as np
from alignment import station
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

RATE = 64
S0, S1 = 154, 396
D0, D1 = -8, 12
W, H = (S1 - S0) * RATE, (D1 - D0) * RATE


def load_site():
    """只有重建回旋弯遮罩时才需要原始测量缓存，全圈可以单独复用笔画。"""
    global ROAD, S, JOINTS, RETURNS, AGE
    with np.load("work/pavement.npz") as data:
        ROAD = dict(data)
    S = ROAD["s"]
    JOINTS = ROAD["joints"]
    # 扫描反射强度控制板材风化，不移动道路顶点。
    with np.load("work/finish.npz") as data:
        RETURNS = data["slabs"]
    assert len(RETURNS) + 1 == len(JOINTS)
    AGE = np.clip((1730 - RETURNS) / 220, 0, 1)


def lane(s, field):
    return np.interp(s, S, ROAD[field])


def concrete(s, f):
    return (1 - f) * lane(s, "ci") + f * lane(s, "co")


def centre(s):
    return (lane(s, "left") + lane(s, "right")) / 2


def pixels(p):
    return (p - [S0, D1]) * [RATE, -RATE] - 0.5


def plane():
    return np.zeros((H, W), np.uint8)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def noise(rng, n, sigma):
    # RMS normalisation makes the scale independent of the sample interval.
    return gaussian_filter1d(rng.standard_normal(n), sigma) * np.sqrt(sigma * 3.545)


def cloud(rng, shape, sx, sy):
    y, x = shape
    grid = rng.standard_normal((max(2, round(y / sy)), max(2, round(x / sx))), dtype="f")
    return cv2.resize(grid, (x, y), interpolation=cv2.INTER_CUBIC)


def poly(mask, points, tone, width=None, *, aa=2, add=False):
    """Local super-sampling preserves fine cracks at the exported texel pitch."""
    xy = pixels(np.asarray(points))
    pad = 3 + ((width or 0) * RATE)
    x, y = np.maximum(0, np.floor(xy.min(axis=0) - pad)).astype(int)
    x1, y1 = np.minimum(mask.shape[::-1], np.ceil(xy.max(axis=0) + pad)).astype(int)
    if x1 <= x or y1 <= y or tone < 1:
        return
    q = ((xy - [x, y] + 0.5) * aa - 0.5).round().astype("i")
    canvas = np.zeros(((y1 - y) * aa, (x1 - x) * aa), np.uint8)
    t = int(np.clip(tone, 1, 255))
    if width is None:
        cv2.fillPoly(canvas, [q], t, lineType=cv2.LINE_AA)
    else:
        # OpenCV adds a cap around the line, so nominal widths include ~1.7 px.
        thickness = max(1, round(width * RATE * aa - 1.7))
        cv2.polylines(canvas, [q], False, t, thickness, cv2.LINE_AA)
    if aa > 1:
        canvas = cv2.resize(canvas, (x1 - x, y1 - y), interpolation=cv2.INTER_AREA)
    dst = mask[y:y1, x:x1]
    if add:
        cv2.add(dst, canvas, dst=dst)
    else:
        np.maximum(dst, canvas, out=dst)


def wobble(points, rng, scale, spacing=0.025):
    p = np.asarray(points)
    dist = station(p)
    n = max(5, int(dist[-1] / spacing))
    t = np.linspace(0, dist[-1], n)
    q = np.column_stack([np.interp(t, dist, v) for v in p.T])
    q += np.column_stack([noise(rng, n, 1.3) for _ in range(2)]) * scale
    return q


# Strokes for hand-scrawled words on a six-by-nine grid, lower left first.
# Separate sub-paths and variant glyphs avoid the clean look of typesetting.
LETTERS = {
    "A": "003960 1553|003960 1353|0016425960 1353",
    "B": "00094869563303 334362502000",
    "C": "67290801025060|682908005060",
    "D": "00094967624000",
    "E": "69090060 0454",
    "F": "000969 0454",
    "G": "671908011050606434",
    "H": "0900 6960 0464",
    "I": "3930|090969 3930 0060",
    "J": "0969 49411002",
    "K": "0900 6903 2460",
    "L": "090060",
    "M": "0009346960|0019345960",
    "N": "00096069",
    "O": "106061686919080110|30100207195967625030",
    "P": "00094968653404",
    "Q": "196967625010020719 4260",
    "R": "00094968663504 3460",
    "S": "6829080624546361400001",
    "T": "0969 3930",
    "U": "090210506269",
    "V": "093069",
    "W": "0910355069",
    "X": "0960 0069",
    "Y": "093469 3430",
    "Z": "09690060",
    "0": "30100207195967625030|200207194967625020",
    "1": "063930|16293930 1060",
    "2": "07194967640060",
    "3": "096935556361501001",
    "4": "490363 5950",
    "5": "690905455562504000",
    "6": "5929070210506264450513",
    "7": "096910|096920 1454",
    "8": "341506185967553415012050625534",
    "9": "606759190705144465",
    "/": "0069",
    "-": "0454",
    ".": "3031",
    "+": "0464 3137",
}


def alphabet(dst, rng, s, d, word, width, height, deg, opacity, nib=0.06, style=1, underline=False):
    """Worn brush, roller or spray writing with a drifting baseline and pressure."""
    angle = np.radians(deg)
    transform = np.array([[np.cos(angle), np.sin(angle)], [np.sin(angle), -np.cos(angle)]])
    widths = np.array([(0.44 if ch in "1I. -/" else 1.0) * rng.uniform(0.85, 1.12) for ch in word])
    pitch = width / widths.sum()
    pen = -width / 2
    slant = rng.uniform(-0.14, 0.22)
    skew = rng.uniform(-0.06, 0.06)
    phase = rng.uniform(0, 2 * np.pi)
    for ch, size in zip(word, widths):
        start = pen
        pen += pitch * size
        if ch == " ":
            continue
        cap = height * rng.uniform(0.87, 1.11)
        floor = height * rng.uniform(-0.08, 0.07)
        stroke = rng.choice(LETTERS[ch].split("|"))
        drift = rng.uniform(-0.076, 0.076) + slant
        for path in stroke.split():
            a = np.array(list(map(int, path))).reshape(-1, 2) / [6.0, 9.0] - 0.5
            a += rng.normal(0, 0.034 if style else 0.013, a.shape)
            if style == 2 and len(a) > 3:
                a = np.vstack(
                    [
                        a[0],
                        np.stack([a[:-1] * 0.76 + a[1:] * 0.24, a[:-1] * 0.24 + a[1:] * 0.76], 1).reshape(
                            -1, 2
                        ),
                        a[-1],
                    ]
                )
            x = start + size * pitch * (0.51 + 0.76 * a[:, 0] + drift * a[:, 1])
            y = cap * a[:, 1] + floor + 0.043 * height * np.sin((x / width) * 9 + phase) + skew * x
            xy = np.c_[x, y] @ transform + [s, d]
            p = wobble(xy, rng, min(0.019, nib * 0.115), 0.026)
            poly(dst, p, opacity * rng.uniform(0.86, 1.09), nib * rng.uniform(0.83, 1.14))
    if underline:
        y = -height * rng.uniform(0.64, 0.81)
        p = np.array([[-0.52 * width, y], [0.08 * width, y + 0.022], [0.55 * width, y - 0.043]]) @ transform + [
            s,
            d,
        ]
        poly(dst, wobble(p, rng, 0.012), opacity * 0.72, nib * 0.72)


def fans(white, yellow):
    rng = np.random.default_rng(1983)
    # Outline is the project OSM trace fitted to the white contour on the 2023
    # ortho via a reflected affine transform in the station/offset frame.
    route = np.array(json.loads(Path("../research/line.geojson").read_text())["geometry"]["coordinates"])
    xy = (route - route.mean(axis=0)) * [0.64, 1.0]
    xy = xy / np.ptp(xy[:, 0]) * [1.0, -1.0]
    c, t = np.cos(2.85768), np.sin(2.85768)
    xy = xy @ [[c, t], [-t, c]] @ [[5.86029, -0.39531], [0.0, 5.71549]] + [187.267, -0.530]
    # A narrow strip of the contour lies right beside the later stripe.
    # The surveyed stripe takes priority over this decorative feature.
    xy[:, 1] = np.maximum(xy[:, 1], lane(xy[:, 0], "left") + 0.134)
    poly(white, wobble(xy, rng, 0.014), 175, 0.098)
    # The surviving daytime shapes are sparse at the entry and concentrated
    # in one band of upper asphalt. Lettering is deliberately interpreted.
    anchors = [
        (173.16, -1.9, "24H", 2.5, 0.79, 89, 88, 0.077),
        (176.8, -3.1, "73", 1.1, 0.52, 69, 65, 0.063),
        (187.82, -1.87, "RING", 2.42, 0.43, 74, 233, 0.099),
        (195.37, -0.85, "1972", 3.94, 0.86, 64, 57, 0.065),
        (212.77, 3.64, "K", 1.1, 0.86, 173, 103, 0.15),
        (218.34, 2.4, "14", 1.25, 0.56, -90, 198, 0.093),
        (221.11, 3.92, "006", 4.37, 2.41, 87, 192, 0.103),
        (224.0, 3.27, "EIFEL", 3.25, 0.69, -14, 120, 0.068),
        (230.82, 5.46, "F1", 2.19, 1.21, 2, 214, 0.213),
        (234.79, 2.83, "NRW", 2.8, 0.8, 4, 100, 0.079),
        (241.59, 4.91, "24", 1.98, 1.23, -4, 195, 0.174),
        (245.54, 3.88, "K O", 4.13, 1.26, 95, 164, 0.096),
        (246.1, 6.81, "RING", 3.14, 1.02, 181, 228, 0.175),
        (249.6, 6.75, "24H", 2.61, 0.89, 180, 137, 0.145),
        (252.59, 5.76, "73", 2.28, 1.62, -2, 182, 0.12),
        (257.08, 3.21, "82", 1.5, 0.53, 83, 165, 0.115),
        (256.6, 7.17, "KO", 1.62, 0.91, -3, 115, 0.109),
        (268.58, 4.09, "GT", 1.46, 0.63, -79, 108, 0.063),
        (281.88, 3.16, "23", 1.4, 0.6, 90, 155, 0.087),
        (285.23, 5.22, "E I F E L", 4.9, 0.85, 176, 163, 0.093),
        (285.65, 6.98, "C", 0.96, 1.47, -7, 166, 0.113),
        (313.84, 4.72, "RA", 2.13, 1.11, -98, 49, 0.091),
        (333.47, 4.86, "B", 2.04, 1.74, 91, 185, 0.127),
        (334.72, 5.13, "93", 1.97, 0.87, 83, 111, 0.096),
        (337.24, 6.14, "NBR", 4.22, 0.84, -92, 115, 0.1),
        (341.87, 3.45, "1973", 2.11, 1.24, 87, 183, 0.102),
        (347.95, 2.59, "EIFEL", 6.14, 1.49, 90, 211, 0.201),
        (349.99, 2.22, "24H", 4.66, 1.38, 88, 208, 0.195),
        (351.91, 3.18, "RENNEN", 6.73, 1.28, 94, 163, 0.16),
        (357.12, 2.65, "2024", 3.78, 1.07, 91, 82, 0.115),
    ]
    for i, args in enumerate(anchors):
        if args[2] == "006":
            # Two adjoining, hand-rolled ovals from the tall shoulder marking.
            for d in [2.69, 4.12]:
                r = np.linspace(-0.85, 5.28, 95)
                oval = np.c_[
                    221.07 + 1.14 * np.cos(r) + 0.05 * np.sin(3 * r), d + 0.702 * np.sin(r) - 0.095 * np.cos(r)
                ]
                poly(white, wobble(oval, rng, 0.017), 176, 0.105)
            alphabet(white, rng, 221.23, 5.35, "6", 1.02, 2.12, 83, 175, 0.12, 2)
        else:
            alphabet(white, rng, *args, style=0 if args[0] > 344 else i % 3, underline=i in [1, 8, 16, 24])

    # Weathered traces of several years of paint. Large gaps are intentional.
    small = (
        "16",
        "FULDA",
        "24",
        "08",
        "E+L",
        "NRW",
        "NBR",
        "KAR",
        "E",
        "RING",
        "76",
        "7",
        "21",
        "K",
        "73",
        "FL",
        "EHR",
        "93",
        "GT",
        "SP9",
        "1",
        "KO",
        "4/6",
        "S",
        "3",
        "AW",
        "VLN",
        "R",
        "BM",
        "19",
        "BR",
        "R+M",
        "M",
        "T",
        "9",
        "AHR",
        "2022",
        "B",
        "CUP",
    )
    zones = [
        (167, 181, 3),
        (189, 203, 5),
        (206, 219, 6),
        (221, 238, 67),
        (238, 251, 59),
        (251, 264, 19),
        (264, 290, 31),
        (290, 305, 12),
        (306, 329, 9),
        (329, 344, 13),
        (350, 367, 16),
    ]
    for lo, hi, count in zones:
        for _ in range(count):
            x = rng.uniform(lo, hi)
            low = lane(x, "co") + 0.6 if 203 <= x <= 345 else lane(x, "left") + 0.95
            high = lane(x, "right") - 0.53
            y = rng.uniform(low, high)
            word = rng.choice(small)
            height = rng.uniform(0.36, 0.97)
            width = np.clip(len(word) * height * rng.uniform(0.54, 1.4), 0.53, 4.33)
            theta = rng.choice([0, 0, 0, 90, -90, 180, 180]) + rng.normal(0, 8.2)
            opacity = rng.triangular(18, 48, 101) * (0.65 if x < 207 else 1)
            if rng.random() < 0.057:
                layer = yellow
                opacity *= 0.75
            else:
                layer = white
            alphabet(
                layer,
                rng,
                x,
                y,
                word,
                width,
                height,
                theta,
                opacity,
                rng.uniform(0.036, 0.091),
                int(rng.integers(0, 3)),
                rng.random() < 0.125,
            )

    # Rim of the round emblem at station 245; sparse checked fields nearby.
    a = np.linspace(0, np.pi * 2, 120)
    for diameter in [1.31, 1.13]:
        xy = np.c_[245.53 + 0.5 * diameter * np.cos(a), 4.53 + 0.5 * diameter * np.sin(a)]
        poly(white, wobble(xy, rng, 0.008), 149, 0.067)
    for x, y, angle, unit, rows, cols in [
        (245.53, 4.53, 21, 0.197, 3, 4),
        (239.31, 2.14, -3, 0.184, 2, 10),
        (222.12, 5.55, -8, 0.145, 2, 8),
        (335.32, 4.17, 82, 0.22, 2, 5),
    ]:
        c, t = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        for row in range(rows):
            for col in range(cols):
                if (row + col) % 2:
                    continue
                xy = (
                    (np.array([[0, 0], [1, 0], [1, 1], [0, 1]]) + [col - cols * 0.5, row - rows * 0.5]) * unit
                ) @ [[c, t], [-t, c]]
                poly(white, xy + [x, y] + rng.normal(0, 0.015, xy.shape), rng.uniform(115, 207))


def rolling(rubber):
    """Superpose asymmetric tyre pairs. Fine brakes use broken ribbed edges."""
    rng = np.random.default_rng(2537)
    ss = np.arange(S0, S1, 1 / RATE)
    bowl = gaussian_filter1d(concrete(ss, 0.5), int(1.26 * RATE))
    # The most heavily loaded wheels stay on the inner lane in the concrete.
    # Smooth crossovers avoid copying the artificial ci/co edge extensions
    # into braking marks at the approach and exit.
    approach = PchipInterpolator(
        [154, 163, 178, 190, 198, 205, 213], [-0.27, 0.10, 0.93, 1.21, 0.18, -0.8, -0.18]
    )(np.clip(ss, 154, 213))
    depart = PchipInterpolator([332, 339, 343, 348, 358, 373, 396], [0.71, 0.52, 0.68, 1.89, 2.62, 2.07, 1.73])(
        np.clip(ss, 332, 396)
    )
    a = smooth((ss - 201) / 10)
    b = smooth((ss - 335) / 11)
    line = (approach * (1 - a) + bowl * a) * (1 - b) + depart * b

    def pass_line(s):
        return np.interp(s, ss, line)

    # Diffuse rubber left by passing traffic. Each pass has a different contact
    # patch and lateral bias. The shoulders of these bands remain feathered.
    for _ in range(71):
        length = rng.uniform(18, 120)
        start = rng.uniform(181, 350) - 0.47 * length
        st = np.linspace(start, start + length, 320)
        offset = rng.normal(0, 0.36)
        d = pass_line(st) + offset + noise(rng, len(st), 21) * 0.16
        roll = rng.uniform(0.671, 0.873)
        for side in (-1, 1):
            path = np.c_[st, d + roll * side + noise(rng, len(st), 29) * 0.046]
            # Raked attachment and exit of the contact patch.
            amount = rng.uniform(2, 10)
            for j in range(5):
                k = 64 * j
                poly(
                    rubber,
                    path[k : k + 65],
                    amount * [0.27, 0.68, 1, 0.72, 0.24][j],
                    rng.uniform(0.17, 0.34),
                    aa=1,
                    add=True,
                )
    cv2.GaussianBlur(rubber, (0, 0), sigmaX=0.42 * RATE, sigmaY=0.078 * RATE, dst=rubber)
    # Long accumulations of rubber above the low-frequency pass marks.
    # Preserve a pale corridor between the two contact bands.
    for side in [-1, 1]:
        age = noise(rng, len(ss), 128) * 0.048
        y0 = line + side * (0.745 + age) + noise(rng, len(ss), 200) * 0.075
        y1, y2 = np.floor((D1 - np.array([y0.max(), y0.min()])) * RATE).astype(int) + [-91, 91]
        offset = D1 - (np.arange(y1, y2, dtype="f") + 0.5)[:, None] / RATE - y0.astype("f")
        amplitude = (25 if side == 1 else 22) + noise(rng, len(ss), 200) * 5
        amplitude *= 0.23 + 0.77 * smooth((ss - 184) / 24) * smooth((365 - ss) / 22)
        sigma = 0.258 + noise(rng, len(ss), 230) * 0.033
        band = np.exp(-0.5 * (offset / sigma.astype("f")) ** 2)
        load = 0.94 + cloud(rng, band.shape, 51, 3) * 0.16 + cloud(rng, band.shape, 19, 1.55) * 0.09
        dst = rubber[y1:y2, :]
        cv2.add(dst, np.clip(amplitude * band * load, 0, 95).astype("uint8"), dst=dst)

    # Locked-wheel marks mostly on the approach, plus a few scuffed arrivals
    # high on the outside where a car has missed the concrete.
    for i in range(28):
        if i < 12:
            first = rng.uniform(160, 200)
            last = min(first + rng.uniform(6, 34), 211)
            bias = rng.uniform(-1.05, 1.1)
        elif i < 21:
            first = rng.uniform(330, 351)
            last = min(first + rng.uniform(3.5, 23), 383)
            bias = rng.uniform(-0.45, 0.87)
        elif i < 24:
            first = rng.uniform(196, 205)
            last = first + rng.uniform(16, 37)
            bias = rng.uniform(2.26, 3.75)
        else:
            first = rng.uniform(224, 318)
            last = first + rng.uniform(6, 27)
            bias = rng.uniform(-0.31, 0.4)
        n = max(55, int((last - first) * 20))
        st = np.linspace(first, last, n)
        f = np.linspace(0, 1, n)
        y = pass_line(st) + bias + rng.uniform(-0.39, 0.38) * (f - 0.5)
        y += np.sin(f * np.pi) * rng.uniform(-0.25, 0.24)
        if 21 <= i < 24:
            y = gaussian_filter1d(lane(st, "co"), max(1, int(n / 7))) + bias - 1.65
        half = rng.uniform(0.69, 0.88)
        for side in [-1, 1]:
            if rng.random() < 0.23:
                continue
            trace = y + side * half + rng.uniform(-0.03, 0.03) + noise(rng, n, 14) * 0.008
            width = rng.uniform(0.138, 0.25)
            amount = rng.triangular(29, 57, 127) * (1 if i < 24 else 0.67)
            # Lift and re-apply: smear starts hard and breaks up as rolling resumes.
            xlo, xhi = np.floor((np.array([first, last]) - S0) * RATE).astype(int) + [-30, 30]
            ylo, yhi = np.floor((D1 - np.array([trace.max(), trace.min()])) * RATE).astype(int) + [-27, 27]
            patch = np.zeros((yhi - ylo, xhi - xlo), np.uint8)
            path = pixels(np.c_[st, trace]) - [xlo, ylo]
            cv2.polylines(patch, [path.round().astype("i")], False, 108, int(width * RATE - 0.5), cv2.LINE_AA)
            for j in range(9):
                offset = rng.uniform(-0.51, 0.51) * width * RATE
                curved = path + [0, offset]
                cv2.polylines(
                    patch, [curved.round().astype("i")], False, int(rng.uniform(39, 212)), 1, cv2.LINE_AA
                )
            ramp = np.linspace(0, 1, xhi - xlo)
            pressure = smooth((ramp - 0.04) / rng.uniform(0.08, 0.43)) * smooth(
                (0.95 - ramp) / rng.uniform(0.19, 0.58)
            )
            pressure *= np.clip(0.87 + noise(rng, len(pressure), 12) * 0.12, 0.52, 1.08)
            shape = np.clip(patch.astype("f") * pressure * (amount / 147), 0, 255).astype("uint8")
            area = rubber[ylo:yhi, xlo:xhi]
            cv2.add(area, shape, dst=area)


def fracture(dst, rng, a, b, depth, width, jag, forks=0):
    """Aggregate-scale deviations at branching edges of a repaired crack."""
    delta = b - a
    length = np.linalg.norm(delta)
    normal = delta[::-1] * [-1, 1] / length
    n = max(7, int(length / 0.018))
    t = np.linspace(0, 1, n)
    p = a + t[:, None] * delta
    jitter = noise(rng, n, max(3, n / 9)) * 0.56 + noise(rng, n, 1.7) * 0.32 + rng.standard_normal(n) * 0.12
    p += (jag * jitter * np.sin(np.pi * t) ** 0.54)[:, None] * normal
    breaks = np.linspace(0, n - 1, 5).astype(int)
    for u, v, k in zip(breaks[:-1], breaks[1:], [1, 0.91, 0.65, 0.39]):
        poly(dst, p[u : v + 1], depth * k * rng.uniform(0.82, 1), width * k, aa=4)
    for _ in range(forks):
        u = rng.integers(n // 5, n * 2 // 3)
        end = p[u] + delta * rng.uniform(0.09, 0.36) + normal * length * rng.uniform(-0.24, 0.24)
        fracture(dst, rng, p[u], end, depth * 0.67, width * 0.67, jag * 0.54)


def spall(light, repairs, seams, rng, point, axis, depth, length, old):
    """A flake broken from a casting edge, sometimes filled with darker mortar."""
    t = np.linspace(-1, 1, max(7, int(length / 0.013)))
    normal = np.array([axis[1], -axis[0]])
    rim = point + t[:, None] * length * 0.5 * axis
    h = depth * (0.86 - 0.57 * t * t) * rng.uniform(0.51, 1.19, len(t))
    profile = rim + h[:, None] * normal
    poly(
        repairs if old else light,
        np.vstack((rim[0], profile, rim[-1])),
        rng.uniform(42, 152) if old else rng.uniform(54, 183),
    )
    poly(seams, profile, rng.uniform(62, 141) if old else rng.uniform(22, 54), 0.012, aa=4)
    if length > 0.188:
        poly(light, profile + 0.014 * normal, rng.uniform(40, 94), 0.013, aa=4)


def repairs_at_slabs(seams, repairs, light):
    rng = np.random.default_rng(5646)
    # Narrow longitudinal joints where the casting meets the bitumen. The
    # inside d-line sits on asphalt and has the slimmer bead.
    for key in ("ci", "co"):
        s = np.linspace(JOINTS[0], JOINTS[-1], 7000)
        d = lane(s, key)
        vel = noise(rng, len(s), 7) * 0.006
        path = np.c_[s, d + vel]
        poly(seams, path, 101 if key == "ci" else 127, 0.038 if key == "ci" else 0.046)
        for _ in range(84):
            start = rng.integers(0, len(s) - 230)
            length = int(np.exp(rng.uniform(1.8, 5.4)))
            section = path[start : start + length]
            poly(seams, section, rng.uniform(55, 184), rng.uniform(0.018, 0.072))
        # Faint asphalt feathering along the strip above the trough.
        sign = -1 if key == "ci" else 1
        shadow = np.c_[s, d + sign * (0.02 + 0.011 * noise(rng, len(s), 8))]
        poly(repairs, shadow, 116, 0.094)
        # A dark margin, pockets of trapped rubber and pale chipped fragments
        # where the exposed lip of each sheet meets the asphalt course.
        s0, s1 = ((JOINTS[[0, -1]] - S0) * RATE).round().astype(int)
        d0, d1 = np.floor((D1 - np.array([d.max(), d.min()])) * RATE).astype(int) + [-27, 27]
        x = S0 + (np.arange(s0, s1) + 0.5) / RATE
        margin = sign * (D1 - (np.arange(d0, d1) + 0.5)[:, None] / RATE - lane(x, key))
        width = 0.065 + noise(rng, len(x), 11) * 0.013
        weight = (0.95 + 0.16 * noise(rng, len(x), 31)) * (1 + 0.23 * cloud(rng, margin.shape, 7, 2.1))
        feather = np.exp(-np.abs(margin - 0.006) / np.maximum(width, 0.026))
        bed = repairs[d0:d1, s0:s1]
        cv2.add(bed, np.clip(weight * feather * 68, 0, 99).astype("uint8"), dst=bed)
    # Joint positions on the measured mesh must survive every level of detail.
    for j, t in enumerate(JOINTS):
        old = AGE[max(0, j - 1) : j + 1].max()
        lo, hi = lane(t, "ci"), lane(t, "co")
        count = int((hi - lo) * 40)
        q = np.c_[t + 0.003 * noise(rng, count, 1.08), np.linspace(lo, hi, count)]
        poly(seams, q, rng.uniform(102, 153), rng.uniform(0.026, 0.041))
        for side in [-1, 1]:
            for _ in range(rng.poisson(4 + old * 8)):
                i = rng.integers(0, count - 6)
                k = min(count, i + rng.integers(4, 23))
                poly(seams, q[i:k] + [side * 0.01, 0], rng.uniform(40, 171), rng.uniform(0.016, 0.054))
            for _ in range(rng.poisson(2 + old * 7)):
                loc = rng.choice(
                    [rng.uniform(lo + 0.06, hi - 0.06), lo + 0.054, hi - 0.054], p=[0.82, 0.09, 0.09]
                )
                size = rng.triangular(0.05, 0.095, 0.31) * (0.78 + old * 0.44)
                spall(
                    light,
                    repairs,
                    seams,
                    rng,
                    np.array([t, loc]),
                    np.array([0, side]),
                    rng.uniform(0.023, 0.084) * (0.67 + old * 0.88),
                    size,
                    rng.random() < 0.5,
                )
    for i, (a, b) in enumerate(itertools.pairwise(JOINTS)):
        old = AGE[i]
        # Isolated splinters at the asphalt lip and a few battered corners.
        for _ in range(rng.poisson(1 + old * 7)):
            t = rng.uniform(a + 0.06, b - 0.06)
            k = rng.choice(["ci", "co"], p=[0.23, 0.77])
            axis = np.array([1 if k == "co" else -1, 0])
            spall(
                light,
                repairs,
                seams,
                rng,
                np.array([t, lane(t, k)]),
                axis,
                rng.uniform(0.02, 0.084),
                rng.uniform(0.045, 0.225),
                rng.random() < 0.4,
            )
        if old > 0.26 and rng.random() < 0.60:
            edge = rng.choice(["ci", "co"])
            end = 1 if edge == "ci" else -1
            t = rng.uniform(a + 0.32, b - 0.32)
            p = np.array([t, lane(t, edge)])
            q = p + np.array([rng.uniform(-0.41, 0.41), end * rng.uniform(0.24, 0.86)])
            fracture(seams, rng, p, q, 169, 0.019, 0.061, 1)
        if old > 0.65:
            for _ in range(rng.integers(1, 4)):
                t = rng.choice([a, b])
                p = np.array([t, concrete(t, rng.uniform(0.13, 0.91))])
                q = p + np.array([(-1 if t == b else 1) * rng.uniform(0.22, 0.95), rng.uniform(-0.26, 0.26)])
                fracture(seams, rng, p, q, 134, 0.014, 0.039, 1)
        # Larger worn islands in older panels are oriented along the tyre path.
        for _ in range(rng.poisson(1 + old * 8)):
            t = rng.uniform(a + 0.12, b - 0.12)
            p = np.array([t, concrete(t, rng.uniform(0.09, 0.91))])
            rad = rng.uniform(0.05, 0.18)
            phi = np.linspace(0, 2 * np.pi, 28)
            lobes = np.c_[rad * np.cos(phi), rad * rng.uniform(0.22, 0.92) * np.sin(phi)]
            poly(light, p + lobes * rng.uniform(0.48, 1.26, (len(phi), 1)), rng.uniform(14, 65))


def scars(seams, repairs, light):
    """Edge pitting, broken seal residue and scattered pockets of fine aggregate."""
    rng = np.random.default_rng(51607)
    for age, a, b in zip(AGE, JOINTS, JOINTS[1:]):
        for _ in range(rng.poisson(14 + age * 29)):
            t = rng.uniform(a + 0.08, b - 0.08)
            mode = rng.random()
            f = rng.uniform(0.014, 0.986)
            if mode < 0.3:
                t = rng.choice([a + 0.078, b - 0.078])
            elif mode < 0.63:
                f = rng.choice([0.033, 0.967])
            n = rng.integers(4, 16)
            grain = rng.normal(0, [0.086, 0.042], (n, 2)) + [t, concrete(t, f)]
            strength = rng.uniform(0.26, 1)
            for x, y in pixels(grain):
                x, y = round(x), round(y)
                size = int(rng.choice([1, 1, 1, 2]))
                cv2.circle(seams, (x, y), size, int(strength * rng.uniform(64, 178)), -1, cv2.LINE_AA)
                cv2.circle(
                    light, (x - size, y - size), 1, int(strength * rng.uniform(45, 124)), -1, cv2.LINE_AA
                )
        # Thin scuffs at leading and trailing corners, intermittent rather than
        # a regular outline drawn around every casting.
        for _ in range(rng.poisson(2 + age * 4)):
            which = rng.choice([-1, 1])
            offset = rng.uniform(0.035, 0.173) * which
            t = (a if which == 1 else b) + offset
            begin = rng.uniform(0.03, 0.76)
            u = np.linspace(begin, min(begin + rng.uniform(0.10, 0.47), 0.98), 42)
            q = np.c_[t + 0.013 * noise(rng, len(u), 4), concrete(t, u)]
            poly(repairs, q, rng.uniform(42, 128), rng.uniform(0.036, 0.085))
            poly(light, q + [0.025 * which, 0], rng.uniform(38, 85), 0.018)


def asphalt_details(seams, repairs, light):
    rng = np.random.default_rng(1991)
    # Against the outer edge the narrow resurfacing ribbon is visible in both
    # the DOP and return strip. It tapers into the white exit line.
    s = np.linspace(207, 344, 7001)
    right = lane(s, "right")
    centreline = right - np.interp(
        s, [207, 228, 251, 279, 302, 318, 339, 344], [0.15, 0.56, 1.38, 1.75, 1.55, 1.36, 0.43, 0.1]
    )
    start = centreline + 0.012 * noise(rng, len(s), 4)
    poly(repairs, np.vstack([np.c_[s, start], np.c_[s, right - 0.035][::-1]]), 43)
    poly(seams, np.c_[s, start], 63, 0.035)
    for _ in range(57):
        k = rng.integers(0, len(s) - 300)
        l = k + rng.integers(9, 300)
        poly(seams, np.c_[s[k:l], start[k:l]], rng.uniform(31, 115), rng.uniform(0.02, 0.048))
    # Small asphalt repairs and split edges in the region visible to the driver.
    for a, b, fraction, width in [
        (163.2, 168.8, 0.86, 0.16),
        (191.4, 195.1, 0.17, 0.24),
        (204.66, 209.31, 0.28, 0.44),
        (224, 230, 0.68, 0.32),
        (248.54, 252, 0.09, 0.24),
        (263.0, 268.46, 0.31, 0.46),
        (283.81, 291.3, 0.81, 0.36),
        (307.16, 308.25, 0.14, 0.78),
        (326.75, 330.67, 0.43, 0.41),
        (345.48, 347.12, 0.72, 0.80),
        (355.21, 357.36, 0.31, 0.28),
        (368.45, 370.17, 0.21, 0.42),
        (381.63, 388.53, 0.61, 0.19),
    ]:
        st = np.linspace(a, b, round((b - a) / 0.027))
        lo = lane(st, "co") if 203.88 < a < 344.52 else lane(st, "left")
        hi = lane(st, "right")
        d = lo + (hi - lo) * fraction
        patch = np.vstack([np.c_[st, d - width / 2], np.c_[st, d + width / 2][::-1]])
        patch = wobble(np.vstack([patch, patch[0]]), rng, 0.019)
        poly(repairs, patch, rng.uniform(71, 181))
        poly(seams, patch, rng.uniform(41, 105), rng.uniform(0.018, 0.037))
        if rng.random() < 0.56:
            p = patch[rng.integers(len(patch))]
            fracture(seams, rng, p, p + [0.86, 0.18], 106, 0.022, 0.087, 2)
    for _ in range(104):
        st = rng.uniform(158, 392)
        lo, hi = lane(st, "left"), lane(st, "right")
        if 203.88 < st < 344.52:
            lo = lane(st, "co")
        start = np.array(
            [
                st,
                rng.choice(
                    [lo + rng.uniform(0.15, 0.4), hi - rng.uniform(0.2, 0.6), rng.uniform(lo + 0.3, hi - 0.3)]
                ),
            ]
        )
        extent = rng.uniform(0.27, 1.68)
        angle = rng.uniform(-np.pi * 0.39, np.pi * 0.39)
        end = start + extent * np.array([np.cos(angle), np.sin(angle)])
        fracture(
            seams, rng, start, end, rng.uniform(66, 191), rng.uniform(0.011, 0.032), 0.095, rng.integers(0, 3)
        )
    # Pinch of pale gravel tint beside the gutter, feathered rather than painted white.
    s = np.linspace(211, 338, 5700)
    d = lane(s, "ci") - 0.02
    poly(light, np.c_[s, d + noise(rng, len(s), 3) * 0.012], 38, 0.043)


def reflectance(repairs, light):
    """Only keep within-slab contrast corroborated by both airborne swaths.

    Surface reflectance here is a cue to broad material changes, not a
    measurement of colour or a classification of the cause of each mark.
    The two source medians and uncertain outside margins are removed per
    slab. The elevation holdout remains excluded via the original split.
    """
    from alignment import project
    from section import split

    p, _ = split()
    s, d = project(p[:, :2])
    k = np.clip(np.searchsorted(JOINTS, s) - 1, 0, len(JOINTS) - 2)
    u = (s - JOINTS[k]) / (JOINTS[k + 1] - JOINTS[k])
    c = lane(s, "ci")
    v = (d - c) / (lane(s, "co") - c)
    good = (u > 0.025) & (u < 0.976) & (v > 0.035) & (v < 0.96)
    counts = dict(zip(*np.unique(p[good, 4].astype(int), return_counts=True)))
    print("Interior laser returns:", {int(k): int(v) for k, v in counts.items()})
    if len(counts) != 2:
        raise ValueError("Expected two overlapping laser swaths on the concrete")

    for i, (a, b) in enumerate(itertools.pairwise(JOINTS)):
        pair = []
        for flight in counts:
            m = good & (k == i) & (p[:, 4] == flight)
            ind = ((v[m] * 32).astype(int), (u[m] * 40).astype(int))
            z = p[m, 5]
            if len(z) < 20:
                raise ValueError(f"Too few samples in swath {flight} on slab {i + 1}")

            # About 10 cm per analysis cell. Use a 25 cm footprint for returns
            # with a mean density of ~12 / m² in each of the two flight strips.
            def raster(values, coords=ind):
                dest = np.zeros((32, 40), np.float32)
                np.add.at(dest, coords, values)
                return cv2.GaussianBlur(dest, (0, 0), 2.65, borderType=cv2.BORDER_CONSTANT)

            pair.append(raster(np.clip(z - np.median(z), -240, 240)) / np.maximum(raster(1), 0.018))
        r1, r2 = pair
        common = np.where(r1 * r2 > 0, np.sign(r1) * np.minimum(abs(r1), abs(r2)), 0)
        x0, x1 = np.round((np.array([a, b]) - S0) * RATE).astype(int)
        st = S0 + (np.arange(x0, x1) + 0.5) / RATE
        lo, hi = lane(st, "ci"), lane(st, "co")
        y0, y1 = round((D1 - hi.max()) * RATE), round((D1 - lo.min()) * RATE)
        ds = D1 - (np.arange(y0, y1) + 0.5)[:, None] / RATE
        su = (st - a) / (b - a)
        dv = (ds - lo) / (hi - lo)
        z = cv2.remap(
            common,
            np.broadcast_to(su * 40 - 0.5, dv.shape).astype("f"),
            (dv * 32 - 0.5).astype("f"),
            cv2.INTER_CUBIC,
            borderMode=cv2.BORDER_REPLICATE,
        )
        z *= smooth(np.minimum(dv, 1 - dv) / 0.06) * smooth(np.minimum(su, 1 - su) / 0.029)
        for mask, tone in (
            (repairs, np.clip((-z - 8) * 0.99, 0, 165)),
            (light, np.clip((z - 8) * 0.95, 0, 132)),
        ):
            dst = mask[y0:y1, x0:x1]
            np.maximum(dst, tone.astype("uint8"), out=dst)


def weather(white, yellow, rubber, seams, repairs, light):
    """Erode every marking in one common coordinate field, without tile repeats."""
    rng = np.random.default_rng(3992)
    # All gradients fade to zero before either end of the atlas. Otherwise the
    # CLAMP_TO_EDGE sampler in the game would leave a streak along the straights.
    st = S0 + (np.arange(W, dtype="f") + 0.5) / RATE
    ds = D1 - (np.arange(H, dtype="f") + 0.5)[:, None] / RATE
    low = lane(st, "left").astype("f")
    hi = lane(st, "right").astype("f")
    outer = np.where((st >= JOINTS[0]) & (st <= JOINTS[-1]), lane(st, "co"), low).astype("f")
    fade = smooth((st - S0 - 0.75) / 4) * smooth((S1 - 0.75 - st) / 4)
    road_edge = (ds >= low - 0.10) & (ds <= hi + 0.09)
    art_zone = (ds >= outer + 0.06) & (ds <= hi - 0.04)
    # Fine holes and larger patches of flaking paint. The coarser abrasions
    # continue from one glyph into the next rather than following the brush.
    flecks = cloud(rng, (H, W), 4.7, 3.4)
    variation = cloud(rng, (H, W), 19, 14)
    grains = rng.standard_normal((H, W), dtype="f")
    eroded = np.clip(0.78 + 0.235 * variation + 0.29 * flecks + 0.222 * grains, 0, 1)
    for mask in [white, yellow]:
        mist = cv2.GaussianBlur(mask, (0, 0), 1.61)
        mask[:] = np.clip(
            (0.92 * mask.astype("f") + 0.145 * mist.astype("f")) * eroded * art_zone * fade, 0, 255
        )
    del eroded, mist
    # Pigment and tyres coexist where old writing extends onto the racing line.
    streaks = cloud(rng, (H, W), 17, 1.85)
    rubber[:] = np.clip(
        rubber
        * np.clip(0.99 + 0.084 * grains + 0.11 * streaks + 0.071 * variation, 0.5, 1.45)
        * road_edge
        * fade,
        0,
        203,
    )
    del streaks
    seams[:] = np.clip(
        seams * np.clip(0.96 + 0.19 * grains + 0.098 * flecks, 0.34, 1.26) * road_edge * fade, 0, 244
    )
    repairs[:] = np.clip(
        repairs * np.clip(1 + 0.12 * flecks + 0.10 * grains + 0.136 * variation, 0.42, 1.52) * road_edge * fade,
        0,
        230,
    )
    light[:] = np.clip(
        light
        * np.clip(0.93 + 0.259 * flecks + 0.22 * grains + 0.14 * variation, 0.21, 1.56)
        * road_edge
        * fade,
        0,
        209,
    )


def render(out):
    load_site()
    white, yellow, rubber, seams, repairs, light = [plane() for _ in range(6)]
    reflectance(repairs, light)
    fans(white, yellow)
    rolling(rubber)
    repairs_at_slabs(seams, repairs, light)
    asphalt_details(seams, repairs, light)
    scars(seams, repairs, light)
    weather(white, yellow, rubber, seams, repairs, light)
    out.mkdir(parents=True, exist_ok=True)
    for name, channels in [("paint", (white, yellow, rubber)), ("patina", (seams, repairs, light))]:
        data = np.dstack(channels)
        assert data.shape == (H, W, 3) and np.all(data.max(axis=(0, 1)) > 0)
        assert not np.any(data[:, [0, -1]]) and not np.any(data[[0, -1]])
        target = out / (name + ".png")
        Image.fromarray(data).save(target, compress_level=6)
        print(name, target, W, H, target.stat().st_size, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out", type=Path, default=Path("work"), help="Destination folder relative to the scene"
    )
    render(parser.parse_args().out)
