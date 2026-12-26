"""2026-12-26 · Codex。按项目现有 Blender / Python / Node 工具链分阶段复现 W14。"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys

BASE = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
BLENDER = os.environ.get("BLENDER", "blender")
ENV = dict(os.environ, PYTHONUTF8="1", OPENBLAS_NUM_THREADS="1", W14_LOD="2",
           NODE_PATH=str(BASE / "game/node_modules"))
for key in "SAVE EXPORT OUT RIG SHOTS FOLDER DEST STEER ROLL DRS BRAKE THROTTLE UPSHIFT DOWNSHIFT SERVICE DEGREE_STEP W14_FILM_PROOF".split():
    ENV.pop(key, None)
SHOTS = {
    "orthographic": "Top:4096 Deck:3504 HeadOn:4096 Sculpt:3200 Trackside:4096",
    "hero4K": "Hero:4096 Flank:4096 Starboard:4096 Tail:4096 Ground:4096 Spine:3504",
    "tail": "Rear:3200 DRS:3200 Exhaust:3000",
    "hardware": "Rim:3200 Service:3200 Brake:3200 Axle:2880 Rotor:2880 Hardware:2880 Suspension:3000 Front:3200",
    "cockpit": "Driver:3840 Halo:3200 Crown:2880 Helmet44:3000 Hands:2880 Shift:2880 Inlet:3200 Carbon:2880",
}


def invoke(log, *cmd, **flags):
    path = BASE / "checks" / (log + ".log")
    print("W14 /", log, flush=True)
    with path.open("wb") as target:
        result = subprocess.run(cmd, cwd=BASE, env={**ENV, **flags}, stdout=target, stderr=subprocess.STDOUT)
    print("\n".join(path.read_text(encoding="utf-8", errors="replace").splitlines()[-6:]), flush=True)
    result.check_returncode()


def blender(log, script, lenses="", **flags):
    load = ["W14.blend"] if script in ("check_blend", "check_hands", "check_clearance", "render", "studio_reference") else []
    extra = ["--", *lenses.split()] if lenses else []
    invoke(log, BLENDER, "-b", *load, "-t", "6", "--disable-autoexec", "--python-exit-code", "1",
           "-P", "source/" + script + ".py", *extra, **flags)


def inputs():
    invoke("cache", PYTHON, "source/parts.py", "--cache-only")
    invoke("calibrate", PYTHON, "source/calibrate.py")


def check_model():
    invoke("validate", "node", "source/validate.cjs")
    invoke("geometry", PYTHON, "source/check_geometry.py")
    for test in ("blend", "import", "hands", "clearance"):
        blender(test, "check_" + test)


def model():
    invoke("instruments", PYTHON, "source/instruments.py")
    blender("export", "build", RIG="0", EXPORT="1")
    invoke("finish", PYTHON, "source/glb_finish.py", "W14.glb")
    blender("build", "build", SAVE="1")
    check_model()


def thumbnails():
    invoke("album", "pwsh", "-NoProfile", "-File", "source/album.ps1")


def render():
    for batch, lenses in SHOTS.items():
        blender(batch, "render", lenses, SPP="96")
    thumbnails()


def compare():
    for name, width, samples in [("Before", 2560, 36), ("After", 2560, 36), ("After", 1440, 18)]:
        blender("compare"+name+str(width), "reference" if name == "Before" else "build",
                RIG="0", WIDTH=str(width), SPP=str(samples), OUT=name,
                FOLDER="reference" if width == 1440 else "previews")
    blender("stock", "studio_reference", " ".join(SHOTS.values()), SPP="96")


def check_game(preview=False):
    entry = "../.w14-preview.html" if preview else "../index.html"
    invoke("physics", "node", "game/physics.cjs", entry, *([] if preview else ["--sweep"]))
    invoke("browser", "node", "game/check.cjs", entry)
    invoke("road", "node", "game/road.cjs", entry)
    invoke("entry", "node", "game/entry.cjs", entry if preview else "../Play/W14.html",
           "studio", "inspect", "cockpit", "service", "dashboard", "original", "wing",
           "tyre", "driver", "tail", "helmet", "pit", *([] if preview else ["grid"]))
    invoke("hall", "node", "game/check_hall.mjs", *(["--preview"] if preview else []))
    thumbnails()
    if not preview:
        invoke("launch", "node", "game/launch.cjs")
        invoke("gallery", "node", "game/gallery.cjs")


def game():
    invoke("bake", PYTHON, "game/prepare.py", "work")
    invoke("pack", "node", "game/pack.cjs", "work")
    invoke("install", PYTHON, "game/install.py")
    invoke("payload", PYTHON, "game/check_pack.py")
    check_game(preview=True)


def package():
    invoke("package", PYTHON, "source/package.py", "--extract")
    root = Path(json.loads((BASE / "work/archive.json").read_text(encoding="utf-8"))["unpacked"])
    launcher = root / "Play/W14.html"
    # 解压副本再次由 Blender 实际读取，副本的 SHA256SUMS 对应原封包内容。
    invoke("packed-blend", BLENDER, "-b", root / "W14/W14.blend", "-t", "6", "--disable-autoexec",
           "--python-exit-code", "1", "-P", root / "W14/source/check_blend.py", "--", "--read-only")
    invoke("packed-import", BLENDER, "-b", "-t", "6", "--disable-autoexec", "--python-exit-code", "1",
           "-P", root / "W14/source/check_import.py", "--", root / "W14/W14.glb")
    invoke("packed-launch", "node", "game/launch.cjs", root)
    invoke("packed-entry", "node", "game/entry.cjs", launcher, "studio", "cockpit", "service", "original")
    invoke("packed-road", "node", "game/road.cjs", launcher)
    invoke("packed-performance", "node", "game/road.cjs", launcher, "--performance")
    invoke("packed-browser", "node", "game/check.cjs", root / "index.html", "road", "pit", "gp")
    invoke("packed-gallery", "node", "game/gallery.cjs", root / "W14/index.html")
    print("W14 package / PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices="inputs model game render compare film check publish package all".split())
    args = parser.parse_args()
    for folder in ("checks", "work", "previews", "reference"):
        (BASE / folder).mkdir(exist_ok=True)
    step = args.stage
    if step in ("all", "inputs", "model", "check", "compare"):
        inputs()
    if step in ("all", "model"):
        model()
    if step in ("all", "render"):
        render()
    if step in ("all", "compare"):
        compare()
    if step in ("all", "game"):
        game()
    if step in ("all", "film"):
        invoke("film", "node", "game/check.cjs", "../.w14-preview.html" if step == "all" else "../index.html", "film")
    if step == "all":
        invoke("gallery", "node", "game/gallery.cjs")
    if step == "publish":
        invoke("publish", PYTHON, "game/install.py", "--publish")
        check_game()
    if step == "check":
        check_model()
        check_game()
    if step == "package":
        package()


if __name__ == "__main__":
    main()
