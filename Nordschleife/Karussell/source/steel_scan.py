"""Shared weathering field for the three courses of the galvanized Armco.

The grain component is derived from Poly Haven's CC0 Metal Plate 02. The
panel transitions, marks, fastener weeps and oxide are procedural detail.
"""

from pathlib import Path
import hashlib
import subprocess
import cv2
import numpy as np

dst = Path(__file__).resolve().parents[1] / "work/photographic/steel"
dst.mkdir(parents=True, exist_ok=True)
hashes = {
    "diff": "2bf77bbcf18c862bf1e1501d1953ce9d511e80df6305b46e2f38b788bd37b581",
    "nor_gl": "1da6ddb0f455d53636754b3b629942e6aec2f77fafaf6a53cee102ec107854c1",
    "rough": "7abccc92dfebe4c6fd21b57b4de659a3b8be7747434af39306fcff2059927734",
}


def load(tag):
    file = dst / f"metal_plate_02_{tag}_2k.jpg"
    if not file.exists():
        url = f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate_02/{file.name}"
        subprocess.run(["curl", "--fail", "--retry", "3", "-L", url, "-o", str(file)], check=True)
    assert hashlib.sha256(file.read_bytes()).hexdigest() == hashes[tag]
    return cv2.imread(str(file)).astype("f") / 255


def details():
    # One metre of the original plate with the regular welded edges masked out.
    # Only small-scale changes in luminance are transferred to the zinc.
    rng = np.random.default_rng(202612)
    dim = 4096
    across = dim // 16
    source = load("diff").mean(axis=2)
    rough = load("rough").mean(axis=2)
    normal = load("nor_gl")[:, :, 1]

    def residual(data, std):
        detail = data - cv2.GaussianBlur(data, (0, 0), std)
        return np.clip(detail / max(detail.std(), 0.001), -3.0, 3.0)

    detail = np.stack([residual(source, 19), residual(rough, 11), residual(normal, 5)], axis=-1)
    detail = cv2.resize(detail, (1024, 1024), interpolation=cv2.INTER_AREA)
    # V increases from the bottom to the top of each W profile.
    h = 112
    y = (np.arange(h, dtype="f")[:, None] + 0.5) / h
    x = (np.arange(dim, dtype="f")[None, :] + 0.5) / across
    out = []
    for row in range(3):

        def cloud(width, height):
            data = rng.normal(size=(height, width)).astype("f")
            return cv2.resize(data, (dim, h), interpolation=cv2.INTER_CUBIC)

        edge = np.minimum(y, 1 - y)
        line1 = np.exp(-(((y - 0.235) / 0.056) ** 2))
        line2 = np.exp(-(((y - 0.764) / 0.061) ** 2))
        streak = cloud(148, 3)
        fine = cloud(900, 4)
        patina = cloud(22, 5)
        # Two slightly different UV directions break up recognisable seams.
        u = (x * 540 + y * 31 + 26 * row + 5 * patina).astype("f")
        v = (y * 190 + x * 7.34 + row * 324 + 6 * patina).astype("f")
        grain, mottle, norm = cv2.split(
            cv2.remap(detail, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        )
        oxide = np.maximum(0, 0.075 + 0.054 * streak + 0.056 * fine + 0.035 * mottle + 0.096 * patina)
        oxide *= 0.22 + (1 - y) * 0.55 + np.exp(-((edge / 0.084) ** 2)) * 0.8
        wash = cloud(64, 2) * 0.028 + 0.056 * patina + 0.042 * grain
        height = 0.498 + 0.045 * norm + 0.023 * grain + 0.049 * cloud(130, 8)
        for bolt in np.arange(0, 16, 2):
            for pos, level in (
                [(0, 0.51), (-0.038, 0.735), (0.038, 0.735), (-0.038, 0.26), (0.038, 0.26)]
                if bolt % 4 == 0
                else [(0, 0.51)]
            ):
                a = np.remainder(x - bolt - pos + 8.0, 16.0) - 8.0
                l = np.sqrt(a * a + ((y - level) * 0.314) ** 2)
                dribble = np.exp(
                    -(((a - 0.0014 * fine - 0.004 * streak) / rng.uniform(0.003, 0.012)) ** 2)
                )
                dribble *= np.maximum(0, 1 - np.abs((y - level + 0.29) / 0.31))
                amount = rng.uniform(0.07, 0.56)
                oxide += np.maximum(0, amount - 0.036 * grain) * dribble + amount * 0.7 * np.exp(
                    -(((l - 0.017) / 0.008) ** 2)
                )
                wash -= 0.12 * np.exp(-((l / 0.029) ** 2))
        for _ in range(12):
            # Rubs from bodywork follow the flutes. Where the coating has
            # broken away, narrow polished edges remain next to oxidised pits.
            start = rng.uniform(0.3, 15.65)
            width = rng.uniform(0.086, 0.58)
            y0 = rng.choice([0.245, 0.755]) + rng.uniform(-0.126, 0.12)
            dy = y - y0 - 0.012 * patina - 0.015 * grain - (x - start) * rng.uniform(-0.14, 0.14)
            damaged = np.exp(-(((x - start) / width) ** 2) - (dy / rng.uniform(0.015, 0.08)) ** 2)
            damaged *= 0.55 + 0.35 * line1 + 0.35 * line2 + 0.13 * cloud(300, 26)
            wash -= damaged * rng.uniform(0.11, 0.386)
            height -= damaged * 0.12
            oxide += damaged * 0.027
        # Values near one half correspond to intact, clean galvanized steel.
        colour = 0.495 + wash - 0.15 * oxide - 0.036 * row
        roughness = 0.48 + 0.089 * mottle + 0.052 * grain + 0.047 * fine + 0.052 * patina + 0.27 * oxide
        channels = np.stack([colour, oxide, roughness, height], axis=2)
        out.append(np.clip(channels, 0.01, 0.99))
    return np.uint8(np.round(np.concatenate(out, axis=0)[::-1] * 63)) * 4


if __name__ == "__main__":
    data = details()
    ok = cv2.imwrite(str(dst / "zinc.png"), cv2.cvtColor(data, cv2.COLOR_RGBA2BGRA))
    assert ok
    print("Weathering field", data.shape)
