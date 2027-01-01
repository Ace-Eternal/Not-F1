"""Exercise offline entry points, section navigation, lap timing and controls.
Only still screenshots are written. No video, no network and no private scene hooks.
"""
import argparse, json, time
from offline import sync_playwright, browser, page, ready, url, work

def survey(stage):
    f=(work/'stage' if stage else work.parent/'assets')/'sectors.js'
    return json.loads(f.read_text().split('=',1)[-1].rstrip(';\n'))[:-1]

HUD="""()=>Object.fromEntries(['zone','remaining','speed','mode','camName','carName',
  'elapsed','personal','hint','material','bank','gear'].map(id=>[id,document.getElementById(id).textContent]))"""
def getready(p,link):
    start=time.monotonic()
    p.goto(link,wait_until='domcontentloaded')
    ready(p)
    t=time.monotonic()-start
    print('Loaded',link.split('/')[-1],round(t,2),'s',p.locator('#carName').inner_text(),flush=True)
    return round(t,2)

def assert_visible(p, selector):
    info=p.locator(selector).evaluate_all("""rows=>rows.filter(b=>b.offsetHeight&&!b.hidden).map(b=>{
      const {top,bottom,left,right}=b.getBoundingClientRect();
      return [b.id||b.dataset.key||b.innerText,top>=-1&&bottom<=innerHeight+1&&left>=-1&&right<=innerWidth+1]})""")
    assert info and all(v for _,v in info),info

def sections(b,stage,folder):
    p,errors=page(b,1440,900)
    duration=getready(p,url(stage)+'#sf26-chase')
    targets=survey(stage)
    locations=[]
    p.keyboard.press('n')
    assert p.locator('.sectorRows button').count()==len(targets)
    p.screenshot(path=folder/'sections.jpg',quality=92)
    cameras=[]
    for _ in range(4):
        p.keyboard.press('c')
        cameras.append(p.locator('#camName').text_content())
        p.wait_for_timeout(90)
    p.keyboard.press('n')
    for i,t in enumerate(targets):
        p.keyboard.press('n')
        p.locator(f'.sectorRows [data-do=sector-{i}]').click()
        p.wait_for_function("n=>document.getElementById('zone').textContent===n",arg=t['name'],timeout=4500)
        data=p.evaluate(HUD)
        assert abs(float(data['remaining'].split()[0])*1000-t['spawn'])<5.1,(data,t)
        assert ('分段练习' in data['mode'])==(i>0),data
        if i%5==0:print(f"{i:02} {t['name']} · {data['remaining']} · {p.url.split('/')[-1]}",flush=True)
        p.screenshot(path=folder/f'road-{i:02}.jpg',quality=94)
        p.keyboard.press('w')
        p.keyboard.press('r')
        p.wait_for_function("document.getElementById('speed').textContent==='0'")
        assert p.locator('#zone').text_content()==t['name']
        locations.append({'name':t['name'],'spawn':t['spawn'],'hud':data['remaining']})
        assert not errors,errors[:1]
    p.keyboard.press('v')
    cars=p.locator('#cars button').count()
    p.locator('[data-do="car:rb14d"]').click()
    p.wait_for_function("document.getElementById('carName')?.textContent.includes('RB14')||document.getElementById('loadFail')?.hidden===false",timeout=90000)
    ready(p)
    print('Car switch',p.url,p.evaluate(HUD),flush=True)
    p.screenshot(path=folder/'swapped.jpg',quality=94)
    assert p.locator('#zone').text_content()==targets[-1]['name']
    assert not errors,errors[:1]
    data={'load':duration,'locations':locations,'cars':cars,'issues':errors}
    p.close()
    return data

def touch(b,stage,folder):
    p,errors=page(b,844,390,True)
    duration=getready(p,url(stage)+'?section=kleines-karussell#sf26-cockpit')
    assert p.locator('#zone').text_content()=='Kleines Karussell'
    sequence=[]
    for w,h in ((844,390),(390,844),(640,360),(360,700),(1024,768)):
        p.set_viewport_size(dict(width=w,height=h))
        p.wait_for_timeout(170)
        p.screenshot(path=folder/f'touch-{w}.jpg',quality=91)
        assert_visible(p,'#mobile button')
        assert_visible(p,'#toolbar button')
        p.locator('#spawns').tap()
        p.screenshot(path=folder/f'choice-{w}.jpg',quality=91)
        p.locator('.sectorRows [data-do=sector-8]').tap()
        p.wait_for_function("document.getElementById('zone').textContent==='Aremberg'")
        sequence.append([w,h])
    rect=p.locator('[data-key=KeyW]').bounding_box()
    cdp=p.context.new_cdp_session(p)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[dict(x=rect['x']+rect['width']*.5,y=rect['y']+rect['height']*.5)]})
    p.wait_for_function("Number(document.getElementById('speed').innerText)>25",timeout=5000)
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    print('Touch',sequence,p.evaluate(HUD),flush=True)
    assert not errors,errors[:1]
    p.close()
    return {'load':duration,'viewports':sequence,'touchThrottle':True,'issues':errors}

def lap(b,stage,folder):
    # Exercise a complete lap through the game's own animation callback. The
    # controlled clock just advances the public animation timestamp at 8 Hz.
    p,errors=page(b,1280,720)
    p.add_init_script("""(()=>{
     let time=1e6,drive;
     const raf=window.requestAnimationFrame.bind(window);
     window.requestAnimationFrame=f=>f.name==='tick'?(drive=f,1):raf(f);
     window.events=[];window.addEventListener('nordschleife-lap',e=>events.push(e.detail));
     window.advance=n=>{while(n-->0&&!events.length)drive(time+=125);return events}
    })()""")
    duration=getready(p,url(stage)+'#sf26-demo')
    events=[]
    times=[]
    for j in range(150):
        events=p.evaluate('advance(40)')
        data=p.evaluate(HUD)
        times.append([data['elapsed'],data['remaining'],data['zone'],data['speed']])
        if j%16==0:print('Lap',times[-1],flush=True)
        if events:break
        assert not errors,errors[:1]
    assert len(events)==1 and events[0]['lap']==1 and not events[0]['valid'],(events,times[-6:])
    p.screenshot(path=folder/'after-lap.jpg',quality=93)
    print('Lap',events,flush=True)
    assert not errors,errors[:1]
    p.close()
    return {'load':duration,'events':events,'interval5s':times,'issues':errors}

def run():
    cli=argparse.ArgumentParser()
    cli.add_argument('--stage',action='store_true')
    cli.add_argument('tests',nargs='*')
    args=cli.parse_args()
    folder=work/'test'/('stage' if args.stage else 'ring')
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        b=browser(pw)
        for name in args.tests or ['sections','touch','lap']:
            result={'sections':sections,'touch':touch,'lap':lap}[name](b,args.stage,folder)
            (folder/(name+'.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
        b.close()
if __name__=='__main__':run()
