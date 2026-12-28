"""Download the cross-border survey tiles and verify the state Metalink checksums."""

from concurrent.futures import ThreadPoolExecutor
import hashlib, subprocess, pathlib
from pathlib import Path
import os

os.chdir(Path(__file__).resolve().parents[1])
W = Path("work")
W.mkdir(exist_ok=True)


def check(path, h):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == h


def fetch(name, url, size, h):
    path = W / name
    if path.exists() and check(path, h):
        return
    step = 16_000_000

    def get(i):
        file = W / (name + ".part" + str(i))
        a = i * step
        b = min(size, (i + 1) * step)
        if file.exists() and file.stat().st_size == b - a:
            return file
        subprocess.run(
            [
                "curl",
                "--fail",
                "-sSL",
                "--max-time",
                "200",
                "--retry",
                "5",
                "--range",
                f"{a}-{b - 1}",
                url,
                "-o",
                str(file),
            ],
            check=True,
        )
        assert file.stat().st_size == b - a, (file, file.stat().st_size)
        return file

    with ThreadPoolExecutor(7) as pool:
        files = list(pool.map(get, range((size + step - 1) // step)))
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("wb") as of:
        for f in files:
            of.write(f.read_bytes())
    assert check(tmp, h)
    tmp.replace(path)
    for f in files:
        f.unlink()
    print(path, "verified", flush=True)


las = "https://geobasis-rlp.de/data/las/current/las/lpolpg_32_356_{}_1_rp.laz"
dop = "https://geobasis-rlp.de/data/dop20rgb/current/jp2/dop20rgb_32_356_{}_2_rp_2023.jp2"
fetch(
    "south.laz",
    las.format(5581),
    537916492,
    "b6ac9c63b1d635d3365fa072fbe6740259a8a095b39dbfec4670491a67ac8c93",
)
fetch(
    "south.jp2",
    dop.format(5580),
    141223683,
    "27c7e838b1c126c2c6e97dbf1a820acac7867b8e5bc3065c1ea4c86bd01c92b2",
)
fetch(
    "north.jp2",
    dop.format(5582),
    148177834,
    "16d937aafdd869951dd27424eb404b4201aa7e9ed4297aeeef9cc1b9d407e15c",
)
fetch(
    "north.laz",
    las.format(5582),
    662623502,
    "b1ffced9bc8a4dc2c36e403a12ab5fb5658b5d7beecf4ba5ffcb21352e2ca244",
)
