"""Cosine-weighted accessibility for the real-time LODs. Run in Blender.
The light transport in the packed Cycles scene stays entirely dynamic.
"""
import time
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def sample(tree, points, normals, radius, rays):
    # Stratify radial area, then advance along a golden-angle spiral. Project
    # the disk onto the unit hemisphere for a cosine-weighted estimator.
    phi = np.arange(rays) * 2.399963229728653
    rr = (np.arange(rays)+.5) / rays
    x, y, z = np.cos(phi)*np.sqrt(rr), np.sin(phi)*np.sqrt(rr), np.sqrt(1-rr)
    x, y, z = [q.astype('f')[:, None] for q in (x, y, z)]
    cast = tree.ray_cast
    out = np.zeros(len(points), 'f')
    for k in range(0, len(points), 4096):
        sl = slice(k, k+4096)
        n = normals[sl]
        ref = np.zeros_like(n)
        ref[:, 1] = (np.abs(n[:, 1]) < .96)
        ref[:, 0] = 1-ref[:, 1]
        a = np.cross(ref, n)
        a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), .00001)
        b = np.cross(n, a)
        bias = np.clip(radius[sl]*.0045, .00021, .00069)
        origins = points[sl]+bias[:, None]*n
        samples = (a[:, None, :]*x + b[:, None, :]*y + n[:, None, :]*z).tolist()
        for i, (p, length, dirs) in enumerate(zip(origins.tolist(), radius[sl].tolist(), samples)):
            origin = Vector(p)
            weight = 0.0
            for d in dirs:
                travel = cast(origin, d, length)[3]
                if travel is not None:
                    weight += (1-travel/length)**2
            out[k+i] = weight/rays
    return out


def bake(folder):
    upload = np.load(folder/'input.npz')
    v, n, idx, kind, reach = (upload[k] for k in ('v', 'n', 'idx', 'kind', 'radius'))
    pts = v.tolist()
    occluded = np.zeros(len(v), 'f')
    # No ghost of the driver on the empty seat in inspection mode. The
    # rotating parts also cannot carry shadows of the fixed brake caliper.
    for group, rays in [(0, 28), (1, 42), (2, 18)]:
        selected = kind == group
        if not np.any(selected):
            continue
        categories = kind[idx[:, 0]]
        keep = (categories != 1 if group == 0 else categories == 2 if group == 2 else categories >= 0)
        tree = BVHTree.FromPolygons(pts, idx[keep].tolist(), all_triangles=True)
        occluded[selected] = sample(tree, v[selected], n[selected], reach[selected], rays)
        del tree
    # One short-range bilateral pass inside each connected component.
    # Sharp edges, material splits and triangle spans larger than the local
    # occlusion radius have no influence on the other side.
    a, b = idx.ravel(), idx[:, [1, 2, 0]].ravel()
    d2 = np.sum((v[a]-v[b])**2, axis=1)
    edge = np.clip(np.sum(n[a]*n[b], axis=1), 0, 1)**4
    w = edge * np.maximum(0, 1-d2/(reach[a]**2*.325))
    num, den = occluded*1.4, np.full(len(v), 1.4, 'f')
    for i, j in [(a, b), (b, a)]:
        num += np.bincount(i, weights=w*occluded[j], minlength=len(v))
        den += np.bincount(i, weights=w, minlength=len(v))
    return np.rint(255*np.clip(1-.842*num/den, .16, 1)).astype('u1')


if __name__ == '__main__':
    start = time.monotonic()
    work = Path(sys.argv[sys.argv.index('--')+1])
    samples = bake(work)
    samples.tofile(work/'light.bin')
    print('Accessibility', len(samples), 'vertices, mean', round(samples.mean()/255, 3),
          'in', round(time.monotonic()-start, 2), 'seconds')
