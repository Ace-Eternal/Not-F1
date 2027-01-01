"""Download and verify the documented reference collection for local study."""

import argparse
import concurrent.futures
import hashlib
import json
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageDraw, ImageOps
from survey import REF, here, refs, work


def filename(url):
    return Path(unquote(urlsplit(url).path)).name


def read_metadata(local):
    with Image.open(local) as pic:
        info = {
            "width": pic.width,
            "height": pic.height,
            "sha256": hashlib.sha256(local.read_bytes()).hexdigest(),
        }
        pic.verify()
    return info


def fetch(url, expected):
    local = refs / filename(url)
    if local.exists():
        info = read_metadata(local)
        if info != expected:
            raise RuntimeError(f"{local.name} differs from the registered reference. Kept the local file.")
        return
    staged = work / (local.name + ".part")
    try:
        subprocess.run(
            ["curl", "--fail", "--retry", "2", "--max-time", "55", "-sSL", url, "-o", str(staged)], check=True
        )
        if read_metadata(staged) != expected:
            raise ValueError(
                "The server supplied a different photograph or compression. Check the recorded calibration."
            )
        staged.replace(local)
    finally:
        staged.unlink(missing_ok=True)


def sheet():
    paths = sorted(refs.glob("*.jpg"))
    if not paths:
        return
    tile = Image.new("RGB", (1200, ((len(paths) + 3) // 4) * 200), "#ececec")
    draw = ImageDraw.Draw(tile)
    for i, p in enumerate(paths):
        with Image.open(p) as pic:
            x = (i % 4) * 300
            y = (i // 4) * 200
            tile.paste(ImageOps.contain(pic, (298, 169)), (x, y))
            draw.text((x, y + 170), f"{i} - {p.stem[:24]} {pic.width}x{pic.height}", fill="black")
    tile.save(work / "sheet.jpg", quality=96)


def main():
    arg = argparse.ArgumentParser()
    arg.add_argument(
        "--all", action="store_true", help="Also fetch supporting detail photographs and publication copies"
    )
    args = arg.parse_args()
    work.mkdir(exist_ok=True, parents=True)
    refs.mkdir(exist_ok=True, parents=True)
    urls = json.loads((here / "photos.json").read_text())
    manifest = json.loads((here / "references.json").read_text())
    required = set(REF.values()) | {"AP-1UTM89KT91W11_hires_jpeg_24bit_rgb.jpg"}
    if not args.all:
        urls = [url for url in urls if filename(url) in required]
    assert required.issubset({filename(u) for u in urls})
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        tasks = {pool.submit(fetch, url, manifest[filename(url)]): url for url in urls}
        for future in concurrent.futures.as_completed(tasks):
            try:
                future.result()
            except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as e:
                errors.append((tasks[future], str(e)))
    if errors:
        raise SystemExit(json.dumps(errors, indent=2))
    sheet()
    print(f"{len(urls)} calibrated images verified. Contact sheet in {work / 'sheet.jpg'}")


if __name__ == "__main__":
    main()
