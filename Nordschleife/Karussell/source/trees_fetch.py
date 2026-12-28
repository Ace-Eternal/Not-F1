"""Collect CC0 foliage references for high-detail trees. The imported data blocks are packed into the delivered file."""

import hashlib, subprocess, json, os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

os.chdir(Path(__file__).resolve().parents[1])
names = ["grass_medium_01", "grass_bermuda_01", "shrub_03", "island_tree_02", "tree_small_02", "fir_tree_01"]
jobs = []
for n in names:
    src = Path("work", n + ".json")
    if not src.exists():
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "https://api.polyhaven.com/files/" + n, "-o", str(src)],
            check=True,
        )
    meta = json.loads(src.read_text())["blend"]["1k"]["blend"]
    for path, j in {n + ".blend": meta, **meta["include"]}.items():
        jobs.append((Path("work/library") / n / path, j))


def fetch(job):
    p, j = job
    p.parent.mkdir(parents=True, exist_ok=True)

    def validate():
        if p.exists() and p.stat().st_size == j["size"]:
            with open(p, "rb") as f:
                return hashlib.file_digest(f, "md5").hexdigest() == j["md5"]
        return False

    if not validate():
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "--max-time", "360", j["url"], "-o", str(p)], check=True
        )
        assert validate(), p
    print(p, flush=True)
    return [str(p), j["url"], j["md5"]]


with ThreadPoolExecutor(5) as pool:
    data = list(pool.map(fetch, jobs))
Path("source/trees.json").write_text(json.dumps(data, indent=2))
