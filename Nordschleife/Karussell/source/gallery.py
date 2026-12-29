"""Build the local inspection page with matched angles and two independent 3D renderers."""

from pathlib import Path
import io, json, os, base64
import numpy as np
from PIL import Image
from pyproj import Transformer

os.chdir(Path(__file__).resolve().parents[1])
draft = bool(os.getenv("GALLERY_DRAFT"))
shots = ["Start", "Cockpit", "Karussell", "Aerial", "Exit", "Straight"]
existing = None


def media(file, size=2560, quality=92):
    with Image.open(file) as img:
        a = img.convert("RGB")
    a.thumbnail((size, size), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    a.save(buf, "WEBP", quality=quality, method=4, exact=True)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def full(i):
    path = Path("previews/HD", f"Karussell-{i}.png")
    if draft and not path.exists():
        for name in ["light5", "light4", "light3", "light2", "light1"]:
            p = Path(f"work/detail/{name}-{i}.png")
            if p.exists():
                return p
        return Path("previews", f"Karussell-{i}.png")
    return path


def old(i):
    path = Path("previews" if i <= 8 else "work/reference", f"Karussell-{i}.png")
    if draft and not path.exists():
        return full(i)
    return path


def drive(folder, key, idx):
    global existing
    file = Path(folder, shots[idx] + ".jpg")
    if file.exists():
        return media(file, 1920, 91)
    if existing is None:
        page = Path("index.html").read_text()
        at = page.index("const pics=") + len("const pics=")
        existing = json.JSONDecoder().raw_decode(page, at)[0]
    # The local viewer retains its reference images if redrawing the geometry
    # later without access to the exact, pre-upgrade WebGL bundle.
    if key in existing:
        return existing[key][idx]
    raise FileNotFoundError(file)


pan = Path("previews/HD/Karussell-360.jpg")
if draft and not pan.exists():
    pan = Path("previews/Karussell-360.jpg")
ids = range(1, 13)
images = dict(
    cover=media(full(1), 1280, 84),
    frames=[media(full(i)) for i in ids],
    thumb=[media(full(i), 356, 83) for i in ids],
    previous=[media(old(i), 1920, 89) for i in ids],
    air=media("checks/DOP20.png", 1024, 96),
    pan="data:image/jpeg;base64," + base64.b64encode(pan.read_bytes()).decode("ascii"),
    drive=[drive("game/checks", "drive", i) for i in range(len(shots))],
    earlier=[drive("work/photographic/base/checks", "earlier", i) for i in range(len(shots))],
)
for key in ("drive", "earlier"):
    assert len(set(images[key])) == 6
images["roadthumb"] = []
for img in images["drive"]:
    file = io.BytesIO(base64.b64decode(img.split(",", 1)[1]))
    images["roadthumb"].append(media(file, 356, 82))
# The field report is self contained. A downloaded copy retains all three
# lighting views and the before/after samples without access to the project.
def embedded(file, key, i, size, q):
    global existing
    if file.is_file():
        return media(file, size, q)
    if existing is None:
        page = Path("index.html").read_text()
        existing = json.JSONDecoder().raw_decode(page, page.index("const pics=")+len("const pics="))[0]
    return existing[key][i]


def print_path(i):
    if i==10:
        path=Path("game/checks/Game-4K.png")
        return Path("work/photographic/photos/Game-4K.png") if draft and not path.exists() else path
    path=Path("previews/Photo",f"Karussell-{i:02d}.png")
    if draft and not path.exists():
        proof=["finalLens/11", "finalLens/28", "finalLens/17", "steelReview/10", "finalLens/19",
               "steelReview/15", "finalLens/21", "finalLens/24", "finalLens/18"][i-1]
        group, n=proof.split("/")
        return Path(f"work/photographic/{group}/Shot-{n}.png")
    return path

images["prints"]=[embedded(print_path(j),"prints",j-1,3840,94) for j in range(1,11)]
def previews(key):
    return [media(io.BytesIO(base64.b64decode(x.split(",",1)[1])),372,85) for x in images[key]]
images["contactSheet"]=previews("prints")
for stage in ("raw","finished"):
    root=Path("work/photographic/texture-check")/stage
    images[stage]=[embedded(root / (frame+".png"),stage,i,1920,96)
                   for i,frame in enumerate(("view-89","view-75","Shot-28","Shot-24"))]
images["detailThumb"]=previews("finished")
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
if draft:
    html = html.replace("<head>", '<head><base href="../">', 1)
temp = out.with_suffix(".html.tmp")
temp.write_text(html)
temp.replace(out)
print(out, out.stat().st_size)
