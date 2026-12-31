"""Preserve local assets, loaders and model launchers when refreshing game code.

The default target is the compact edition. --renderers updates graphics and
race UI in the five four-car editions, leaving their physics and cameras intact.
The full-fleet RB14 editions have a separate builder in RB14/game/standalone.py.
"""
import os
from pathlib import Path
from game_script import game_script
import sys
from tempfile import NamedTemporaryFile

here = Path(__file__).resolve().parent
root = here.parents[1]
renderers = "--renderers" in sys.argv


def sync(page):
    stamp = page.stat().st_mtime_ns
    prefix, tag, js = page.read_bytes().rpartition(b"<script>")
    compact = page.name == "ValeDourado-Offline.html"
    if not tag or compact and b"async function loadCarData(index)" not in js:
        raise ValueError(f"Missing game script in {page}")
    encoding = "ascii" if compact else "utf-8"
    js = js.decode(encoding)

    def replace(old, new):
        nonlocal js
        if js.count(old) != 1:
            raise ValueError(f"Missing or ambiguous hook {old!r}")
        js = js.replace(old, new)

    if "// VD:grandprix\n" not in js:
        if renderers:
            raise ValueError(f"Missing race modules in {page}")
        replace("// /VD:dynamics", "// /VD:dynamics\n// VD:grandprix\n// /VD:grandprix")
        replace("// VD:rendering\n", "// VD:racecars\n// /VD:racecars\n// VD:raceui\n// /VD:raceui\n// VD:rendering\n")
        replace("  const start=sample(0), flagSide=", "  hud.racePoint=(x,z)=>[mapX(x),mapY(z)];\n  const start=sample(0), flagSide=")
        replace("function resetVehicle(){", "function resetVehicle(){\n if(grandPrix){grandPrix.reset();snap=dirty=true;clearInput();return}")
        replace("async function changeCar(){", "async function changeCar(){\n if(grandPrix)return;")
        replace("function watch(){\n if(options.inspect)return;", "function watch(){\n if(grandPrix||options.inspect)return;")
        replace("  dynamics.pitRequest();\n  if(!state.started)", "  if(grandPrix&&grandPrix.phase!=='race')return;\n  dynamics.pitRequest();\n  if(!state.started)")
        replace("tick(0);", 'if(location.hash==="#race")raceUI.open();\ntick(0);')

    # Some four-car exports combined the end of the forest module with
    # the mirror helper. Restore just the two missing marker lines.
    if "// /VD:trees\n" not in js and "// VD:cockpits\n" not in js:
        replace("const glassClip=", "// /VD:trees\n// VD:cockpits\nconst glassClip=")
    modules = ("trees", "sunlight", "visor", "road", "proximity", "optics",
               "pitlane", "racecars", "raceui", "rendering",
               "worldkit", "foreshore", "scenery", "districts", "lakeside")
    if not renderers:
        modules += ("dynamics", "grandprix", "camera")
    sources = {"VD:" + key: game_script(here / (key + ".js")) for key in modules}
    sources["W11:renderer"] = game_script(root / "W11/source/w11.js")
    sources["VD:x01"] = game_script(root / "X01/source/x01.js")
    # Use the same order as pack.py. The chrome probe and the main loop
    # must agree on which frame services the additional reflection camera.
    sources["MP421:reflection"] = "\n".join(
        game_script(root / "MP421/source" / name) for name in ("wing_mirror.js", "chrome.js", "studio.js"))
    for name, body in sources.items():
        start, end = "// " + name + "\n", "// /" + name + "\n"
        if js.count(start) != 1 or js.count(end) != 1:
            raise ValueError(f"Missing or ambiguous module {name} in {page}")
        i = js.index(start) + len(start)
        j = js.index(end, i)
        js = js[:i] + body + "\n" + js[j:]
    payload = prefix + tag + js.encode(encoding, "backslashreplace")
    if "--check" in sys.argv:
        assert payload == page.read_bytes()
    else:
        with NamedTemporaryFile(dir=page.parent, delete=False) as out:
            out.write(payload)
        tmp = Path(out.name)
        try:
            tmp.chmod(page.stat().st_mode & 0o777)
            assert page.stat().st_mtime_ns == stamp
            os.replace(tmp, page)
        finally:
            tmp.unlink(missing_ok=True)
    print("Verified", page.name, len(payload))


pages = ["ValeDourado-Offline"]
if renderers:
    pages += [name for name in ("W11", "RB20", "MP421", "X01")
              if (root / "Play" / (name + ".html")).is_file()]
for name in pages:
    sync(root / "Play" / (name + ".html"))
