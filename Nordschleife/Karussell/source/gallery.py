from pathlib import Path
import io, json, os, base64
import numpy as np
from PIL import Image
from pyproj import Transformer

os.chdir(Path(__file__).resolve().parents[1])
draft = os.getenv("GALLERY_DRAFT")


def enc(f, thumb=False):
    a = Image.open(f).convert("RGB")
    buf = io.BytesIO()
    if thumb:
        a.thumbnail((360, 204))
    a.save(buf, "JPEG", quality=82 if thumb else 94, optimize=True, subsampling=0)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def frame(i):
    p = Path("previews", f"Karussell-{i}.png")
    if draft and not p.exists():
        return Path("work", f"finaltest-{i}.png")
    return p


a = Path("previews/Karussell-360.jpg") if not draft else Path("work/pano.jpg")
images = dict(
    frames=[enc(frame(i)) for i in range(1, 9)],
    thumb=[enc(frame(i), True) for i in range(1, 9)],
    air=enc("checks/DOP20.png"),
    pan="data:image/jpeg;base64," + base64.b64encode(a.read_bytes()).decode("ascii"),
)
coords = np.asarray(json.loads(Path("../research/line.geojson").read_text())["geometry"]["coordinates"])
tr = Transformer.from_crs(4326, 25832, always_xy=True)
poly = np.column_stack(tr.transform(*coords.T))
pt = np.array([356752.0, 5581925.0])


def view(x):
    return (x - poly.min(axis=0)) / np.ptp(poly, axis=0).max() * [100, -100] + [0, 100]


line = " ".join(f"{x:.2f},{y:.2f}" for x, y in view(poly))
x, y = view(pt)
route = f'<polyline points="{line}" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/><circle cx="{x:.2f}" cy="{y:.2f}" r="6" fill="#dcff73" stroke="#121814" stroke-width="2"/>'
html = (
    Path("source/view.html")
    .read_text()
    .replace("__ROUTE__", route)
    .replace("__IMAGES__", json.dumps(images, separators=(",", ":")))
)
out = Path("work/gallery-draft.html" if draft else "index.html")
out.write_text(html)
print(out, out.stat().st_size)
