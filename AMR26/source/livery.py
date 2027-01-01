"""Codex 2026-12-26 · 上海站 14 号背鳍、端板和底板竖翼。沿用作者贴花图集。"""
from mathutils.bvhtree import BVHTree

# 端板上半部无白字。下半部仍有暗色字。背鳍上不保留早期两块标识。
x_px = uv[t, 0].mean(1) * 4096
y_px = (2 - uv[t, 1].mean(1)) * 4096
remove = (np.isin(c, [11, 82]) & (x_px < 2500)) | np.isin(c, [50, 51])
assert remove.sum() == 590
t, c = t[~remove], c[~remove]
# 将同一张图集上的小标重新投影到 8 号碳翼。避开背面与下方折线。
with np.load('work/08.npz') as src:
    skin = src['v'] * [1, -1, -1] + [0, 0, .046]
    tris = src['t'][np.isin(src['c'], [0, 121])]
    fences = BVHTree.FromPolygons(skin.tolist(), tris.tolist(), all_triangles=True)

def field(sg, cols, rows, target, atlas):
    positions, normals, coords, faces = [], [], [], []
    for j in range(rows + 1):
        for k in range(cols + 1):
            u, w = k / cols, j / rows
            p, normal = target(sg, u, w)
            positions.append(p)
            normals.append(normal)
            a, b = atlas(u, w)
            coords.append([a / 4096, 1 - b / 4096])
            if j and k:
                i = len(positions) - 1
                faces.extend([(i-cols-2, i-1, i), (i-cols-2, i, i-cols-1)])
    return positions, normals, coords, faces

def shield(sg, u, w):
    return (sg * .0032, 1.642 + sg * (u - .5) * .286, .934 - w * .148), (sg, 0, 0)

def fence(sg, u, w):
    pos, norm, _, _ = fences.ray_cast((sg, -.712 + sg*(u-.5)*.155, .419 - w*.044), (-sg, 0, 0))
    assert pos is not None and norm.x * sg > .52
    return tuple(pos + norm * .00059), tuple(norm)

def roundel(u, w):
    return 3845 + 106*w, 507 - 362*u

def stag(u, w):
    return 3195 + 232*u, 1469 + 122*w

for sg in (1, -1):
    for vertices, normals, coords, faces in (field(sg, 1, 1, shield, stag), field(sg, 18, 6, fence, roundel)):
        t = np.vstack([t, np.array(faces) + len(v)])
        c = np.r_[c, np.full(len(faces), 91)]
        v = np.vstack([v, vertices])
        n = np.vstack([n, normals])
        uv = np.vstack([uv, coords])
print('Shanghai 14 | 2 fin and 2 fence marks | low-contrast endplate lettering')
