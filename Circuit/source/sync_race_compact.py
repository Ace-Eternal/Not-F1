"""Keep the compact edition's binary assets and lazy loader intact."""
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

here = Path(__file__).resolve().parent
root = here.parents[1]
page = root / "Play/ValeDourado-Offline.html"
stamp = page.stat().st_mtime_ns
prefix, tag, js = page.read_bytes().rpartition(b"<script>")
assert tag and b"async function loadCarData(index)" in js
js = js.decode("ascii")

def replace(old, new):
    global js
    if js.count(old) != 1:
        raise ValueError(f"Missing or ambiguous hook {old!r}")
    js = js.replace(old, new)

if "// VD:grandprix\n" not in js:
    replace("// /VD:dynamics", "// /VD:dynamics\n// VD:grandprix\n// /VD:grandprix")
    replace("// VD:rendering\n", "// VD:racecars\n// /VD:racecars\n// VD:raceui\n// /VD:raceui\n// VD:rendering\n")
    replace("  const start=sample(0), flagSide=", "  hud.racePoint=(x,z)=>[mapX(x),mapY(z)];\n  const start=sample(0), flagSide=")
    replace("function resetVehicle(){", "function resetVehicle(){\n if(grandPrix){grandPrix.reset();snap=dirty=true;clearInput();return}")
    replace("async function changeCar(){", "async function changeCar(){\n if(grandPrix)return;")
    replace("function watch(){\n if(options.inspect)return;", "function watch(){\n if(grandPrix||options.inspect)return;")
    replace("  dynamics.pitRequest();\n  if(!state.started)", "  if(grandPrix&&grandPrix.phase!=='race')return;\n  dynamics.pitRequest();\n  if(!state.started)")
    replace("tick(0);", 'if(location.hash==="#race")raceUI.open();\ntick(0);')

sources = {"VD:" + key: here / (key + ".js")
           for key in ("dynamics", "grandprix", "camera", "pitlane", "racecars", "raceui", "rendering")}
sources["W11:renderer"] = root / "W11/source/w11.js"
for name, file in sources.items():
    start, end = "// " + name + "\n", "// /" + name
    assert js.count(start) == js.count(end) == 1
    i = js.index(start) + len(start)
    j = js.index(end, i)
    js = js[:i] + file.read_text().strip() + "\n" + js[j:]
payload = prefix + tag + js.encode("ascii", "backslashreplace")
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
