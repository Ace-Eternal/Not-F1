"""Offline multi-pointer test using Chromium's emulated touch screen, no keyboard."""
import json
from fleet import browser, ready, pageurl, sync_playwright, GAME, WORK

def exercise(b,width,height):
    p=b.new_page(viewport={'width':width,'height':height},is_mobile=True,has_touch=True,offline=True)
    issues=[]
    p.on('pageerror',lambda e:issues.append(str(e)[:400]))
    p.on('console',lambda m:issues.append(m.text[:400]) if m.type=='error' else None)
    p.set_default_timeout(12000)
    cdp=p.context.new_cdp_session(p)
    def fingers(mode,*keys):
        points=[]
        for k in keys:
            box=p.locator('[data-key=Key'+k+']').bounding_box()
            points.append({'x':box['x']+box['width']*.5,'y':box['y']+box['height']*.5,'id':'WASD'.index(k)+1,'force':.8})
        cdp.send('Input.dispatchTouchEvent',dict(type='touch'+mode,touchPoints=points))
    def snap(n): p.screenshot(path=WORK/('touch-%s-%s.png'%(width,n)))
    p.goto(pageurl+'#sf26-chase');ready(p)
    p.wait_for_selector('#mobile button:visible')
    snap('grid')
    fingers('Start','W')
    p.wait_for_function("Number(document.querySelector('#speed').innerText)>19")
    fingers('Start','W','A')
    p.wait_for_function("document.querySelectorAll('#mobile button.pressed').length===2")
    p.wait_for_timeout(150)
    snap('steer')
    speed=int(p.locator('#speed').inner_text())
    fingers('End')
    p.wait_for_function("!document.querySelector('#mobile button.pressed')")
    fingers('Start','S')
    p.wait_for_function("Number(document.querySelector('#speed').innerText)<7")
    fingers('End')
    p.locator('#view').tap()
    p.wait_for_function("document.querySelector('#camName').innerText==='驾驶舱'")
    snap('cockpit')
    p.locator('#pause').tap()
    p.wait_for_selector('#sheet:visible')
    snap('sheet')
    assert p.evaluate("document.querySelector('.panel').scrollWidth<=document.querySelector('.panel').clientWidth")
    p.locator('button[data-do=reset]').tap()
    p.wait_for_function("document.querySelector('#remaining').innerText==='452 m' && document.querySelector('#sheet').hidden")
    p.locator('#pick').tap()
    p.wait_for_selector('#cars:visible')
    snap('cars')
    assert p.locator('#cars button').count()==12
    p.locator('button[data-do=return]').tap()
    p.wait_for_selector('#sheet',state='hidden')
    assert not issues,issues
    r=dict(engine='Chromium touch emulation',screen=[width,height],twoFingers=True,kmh=speed,brake=True,camera=True,pause=True,reset=True,carMenu=True,errors=issues)
    print(r,flush=True)
    p.close()
    return r

if __name__=='__main__':
    with sync_playwright() as pw:
        b=browser(pw)
        rows=[exercise(b,*size) for size in ((844,390),(390,844),(667,375))]
        b.close()
    (GAME/'checks/touch.json').write_text(json.dumps(rows,indent=2)+'\n')
