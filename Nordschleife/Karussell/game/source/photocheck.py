"""Exercise the public photo controls and check the exported frame on disk."""

from pathlib import Path
import os, json
from PIL import Image, ImageStat
from fleet import page, browser, pageurl, sync_playwright
from share import GAME, write

url = os.getenv("TEST_PHOTOGRAPHY", pageurl)
dst = Path(os.getenv("SHOT_DEST", GAME / "checks"))
dst.mkdir(exist_ok=True, parents=True)


def capture(b, model="sf26", w=1536, h=864):
    p, err = page(b, w, h)
    p.on(
        "console",
        lambda e: print(e.type, e.text[:420], flush=True) if e.type in ("error", "warning") else None,
    )
    p.on("pageerror", lambda e: print(e, flush=True))
    p.goto(url + "#" + model + "-photo", wait_until="domcontentloaded")
    p.wait_for_selector("#finder:visible", timeout=60000)
    p.wait_for_function("!document.getElementById('vd-loading')", timeout=60000)
    # In-game pause must leave simulation time unchanged during a long exposure.
    timer = p.locator("#elapsed")
    before = timer.text_content()
    assert before != "0:00.000", before
    frames = []
    for i in range(4):
        p.evaluate("""()=>new Promise(resolve=>{
          let n=35;function go(){if(--n>0)requestAnimationFrame(go);else resolve(true)}go()
        })""")
        label = p.locator("#photoPose").text_content()
        frames.append(label)
        p.screenshot(path=dst / f"PhotoMode-{i + 1}.jpg", quality=94)
        if not i:
            with p.expect_download(timeout=90000) as download:
                p.get_by_role("button", name="保存 4K").click()
            image = dst / "Game-4K.png"
            download.value.save_as(image)
            with Image.open(image) as im:
                assert im.size == (3840, 2160)
                stat = ImageStat.Stat(im.convert("RGB").resize((128, 72)))
                assert min(stat.stddev) > 8, stat.stddev
            print("Downloaded", image, download.value.suggested_filename, flush=True)
        p.keyboard.press("c")
    assert len(set(frames)) == 4, frames
    old = p.locator("#photoLens").text_content()
    p.mouse.move(300, 300)
    p.mouse.wheel(0, -95)
    p.wait_for_function('(old)=>document.getElementById("photoLens").textContent!==old', arg=old)
    p.mouse.down()
    p.mouse.move(240, 320, steps=4)
    p.mouse.up()
    p.keyboard.press("b")
    assert p.locator("#photoStop").text_content() == "ƒ/11"
    assert timer.text_content() == before
    p.keyboard.press("Escape")
    assert not p.locator("#finder").is_visible()
    p.wait_for_function('(old)=>document.getElementById("elapsed").textContent!==old', arg=before)
    p.keyboard.press("j")
    p.wait_for_selector("#finder:visible")
    p.keyboard.press("j")
    p.keyboard.press("Escape")
    p.wait_for_selector("#sheet:visible")
    p.locator('button[data-do="photo"]').click()
    p.wait_for_selector("#finder:visible")
    p.locator('[data-photo="close"]').click()
    assert p.locator("#sheet").is_visible()
    p.close()
    assert not err, err
    result = dict(car=model, angle=frames, paused_at=before, render_size=[3840, 2160], errors=err)
    write(dst / "photomode.json", json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(result, flush=True)


def interface_check(b, touch=False):
    from fleet import ready
    from share import WORK

    dimensions = [390, 844] if touch else [1440, 900]
    p = b.new_page(
        viewport=dict(zip(("width", "height"), dimensions)),
        is_mobile=touch,
        has_touch=touch,
        offline=True,
    )
    err = []
    p.on("pageerror", lambda e: err.append(str(e)[:512]))
    p.on("console", lambda m: err.append(m.text[:512]) if m.type == "error" else None)
    p.goto(pageurl + "#w17-cockpit", wait_until="domcontentloaded")
    ready(p)

    def hit(selector):
        control = p.locator(selector)
        if touch:
            control.tap()
        else:
            control.click()

    hit("#pause")
    assert p.locator("[data-do=graphics] b").inner_text() == "摄影"
    assert p.locator("[data-do=line] b").inner_text() == "关"
    hit("button[data-do=line]")
    assert p.locator("[data-do=line] b").inner_text() == "开"
    for quality in ["流畅", "均衡", "摄影", "流畅"]:
        hit("button[data-do=graphics]")
        assert p.locator("[data-do=graphics] b").inner_text() == quality
    hit("button[data-do=photo]")
    p.wait_for_selector("#finder:visible")
    if touch:
        p.screenshot(path=WORK / "touch-photo-portrait.png")
        p.set_viewport_size({"width": 844, "height": 390})
        p.wait_for_function('document.querySelector("#race").width===960')
        p.screenshot(path=WORK / "touch-photo-landscape.png")
    hit("[data-photo=pose]")
    hit("[data-photo=aperture]")
    hit("[data-photo=wider]")
    assert p.locator("#photoStop").inner_text() == "ƒ/11"
    assert "路肩" in p.locator("#photoPose").inner_text()
    hit("[data-photo=close]")
    assert p.locator("#sheet").is_visible()
    assert p.locator("[data-do=graphics] b").inner_text() == "流畅"
    hit("[data-do=resume]")
    assert p.locator("#camName").text_content() == "驾驶舱"
    p.reload(wait_until="domcontentloaded")
    ready(p)
    hit("#pause")
    assert p.locator("[data-do=line] b").inner_text() == "开"
    assert p.locator("[data-do=graphics] b").inner_text() == "流畅"
    p.close()
    assert not err, err
    return {
        "screen": dimensions,
        "touch_emulation": touch,
        "camera_restored": True,
        "settings_persist": True,
        "errors": err,
    }


if __name__ == "__main__":
    with sync_playwright() as pw:
        b = browser(pw)
        capture(b)
        checks = [interface_check(b, touch) for touch in [False, True]]
        write(dst / "camera-settings.json", json.dumps(checks, indent=2) + "\n")
        b.close()
