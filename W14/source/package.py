"""2026-12-26 · Codex。制作独立 W14 离线包，验证 CRC、逐文件 SHA-256 与干净目录解压。"""
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import sys
from tempfile import mkdtemp
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

BASE = Path(__file__).resolve().parents[1]
TOP = BASE.parent
ARCHIVE = TOP / "Play/W14.zip"
ORIGINAL = "060eed0b0c6234cbc1617ecb5344f52d624d82d64c1788b6658bb3c88ae67f80"
GUIDE = """Mercedes-AMG W14 · 44 号   /   Vale Dourado
2026-12-26 · Codex

完整解压到同一目录后，用支持 WebGL 2 的新版 Chrome 或 Edge 打开 Play/W14.html。
默认进入摄影棚。P 返回赛道，W 加速，A / D 转向，S 制动。C 切换镜头。
在直道上达到 120 km/h 并满足条件后，按住 Shift 打开后翼。X 提高电动助力。
停车时 B 练习换胎，J 打开正赛设置。选择两辆 W14 可以同场驾驶。
打开 W14/index.html 观看 5 组基准对照、30 组可拖动棚拍对照和 32 张游戏实拍。
W14/previews/W14.mp4 是 42 秒无声 WebGL 演示，可单独播放。
查看 W14/README.md 了解模型和重建方式。Blender 工程已嵌入贴图。GLB 为中立姿态。
本包提供主游戏及当前车库可驾驶车辆。独立展厅与其他车型的图集、工程不在包内。
完整项目内的展厅入口在本包中改为 W14 图集。可验证文件清单见 SHA256SUMS。

原模型 VTX · CC BY-NC-SA 4.0，仅限非商业使用。改编时须保留署名与相同许可。
详见 W14/CREDITS.md、Garage/CREDITS.md、各车署名与 LICENSE。
"""


def digest(file):
    h = sha256()
    with file.open("rb") as src:
        for buf in iter(lambda: src.read(2**20), b""):
            h.update(buf)
    return h.hexdigest()


def members():
    files = {
        "LICENSE", "Play/W14.html", "Play/Race.html", "Garage/source/cars.js",
        "Garage/CREDITS.md", "Garage/THREE-LICENSE.txt", "Garage/models/mercedes_w14.glb",
        "Garage/data/mercedes_w14.js", "Circuit/source/check_grandprix.cjs", "Circuit/source/check_pit.cjs",
        "Hall/src/collection.json", "Hall/src/geo.mjs", "Hall/src/package.json",
        "Hall/src/package-lock.json", "Hall/THREE-LICENSE.txt", "Hall/MESHOPTIMIZER-LICENSE.txt",
        "W14/W14.blend", "W14/W14.glb", "W14/index.html", "W14/HANDOFF.md", "W14/README.md",
        "W14/CREDITS.md", "R26/source/assets/CREDITS.md", "W14/previews/W14.mp4",
    }
    for name in ("W17", "MAC26", "RB22", "RB20", "W11", "MP421", "X01", "Circuit", "E20", "SF26"):
        credit = name + "/CREDITS.md"
        if (TOP / credit).is_file():
            files.add(credit)
    for name in ("dynamics", "acoustics", "camera", "pitmap", "pitcrew", "rendering", "grandprix", "raceui"):
        files.add("Circuit/source/" + name + ".js")
    table = (TOP / "Garage/source/cars.js").read_text(encoding="utf-8").split("const additions=[")[1].split("];")[0]
    cars = dict(re.findall(r"\['([\w-]+)','([\w-]+)'", table))
    assert cars.get("w14") == "mercedes_w14_detail" and len(cars) >= 8
    for car, name in cars.items():
        files.add("Garage/data/" + name + ".js")
        files.add("Garage/previews/" + car + ".jpg")
    for name in ("textures", "source", "game", "reference", "reference/game", "previews", "previews/album", "previews/game", "previews/original"):
        for file in (BASE / name).iterdir():
            if file.is_file() and not file.name.startswith(".") and file.suffix in {
                ".js", ".cjs", ".mjs", ".json", ".py", ".ps1", ".md", ".txt", ".png", ".jpg", ".webp"
            }:
                files.add(file.relative_to(TOP).as_posix())
    for stem in ("W14.validation", "blend", "browser", "calibration", "clearance", "fasteners", "gallery", "film",
                 "geometry", "hall", "hands", "maps", "packed", "payload", "physics", "publish", "road", "wheels", "reproduction"):
        files.add("W14/checks/" + stem + ".json")
    for stem in ("parts", "build", "blend", "baseline", "bake", "browser", "clearance", "geometry", "hands", "hall",
                 "physics", "payload", "validate", "finish", "pack", "entry", "road", "gallery", "launch", "preflight",
                 "orthographic", "hero4K", "tail", "hardware", "cockpit", "compareBefore2560", "compareAfter2560",
                 "compareAfter1440", "stock", "baseline-replay", "import", "repro", "repro-geo", "repro-pack",
                 "repro-bake", "repro-clearance", "repro-payload", "repro-compare", "film"):
        files.add("W14/checks/" + stem + ".log")
    files.update({"W14/checks/parts.csv", "W14/checks/REPORT.md"})
    return sorted(files)


def portable():
    # 只替换本包没有附带的展厅和外部车型图集入口，不改游戏代码、车型或原项目页面。
    home = (TOP / "index.html").read_bytes()
    assert home.count(b"function makeW14(remote=false)") == 1
    if b'href="Hall/index.html"' in home:
        tag = 'href="W14/index.html" target="_blank" rel="noopener" title="W14 · 44">W14 图集　↗</a>'.encode()
        home, count = re.subn(rb'href="Hall/index\.html"[^>]*>[^<]*</a>', tag, home)
        assert count == 1
    garage = (TOP / "Garage/index.html").read_text(encoding="utf-8")
    garage = re.sub(r'<a class="hallDoor".*?</a>\s*', '', garage, flags=re.S)
    garage = re.sub(r'<a href="\.\./(?!W14/)[A-Za-z0-9_-]+/index\.html">图集</a>', '', garage)
    assert '../W14/index.html' in garage
    return {"index.html": home, "Garage/index.html": garage.encode(), "打开说明.txt": GUIDE.encode("utf-8-sig")}


def manifest(items):
    return "".join(f"{value}  {key}\n" for key, value in sorted(items.items()))


def build():
    files = members()
    missing = [f for f in files if not (TOP / f).is_file()]
    assert not missing, missing
    stamps = {k: (TOP / k).stat().st_mtime_ns for k in files + ["index.html", "Garage/index.html"]}
    extras = portable()
    hashes = {key: digest(TOP / key) for key in files}
    assert hashes["Garage/models/mercedes_w14.glb"] == ORIGINAL
    assert len(list((BASE / "previews").glob("*.png"))) == 30
    assert {f.stem for f in (BASE / "previews").glob("*.png")} == {f.stem for f in (BASE / "previews/original").glob("*.jpg")}
    assert len(list((BASE / "previews/game").glob("*.jpg"))) == 32
    assert len(list((BASE / "previews/album").glob("*.webp"))) == 62
    assert hashes["Garage/previews/w14.jpg"] == hashes["W14/previews/Garage.jpg"]
    assert hashes["Garage/data/mercedes_w14_detail.js"] == json.loads((BASE / "checks/payload.json").read_text())["sha256"]
    local = {**hashes, "index.html": digest(TOP / "index.html"), "Garage/index.html": digest(TOP / "Garage/index.html")}
    hashes.update({key: sha256(data).hexdigest() for key, data in extras.items()})
    temp = ARCHIVE.with_suffix(".zip.part")
    with ZipFile(temp, "w", compression=ZIP_DEFLATED, compresslevel=2, allowZip64=True) as out:
        for name in files:
            method = ZIP_STORED if name.endswith((".blend", ".png", ".jpg", ".webp", ".mp4")) else ZIP_DEFLATED
            out.write(TOP / name, name, compress_type=method, compresslevel=2)
        for name, data in extras.items():
            out.writestr(name, data)
        out.writestr("SHA256SUMS", manifest(hashes))
    assert all((TOP / f).stat().st_mtime_ns == stamp for f, stamp in stamps.items()), "装包时源文件已被更新"
    with ZipFile(temp) as z:
        assert z.testzip() is None and len(z.namelist()) == len(hashes) + 1
    temp.replace(ARCHIVE)
    (BASE / "SHA256SUMS").write_text(manifest(local), encoding="utf-8", newline="\n")
    sha = digest(ARCHIVE)
    ARCHIVE.with_suffix(".zip.sha256").write_text(sha+"  W14.zip\n", encoding="utf-8", newline="\n")
    print("ZIP OK", len(hashes) + 1, ARCHIVE.stat().st_size, sha, flush=True)


def extract():
    work = BASE / "work"
    work.mkdir(exist_ok=True)
    dest = Path(mkdtemp(prefix="unpack-", dir=work))
    with ZipFile(ARCHIVE) as z:
        files = z.namelist()
        assert len(files) == len(set(files))
        assert all("\\" not in f and not PurePosixPath(f).is_absolute() and ".." not in PurePosixPath(f).parts for f in files)
        z.extractall(dest)
    records = (dest / "SHA256SUMS").read_text(encoding="utf8").splitlines()
    hashes = {f: sha for sha, f in (row.split("  ", 1) for row in records)}
    assert set(files) == set(hashes) | {"SHA256SUMS"}
    for name, sha in hashes.items():
        assert digest(dest / name) == sha, name
    for name in ("Play/W14.html", "W14/W14.blend", "W14/W14.glb", "W14/index.html", "Garage/data/mercedes_w14_detail.js"):
        assert hashes[name] == digest(TOP / name), name
    actual = digest(ARCHIVE)
    assert ARCHIVE.with_suffix(".zip.sha256").read_text().split()[0] == actual
    report = dict(time=datetime.now().astimezone().isoformat(), author="Codex", archive=ARCHIVE.name,
                  bytes=ARCHIVE.stat().st_size, sha256=actual, files=len(files), verified=len(hashes), crc_errors=0,
                  unpacked_bytes=sum((dest / k).stat().st_size for k in files), unpacked=dest.relative_to(BASE).as_posix())
    (work / "archive.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print("EXTRACT OK", json.dumps(report), flush=True)


if __name__ == "__main__":
    if "--verify" not in sys.argv:
        build()
    if "--verify" in sys.argv or "--extract" in sys.argv:
        extract()
