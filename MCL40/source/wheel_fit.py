"""2026-12-26 · Codex。按 SF26 / W17 的轮缘拟合流程测量 MCL40 的四个轮角。"""
from functools import lru_cache
from pathlib import Path
from math import cos, sin
import json

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
LIFT = .036


@lru_cache(None)
def data(k):
    with np.load(ROOT / f'work/{k:02d}.npz') as arrays:
        return dict(arrays)


def points(k, js):
    d = data(k)
    v = np.unique(d['tri'][np.isin(d['index'], js)].ravel())
    return np.unique(d['pos'][v], axis=0).astype(float)


def circle(p):
    c = np.linalg.lstsq(np.c_[2 * p, np.ones(len(p))], (p * p).sum(1), rcond=None)[0]
    radius = np.sqrt(c[2] + c[:2] @ c[:2])
    return c[:2], radius


def fit(tag, tread, walls, rim):
    # 先在轮毂的两端各拟合一条圆周，再让测得的轮轴穿过两个圆心。
    side = 1 if tag.endswith('R') else -1
    shell = points(8, rim)
    disc = points(7, tread)
    ax = np.linalg.svd(disc - disc.mean(0))[2][-1]
    ax *= np.sign(side * ax[0])
    centred = shell - disc.mean(0)
    d = centred @ ax
    radius = np.linalg.norm(centred - d[:, None] * ax, axis=1)
    flanges = []
    for sign in (-1, 1):
        mask = (sign * d > np.max(sign * d) - .00045) & (radius > .246)
        edge = shell[mask]
        assert len(edge) >= 64, (tag, sign, len(edge))
        plane = np.linalg.svd(edge - edge.mean(0))[2][:2]
        q = (edge - edge.mean(0)) @ plane.T
        c, r = circle(q)
        centre = edge.mean(0) + c @ plane
        error = abs(np.linalg.norm(q - c, axis=1) - r).max()
        flanges.append(dict(centre=centre.tolist(), radius=r, samples=len(edge), residual=error))
    c0, c1 = (np.array(i['centre']) for i in flanges)
    centre = (c0 + c1) / 2
    axle = (c1 - c0) / np.linalg.norm(c1 - c0)
    assert abs(axle[2]) < .0001 and abs(axle @ ax) > .99999
    up = np.cross([0, 0, side], axle)
    up /= np.linalg.norm(up)
    axes = np.column_stack((axle, up, side * np.cross(axle, up)))
    tyre = points(6, tread)
    band = (tyre - centre) @ axes
    band = band[np.argsort(band[:, 0])]
    # 轮胎原件的 19 道胎冠截面含 70 和 105 两种圆周分段。
    rings = np.split(band, np.where(np.diff(band[:, 0]) > .00032)[0] + 1)
    assert len(rings) == 19 and {len(ring) for ring in rings} == {70, 105}
    profile = [[q[:, 0].mean(), circle(q[:, 1:])[1]] for q in rings]
    wall = (points(5, walls) - centre) @ axes
    return dict(source_centre=centre.tolist(), axis=axle.tolist(), rim_half_span=np.linalg.norm(c1-c0)/2,
                angle=float(np.arcsin(axle[1])), width=float(np.ptp(wall[:, 0])),
                ground=tyre[:, 1].min(), profile=profile, flanges=flanges,
                source_islands={'tread': tread, 'sidewalls': walls, 'rim': rim})


def smooth_profile(front, w, radius, lip):
    # 单位 mm。保留轮胎的标识区与实际安装宽度，胎肩倒圆，消除原件细碎折面。
    # 外唇从轮缘内侧起，转入胎侧后再铺向胎冠。相邻断面间的夹角通过自定义法线连续过渡。
    margin = w * 1000
    seat = lip * 1000
    cheek = [(seat-10,245.4), (seat-9.3,247.4), (seat-8.1,248.3),
             (seat-6.2,248.8), (seat-5.6,249.5), (seat-5.6,250.5),
             (seat-6.3,251.5), (seat-6.7,252.75), (seat-6.5,254.2),
             (seat-5.8,256.4), (margin-2.4,261.6), (margin-1.1,266.2),
             (margin-.41,270.7), (margin-.04,275.4), (margin,280),
             (margin-.23,285.2), (margin-.99,290.5), (margin-2.10,295.7)]
    if front:
        shoulder = [(161.51,300.9), (159.8,305.4), (157.59,309.0),
                    (154.61,313.45), (151.0,318.0), (147.0,322.85),
                    (142.98,327.1), (137.66,332.85), (133.35,336.06),
                    (128.57,338.82), (122.95,341.28), (116.0,343.62),
                    (108.1,345.66), (99.4,347.49), (90.5,348.87),
                    (80.2,350.1), (70.6,351.02), (60.9,351.78),
                    (50.2,352.23), (40.5,352.57), (30.3,352.83),
                    (20.4,352.99), (10.2,353.06)]
    else:
        shoulder = [(203.5,300.8), (201.9,305.45), (200.80,309.0),
                    (198.7,313.45), (195.9,318.0), (192.99,322.8),
                    (189.21,327.1), (184.58,332.85), (180.31,336.06),
                    (175.8,339.5), (170.6,342.3), (164.1,345.2),
                    (157.4,347.42), (149.2,349.43), (140.5,350.88),
                    (129.6,352.2), (118.2,353.02), (106.4,353.46),
                    (94.6,353.63), (82.7,353.75), (71.0,353.87),
                    (59.0,353.98), (47.4,354.08), (35.5,354.15),
                    (23.6,354.2), (11.8,354.23)]
    # 让半径以拟合值结束，同时保持胎顶切线平顺。
    dR = radius * 1000 - (353.09 if front else 354.24)
    half = [(x*.001, (y + dR*min(1., max(0., (y-295.)/48.)))*.001) for x,y in cheek+shoulder]
    assert np.all(np.diff([r for x,r in half]) > 0)
    return [(-x, r) for x, r in half] + [(0.,radius)] + half[::-1]


def create():
    corners = {tag: fit(tag, tread, walls, rim)
               for tag, tread, walls, rim in [
                   ('FL', 0, [0,2], 2), ('FR', 3, [5,6], 3),
                   ('RL', 1, [1,3], 0), ('RR', 2, [4,7], 1)]}
    def pair(ax):
        front = ax == 'F'
        both = [corners[ax+side] for side in 'LR']
        x, y, z = np.mean([np.abs(d['source_centre']) for d in both], axis=0)
        angle = float(np.mean([d['angle'] for d in both])) if front else 0.
        radius = float(np.mean([max(r for x,r in d['profile']) for d in both]))
        lip = float(np.mean([d['rim_half_span'] for d in both]))
        w = float(np.mean([d['width'] for d in both]) / 2)
        profile = smooth_profile(front, w, radius, lip)
        height = max(r * cos(angle) - d * sin(angle) for d,r in profile)
        return dict(x=x, y=height, z=-z if front else z, camber=angle, radius=radius, width=w*2,
                    half_lip=lip, original_lifted_y=y+LIFT, profile=profile)
    front, rear = pair('F'), pair('R')
    return dict(lift=LIFT, front=front, rear=rear, widths=[front['width']/2,rear['width']/2],
                wheelbase=rear['z']-front['z'], kingpin_inset=.130, kingpin_trail=.020,
                toe=0., corners=corners, units='m, rad', date='2026-12-26', author='Codex')


if __name__ == '__main__':
    report = create()
    (ROOT/'checks/wheels.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    for axle in ('front','rear'):
        print(axle,{key: val for key,val in report[axle].items() if key!='profile'})
    print('wheelbase', report['wheelbase'])
