"""Take the six gallery stills from the installed game with clocked key events."""

import json
import subprocess
from fleet import browser, page, ready, pageurl, sync_playwright, GAME, WORK

samples = {
    240: "Start",
    1230: "Cockpit",
    1590: "Karussell",
    1890: "Aerial",
    2130: "Exit",
    2820: "Straight",
}
cameras = {480: "c", 1260: "ccc", 1740: "ccc", 2040: "cc", 2580: "ccc"}
setup = """
for(const [k,v] of Object.entries({camera:0,quality:2,audio:0,braking:0,guide:0,turn:1}))
  localStorage.setItem('not-f1.karussell.'+k,v);
const raf=requestAnimationFrame;
let callback;
window.requestAnimationFrame=cb=>cb.name==='tick'?(callback=cb,1):raf(cb);
window.advance=i=>{
   const t=1e7+1000*i/120;
   performance.now=()=>t;
   callback(t);
};
"""


def capture(b):
    p, issues = page(b, 1920, 1080)
    p.add_init_script(setup)
    p.goto(pageurl + "#sf26-chase", wait_until="domcontentloaded")
    ready(p)
    actions = json.loads((WORK / "sf26-input.json").read_text())
    held = set()
    for tick in range(0, max(samples) + 1, 15):
        for key in cameras.get(tick, ""):
            p.keyboard.press(key)
        p.evaluate("i=>advance(i)", tick)
        keys = {k[-1].lower() for k in actions[tick // 15]}
        for key in held - keys:
            p.keyboard.up(key)
        for key in keys - held:
            p.keyboard.down(key)
        held = keys
        if tick in samples:
            p.screenshot(path=GAME / "checks" / (samples[tick] + ".jpg"), quality=98)
            print(
                samples[tick],
                p.locator("#elapsed").text_content(),
                p.locator("#camName").text_content(),
                flush=True,
            )
    assert not issues, issues
    p.close()


if __name__ == "__main__":
    subprocess.run(["node", str(GAME / "source/keyboard.cjs")], check=True, stdout=subprocess.DEVNULL)
    with sync_playwright() as pw:
        b = browser(pw)
        capture(b)
        b.close()
