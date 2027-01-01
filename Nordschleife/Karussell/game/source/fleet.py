"""Black-box regression. Drive using real browser key events on the file:// launcher."""
import json, os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
from share import ROOT, GAME, WORK

fleet=['sf26','w17','w14','mac26','rb22','e20','w11','mp421','rb20','r26','r26-27','x01']
pageurl=(ROOT/'Play/Karussell.html').as_uri()
def browser(w):
    exe=os.getenv('CHROMIUM') or next(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/**/chrome-headless-shell'),None)
    args=['--enable-gpu','--enable-webgl','--ignore-gpu-blocklist']
    if sys.platform=='darwin':args+=['--use-angle=metal']
    return w.chromium.launch(executable_path=str(exe) if exe else None,args=args)
def page(b,width=1280,height=720):
    p=b.new_page(viewport={'width':width,'height':height},offline=True)
    issues=[]
    p.on('pageerror',lambda e:issues.append(str(e)[:650]))
    p.on('request',lambda req: None if req.url.startswith(('file:','data:','blob:','about:')) else issues.append(req.url[:120]))
    p.on('console',lambda m:issues.append(m.text[:420]) if m.type=='error' else None)
    p.set_default_timeout(20000)
    return p,issues
def ready(p):
    p.wait_for_function("!document.querySelector('#vd-loading')||!document.querySelector('#loadFail')?.hidden",timeout=60000)
    if p.locator('#loadFail').is_visible():raise RuntimeError(p.locator('#loadInfo').inner_text())
def drive(b,model):
    t=time.monotonic();p,err=page(b,1120,630)
    r={'car':model,'errors':err}
    try:
        p.goto(pageurl+'#'+model,wait_until='domcontentloaded');ready(p)
        r['secondsToGrid']=round(time.monotonic()-t,2);r['name']=p.locator('#carName').inner_text()
        p.keyboard.down('w')
        p.wait_for_function("Number(document.querySelector('#speed').innerText)>13")
        p.keyboard.down('a');p.wait_for_timeout(120);p.keyboard.up('a')
        p.keyboard.up('w');p.keyboard.press('c');p.wait_for_function("document.querySelector('#camName').innerText==='驾驶舱'")
        p.keyboard.down('q');p.wait_for_timeout(120);p.keyboard.up('q');p.wait_for_timeout(230)
        p.screenshot(path=WORK/f'check-{model}.jpg',quality=87)
        r['speed']=int(p.locator('#speed').inner_text())
        for i in range(3):p.keyboard.press('c');p.wait_for_timeout(120)
        p.keyboard.press('Escape');p.wait_for_selector('#sheet:visible')
        r['paused']=p.locator('#elapsed').inner_text()
        p.wait_for_timeout(150)
        later=p.locator('#elapsed').inner_text()
        assert r['paused']==later,('paused timer',r['paused'],later)
        p.keyboard.press('r')
        p.wait_for_function("document.querySelector('#speed').innerText==='0' && document.querySelector('#remaining').innerText==='452 m' && document.querySelector('#sheet').hidden")
        r['reset']=True
    except Exception as ex:err.append(type(ex).__name__+' '+str(ex)[:340])
    finally:p.close()
    print(json.dumps(r,ensure_ascii=False),flush=True);return r
if __name__=='__main__':
    with sync_playwright() as pw:
        b=browser(pw)
        runs=[drive(b,k) for k in (sys.argv[1:] or fleet)]
        b.close()
    if len(runs)==len(fleet):(GAME/'checks/fleet.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2))
    if any(r['errors'] for r in runs):raise SystemExit(1)
