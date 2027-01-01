"""Offline, real keyboard and mouse travel between Vale, Garage and the two routes."""
from offline import browser,page,ready,url,repo,work,sync_playwright
import json,sys
from pathlib import Path

def run(b,home=None):
    home=repo if home is None else Path(home)
    root=home/'index.html'
    p,errors=page(b,1280,720)
    p.on('framenavigated',lambda f: print('Page',f.url.split('/')[-1][:100],flush=True) if f==p.main_frame else None)
    keep=work/'test/navigation'
    keep.mkdir(parents=True,exist_ok=True)
    def grid(key):
        p.goto(root.as_uri()+'#'+key,wait_until='domcontentloaded',timeout=100000)
        p.wait_for_selector('#vd97 .broadcast .ringEntry:visible',timeout=90000)
        p.wait_for_function("!document.getElementById('vd-loading')",timeout=90000)
    def enter(key):
        p.wait_for_url('**/Play/Nordschleife.html#'+key,timeout=70000)
        ready(p)
        print('entered',key,p.locator('#carName').text_content(),p.locator('#camName').text_content(),flush=True)
    grid('sf26-cockpit')
    view=[]
    for w,h in [(1280,720),(990,620),(844,390),(390,844),(1440,900)]:
        p.set_viewport_size(dict(width=w,height=h))
        p.wait_for_timeout(200)
        p.screenshot(path=keep/f'grid-{w}.jpg',quality=94)
        for selector in ['.broadcast .ringEntry','.broadcast .krEntry']:
            r=p.locator('#vd97 '+selector).bounding_box()
            print(w,selector, list(map(round,r.values())) if r else None,flush=True)
            assert r and r['x']>-1 and r['x']+r['width']<=w+1 and r['y']>=0,r
        view.append(w)
    p.keyboard.press('j')
    p.wait_for_selector('#gpPanel:visible')
    p.keyboard.press('i')
    assert p.locator('#gpPanel').is_visible()
    p.keyboard.press('Escape')
    p.wait_for_selector('#gpPanel',state='hidden')
    p.locator('#vd97 .broadcast .ringEntry').click()
    enter('sf26-cockpit')
    assert 'SF-26' in p.locator('#carName').text_content() and p.locator('#camName').text_content()=='驾驶舱'
    p.keyboard.press('Escape')
    p.locator('#panelBody .mini a',has_text='Vale Dourado').click()
    p.wait_for_selector('#vd97 .broadcast .ringEntry:visible',timeout=90000)
    p.wait_for_function("!document.getElementById('vd-loading')",timeout=90000)
    p.keyboard.down('w')
    p.wait_for_selector('#vd97 .broadcast .ringEntry',state='hidden')
    p.keyboard.up('w')
    p.keyboard.press('i')
    assert '/Play/Nordschleife.html' not in p.url
    p.keyboard.press('Escape')
    p.wait_for_selector('#vd97 .sheet .ringEntry:visible')
    p.screenshot(path=keep/'paused.jpg',quality=94)
    p.keyboard.press('i')
    p.wait_for_url('**/Play/Nordschleife.html#sf26-*',timeout=80000)
    ready(p)
    p.keyboard.press('v')
    p.locator('#panelBody a',has_text='打开车库').click()
    p.wait_for_selector('nav #ring:visible')
    assert p.locator('nav #ring').get_attribute('aria-current')=='true'
    p.screenshot(path=keep/'garage.jpg',quality=94)
    count=p.locator('a.drive').count()
    for where,target in [('kar','Karussell.html'),('vale','index.html'),('ring','Nordschleife.html')]:
        p.locator('#'+where).click()
        p.wait_for_function("t=>Array.from(document.querySelectorAll('a.drive')).every(x=>x.href.endsWith('/'+t+'#'+x.dataset.car))",arg=target)
    p.locator('a.drive[data-car=w17]').click()
    enter('w17')
    assert 'W17' in p.locator('#carName').text_content()
    p.keyboard.press('Escape')
    p.locator('#panelBody .mini a',has_text='练习大回旋弯').click()
    p.wait_for_url('**/Play/Karussell.html*',timeout=90000)
    ready(p)
    assert not errors,errors[:2]
    p.close()
    return dict(gridScreenWidths=view,garageCars=count,returnLink=True,selectedCamera=True,protectedRace=True,protectedDrive=True,practice=True,errors=errors)

if __name__=='__main__':
    with sync_playwright() as w:
        b=browser(w)
        data=run(b)
        b.close()
        (work/'test/navigation/result.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
