"""Live, unmodified RAF delivery intervals of one complete game session per camera/quality preset."""
from fleet import *
import numpy as np
def capture(b,key,view,quality):
    p,err=page(b,1920,1080)
    p.add_init_script("""
    localStorage.setItem('not-f1.karussell.quality','%i');
    localStorage.setItem('not-f1.karussell.camera','%i');
    window.addEventListener('karussell-ready',()=>{
       const list=window.probe=[];
       function each(t){
         list.push([t, Number(document.querySelector('#speed').textContent)]);
         if(document.querySelector('#sheet').hidden) requestAnimationFrame(each)
       }requestAnimationFrame(each)
    });"""%(quality,view))
    p.goto(pageurl+'#'+key)
    ready(p);p.keyboard.press('o')
    p.wait_for_selector('#sheet:visible',timeout=70000)
    assert p.locator('#panelTitle').inner_text()=='示范完成'
    a=np.asarray(p.evaluate("probe"))
    a=a[a[:,1]>1]
    dt=np.diff(a[:,0])
    size=p.locator('#race').evaluate('c=>[c.width,c.height]')
    r=dict(model=key,camera=view,quality=quality,pixels=size,frames=len(dt),fps=round(1000/np.mean(dt),1),p95_ms=round(np.percentile(dt,95),2),p99_ms=round(np.percentile(dt,99),2),max_ms=round(max(dt),2),errors=err)
    print(r,flush=True)
    p.close();return r
if __name__=='__main__':
    with sync_playwright() as w:
        b=browser(w)
        cases=[('sf26',0,1),('sf26',1,1),('sf26',0,2),('w17',1,0)]
        tests=[capture(b,*case) for case in cases];b.close()
        (GAME/'checks/timing.json').write_text(json.dumps(tests,indent=2))
