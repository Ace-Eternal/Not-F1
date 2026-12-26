"""Test the air passage in the three game exports before packaging."""
import sys
from pathlib import Path
import numpy as np
from wing_trace import source_triangles, SURFACES


def altitude(triangles, x, z):
    """Interpolate Y on each triangle crossing the vertical ray at X,Z."""
    select = ((triangles[:, :, 0].min(1) <= x) & (triangles[:, :, 0].max(1) >= x) &
              (triangles[:, :, 2].min(1) <= z) & (triangles[:, :, 2].max(1) >= z))
    t = triangles[select]
    a, b, c = t[:, 0], t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]
    det = b[:, 0]*c[:, 2]-c[:, 0]*b[:, 2]
    ok = np.abs(det) > 1.e-11
    a, b, c, det = a[ok], b[ok], c[ok], det[ok]
    u = ((x-a[:, 0])*c[:, 2]-(z-a[:, 2])*c[:, 0])/det
    v = ((z-a[:, 2])*b[:, 0]-(x-a[:, 0])*b[:, 2])/det
    h = a[:, 1]+b[:, 1]*u+c[:, 1]*v
    return h[(u >= -.0001) & (v >= -.0001) & (u+v < 1.0001)]


def inspect(path):
    g = np.concatenate(list(source_triangles(path)))
    upper, underside, middle = [g[g[:, 3, 3] == SURFACES[name], :3, :3]
                                 for name in ('Markings', 'Ruby', 'Signal')]
    # A raised outboard extension could conceal the mirror without
    # closing the slot. Check both physical tips of the exported red skin.
    tips=middle.reshape(-1,3)
    for sign in (-1,1):
        side=tips[tips[:,0]*sign>.495]
        assert len(side)>0
        span=(side[:,0]*sign).max()
        assert .531<span<.537 and .297<side[:,1].max()<.327,(path.name,span)
        assert side[:,2].min()>-2.505
    gap, surface = [], []
    # Test the same world stations on all three exported meshes.
    for side in (-1, 1):
        for x in side*np.linspace(.088, .491, 43):
            z0 = -2.405+.015*(x/.616)**2
            for dz in (.003, .009, .017, .024):
                t, u, v = (altitude(tri, x, z0+dz) for tri in (upper, underside, middle))
                assert t.size and u.size and v.size, (path.name, x, z0+dz)
                gap.append(1000*(u.max()-v.max()))
                surface.append(t.max()*1000)
    assert min(gap) > 5, (path.name, min(gap))
    print(f'{path.name} | {len(gap)} clear slots sampled, smallest {min(gap):.2f} mm')
    return np.array(surface)


if __name__ == '__main__':
    directory = Path(sys.argv[1])
    high = inspect(directory / 'MP421.glb')
    for level in (0, 1):
        delta = np.max(np.abs(inspect(directory / f'MP421-{level}.glb')-high))
        assert delta < 1., (level, delta)
        print(f'Maximum difference in sampled upper-surface heights {delta:.3f} mm')
