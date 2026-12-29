"""Link the offline sector into the existing game shell using the installed driving modules."""

import argparse
import hashlib
from share import ASSETS, GAME, ROOT, SRC, circ, shared, write
from physics import adapt_dynamics


def dynamics():
    s = adapt_dynamics(circ("dynamics"))
    for k, v in [
        ("const braking=foot||pit?.brake>0;", "const braking=foot||pit?.brake>0||keys.krBrake>0;"),
        ("Math.min(cap,pit?.power??1)", "Math.min(cap,pit?.power??1,keys.krPower??1)"),
        ("(foot?1:(pit?.brake??0))", "(foot?1:Math.max(pit?.brake??0,keys.krBrake??0))"),
    ]:
        if s.count(k) != 1:
            raise ValueError(k)
        s = s.replace(k, v)
    return s


def bundle():
    parts = [
        """(async()=>{'use strict';
if(typeof VD_ENGINE==='undefined')throw Error('找不到渲染器 engine.js');
if(typeof DecompressionStream==='undefined')throw Error('浏览器缺少解压功能，请使用支持 DecompressionStream 的浏览器');
const {THREE,RoundedBoxGeometry,mergeGeometries}=VD_ENGINE;""",
        shared(),
        dynamics(),
    ]
    parts += [
        (SRC / (n + ".js")).read_text()
        for n in ("loader", "lighting", "reflections", "rubber", "contact", "paving", "site", "forest", "rails", "guide", "photomode", "controls", "run")
    ]
    parts.append("""await bootSection();
})().catch(e=>{
 console.error(e);
 const info=document.getElementById('loadInfo');
 if(info){info.textContent='加载失败，'+(e.message||String(e));document.getElementById('loadFail').hidden=false}
});""")
    return "\n".join(parts)


def launcher_bytes():
    # The lightweight aerial cover comes from the gallery. Keep the HTML
    # usable offline, even when the large reference PNGs are not installed.
    shell = (SRC / "shell.html").read_bytes()
    gallery = GAME.parent / "index.html"
    if gallery.is_file():
        with gallery.open("rb") as stream:
            prefix = stream.read(2 * 1024 * 1024)
        import re

        cover = re.search(rb'"cover":"(data:image/webp;base64,[a-zA-Z0-9+/=]+)"', prefix)
        if cover:
            shell = shell.replace(b"../Nordschleife/Karussell/previews/Karussell-1.png", cover[1])
    return shell


def build(check=False):
    launcher = ROOT / "Play/Karussell.html"
    products = {ASSETS / "race.js": bundle().encode(), launcher: launcher_bytes()}
    products[ROOT / "Play/Karussell-Photo.html"] = (SRC / "photolink.html").read_bytes()
    inputs = [ASSETS / (name + ".js") for name in ("driver", "kar-maps", "kar-terrain", "kar-trees")]
    for f in inputs:
        if not f.is_file():
            raise FileNotFoundError(f)
    digests = []
    for f in [*inputs, *products]:
        data = products[f] if f in products else f.read_bytes()
        digests.append(hashlib.sha256(data).hexdigest() + "  " + f.relative_to(ROOT).as_posix())
    products[GAME / "checks/playable.sha256"] = ("\n".join(digests) + "\n").encode()
    if check:
        mismatched = [str(p) for p, data in products.items() if not p.exists() or p.read_bytes() != data]
        if mismatched:
            raise RuntimeError("Rebuild required: " + ", ".join(mismatched))
        print("Karussell launcher, vehicle code and terrain verified")
    else:
        for p, data in products.items():
            p.parent.mkdir(exist_ok=True, parents=True)
            write(p, data)
        print("Karussell offline page linked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Compare the installed build with the local sources"
    )
    build(parser.parse_args().check)
