"""PBR channels for the surveyed Karussell surface. Run with the external environment.

All source scans are CC0 Poly Haven assets. They supply mineral shapes and
material variation, not surveyed coordinates or claims about actual distress.
The traffic field follows the measured road positions and local orientations.

    stone.png     exposed rock / cement film / hairline and pores
    stoneNR.png   tangent normal X and Y / microsurface roughness
    traffic.png   tyre polish / macro colour variation / distress and dirt

All maps use Non-Color sampling. The first two maps are tileable at two metres;
traffic follows Exposure UVs on the open 10–516 m road, with no repetition.
"""

import argparse
import hashlib
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter

BASE = Path(__file__).resolve().parents[1]
WORK = BASE / "work"
DEST = WORK / "photographic" / "surface"
URL = "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k"
NAMES = {"Diffuse": "diff", "AO": "ao", "Rough": "rough", "nor_gl": "nor_gl"}
FILES = {
    (
        "gravel_embedded_concrete_02",
        "Diffuse",
    ): "ed58085bbf23f8e5b29270f023a6c659b9af4a7e1f4662619629eb56a7e30894",
    (
        "gravel_embedded_concrete_02",
        "AO",
    ): "b9af8c70ff311a8e35c20a72c5872ce421f25856a2ff01dd890eb03832d20ea5",
    (
        "gravel_embedded_concrete_02",
        "Rough",
    ): "9d39fc758e955fd9a86faae52c79fe4706f9949ba369f5293d4ade1027363a8c",
    (
        "gravel_embedded_concrete_02",
        "nor_gl",
    ): "16e77884656c4f15564cf1b404999c17d5f1851ae603f0a9f0d3a65d8290c298",
    ("concrete_floor_01", "Diffuse"): "ca24c52dabae67ef49093f91d8f9b9e5328a3b9fcb1327742ff6181ee542e017",
    ("concrete_floor_01", "nor_gl"): "796b010208e346bbeec4c468f286c3892852a454f77cb516d6f4a6e7c240de01",
    (
        "concrete_floor_worn_02",
        "Diffuse",
    ): "78b3a3431d2803508cbcb683195c31d74af26d895cc17f708007f6b46c52b740",
    ("concrete_floor_worn_02", "AO"): "70cf27dc39823a90d95ef9bc3b5ee5286309be57f8458f3494c99a19815299c2",
    (
        "concrete_floor_worn_02",
        "nor_gl",
    ): "1d301d3a42248a7efdb4a5507d2a364847c418bdd56652bc36086edd98579c95",
    (
        "cracked_concrete_02",
        "Diffuse",
    ): "c4d4077206db61f8e22051b3d3b4fa73022d21f09436c6002be01a745251a71b",
    ("cracked_concrete_02", "AO"): "b4ae8027fb2fb3948002dfaae156ebfdd269ed7951722a571f65e6da97063333",
    ("asphalt_pit_lane", "Diffuse"): "35f41f618a4342454b9a46d136b5086e8f1872a866aa1a7db2f813be3c6059d3",
    ("worn_asphalt", "Diffuse"): "8313d3f8d25515d6ef0be59d461cdeb0feb484694eae385711ecf688c0afa4de",
}


def fetch(asset):
    n, k = asset
    url = f"{URL}/{n}/{n}_{NAMES[k]}_2k.jpg"
    dest = DEST / "raw" / f"{n}_{k}_2k.jpg"
    if not dest.exists():
        if ARGS.offline:
            raise FileNotFoundError(dest)
        part = dest.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "3",
                "--max-time",
                "180",
                "-A",
                "NotF1 Karussell local 3D study",
                url,
                "-o",
                str(part),
            ],
            check=True,
        )
        if hashlib.sha256(part.read_bytes()).hexdigest() != FILES[asset]:
            raise ValueError(f"Unexpected scan: {url}")
        os.replace(part, dest)
    if hashlib.sha256(dest.read_bytes()).hexdigest() != FILES[asset]:
        raise ValueError(f"Local scan differs: {dest}")
    return asset, dest


def channel(name, layer="Diffuse"):
    with Image.open(SCANS[name, layer]) as im:
        if im.size != (2048, 2048):
            raise ValueError(f"Unexpected size for {name}")
        if layer == "nor_gl":
            return np.asarray(im.convert("RGB"), dtype="f")[:, :, :2] / 255 - 0.5
        return np.asarray(im.convert("L"), dtype="f") / 255


def save(name, three, reverse=False):
    # These PNG channels stay independent through packing in Blender and WebGL.
    values = np.dstack(three)
    assert values.shape[-1] == 3 and np.isfinite(values).all()
    if reverse:
        values = values[::-1]
    image = np.clip(values * 255 + 0.5, 0, 255).astype("uint8")
    Image.fromarray(image).save(DEST / (name + ".png"))
    print(name, image.shape, image.mean(axis=(0, 1)).round(2), flush=True)


def clip(x):
    return np.clip(x, 0, 1)


def fade(a, b, x):
    t = clip((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def soften(x, r):
    return gaussian_filter(x, r, mode="wrap")


def mineral():
    # Two-metre gravel scan, with sparse, larger pale chips from an outdoor
    # poured floor. Keep texture structure at its physical scale, including the
    # small dark cavities, rather than distributing homogeneous artificial grain.
    rock = "gravel_embedded_concrete_02"
    poured = "concrete_floor_01"
    film = "concrete_floor_worn_02"
    hairline = "cracked_concrete_02"
    pebbles = channel(rock)
    holes = channel(rock, "AO")
    grit = channel(poured)
    worn = channel(film)
    pits = channel(film, "AO")
    fleck = fade(0.49, 0.86, grit)
    grain = (pebbles - 0.446) * 1.17 + (holes - 0.914) * 0.44 + 0.42 * fleck - 0.034
    grain += 0.51 * (grit - soften(grit, 6))
    exposed = 0.49 + 0.53 * np.tanh(2.32 * grain)
    # Pits and scratches on cement are visible in both the reflected-light
    # and AO scans. Broad stains are sampled again at a second scale.
    cement = 0.536 + 2.35 * (worn - 0.421) + 0.93 * (pits - 0.856) + 0.135 * (exposed - 0.5)
    cement += 0.69 * (worn - soften(worn, 18))
    # Cross-check darker fissures against crevices to preserve the sides of real
    # splits without reproducing the original yellow cast of the damp concrete.
    crack = channel(hairline)
    heave = channel(hairline, "AO")
    fissure = clip(3.86 * (1 - heave) + 1.74 * (soften(crack, 19) - crack) - 0.155)
    fissure *= fade(0.42, 0.135, crack) * 0.84 + 0.16
    save("stone", (exposed, cement, fissure))
    n = (
        channel(rock, "nor_gl") * 0.89
        + channel(poured, "nor_gl") * (0.32 + 0.45 * fleck[:, :, None])
        + channel(film, "nor_gl") * 0.37
    )
    rough = (
        0.73
        + (channel(rock, "Rough") - 0.922) * 0.60
        - (exposed - 0.5) * 0.24
        + (1 - holes) * 0.36
        - 0.06 * fleck
    )
    save("stoneNR", (n[:, :, 0] + 0.5, n[:, :, 1] + 0.5, rough))


def weather():
    """Unique 506 m field tied to the station and edge channels of the survey."""
    h, w = 512, 8192
    s = (np.arange(w, dtype="f")[None, :] + 0.5) * (506 / w) + 10
    d = (np.arange(h, dtype="f")[:, None] + 0.5) * (20 / h) - 8
    rng = np.random.default_rng(4534223)
    road = np.load(WORK / "pavement.npz")
    l, r, ci, co = [np.interp(s, road["s"], road[k]).astype("f") for k in ("left", "right", "ci", "co")]
    near = np.minimum(d - l, r - d)
    # The macro film is assembled from low-frequency patches in real dry road
    # scans. Different offsets, rotation and scales prevent visible tile repeats.
    field = channel("asphalt_pit_lane")
    grit = channel("worn_asphalt")

    def scan(img, metres, shear, angle, x, y):
        a = img.shape[0] / metres
        scale = 1.0 / shear
        xx = a * (s * np.cos(angle) + d * np.sin(angle)) + x
        yy = a * (-s * np.sin(angle) + d * np.cos(angle)) * scale + y
        m = cv2.remap(img, xx.astype("f"), yy.astype("f"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        return np.clip((m - m.mean()) / max(m.std(), 0.0001), -3, 3)

    long = scan(soften(field, 18), 42, 0.28, 0.015, 131, 281)
    medium = scan(soften(grit, 27), 17, 0.56, -0.04, 4, 132)
    cross = scan(soften(field, 29), 22, 1.26, -0.87, 183, 2)
    fringe = scan(soften(grit, 12), 5.6, 0.52, 0.68, 198, 8)
    score = scan(soften(field, 26), 25, 0.118, 0.012, 529, 17)
    blend = fade(195, 210, s) * fade(351, 336, s)
    offset = PchipInterpolator(
        [10, 38, 74, 116, 143, 167, 188, 201, 208, 248, 279, 312, 339, 348, 369, 406, 432, 470, 496, 516],
        [
            0.19,
            0.64,
            -0.45,
            -0.31,
            0.08,
            0.75,
            0.93,
            -0.11,
            -0.32,
            -0.14,
            -0.05,
            -0.07,
            0.1,
            0.51,
            0.76,
            0.85,
            -0.38,
            -0.9,
            0.82,
            0.35,
        ],
    )(s).astype("f")
    line = (0.5 * (l + r) + offset) * (1 - blend) + (0.5 * (ci + co) - 0.035) * blend
    line = gaussian_filter(line, (0.0, 31.0), mode="nearest")
    # Fine concentric wheel runs, darker near braking, with a second line for
    # vehicles taking the upper apron above the heavily banked lane.
    length = fade(169, 194, s) * fade(223, 206, s) + fade(314, 347, s) * fade(379, 358, s)
    rubber = np.zeros((h, w), "f")

    def buildup(path, base, weight, spread):
        for sign in (-1, 1):
            phase = rng.uniform(0, 2 * np.pi)
            col = d - path - sign * base
            col -= 0.054 * np.sin(s * 0.32 + phase) + 0.033 * np.cos(s * 0.83 + phase)
            radius = spread * (0.92 + 0.106 * np.sin(s * 0.248 + phase) + 0.021 * medium)
            broad = np.exp(-0.5 * (col / radius) ** 2)
            tight = np.exp(-0.5 * (col / (0.42 * radius)) ** 2)
            ridges = 0.51 + 0.22 * score + 0.12 * fringe + 0.125 * medium
            rubber[:] += weight * clip(0.63 * broad + 0.41 * tight * clip(ridges))

    buildup(line, 0.812, 0.37 + 0.23 * blend + 0.21 * length, 0.52 - 0.17 * blend)
    buildup(line + 0.16, 0.73, 0.23 + 0.15 * length, 0.41 - 0.16 * blend)
    buildup(0.43 * co + 0.57 * r, 0.826, 0.22 * blend, 0.49)
    rubber *= clip(0.89 + 0.117 * score + 0.081 * medium + 0.069 * long)
    # Skids are coupled tyre pairs with independent feathered tip segments.
    # Keep most on braking zones before the entry and on the uphill exit.
    for anchor in (
        35,
        77,
        109,
        139,
        165,
        173,
        182,
        190,
        196,
        204,
        213,
        221,
        232,
        263,
        286,
        314,
        332,
        336,
        342,
        351,
        364,
        376,
        389,
        414,
        436,
        471,
        488,
    ):
        duration = rng.uniform(6, 28)
        start = anchor + 0.11 * duration * rng.normal()
        m = np.where((s[0] >= start) & (s[0] < start + duration))[0]
        if not len(m):
            continue
        u = (s[:, m] - start) / duration
        bias = rng.uniform(-0.89, 0.89)
        travel = (
            line[:, m]
            + bias
            + rng.uniform(-0.47, 0.47) * u
            + rng.uniform(-0.33, 0.33) * np.sin(u * np.pi)
        )
        if 204 <= anchor < 335 and rng.random() < 0.45:
            travel += 3.38
        for j in (-1, 1):
            amplitude = rng.triangular(0.12, 0.26, 0.66)
            if rng.random() < 0.12:
                continue
            across = d - travel + j * rng.uniform(0.735, 0.859) + 0.023 * np.sin(14 * u + j)
            tw = rng.uniform(0.056, 0.116)
            inside = fade(tw * 1.28, tw * 0.58, abs(across))
            rib = 0.69 + 0.26 * np.sin(across * 98) + 0.18 * score[:, m]
            pressure = fade(0.01, 0.11, u) * fade(0.99, rng.uniform(0.39, 0.82), u)
            rubber[:, m] += amplitude * inside * clip(rib) * pressure
    rubber *= fade(-0.26, 0.18, near)
    # Strong wear next to the strip of asphalt inside the bowl, grit at the
    # guard rail and a distinct black cradle at both concrete lips.
    toe = ci - d
    lip = np.minimum(np.abs(d - ci), np.abs(d - co))
    bound = fade(0.27, 0.015, lip + 0.032 * fringe) * blend
    shoulder = fade(0.61, -0.15, near + 0.067 * medium + 0.054 * cross)
    dark = fade(0.075, 0.008, np.abs(d - (0.61 * l + 0.39 * r) - 0.018 * fringe))
    # Aged shoulders catch debris in irregular patches. Rare loose white
    # crystals have a stronger albedo than surrounding bound aggregate.
    distressed = clip(0.21 + 0.145 * cross + 0.103 * medium + 0.068 * long + 0.055 * fringe)
    distressed *= 0.84 + 0.22 * blend
    distressed += bound * 0.36 + shoulder * clip(0.58 + 0.13 * long + 0.101 * fringe)
    mottle = 0.512 + 0.105 * long + 0.068 * medium + 0.063 * cross + 0.033 * fringe + 0.046 * score
    mottle -= 0.081 * bound + 0.042 * dark
    mottle += 0.077 * shoulder - 0.062 * fade(0.04, 0.13, toe) * fade(0.93, 0.32, toe) * blend
    save("traffic", (rubber, mottle, distressed), reverse=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Only use the validated local scan cache")
    ARGS = parser.parse_args()
    (DEST / "raw").mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        SCANS = dict(pool.map(fetch, FILES))
    mineral()
    weather()
