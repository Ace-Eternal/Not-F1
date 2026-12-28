from alignment import *
import cv2

im = cv2.imread("work/ortho.png")
p = np.load("work/pavement.npz")


def stroke(xy, col):
    cv2.polylines(im, [topx(xy[:, :2]).round().astype("i")], False, col, 1, cv2.LINE_AA)


for k in ["left", "right", "ci", "co"]:
    s = p["s"]
    m = (s > 203.8) & (s < 344.6) if k in ("ci", "co") else s > 0
    stroke(pos(s[m], p[k][m]), (0, 255, 255) if k in ("ci", "co") else (255, 210, 20))
for k, v in np.load("work/rails.npz").items():
    stroke(v, (200, 40, 225) if k == "wire" else (28, 50, 255))
cv2.imwrite("checks/Plan.png", im)
