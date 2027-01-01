"""Offline acceptance including an entire hand-control run. Advance RAF in fixed slices;
all movement in the page comes from browser keyboard events and its normal tick."""
from fleet import *
from subprocess import run

def take(p,name):
    p.screenshot(path=WORK/(name+'.png'))
def log(obj):
    print(json.dumps(obj,ensure_ascii=False),flush=True)
def runcheck(b):
    p,issues=page(b,1366,768)
    p.add_init_script("""
    const raf=requestAnimationFrame;
    let now=1e7,callback,stepping=false;
    window.requestAnimationFrame=cb=>cb.name==='tick'?(callback=cb,1):raf(cb);
    window.frameDrive=(ms=125)=>{if(!callback)throw Error("missing tick");if(!stepping){performance.now=()=>now;stepping=true}callback(now+=ms)};
    """)
    p.goto((ROOT/'Garage/index.html').as_uri())
    assert p.locator('.drive').count()==8
    p.locator('#kar').click()
    p.wait_for_function("document.querySelector('.drive').href.includes('Karussell.html')")
    assert p.locator('.drive').evaluate_all("a=>a.every(x=>x.href.endsWith('/Play/Karussell.html#'+x.dataset.car))")
    take(p,'garage')
    p.locator('.drive[data-car=sf26]').click()
    ready(p)
    p.keyboard.press('g')
    def advance(ms=125):p.evaluate('ms=>frameDrive(ms)',ms)
    advance();advance()
    assert '手动驾驶' in p.locator('#mode').inner_text()
    events=json.loads((WORK/'sf26-input.json').read_text())
    before=set()
    snaps=[]
    for n,keys in enumerate(events):
        after=set(k[-1].lower() for k in keys)
        for k in before-after:p.keyboard.up(k)
        for k in after-before:p.keyboard.down(k)
        advance()
        before=after
        if n%16==0:
            stat=p.evaluate("()=>['elapsed','speed','remaining','material','bank'].map(id=>document.getElementById(id).innerText)")
            snaps.append(stat);log(stat)
        if n in (0,70,98,112,136,158,192):take(p,f'manual-{n}')
    for k in before:p.keyboard.up(k)
    advance()
    log(p.locator('#panelBody').inner_text()[:125])
    assert p.locator('#sheet').is_visible()
    assert '个人最佳' in p.locator('#panelBody').inner_text()
    take(p,'finish')
    elapsed=p.locator('#resultTime').inner_text()
    p.keyboard.press('r');advance()
    assert elapsed in p.locator('#personal').inner_text()
    # Records survive reloading, but stay isolated by car and brake-assist setting.
    p.reload(wait_until='domcontentloaded')
    ready(p);advance()
    assert elapsed in p.locator('#personal').inner_text()
    p.keyboard.press('g');advance()
    assert '最佳 —'==p.locator('#personal').inner_text()
    p.keyboard.down('w');advance();advance();p.keyboard.up('w')
    p.keyboard.press('g');advance()
    assert '本次无效'==p.locator('#personal').inner_text()
    p.keyboard.press('r');advance()
    assert elapsed in p.locator('#personal').inner_text()
    p.keyboard.press('o');advance()
    for _ in range(152):advance()
    assert '示范完成'==p.locator('#panelTitle').inner_text()
    assert '示范不计入' in p.locator('#panelBody').inner_text()
    p.keyboard.press('r');advance()
    assert elapsed in p.locator('#personal').inner_text()
    p.keyboard.down('w');p.keyboard.down('d');advance()
    for _ in range(25):advance()
    p.keyboard.up('d');p.keyboard.up('w');advance()
    take(p,'impact')
    p.keyboard.press('r');advance()
    p.keyboard.down('s')
    for _ in range(14):advance()
    p.keyboard.up('s');advance();p.wait_for_timeout(50);advance()
    assert p.locator('#gear').inner_text()=='R'
    p.keyboard.press('r');advance()
    p.keyboard.press('h');assert not p.locator('#ui').is_visible()
    p.keyboard.press('h');assert p.locator('#ui').is_visible()
    p.keyboard.press('Escape');advance()
    take(p,'pause')
    p.locator('button[data-do="cars"]').click()
    take(p,'cars')
    p.locator('button[data-do="car:w17"]').click()
    p.wait_for_function("document.getElementById('carName')?.innerText.includes('W17')",timeout=30000)
    ready(p);advance()
    assert '最佳 —'==p.locator('#personal').inner_text()
    p.locator('#pause').click()
    assert p.locator('a[href*="index.html#w17"]').count()==1
    p.keyboard.press('v')
    p.locator('button[data-do="car:sf26"]').click()
    p.wait_for_function("document.getElementById('carName')?.innerText.includes('SF-26')",timeout=30000)
    ready(p);advance()
    assert elapsed in p.locator('#personal').inner_text()
    log(issues);assert not issues,issues
    p.close()
    return dict(browser='Chromium / offline file URL',vehicle='SF-26',manualInput='Playwright keyboard, 125 ms control intervals, stepped RAF, braking assist disabled',elapsed=elapsed,history=snaps,demo_record_isolated=True,persisted_after_reload=True,assistance_change_invalidated=True,records_separated_by_car_and_mode=True,reverse=True,garage=True,change_to='W17',errors=issues)
if __name__=='__main__':
    run(['node',str(GAME/'source/keyboard.cjs')],check=True,stdout=-1)
    with sync_playwright() as pw:
        b=browser(pw)
        stats=runcheck(b);b.close()
        (GAME/'checks/playthrough.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n')
