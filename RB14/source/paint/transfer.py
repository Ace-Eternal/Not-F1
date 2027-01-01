"""Recompose transparent silkscreen areas. The vector race marks stay distinct from the matte blue field."""

import cv2
import numpy as np
from flanks import marks
from PIL import Image, ImageDraw, ImageFont
from survey import art, refs
from vector import WHITE, doc, draw, path, trace

INK = (244, 246, 251)
DYE = (18, 22, 31)


def wingprint():
    # Untwist the lettering around the sidepod before raking it over the 2018
    # wing references. Each quad is registered to the same letter in the donor UV.
    tile = draw(doc((1290, 1238, 428, 150), marks["L-word"]), width=1712)
    src = np.asarray(tile.getchannel("A"))
    letters = [
        ([(1301, 1242), (1369, 1247), (1375, 1365), (1308, 1362)], (0, 26, 217, 389)),
        ([(1372, 1296), (1438, 1297), (1441, 1370), (1377, 1371)], (201, 152, 186, 253)),
        ([(1438, 1264), (1504, 1264), (1512, 1364), (1446, 1367)], (398, 0, 200, 402)),
        ([(1511, 1266), (1582, 1267), (1592, 1360), (1520, 1365)], (0, 63, 215, 318)),
        ([(1593, 1299), (1645, 1299), (1651, 1360), (1598, 1361)], (222, 152, 181, 222)),
        ([(1647, 1267), (1666, 1267), (1674, 1357), (1655, 1357)], (426, 1, 63, 376)),
        ([(1669, 1267), (1695, 1268), (1703, 1355), (1677, 1356)], (517, 0, 80, 375)),
    ]
    result = np.zeros((776, 1300), "uint8")
    for index, (quad, (a, b, w, h)) in enumerate(letters):
        coords = (np.array(quad, dtype="f") - [1290, 1238]) * 4
        target = np.array([[a, b], [a + w, b], [a + w, b + h], [a, b + h]], "f")
        # The upper flaps on the February test car carry a shorter leading stroke.
        if index < 3:
            target[:, 1] = 412.0 - (412.0 - target[:, 1]) * 0.914
        else:
            target[:, 1] = 379.0 - (379.0 - target[:, 1]) * 0.892
        c, s = 0.791, 0.612
        if index < 3:
            target += [136.73, -45.26]
        else:
            s = -s
            target += [200.90, 699.58]
        goal = target @ np.array([[c, s], [-s, c]])
        H = cv2.getPerspectiveTransform(coords.astype("f"), goal.astype("f"))
        stencil = np.zeros(src.shape, "uint8")
        cv2.fillConvexPoly(stencil, np.rint(coords).astype("i"), 255)
        image = cv2.warpPerspective(np.minimum(src, stencil), H, (1300, 776), flags=cv2.INTER_CUBIC)
        result = np.maximum(result, image)
    # Compare with the front launch image: the top edge of the d is removed on the inboard flap.
    artwork = doc(
        (0, 0, 1300, 776),
        path(trace(result >= 125, alpha=0.57, curve=0.36, speck=17), WHITE, "Red-Bull-wing"),
        "Red Bull / front wing",
    )
    (art / "Wing_Print.svg").write_text(artwork)


def panel(x, y, X, Y):
    return tuple(round(v * 4096 / 1450) for v in [x, y, X, Y])


def letter(s, w, h):
    ft = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
    f = ImageFont.truetype(ft, 130)
    a = Image.new("L", (int(f.getlength(s)) + 30, 185))
    ImageDraw.Draw(a).text((10, 5), s, font=f, fill=255)
    return a.crop(a.getbbox()).resize((w, h), Image.Resampling.LANCZOS)


def decals():
    d = np.array(Image.open(refs.parents[1] / "original/maps/25.png").convert("RGBA"))
    out = np.empty_like(d)
    out[:, :, :3] = INK
    out[:, :, 3] = d[:, :, 3]

    def sl(rect):
        x0, y0, x1, y1 = panel(*rect)
        return np.s_[y0:y1, x0:x1]

    # Eliminate race accents, red film stripes, the race team's number and
    # the original unbroken sidepod lettering. Retain the UV support for technical marks.
    for rect in [
        (0, 299, 643, 616),
        (572, 212, 887, 449),
        (882, 149, 1116, 391),
        (862, 855, 1450, 1380),
        (910, 399, 1430, 469),
        (0, 1182, 451, 1450),
    ]:
        out[sl(rect)][:, :, 3] = 0
    reg = sl((104, 541, 291, 601))
    out[reg][:, :, 3] = d[reg][:, :, 3]
    # Keep only the four Esso glyphs. The silverstone plate has no red background.
    for rect in [(74, 424, 322, 525), (607, 231, 846, 321), (102, 829, 322, 1027)]:
        src = d[sl(rect)]
        coverage = np.clip((src[:, :, :3].min(2).astype("f") - 61) * 1.82, 0, 255)
        out[sl(rect)][:, :, 3] = np.minimum(coverage, src[:, :, 3])
    # Preserve safety signs (N, E, hybrid voltage) with their red or yellow keyline.
    for rect in [(1275, 33, 1414, 181), (1269, 245, 1410, 379), (1134, 65, 1208, 137)]:
        region = sl(rect)
        out[region] = d[region]
    # These three sponsors are printed into the shell. Their donor film clips the lower half.
    for rect in [(498, 788, 831, 842), (497, 668, 831, 720)]:
        out[sl(rect)][:, :, 3] = 0
    # Rear wing AM silhouette: dark cut-outs within the silver wings.
    region = sl((450, 1338, 861, 1449))
    m = d[region]
    q = out[region]
    q[:, :, :3] = np.where((m[:, :, 0] > 130)[:, :, None], INK, DYE)
    # Monochrome team oval on the nose and paired bulls at the head pad.
    for rect in [(130, 1095, 279, 1164), (78, 161, 205, 270)]:
        region = sl(rect)
        m = d[region]
        q = out[region]
        coverage = np.clip((m[:, :, 0].astype("f") - 48) * 2.4, 0, 255)
        q[:, :, 3] = np.minimum(coverage, m[:, :, 3])
    # The launch car has an unfilled white sun ring around the base of the Halo.
    ry, rx = np.indices((434, 434), "f")
    d2 = np.sqrt((rx - 217) ** 2 + (ry - 217) ** 2)
    inner = out[1778:2212, 474:908, 3]
    np.maximum(inner, np.clip((5.1 - np.abs(d2 - 182.5)) * 255, 0, 255).astype("uint8"), out=inner)
    # The mirrored sponsor carrier in the donor must be cleared inside the oval.
    reg = sl((354, 1093, 554, 1189))
    o = out[reg]
    mask = d[reg][:, :, 3]
    y, x = np.nonzero(mask > 96)
    cx = (x.max() + x.min()) * 0.5
    cy = (y.max() + y.min()) * 0.5
    a = (x.max() - x.min()) * 0.5
    b = (y.max() - y.min()) * 0.5
    y, x = np.indices(mask.shape)
    outer = ((x - cx) / a) ** 2 + ((y - cy) / b) ** 2
    inner = ((x - cx) / (a - 14)) ** 2 + ((y - cy) / (b - 7)) ** 2
    ink = np.clip(255 * (1 - mask.astype("f") / 255), 0, 255)
    o[:, :, 3] = np.where(outer >= 0.96, mask, np.where(inner <= 1, ink, 0)).astype("uint8")
    # The Red Bull Racing website in white on both cockpit sills, rather than the social handle.
    reg = sl((962, 1388, 1160, 1428))
    o = out[reg]
    o[:, :, 3] = 0
    o[27:84, 22:536, 3] = letter("REDBULLRACING.COM", 514, 57)
    # Distressed front word, with the print path alone in an independent SVG.
    wing = draw((art / "Wing_Print.svg").read_text())
    out[3320:, 0:1300, 3] = np.asarray(wing.getchannel("A"))
    # Smaller D. Ricciardo lettering and Australian flag for the two sill decals.
    reg = np.s_[2705:2805, 2510:3830]
    o = out[reg]
    o[:, :, 3] = 0
    name = Image.new("RGBA", (1320, 100))
    dr = ImageDraw.Draw(name)
    dr.rectangle((26, 9, 191, 90), fill=(16, 33, 86, 255))
    for c, w in [((245, 246, 250), 9), ((215, 36, 49), 4)]:
        dr.line((28, 13, 108, 49), fill=c, width=w)
        dr.line((28, 49, 108, 13), fill=c, width=w)
        dr.line((27, 30, 109, 30), fill=c, width=w + 3)
        dr.line((68, 9, 68, 51), fill=c, width=w + 3)
    for x, y, r in [(67, 69, 10), (144, 21, 5), (124, 40, 5), (164, 32, 5), (149, 66, 5), (156, 45, 3)]:
        ang = np.arange(14) * np.pi / 7 - np.pi / 2
        radii = np.where(np.arange(14) % 2 == 0, r, r * 0.45)
        dr.polygon(list(zip(x + np.cos(ang) * radii, y + np.sin(ang) * radii)), fill=INK)
    name.paste(INK, (219, 9, 1297, 91), letter("D. RICCIARDO", 1078, 82))
    o[:] = np.array(name)
    # One-pixel bleed around coloured safety graphics, avoiding black fringes in filtered mips.
    for x0, y0, x1, y1 in [
        panel(1270, 30, 1418, 184),
        panel(1265, 239, 1413, 385),
        panel(1131, 60, 1214, 144),
    ]:
        region = out[y0:y1, x0:x1]
        valid = region[:, :, 3] > 150
        color = cv2.dilate(np.where(valid[:, :, None], region[:, :, :3], 0), np.ones((5, 5), "uint8"))
        region[:, :, :3] = np.where(valid[:, :, None], region[:, :, :3], color)
    print("film", out.shape, flush=True)
    Image.fromarray(out).save(art.parent / "Disruptobull_Film.png", compress_level=5)


if __name__ == "__main__":
    wingprint()
    decals()
