/* Capture the visible portion of the full studio camera corresponding to the
   supplied 1156 x 344 detail. The production page receives only the H key. */
'use strict';
const path=require('node:path');
const {withGame,root}=require('../../Circuit/source/browser.cjs');
const entry=process.argv[2]||'index.html';
const out=process.env.MP421_PREVIEW||path.join(root,'MP421/previews');
withGame({entry,width:1890,height:1260,hash:'#mp421-studio'},async page=>{
 await page.waitForFunction(()=>!document.getElementById('vd-loading'),null,{timeout:85000});
 await page.keyboard.press('h');
 await page.waitForTimeout(800);
 await page.screenshot({path:path.join(out,'wing-match.png'),clip:{x:368,y:720,width:1156,height:344}});
 console.log('Wing detail from the offline car, 1156 × 344')
}).catch(e=>{console.error(e);process.exitCode=1})
