"""CC0 surface maps from Poly Haven. Keep the file metadata with the scene sources."""

import hashlib, subprocess, json, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

os.chdir(Path(__file__).resolve().parents[1])


def get(k):
    n, p = k
    f = Path("work", n + "_" + p + ".jpg")
    res = "2k" if n in ["concrete_floor_02", "asphalt_02", "grass_path_2"] else "1k"
    src = Path("work", n + ".json")
    info = json.loads(src.read_text())[p][res]["jpg"]
    if not f.exists():
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "--max-time", "120", info["url"], "-o", str(f)], check=True
        )
    assert hashlib.md5(f.read_bytes()).hexdigest() == info["md5"]
    return [f.name, info["url"], hashlib.sha256(f.read_bytes()).hexdigest()]


assets = ["asphalt_02", "concrete_floor_02", "grass_path_2", "gravelly_sand", "aerial_grass_rock"]
for n in assets:
    src = Path("work", n + ".json")
    if not src.exists():
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "https://api.polyhaven.com/files/" + n, "-o", str(src)],
            check=True,
        )
with ThreadPoolExecutor(4) as pool:
    sources = list(pool.map(get, [(n, p) for n in assets for p in ["Diffuse", "nor_gl"]]))
Path("source/surfaces.json").write_text(json.dumps(sources, indent=2))
