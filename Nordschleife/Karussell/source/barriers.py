from ground import *
from scipy.ndimage import gaussian_filter1d as smooth
from scipy.interpolate import PchipInterpolator

# Surveyed beam returns. Interpolate only within the seed corridor of each distinct installation.
low = np.load("work/low.npy")
H = np.load("work/ground.npz")["H"]


def fit(xy, wire=False):
    inc = (low[:, 6] > 1.35) & (low[:, 6] < 3.45) if wire else (low[:, 6] > 0.38) & (low[:, 6] < 1.32)
    cloud = low[inc]
    for radius in (1.15, 0.5, 0.32, 0.25):
        sl = station(xy)
        t = np.linspace(0, sl[-1], round(sl[-1] / 0.25) + 1)
        xy = CubicSpline(sl, xy)(t)
        normal = np.gradient(xy, axis=0)[:, ::-1] * [1, -1]
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        ds, ii = cKDTree(xy).query(cloud[:, :2], distance_upper_bound=radius)
        m = ds < radius
        along = ii[m]
        p = cloud[m]
        offset = ((p[:, :2] - xy[along]) * normal[along]).sum(axis=1)

        def conv(x):
            return smooth(np.bincount(along, weights=x, minlength=len(t)), 4, mode="constant")

        avg = conv(offset) / np.maximum(0.2, conv(np.ones_like(offset)))
        xy += avg[:, None] * normal
    # Align with the 95th percentile of the rail cap, with a limit for nearby tree returns.
    xy = smooth(xy, 9 if wire else 2.35, axis=0, mode="nearest")
    z = heightmap(H, xy)
    residual = p[:, 2] - z[along]
    i = np.argsort(along)
    lo, hi = np.searchsorted(along[i], [np.arange(len(t)) - 7, np.arange(len(t)) + 8])
    delta = np.array([np.percentile(residual[i[l:r]], 94) if r - l > 4 else 1.12 for l, r in zip(lo, hi)])
    dz = smooth(np.clip(delta, 0.94, 1.24), 5)
    mz = smooth(z + dz, 5)
    print(
        "fit",
        round(t[-1], 2),
        len(p),
        "p50 p95 offsets",
        np.percentile(abs(offset), [50, 95]).round(3),
        "height",
        np.percentile(mz - z, [5, 50, 95]).round(2),
    )
    return np.c_[xy, mz if not wire else smooth(z, 4)]


s = np.arange(11.0, 515.0, 0.5)
outer = [
    8.8,
    7.6,
    7.85,
    8.3,
    8.6,
    7.9,
    7.3,
    6.7,
    6.1,
    5.7,
    5.8,
    6.1,
    6,
    5.6,
    5.45,
    5.42,
    5.58,
    5.9,
    6.15,
    6.36,
    6.56,
    6.35,
    6.5,
    7.28,
    8.36,
    8.62,
    8.9,
    9.6,
    10.13,
    10.35,
    9.7,
    9.86,
    9.9,
    9.6,
    9.6,
    9.9,
    10.1,
    9.86,
    10.08,
    10.1,
    10.38,
    10.6,
    10.37,
    10.15,
    9.86,
    9.1,
    8.87,
    8.6,
    8.65,
    8.64,
    7.8,
    5.9,
]


def follow(ts, offsets, start):
    return pos(ts, PchipInterpolator(np.arange(len(offsets)) * 10 + start, offsets)(ts))


A = fit(follow(s, outer, 10))
a = follow(
    np.arange(11, 182, 1),
    [
        -5.9,
        -6.58,
        -6.65,
        -6.19,
        -5.65,
        -5.63,
        -6.35,
        -6.84,
        -7.4,
        -7.9,
        -7.87,
        -7.41,
        -7.07,
        -7.59,
        -7.93,
        -8.14,
        -8.09,
        -7.42,
        -7.66,
    ],
    10,
)
b = follow(
    np.arange(370, 515, 1),
    [
        -5.6,
        -5.11,
        -4.85,
        -4.4,
        -4.12,
        -4.1,
        -4.09,
        -4.4,
        -4.85,
        -5.13,
        -5.66,
        -5.83,
        -5.5,
        -5.42,
        -6.41,
        -8.12,
    ],
    370,
)
B = fit(
    np.r_[
        a,
        curve(
            [[509, 478], [476, 499], [454, 519], [435, 541], [416, 572], [398, 610], [388, 651], [379, 684]],
            0.22,
        )(np.arange(0, 51, 0.5)),
    ]
)
ctrl = frompx(
    [
        [397, 676],
        [405, 686],
        [420, 693],
        [436, 696],
        [453, 692],
        [480, 682],
        [505, 671],
        [530, 657],
        [550, 641],
        [566, 624],
        [584, 599],
    ]
)
C = fit(np.r_[ctrl, b])


def trace(ctrl, sm):
    c = curve(ctrl, sm)
    return c(np.linspace(0, c.x[-1], round(c.x[-1] / 0.4)))


fence = fit(
    trace(
        [
            [1135, 16],
            [1080, 64],
            [991, 134],
            [912, 207],
            [849, 272],
            [795, 310],
            [727, 356],
            [647, 408],
            [568, 460],
            [494, 505],
            [464, 531],
            [439, 561],
            [421, 599],
            [411, 632],
            [412, 658],
            [422, 674],
            [437, 682],
            [455, 678],
            [494, 656],
            [536, 625],
            [567, 588],
            [600, 535],
            [655, 467],
            [703, 424],
            [758, 385],
            [829, 335],
            [895, 290],
            [955, 249],
            [1026, 206],
            [1094, 181],
            [1140, 169],
        ],
        0.75,
    ),
    True,
)
np.savez("work/rails.npz", outer=A, entry=B, exit=C, wire=fence)
