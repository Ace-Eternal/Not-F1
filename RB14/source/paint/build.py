"""Build the vector camouflage and per-corner UVs for the February 19, 2018 show car.
Input is the normalized, original-index body.npz; outputs contain no photo colour pixels.
"""

import argparse
import json
from pathlib import Path

import flanks
import nose
import numpy as np
import panels
import transfer
from project import noseuv, sideuv
from survey import art
from vector import BASE, BLACK, COBALT, doc, draw, g, path, rect, stamp

root = art.parents[1]
out = art.parent
SIZE = (8192, 4096)


class Layout:
    def __init__(self):
        raw = np.load(root / "work/body.npz")
        self.t, self.mt, self.i, self.pos, self.orig = (
            raw[k] for k in ("faces", "mat", "island", "pos", "uv")
        )
        assert len(self.t) == 149629
        self.xyz = self.pos[self.t]
        self.mean = self.xyz.mean(1)
        self.uv = self.orig[self.t].copy()
        self.page = np.full(len(self.t), -1, "i")
        self.svg = rect(BASE, 0, 0, *SIZE)
        self.info = {}

    def assign(self, key, ids, coords, viewbox, position, artwork):
        x, y, w, h = viewbox
        X, Y, W, H = position
        lo = coords.min((0, 1))
        hi = coords.max((0, 1))
        if np.any(lo < [x, y]) or np.any(hi > [x + w, y + h]):
            raise ValueError(f"outside chart {key} | {lo} {hi} expected {viewbox}")
        q = (coords - [x, y]) * [W / w, H / h] + [X, Y]
        self.uv[ids] = q / SIZE
        self.page[ids] = 0
        placement = f"translate({X},{Y}) scale({W / w:.9f},{H / h:.9f}) translate({-x},{-y})"
        clip = f'<defs><clipPath id="clip-{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>'
        self.svg += clip + g(key, artwork, placement, **{"clip-path": f"url(#clip-{key})"})
        self.info[key] = {
            "box": viewbox,
            "atlas": position,
            "faces": int(ids.sum()),
            "limits": np.round([lo, hi], 3).tolist(),
        }

    def build(self):
        mt = self.mt
        i = self.i
        xyz = self.xyz
        x, y, z = self.mean.T
        solid = (mt == 1) | (mt == 11)
        self.page[solid] = 0
        # Slide every matte paint surface off the original livery, even tiny unprinted tabs.
        self.uv[solid] = np.array([2020, 3960]) / SIZE
        self.uv[(mt == 11) | np.isin(i, [251, 262, 292, 294, 249, 250, 256, 257])] = (
            np.array([2400, 3960]) / SIZE
        )
        self.svg += rect(BASE, 1850, 3860, 320, 200) + rect(BLACK, 2230, 3860, 320, 200)
        front = (i == 247) & (z < -1.46)
        self.assign(
            "Nose", front, noseuv(xyz[front]), (1490, 940, 780, 634), (5050, 10, 3100, 1870), nose.nose()
        )
        wing = np.isin(i, [248, 263, 264, 269, 270, 279, 280, 283, 284, 287, 288, 291, 293])
        from lenses import project

        q = np.array(json.loads((art / "cameras.json").read_text())["F"])
        self.assign(
            "Foreplane",
            wing,
            project(xyz[wing], q, (3840, 2161))[..., :2],
            (1130, 1335, 1460, 420),
            (5050, 1910, 3100, 1330),
            panels.wing(),
        )
        upper = (i == 247) & (np.abs(x) > 0.306) & (z < -0.147) & (z > -0.645) & (y > 0.617) & (y < 0.704)
        for k, tag in enumerate(("L", "R")):
            port = x < 0 if tag == "L" else x >= 0
            side = (i == 247) & ~front & ~upper & port
            self.assign(
                "Body-" + tag,
                side,
                sideuv(xyz[side], tag),
                [(780, 982, 1300, 450), (587, 280, 1426, 455)][k],
                [(20, 15, 4990, 1670), (20, 1710, 4990, 1580)][k],
                flanks.left() if k == 0 else flanks.right(),
            )
            mask = i == 254 + k
            self.assign(
                "Front-plate-" + tag,
                mask,
                xyz[mask][:, :, [2, 1]] * 1000,
                (-2810, 75, 565, 245),
                (1570 + 930 * k, 3335, 915, 396),
                panels.frontplate(tag),
            )
            mask = i == 252 + k
            self.assign(
                "Rear-plate-" + tag,
                mask,
                xyz[mask][:, :, [2, 1]] * 1000,
                (1765, 340, 710, 675),
                (20 + 770 * k, 3335, 745, 708),
                panels.rearplate(tag),
            )
            mask = np.isin(i, [258 + k, 260 + k, 265 + k, 275 + k, 277 + k, 281 + k, 285 + k])
            self.assign(
                "Bargeboard-" + tag,
                mask,
                xyz[mask][:, :, [2, 1]] * 1000,
                (-1380, 80, 1160, 545),
                (3460 + 1560 * k, 3335, 1530, 710),
                panels.fence(tag),
            )
            mask = upper & port
            world = xyz[mask].copy()
            world[..., 0] = -np.abs(world[..., 0])
            coords = project(
                world, np.asarray(json.loads((art / "cameras.json").read_text())["A"]), (3840, 1866)
            )[..., :2]
            self.assign(
                "Inlet-" + tag,
                mask,
                coords,
                (1800, 645, 450, 285),
                (6580 + 790 * k, 3335, 704, 716),
                panels.shoulder(tag),
            )
        # Each exposed headrest lip is only 6 cm across. Project the elevation
        # directly to keep the small white cat off the inclined side panel.
        q = np.asarray(json.loads((art / "cameras.json").read_text())["A"])
        pad = (i == 247) & (np.abs(x) < 0.149) & (y > 0.720) & (y < 0.837) & (z > -0.086) & (z < 0.072)
        pad3 = xyz[pad].copy()
        pad3[..., 0] = -np.abs(pad3[..., 0])
        padxy = project(pad3, q, (3840, 1866))[..., :2]
        self.assign(
            "Headrest",
            pad,
            padxy,
            (2050, 410, 180, 260),
            (2590, 3770, 260, 300),
            stamp(flanks.marks["Puma"], 2105, 573, 37, 29, key="Headrest-cat"),
        )
        rail = (
            (i == 247)
            & (np.abs(x) > 0.147)
            & (np.abs(x) < 0.25)
            & (y > 0.688)
            & (y < 0.815)
            & (z > -0.298)
            & (z < -0.072)
        )
        rail3 = xyz[rail].copy()
        rail3[..., 0] = np.abs(rail3[..., 0])
        railxy = project(rail3, q, (3840, 1866))[..., :2]
        railart = path(
            "M1996 533L1991 529L1967 534L1950 521L1951 528L1943 537L1927 540L1919 536L1911 540L1912 546L1946 549L1949 581L1945 588L1900 598L1901 605L1912 614L1930 616L1933 599L1947 597L1951 606L2000 600L2002 577Z",
            COBALT,
        )
        self.assign("Inner-rim", rail, railxy, (1855, 490, 210, 145), (2890, 3770, 473, 300), railart)
        # Keep the painted halo attachment and the lower lip independent of the sidepod projection.
        tab = (i == 247) & (np.abs(x) > 0.275) & (z < -0.096) & (z > -0.324) & (y > 0.802)
        self.uv[tab] = np.array([2400, 3960]) / SIZE
        decals = mt == 28
        self.page[decals] = 1
        # Use a coherent local repeat at glTF wrap seams.
        self.uv[decals] -= np.floor(self.uv[decals].mean(1, keepdims=True))
        ux, uy = (self.uv.mean(1) * 1450).T
        self.page[(mt == 29) | np.isin(i, [846, 859, 864, 869, 873])] = -2
        self.page[(mt == 28) & (np.ptp(self.uv, axis=1).max(1) > 0.97)] = -2
        self.page[np.isin(i, [845, 855]) & (ux > 860) & (uy > 855)] = -2
        self.page[((i == 845) & (ux > 480) & (ux < 847) & (uy > 775) & (uy < 855)) | (i == 863)] = -2
        # The 2018 shakedown driver's name lies just outside each mirror foot.
        for k in [890, 891]:
            mask = i == k
            xx = xyz[mask][:, :, 2]
            yy = np.abs(xyz[mask][:, :, 0])
            u = (xx + 0.440) / 0.124
            if k == 891:
                u = 1 - u
            v = (yy - (0.286 + 0.060 * (xx + 0.48))) / 0.0069
            self.uv[mask, :, 0] = (2510 + 1320 * np.clip(u, 0, 1)) / 4096
            self.uv[mask, :, 1] = (2705 + 100 * np.clip(v, 0, 1)) / 4096
            self.page[mask] = 1
        self.uv[self.page == -2] = 0
        assert set(self.page[solid]) == {0}
        assert np.isfinite(self.uv).all()
        return doc((0, 0, *SIZE), self.svg, "Disruptobull / RB14 / Silverstone / 19 February 2018")

    def save(self, path):
        paths = np.array(["livery/Disruptobull.png", "livery/Disruptobull_Film.png"])
        temp = path.with_name(".tmp_camo.npz")
        np.savez(temp, page=self.page, uv=self.uv, paths=paths)
        temp.replace(path)
        (art / "charts.json").write_text(json.dumps(self.info, indent=2))
        print("page totals", dict(zip(*[q.tolist() for q in np.unique(self.page, return_counts=True)])))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--film", action="store_true", help="Rebuild the transparent mapping as well")
    parser.add_argument(
        "--from-svg",
        action="store_true",
        help="Use an edited Disruptobull.svg without regenerating the paths",
    )
    parser.add_argument("--target", default=str(root / "work/camo.npz"))
    args = parser.parse_args()
    (out / "work").mkdir(exist_ok=True)
    atlas = Layout()
    svg = atlas.build()
    if args.from_svg:
        svg = (art / "Disruptobull.svg").read_text()
    else:
        (art / "Disruptobull.svg").write_text(svg)
    draft = out / "work/body-draft.png"
    print("render vector", len(svg), flush=True)
    draw(svg).convert("RGB").save(draft, compress_level=5)
    draft.replace(out / "Disruptobull.png")
    if args.film or not (out / "Disruptobull_Film.png").exists():
        transfer.decals()
    atlas.save(Path(args.target))


if __name__ == "__main__":
    main()
