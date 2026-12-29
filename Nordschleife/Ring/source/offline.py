"""Offline Chromium acceptance checks using the game's public controls."""
from pathlib import Path
import os,json,sys,time
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
repo=root.parents[1]
work=root/'work'
def browser(pw):
    exe=os.getenv('CHROMIUM') or next(Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/**/chrome-headless-shell'),None)
    args=['--enable-gpu','--enable-webgl','--ignore-gpu-blocklist']
    if sys.platform=='darwin':args+=['--use-angle=metal']
    return pw.chromium.launch(executable_path=str(exe) if exe else None,args=args)
def page(b,w=1440,h=900,touch=False):
    p=b.new_page(viewport=dict(width=w,height=h),offline=True,has_touch=touch,is_mobile=touch)
    issues=[]
    def warn(msg):
        if msg.type=='error':
            issues.append(msg.text[:1600])
            if len(issues)<=2:print(issues[-1],flush=True)
        elif msg.type=='warning' and ('GL_' in msg.text or 'failed' in msg.text):print('GL',msg.text[:265],flush=True)
    p.on('console',warn)
    def fail(e):print('EXC',e,e.stack[:420],flush=True);issues.append(str(e)[:700])
    p.on('pageerror',fail)
    p.on('request',lambda r: None if r.url.startswith(('file:','data:','blob:','about:')) else issues.append(r.url[:120]))
    p.set_default_timeout(45000)
    return p,issues
def ready(p):
    p.wait_for_function("!document.getElementById('vd-loading')||!document.getElementById('loadFail')?.hidden",timeout=85000)
    if p.locator('#loadFail').is_visible():raise RuntimeError(p.locator('#loadInfo').inner_text())
def url(stage=False):
    return (work/'stage/index.html' if stage else repo/'Play/Nordschleife.html').as_uri()
def check(stage=False):
    folder=work/'test';folder.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        b=browser(pw);p,errors=page(b,1536,864)
        t=time.monotonic()
        p.goto(url(stage)+'#sf26-chase',wait_until='domcontentloaded')
        ready(p)
        print('grid',round(time.monotonic()-t,2),p.title(),p.locator('#zone').inner_text(),flush=True)
        p.screenshot(path=folder/'start.jpg',quality=96)
        assert not errors,errors[:1]
        p.keyboard.down('w')
        p.wait_for_function("Number(document.getElementById('speed').innerText)>14")
        p.keyboard.up('w')
        p.keyboard.press('n');p.screenshot(path=folder/'menu.jpg',quality=95)
        print('sectors',p.locator('.sectorRows button').count(),flush=True)
        p.locator('[data-do=sector-25]').click()
        p.keyboard.press('o')
        p.wait_for_function("parseFloat(document.getElementById('remaining').textContent)>12.065")
        p.keyboard.press('j')
        p.screenshot(path=folder/'apex.jpg',quality=96)
        p.keyboard.press('j');p.keyboard.press('Escape')
        p.screenshot(path=folder/'pause.jpg',quality=92)
        print('issues',errors[:2]);assert not errors
        p.close();b.close()
if __name__=='__main__':check('--stage' in sys.argv)
