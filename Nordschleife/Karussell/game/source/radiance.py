"""Encode linear, scene-referred illumination and two scales of sky visibility."""

import os
import numpy as np
import cv2


def encode_light(a):
    # Log1p, uniform 1.7% relative error or better in the highlights.
    # Decoded into a half-float texture once at startup, before PMREM.
    return np.clip(np.rint(np.log1p(np.maximum(a, 0) * 18) * (255 / np.log(289))), 0, 255).astype("uint8")


def lighting(folder, rotation, vertical_scale):
    p = folder / "photographic"
    hdr = cv2.imread(str(folder / "sky.hdr"), -1)[:, :, ::-1]
    w, h = 3072, 1536
    lat = (0.5 - np.arange(0.5, h)[:, None].astype("f") / h) * np.pi
    # The same rotation and cloud elevation as the Cycles world.
    sy = (0.5 - np.arctan2(vertical_scale * np.sin(lat), np.cos(lat)) / np.pi) * hdr.shape[0] - 0.5
    sx = ((np.arange(0.5, w)[None, :].astype("f") / w - rotation / 360) % 1) * hdr.shape[1] - 0.5
    u, v = np.broadcast_arrays(sx, sy)
    sky = cv2.remap(hdr, u.astype("f"), v.astype("f"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    sky = np.minimum(sky, 8.4) * np.array([0.93, 0.982, 1.054], "f") * 1.31
    fade = np.clip((0.072 - lat) / 0.112, 0, 1)[:, :, None]
    sky = (1 - fade) * sky + fade * np.array([0.53, 0.636, 0.722], "f")
    probe = cv2.imread(str(p / "probe-268.hdr"), -1)[:, :, ::-1]
    return encode_light(sky), encode_light(probe)


def visibility(folder):
    p = folder / "photographic" / os.getenv("ATLAS", "light.png")
    a = cv2.imread(str(p), -1)
    if a is None:
        raise FileNotFoundError(p)
    close, sky, direct = cv2.split(a.astype("f") / 65535.0)
    # Use separate filters before quantisation, keeping the umbra outline and
    # softening the indirect term over approximately a metre of undergrowth.
    step = a.shape[0] / 256.0

    def blur(ch, scale):
        return cv2.GaussianBlur(ch, (0, 0), scale * step)

    direct = blur(direct, 0.044)
    sky = blur(sky, 0.49)
    close = blur(close, 0.097)
    # Keep the same quadrature coordinates for level 0 and the whole mip chain.
    return np.uint8(np.clip(np.stack([direct, sky, close], axis=2) * 63 + 0.5, 0, 63)) * 4
