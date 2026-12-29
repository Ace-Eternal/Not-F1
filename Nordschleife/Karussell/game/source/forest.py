"""Encode the Karussell growth survey in the same local frame as the drivable mesh.

Coordinates remain metric. Positions are centimetres, root width and height
are in 1/500 m units and yaw is in 1/10000 radian units. Keeping the class
on each row allows us to validate coverage independently of the GPU budget.
"""

from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

DATA = Path(__file__).resolve().parents[2] / "work"
# IDs match the original 16-view woodland texture + the four fern geometries.
PROTOTYPES = {
    "spruce": (8, 9, 10),
    "beech": (0, 1, 2),
    "secondary": (0, 1, 2, 8, 9, 10),
    "edge": (0, 1, 2),
    "scrub": (12, 13, 14),
    "ferns": (16, 17, 18, 19),
    "grass": (20,),
    "weeds": (21,),
}


def forest_data():
    """Pack all LAS-inferred trees plus the Blender scene's verge samples."""
    strata = {"krTrees": [], "krMeadow": []}
    roots = []
    rng = np.random.default_rng(483)
    with np.load(DATA / "rails.npz") as rails:
        centre = cKDTree(np.vstack([rails[name][:, :2] for name in ("outer", "entry", "exit")]))
    with np.load(DATA / "plants.npz") as source:
        for kind, models in PROTOTYPES.items():
            points = source[kind]
            x, north, up, width, height, yaw = points.T
            model = rng.choice(models, len(points))
            columns = np.column_stack(
                (x * 100, up * 100, -north * 100, width * 500, height * 500, yaw * 10000, model)
            )
            if kind == "ferns":
                # The leaflet extents are wider than the nominal mean crown span.
                # Keep the fern's entire footprint clear of the steel and posts.
                clearance = centre.query(points[:, :2])[0]
                columns = columns[clearance > 0.29 + width * 0.83]
            if not np.isfinite(columns).all() or abs(columns).max() > 32767:
                raise ValueError(f"Karussell {kind} outside packed range")
            # Tree atlas geometry and blade geometry are separate streams.
            key = "krMeadow" if kind in ("grass", "weeds") else "krTrees"
            strata[key].append(np.rint(columns).astype("<i2"))
            if key == "krMeadow":
                roots.append(points[:, :3])
    out = {}
    for group, rows in strata.items():
        all_rows = np.vstack(rows)
        # Retain close points together in the compressed file and in JS.
        cells = (all_rows[:, 0].astype(np.int32) // 1000) + 64 * (all_rows[:, 2].astype(np.int32) // 1000)
        order = np.argsort(cells, kind="stable")
        out[group] = np.ascontiguousarray(all_rows[order].ravel())
        if group == "krMeadow":
            turf = np.vstack(roots)[order]
    out.update(habitat_data(out["krTrees"].reshape(-1, 7), out["krMeadow"].reshape(-1, 7), turf))
    from canopy_photo import load_photo

    out.update(load_photo())
    return out


def i16(values):
    if not np.isfinite(values).all() or abs(values).max() > 32767:
        raise ValueError("Habitat value outside int16 range")
    return np.ascontiguousarray(np.rint(values).astype("<i2").ravel())


def habitat_data(trees, meadow, roots):
    """Add packed crown shape, terrain tangents and visually separate background."""
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("understory", DATA.parent / "source" / "understory.py")
    growth = module_from_spec(spec)
    spec.loader.exec_module(growth)
    with np.load(DATA / "ground.npz") as terrain:
        ground, canopy = terrain["H"], terrain["trees"]
    out = {}
    # Byte 0 and 1 store dz/dE and dz/dS. Preserve the fractional centimetre
    # of a surveyed lawn root; even a 5 mm error lifts a short blade.
    shift = growth.slopes(ground, roots[:, :2]) * [150.0, -150.0]
    shade = growth.local_cover(canopy, roots[:, :2])
    residual = (roots[:, 2] - meadow[:, 1] * 0.01) * 2e4
    out["krTurf"] = np.rint(np.c_[128 + shift, 128 + residual, shade * 255]).clip(0, 255).astype("u1").ravel()

    # Relative heights on a ring around each peak approximate its eccentricity.
    # Adjacent high crowns block more light than an open boundary.
    xy = trees[:, [0, 2]] * [0.01, -0.01]
    width, height = trees[:, 3] * 0.002, trees[:, 4] * 0.002
    direction = np.linspace(0, 2 * np.pi, 12, endpoint=False)
    vectors = np.c_[np.cos(direction), np.sin(direction)]
    radii = (0.9 + 0.38 * width)[:, None]
    samples = np.column_stack([growth.field(canopy, xy + delta * radii) for delta in vectors])
    ratio = np.clip(samples / (0.45 + height[:, None]), 0, 1.0)
    moment = ratio @ vectors / len(vectors)
    cover = growth.local_cover(canopy, xy)
    # Hold trunks at their measured root. Keep extra crown skew well clear
    # of the road and of every rail including wide asymmetric branches.
    with np.load(DATA / "pavement.npz") as p, np.load(DATA / "rails.npz") as r:
        v = p["v"]
        polygon = np.vstack(
            [v[:, 0, :2], v[::-1, -1, :2], *[r[k][:, :2] for k in ("outer", "entry", "exit")]]
        )
    distance = cKDTree(polygon).query(xy)[0]
    freedom = np.clip((distance - 0.83 * width - 0.84) / (1.12 + 0.21 * width), 0, 1)
    profile = ratio.mean(axis=1)
    shelter = 0.57 * profile + 0.43 * cover
    out["krCrowns"] = (
        np.rint(np.c_[shelter * 255, 128 + moment * [370, -370], freedom * 255])
        .clip(0, 255)
        .astype("u1")
        .ravel()
    )

    # Small shared meshes. The 5 prototypes use metres in Blender and inside
    # JS are normalized once before applying each measured size.
    parts = []
    details = []
    habitats = growth.habitat()
    for index, (name, (v, f, c)) in enumerate(growth.herbs().items()):
        scale = np.mean(np.ptp(v[:, :2], axis=0))
        normalized = v[:, [0, 2, 1]] * [1.0 / scale, 1.0 / v[:, 2].max(), -1.0 / scale]
        parts.extend([np.array([len(v), f.size], "i2"), i16(np.c_[normalized * 1e4, c * 1e4]), i16(f)])
        rows = habitats[name]
        x, n, z, w, h, yaw = rows.T
        tangent = growth.slopes(ground, rows[:, :2])
        shade = growth.local_cover(canopy, rows[:, :2])
        details.append(
            i16(
                np.c_[
                    x * 100,
                    z * 1000,
                    -n * 100,
                    w * 1000,
                    h * 1000,
                    yaw * 10000,
                    np.full(len(rows), index),
                    tangent * [1e3, -1e3],
                    shade * 1000,
                ]
            )
        )
    out["krHerbs"] = np.concatenate(parts)
    out["krFloor"] = np.concatenate(details)

    # The distant mesh has no collision and does not extend the playable road.
    far = growth.relief()
    chroma = growth.foliage(far["palette"], xy)
    out["krChroma"] = np.rint(128 + 127 * chroma).clip(1, 255).astype("u1").ravel()
    out["krRidges"] = i16(far["ground"][:, [0, 2, 1]] * [20.0, 100.0, -20.0])
    out["krRidgeColors"] = np.rint(far["colors"] * 1600).clip(0, 255).astype("u1").ravel()
    out["krRings"] = np.array([far["faces"][0, 1]], dtype="uint16")
    out["krSkyline"] = i16(far["peaks"][:, [0, 2, 1, 3, 4, 5, 6]] * [20, 100, -20, 500, 500, 1e4, 1])
    return out
