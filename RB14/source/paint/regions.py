import sys

import cv2
import numpy as np
from survey import image


def detect(tag, box, threshold=67, area=65, eps=2):
    x0, y0, _x1, _y1 = box
    rgb = np.array(image(tag).crop(box), "f")
    r, _g, b = rgb.transpose(2, 0, 1)
    v = b - r
    mask = (cv2.GaussianBlur(v, (3, 3), 0.68) >= threshold).astype("uint8")
    contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    for a in sorted(contours, key=lambda c: -abs(cv2.contourArea(c))):
        if abs(cv2.contourArea(a)) < area:
            continue
        c = cv2.approxPolyDP(a, eps, True).reshape(-1, 2) + [x0, y0]
        print(f"{round(cv2.contourArea(a))}:", " ".join(f"{u},{v}" for u, v in c))


if __name__ == "__main__":
    detect(sys.argv[1], list(map(int, sys.argv[2:6])), *map(int, sys.argv[6:]))
