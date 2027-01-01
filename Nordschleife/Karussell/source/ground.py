from alignment import *
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, maximum_filter


def fill(g, a):
    return g[tuple(distance_transform_edt(~a, return_distances=False, return_indices=True))]


def ground_raster(p):
    m = p[:, 3] == 2
    x, y, z = p[m, :3].T

    def rast(a):
        out = np.zeros((1280, 1280), np.float32)
        np.add.at(
            out, (((y + 140) * 4).astype("i").clip(0, 1279), ((x + 140) * 4).astype("i").clip(0, 1279)), a
        )
        return out

    h, w = rast(z), rast(1)
    a = gaussian_filter(h, 1.2) / np.maximum(gaussian_filter(w, 1.2), 0.00001)
    b = gaussian_filter(h, 4) / np.maximum(gaussian_filter(w, 4), 0.00001)
    c = gaussian_filter(w, 1.2)
    t = np.clip((c - 0.05) / 0.18, 0, 1)
    g = a * t + b * (1 - t)
    return fill(g, gaussian_filter(w, 4) > 0.06)


def heightmap(g, xy, order=1):
    return map_coordinates(
        g, ((xy[..., ::-1] + 140) * (len(g) / 320) - 0.5).reshape(-1, 2).T, order=order, mode="nearest"
    ).reshape(xy.shape[:-1])


if __name__ == "__main__":
    import cv2

    p = clouds()
    H = ground_raster(p)
    top = np.maximum(*[np.load("work/" + k + "-cloud.npz")["top"] for k in ["south", "north"]])
    canopy = top - H.reshape(640, 2, 640, 2).mean(axis=(1, 3))
    np.savez("work/ground.npz", H=H, trees=canopy)
    q = p[(p[:, 3] == 20)]
    dz = q[:, 2] - heightmap(H, q[:, :2])
    q = q[(dz > 0.28) & (dz < 3.8)]
    low = np.c_[q, q[:, 2] - heightmap(H, q[:, :2])]
    np.save("work/low.npy", low)
    im = cv2.imread("work/ortho.png") // 2
    for a, b, col in [(0.35, 1.25, [20, 60, 255]), (1.25, 2.5, [80, 245, 0]), (2.5, 3.8, [245, 100, 0])]:
        u = low[(low[:, -1] > a) & (low[:, -1] < b)]
        x, y = topx(u[:, :2]).astype(int).T
        ok = (x >= 0) & (x < im.shape[1]) & (y >= 0) & (y < im.shape[0])
        im[y[ok], x[ok]] = col
    for i in range(0, im.shape[1], 50):
        for j in range(0, im.shape[0], 50):
            cv2.circle(im, (i, j), 1, (255, 255, 255))
            if j == 50 or j == 750:
                cv2.putText(im, str(i), (i, j), 0, 0.4, (255, 255, 255), 1, 16)
            if i == 100 or i == 1000:
                cv2.putText(im, str(j), (i, j), 0, 0.4, (255, 255, 255), 1, 16)
    cv2.imwrite("work/railmap.png", im)
