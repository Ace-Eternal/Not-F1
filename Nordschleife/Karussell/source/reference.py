"""Export reference orthotile and re-projected outline without perspective distortion."""

from pathlib import Path
import os
import rasterio
from PIL import Image
import numpy as np

os.chdir(Path(__file__).resolve().parents[1])
# Center E356789.6 N5581928.4. 204.8 x 115.2 m. North is up.
with rasterio.open("work/south.jp2") as src:
    data = src.read(window=((70, 646), (3436, 4460))).transpose(1, 2, 0)
    Image.fromarray(data).save("checks/DOP20.png")
