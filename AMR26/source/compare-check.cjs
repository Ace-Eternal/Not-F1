// Codex 2026-12-26 · 本地相片对齐、交互、移动端及图集解码。
const {chromium}=require(require.resolve('playwright',{paths:[__dirname+'/../../Hall/src']}))
const {pathToFileURL}=require('node:url')
const assert=require('node:assert/strict')
const path=require('node:path')
const fs=require('node:fs')
const root=path.resolve(__dirname,'..')
const quick=process.argv.includes('--quick')
async function check(){
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--disable-gpu','--disable-background-networking']})
  try{
    const p=await browser.newPage({viewport:{width:1620,height:990},offline:true})
    const errors=[]
    p.on('pageerror',e=>errors.push(e.message))
    p.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())})
    await p.goto(pathToFileURL(path.join(root,'compare.html')).href)
    for(const i of [2,1,0,3,4,5]){
      await p.locator('[data-key="'+i+'"]').click()
      await p.evaluate(()=>Promise.all(['ref','render'].map(id=>document.getElementById(id).decode())))
      const alignment=await p.evaluate(()=>['ref','render'].map(id=>{
        const a=document.getElementById(id),r=a.getBoundingClientRect()
        return [a.naturalWidth,a.naturalHeight,r.width,r.height]
      }))
      console.log('alignment',i,alignment)
      assert.equal(alignment[0][2],alignment[1][2])
      assert.equal(alignment[0][3],alignment[1][3])
      assert.equal(await p.locator('#photo').isVisible(),i<3)
      assert.equal((await p.locator('#ref').getAttribute('src')).startsWith('reference/'),i<3)
      assert((await p.locator('#real figcaption').textContent()).includes(i<3?'实车':i===5?'日照':'弯道'))
      assert.equal(await p.locator('#full').getAttribute('href'),await p.locator('#render').getAttribute('src'))
      assert.equal(await p.locator('#raw').getAttribute('href'),await p.locator('#ref').getAttribute('src'))
      const r=await p.locator('#stage').boundingBox()
      await p.mouse.click(r.x+r.width*.65,r.y+r.height*.4)
      assert(Math.abs(Number(await p.locator('#ratio').inputValue())-65)<=1)
      await p.locator('#layout').selectOption('pair')
      assert(await p.locator('#blade').isHidden())
      await p.locator('#layout').selectOption('solo')
      assert(await p.locator('#real').isHidden())
      await p.locator('#layout').selectOption('')
    }
    await p.locator('[data-key="2"]').click()
    await p.evaluate(async()=>{
      await Promise.all(['ref','render'].map(id=>document.getElementById(id).decode()))
      document.querySelector('#ratio').value=46
      document.querySelector('#ratio').oninput()
    })
    await p.screenshot({path:'checks/compare.png'})
    await p.locator('#layout').selectOption('pair')
    await p.setViewportSize({width:1980,height:900})
    await p.screenshot({path:'renders/Comparison.png',clip:{x:0,y:0,width:1980,height:685}})
    if(!quick){
      const n=await p.evaluate(async()=>{
        const images=[...document.querySelectorAll('#grid img')]
        for(const img of images){img.loading='eager'; await img.decode();if(img.naturalWidth<1600)throw Error(img.src)}
        return images.length
      })
      console.log('decoded',n)
      assert.equal(n,44)
      const counts={}
      for(const key of ['print','running','aero','cabin','body','all']){
        await p.locator('[data-filter="'+key+'"]').click()
        counts[key]=await p.locator('#grid a:visible').count()
        if(key==='print'){
          const widths=await p.locator('#grid a:visible img').evaluateAll(nodes=>nodes.map(n=>n.naturalWidth))
          assert(widths.every(w=>w===4096))
          await p.screenshot({path:'checks/prints.png'})
        }
      }
      console.log('filters',counts)
      assert.equal(counts.print,4)
      assert.equal(counts.all,n)
      assert.equal(counts.running+counts.cabin+counts.aero+counts.body,n)
      if(fs.existsSync('renders/AMR26-14.mp4')){
        await p.waitForFunction(()=>document.querySelector('#film')?.readyState>=1)
        const meta=await p.locator('#film').evaluate(v=>[v.videoWidth,v.videoHeight,v.duration])
        assert.deepEqual(meta,[1920,1080,20])
        const starts=await p.locator('#cuts button').evaluateAll(ns=>ns.map(b=>Number(b.dataset.start)))
        assert.equal(starts.length,8)
        for(const [i,start] of starts.entries()){
          await p.locator('#cuts button').nth(i).click()
          await p.waitForFunction(t=>{
            const v=document.querySelector('#film')
            return !v.paused&&!v.seeking&&v.readyState>1&&v.currentTime>=t&&v.currentTime<t+1.5
          },start)
          await p.locator('#film').evaluate(v=>v.pause())
        }
        console.log('motion',meta,'cuts',starts)
      }
    }
    await p.evaluate(()=>scrollTo(0,0))
    await p.setViewportSize({width:390,height:844})
    for(const mode of ['','pair','solo']){
      await p.locator('#layout').selectOption(mode)
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
    }
    await p.screenshot({path:'checks/compare-mobile.png'})
    assert.deepEqual(errors,[])
    console.log('PASS')
  }finally{await browser.close()}
}
check().catch(e=>{console.error(e);process.exitCode=1})
