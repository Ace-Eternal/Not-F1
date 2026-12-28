"""Offline smoke tests for gallery controls and the WebGL spherical camera."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import json, os, sys

os.chdir(Path(__file__).resolve().parents[1])
pagepath = Path(sys.argv[1] if len(sys.argv) > 1 else "index.html").resolve().as_uri()
with sync_playwright() as pw:
    exe = os.getenv("CHROMIUM") or next(
        Path.home().glob("Library/Caches/ms-playwright/chromium_headless_shell-*/**/chrome-headless-shell"),
        None,
    )
    b = pw.chromium.launch(executable_path=str(exe) if exe else None, args=["--enable-unsafe-swiftshader"])
    checks = []
    for width, height in [(1440, 940), (390, 844)]:
        p = b.new_page(viewport={"width": width, "height": height}, offline=True)
        errs = []
        p.on("pageerror", lambda e: errs.append(str(e)))
        p.on("console", lambda m: errs.append(m.text[:240]) if m.type == "error" else None)
        p.goto(pagepath)
        p.wait_for_function('document.getElementById("photo").naturalWidth>0')
        p.screenshot(path=f"work/gallery-{width}.png", full_page=True)
        assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
        for i in range(8):
            p.locator("#views button").nth(i).click()
            assert p.locator("#stamp span").inner_text().startswith(str(i + 1).zfill(2))
            p.locator("#photo").evaluate("(o)=>o.decode()")
        p.locator("#next").click()
        assert p.locator("#title").inner_text() == "弯道俯瞰"
        p.locator('[data-mode="compare"]').click()
        p.locator("#air").evaluate("o=>o.decode()")
        r = p.locator("input")
        r.focus()
        r.press("End")
        assert r.input_value() == "100"
        r.press("Home")
        assert r.input_value() == "0"
        r.evaluate("e=>{e.value='48';e.dispatchEvent(new Event('input'))}")
        p.screenshot(path=f"work/compare-{width}.png", full_page=True)
        p.locator('[data-mode="panorama"]').click()
        p.wait_for_function('typeof draw==="function"', timeout=12000)
        pan = p.locator("#pano")
        assert pan.is_visible()
        p.screenshot(path=f"work/pano-{width}.png", full_page=True)
        one = pan.screenshot()
        a = pan.bounding_box()
        p.mouse.move(a["x"] + 100, a["y"] + 70)
        p.mouse.down()
        p.mouse.move(a["x"] + 190, a["y"] + 85, steps=3)
        p.mouse.up()
        assert p.evaluate("dir<0") and one != pan.screenshot()
        p.locator("#recenter").click()
        assert p.evaluate("dir===0")
        p.locator('[data-mode="gallery"]').click()
        assert not errs, errs
        checks.append(dict(width=width, height=height, views=8, comparison=True, pano=True, errors=errs))
        p.close()
    print(checks)
    if not "draft" in pagepath:
        Path("checks/gallery.json").write_text(json.dumps(checks, indent=2))
    b.close()
