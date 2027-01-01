// Race entry, timing and parking guidance. UI has no vehicle controls beyond
// the regular keyboard: x/z are read for the pit board, never written by it.
// A dedicated entry starts the two 2018 liveries together. Keep the
// user's ordinary race setup and their driver choices in a separate slot.
const rb14Duel=carKeys.includes('rb14d')&&/^#(rb14d?)-(race|spectate)$/.exec(location.hash);
const raceUI=(()=>{
 const hud=document.getElementById('vd97'),find=s=>hud.querySelector(s);
 const style=document.createElement('style');
 style.textContent=`
 #vd97 .broadcast:not(.grid) .gpEntry{display:none}
 #vd97 .broadcast .gpEntry{color:#131b1d;background:#ffc05a;border-color:#ffd58d;letter-spacing:1px}
 #vd97 .broadcast .gpEntry:hover{background:#ffdc9e}
 #vd97 .broadcast .gpEntry kbd{color:#171f20;border:1px solid #191d1e77;border-radius:3px;padding:1px 4px}
 #vd97.narrow .broadcast.grid{flex-wrap:wrap;justify-content:center;width:calc(100% - 24px)}
 #vd97.gpMenu .race,#vd97.gpMenu .paused,#vd97.gpActive .watchPause,#vd97.gpActive .switch,
 #vd97.gpActive .times,#vd97.gpActive .message{display:none!important}
 #vd97.gpActive .hybrid{top:calc(var(--edge) + 183px);width:211px;font-size:10px;padding:6px 8px}
 #vd97.gpActive .sheet .gpExit{margin-bottom:9px;background:#ffffff0b;border:1px solid #ffffff30;color:#fff1d8}
 #vd97:not(.gpActive) .gpExit{display:none}
 #vd97 .gpDesk{position:absolute;top:var(--edge);left:var(--edge);width:211px;overflow:hidden;border-radius:5px;background:#081216e8;box-shadow:0 4px 24px #0003;font:700 13px Arial,sans-serif;font-variant-numeric:tabular-nums}
 #vd97 .gpTop{padding:9px 11px;display:flex;justify-content:space-between;align-items:center;background:#1d3035;border-top:3px solid #ffb849;letter-spacing:.4px}
 #vd97 .gpTop b{color:#ffca76;font:italic 900 17px Arial,sans-serif}
 #vd97 .gpRow{height:26px;border-top:1px solid #ffffff14;display:grid;grid-template-columns:24px 44px 52px 1fr;align-items:center;padding:0 9px}
 #vd97 .gpRow b{border-left:3px solid var(--trim);padding-left:7px}
 #vd97 .gpRow small{color:#c8d5d9;font:10px Arial;text-align:right}
 #vd97 .gpRow span{text-align:right;font:700 11px Arial,sans-serif}
 #vd97 .gpRow.mine{color:#ffcc7f;background:#feb54324}
 #vd97 .gpGuide{position:absolute;left:50%;bottom:var(--edge);transform:translateX(-50%);text-align:center;white-space:nowrap;background:#091519ec;padding:12px 22px;border-radius:5px;min-width:236px;border-bottom:3px solid #4fe0c5;font-size:12px;color:#c5dbda;letter-spacing:.5px}
 #vd97 .gpGuide strong{display:block;font:800 19px/1.4 Arial,sans-serif;color:#fff;margin-bottom:4px}
 #vd97 .gpGuide.caution{border-color:#ffb84c}
 #vd97 .gpGuide.caution strong{color:#ffca76}
 #vd97 .gpLights{display:flex;gap:9px;justify-content:center;margin:0 0 10px}
 #vd97 .gpLights i{width:27px;height:27px;border-radius:50%;background:#331515;box-shadow:0 0 0 3px #000}
 #vd97 .gpLights .on{background:radial-gradient(circle at 45% 40%,#ff7461,#ff1813 57%,#a00);box-shadow:0 0 0 3px #080708,0 0 19px #ff210b99}
 #vd97 .gpDock{position:relative;height:14px;margin:0 auto 8px;border-radius:2px;overflow:hidden;background:linear-gradient(90deg,#394d50 40%,#30bb9977 40%,#30bb9977 60%,#394d50 60%)}
 #vd97 .gpDock i{position:absolute;width:5px;height:100%;top:0;left:50%;background:white}
 #vd97 .gpTag{position:absolute;left:0;top:0;will-change:transform;font:bold 11px Arial;background:#0d161cdf;border-left:3px solid var(--trim);padding:4px 6px;border-radius:2px;transform:translate(-50%,-100%);white-space:nowrap}
 #vd97.narrow .gpGuide{bottom:calc(var(--edge) + 205px);font-size:11px;padding:9px 12px}
 #vd97.portrait .gpGuide{bottom:calc(var(--edge) + 212px)}
 #vd97.portrait .gpDesk{transform:scale(.86);transform-origin:top left}
 #vd97.portrait.gpActive .hybrid{top:calc(var(--edge) + 158px)}
 #gpPanel,#gpPanel *{box-sizing:border-box}
 #gpPanel[hidden]{display:none}
 #gpPanel{position:fixed;inset:0;z-index:95;overflow:auto;display:flex;align-items:safe center;justify-content:center;background:linear-gradient(115deg,#050c10e6,#09232a8c),#07121455;color:#f8f6ed;font:14px Arial,"PingFang SC","Microsoft Yahei",sans-serif;font-variant-numeric:tabular-nums;padding:clamp(12px,3vw,46px)}
 #gpPanel .gpCard{width:min(100%,984px);margin:auto;background:#101d22;border:1px solid #476064;border-radius:10px;box-shadow:0 24px 100px #05090cb3;overflow:hidden}
 #gpPanel header{display:flex;position:relative;align-items:center;justify-content:space-between;padding:23px 32px;background:repeating-linear-gradient(116deg,#ffffff04 0 2px,transparent 2px 19px),linear-gradient(105deg,#162a31,#143a3d);border-bottom:1px solid #ffffff22}
 #gpPanel header:before{content:'';position:absolute;left:0;top:24px;bottom:24px;width:5px;background:#ffb84d}
 #gpPanel h1{font-size:clamp(23px,3vw,34px);font-weight:900;margin:7px 0 0;letter-spacing:1px;line-height:1.22}
 #gpPanel .gpWord{font:italic 900 13px Arial,sans-serif;color:#ffc472;letter-spacing:1.5px}
 #gpPanel .gpWord:before{content:'';display:inline-block;width:35px;height:10px;background:repeating-linear-gradient(116deg,transparent 0 4px,#ffc05e 4px 8px);margin-right:7px}
 #gpPanel .gpCircuit{display:flex;align-items:center;gap:14px;text-align:right;font:bold 15px Arial}
 #gpPanel .gpCircuit svg{width:96px;height:76px;overflow:visible}
 #gpPanel .gpCircuit small{display:block;font:11px Arial;letter-spacing:1.4px;color:#a8c4c8;margin-top:6px}
 #gpPanel .gpBody{padding:20px 32px 23px}
 #gpPanel select,#gpPanel button{color:inherit;cursor:pointer;background:#203136;border:1px solid #45575b;border-radius:5px;font:600 14px Arial,"PingFang SC",sans-serif;min-height:38px;min-width:0;padding:6px 10px;transition:background .15s;color-scheme:dark}
 #gpPanel select:hover,#gpPanel button:hover{background:#344e53}
 #gpPanel :focus-visible{outline:2px solid #ffd489;outline-offset:2px}
 #gpPanel .gpSettings,#gpPanel label,#gpPanel footer{display:flex;gap:12px;align-items:center}
 #gpPanel label{gap:10px;color:#cad7d9;font-weight:600}
 #gpPanel label select{min-width:80px;color:#fff}
 #gpPanel .gpMode{display:flex;gap:3px;background:#071519;border-radius:6px;padding:3px}
 #gpPanel .gpSettings .gpMode button{border:none;margin:0;min-height:32px;padding:6px 12px;background:transparent;color:#adc2c6}
 #gpPanel .gpSettings .gpMode button[aria-pressed=true]{color:#071519;background:#70e1cb}
 #vd97.gpTv .gpRow{grid-template-columns:21px 61px 47px 1fr;cursor:pointer;pointer-events:auto}
 #vd97.gpTv .gpRow:hover{background:#ffffff22}
 #vd97.gpTv .sheet .legend,#vd97.gpTv .sheet .steering{display:none}
 #vd97 .gpHelp{display:none}
 #vd97.gpTv .gpHelp{display:block;line-height:2;color:#bde9df;margin-bottom:16px}
 #gpPanel .gpSettings{gap:16px;flex-wrap:wrap}
 #gpPanel .gpSettings button{margin-left:auto;font-size:13px;color:#a6eee2}
 #gpPanel .gpLine{display:grid;grid-template-columns:49px minmax(140px,1.06fr) minmax(232px,1.59fr) minmax(80px,.54fr) minmax(80px,.54fr) 74px;gap:10px;padding:8px 12px;align-items:center;border-bottom:1px solid #ffffff18}
 #gpPanel .gpHead{border-bottom:1px solid #53656a;color:#9ab4ba;font-size:12px;font-weight:600;letter-spacing:.7px;padding-top:20px}
 #gpPanel .gpLine.mine{background:linear-gradient(90deg,#ffb54221,#ffb5420b);box-shadow:inset 3px 0 #ffbe5d}
 #gpPanel .gpLine select{width:100%;background-color:#0815197a;border-color:#ffffff24}
 #gpPanel .gpLine select:hover{background-color:#253a40}
 #gpPanel .gpLine .gpModel{border-left:3px solid var(--trim)}
 #gpPanel .gpLine b{font:italic 900 18px Arial;color:#b8cacd}
 #gpPanel .gpLine.mine b{color:#ffc76b}
 #gpPanel .gpLine span{grid-column:4/6;color:#ffcf89;text-align:center;font-weight:bold}
 #gpPanel .gpLine button{font-size:12px;padding:5px}
 #gpPanel .gpLine.mine button{color:#ffc668;background:#62472044;border-color:#b98b4c}
 #gpPanel .gpNotes{color:#a9c1c5;line-height:1.7;margin:14px 0;font-size:13px}
 #gpPanel footer{padding-top:16px;border-top:1px solid #ffffff24;justify-content:flex-end}
 #gpPanel footer button{padding:10px 19px;min-height:44px}
 #gpPanel .gpStart{color:#101a1e;border-color:#ffd282;background:#ffc05d;font-weight:800;min-width:170px}
 #gpPanel .gpStart:hover{background:#ffda88}
 #gpPanel .gpSummary{margin-right:auto;font:700 13px Arial;color:#73e3ce}
 #gpPanel .gpResult{display:grid;grid-template-columns:45px minmax(100px,1.3fr) 1fr 1fr 1fr;gap:7px;align-items:center;padding:16px 8px;border-bottom:1px solid #ffffff1c;font-weight:bold}
 #gpPanel .gpResult.mine{background:#ffb84d19;color:#ffc166}
 #gpPanel .gpResult.gpHead{font-size:12px}
 @media(max-width:850px){
 #gpPanel{padding:10px}
 #gpPanel .gpBody,#gpPanel header{padding:16px}
 #gpPanel .gpLine{gap:6px;grid-template-columns:34px 1fr 1.55fr .56fr .56fr 60px;padding:7px}
 #gpPanel select,#gpPanel button{font-size:12px;padding:5px}
 }
 @media(max-width:735px){
 #gpPanel .gpLine{grid-template-columns:30px 1fr 1fr 52px}
 #gpPanel .gpLine select{font-size:11px;padding:4px;min-height:34px}
 #gpPanel .gpLine b{font-size:15px}
 #gpPanel .gpLine .gpModel{grid-column:2/4!important;grid-row:2}
 #gpPanel .gpLine select[data-key=driver]{grid-column:2/4}
 #gpPanel .gpLine span{font-size:11px}
 #gpPanel .gpLine.mine span{display:none}
 #gpPanel .gpWord{font-size:10px;letter-spacing:1px}
 #gpPanel .gpLine.gpHead{display:none}
 #gpPanel .gpLine button{grid-column:4;grid-row:1}
 #gpPanel .gpLine select:nth-child(4){grid-column:2}
 #gpPanel .gpLine span{grid-column:2/4}
 #gpPanel .gpCircuit div,#gpPanel .gpSummary{display:none}
 #gpPanel .gpSettings{gap:8px;margin-bottom:10px}
 #gpPanel label{gap:6px;font-size:12px}
 #gpPanel label select{min-width:52px}
 #gpPanel .gpSettings button{margin-left:0}
 #gpPanel .gpBody{padding:12px 8px}
 #gpPanel .gpStart{min-width:122px}
 #gpPanel .gpResult>*{min-width:0;overflow-wrap:anywhere}
 #gpPanel .gpResult{font-size:11px;grid-template-columns:21px 1fr 1fr 1fr 1fr;gap:4px;padding:12px 2px}
 #gpPanel footer button{padding:8px}
 }
 `;
 document.head.append(style);
 const entry=document.createElement('button');
 entry.className='gpEntry';entry.type='button';entry.innerHTML='<kbd>J</kbd> 正赛';
 entry.setAttribute('aria-keyshortcuts','J');entry.onclick=open;
 find('.broadcast').prepend(entry);
 const panel=document.createElement('section');
 panel.id='gpPanel';panel.hidden=true;panel.lang='zh-CN';
 panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');
 panel.setAttribute('aria-labelledby','gpTitle');document.body.append(panel);
 const controls=document.createElement('div');
 controls.className='gpLive';
 controls.innerHTML='<div class="gpDesk"><div class="gpTop"><b></b><span></span></div><div class="gpOrder"></div></div>'+
 '<div class="gpGuide"><div class="gpLights" hidden>'+('<i></i>'.repeat(5))+'</div><div class="gpDock" hidden><i></i></div><strong></strong><span></span></div>';
 controls.hidden=true;find('.race').append(controls);
 const top=find('.gpTop'),guide=find('.gpGuide'),dock=find('.gpDock'),lamps=find('.gpLights');
 const path=find('.route').getAttribute('d'),start=hud.racePoint(0,0);
 const rows=[],tags=[],pins=[];
 for(let i=0;i<5;i++){
   const row=document.createElement('div');row.className='gpRow';row.innerHTML='<i></i><b></b><small></small><span></span>';
   find('.gpOrder').append(row);rows.push(row);
   const pin=document.createElementNS('http://www.w3.org/2000/svg','circle');
   pin.setAttribute('r','4.3');pin.setAttribute('stroke','#0e161b');pin.setAttribute('stroke-width','1.5');
   pin.style.display='none';find('.driver').before(pin);pins.push(pin);
   const tag=document.createElement('div');tag.className='gpTag';tag.hidden=true;controls.append(tag);tags.push(tag)
 }
 function addPause(name,fn){
   const btn=document.createElement('button');btn.textContent=name;btn.className='gpExit';
   btn.onclick=()=>{btn.blur();fn()};find('.switch').before(btn)
 }
 addPause('J  ·  调整阵容并重新比赛',open);
 addPause('退出正赛，返回自由驾驶',exit);
 const models=Object.keys(gpModels).filter(k=>carKeys.includes(k));
 const settingKey='vale-dourado.race.v1'+(rb14Duel?'.rb14-pair':'');
 const help=document.createElement('div');help.className='gpHelp';
 help.textContent='1–5 选择车手　 C 切换机位　 O 自动导播　 H 隐藏界面';
 find('.gpExit').before(help);
 let spectator=false,first=0,savedLineup=null;
 let slots,count=5,laps=3,player=2,old=null,mode='',busy=false,previousPause=false;
 const current=()=>models.includes(carKeys[selection])?carKeys[selection]:'w11';
 function defaults(){
   return [1,3,0,4,2].map((driver,i)=>({driver,model:['rb20','mp421',current(),models[0],'w11'][i],
     pace:[2,1,1,2,1][i],attackLevel:[2,1,1,1,2][i]}))
 }
 const distances=[1,2,3,5,10,15,20,30,50];
 function load(){
   slots=defaults();
   if(rb14Duel){
     const special=rb14Duel[1]==='rb14d';
     player=first=0;count=2;laps=1;
     slots[0]={driver:special?14:1,model:rb14Duel[1],pace:1,attackLevel:1};
     slots[1]={driver:special?1:14,model:special?'rb14':'rb14d',pace:1,attackLevel:1};
     Object.assign(slots[2],{driver:3,model:'mp421'});
     return
   }
   try{
     const o=JSON.parse(localStorage.getItem(settingKey));
     const valid=n=>Number.isInteger(n)&&n>=0&&n<=2;
     if(!o||![2,3,4,5].includes(o.count)||!distances.includes(o.laps)||!Number.isInteger(o.player)||o.player<0||o.player>=o.count||
       !Array.isArray(o.slots)||o.slots.length!==5||new Set(o.slots.map(s=>s.driver)).size!==5||
       !o.slots.every(s=>Number.isInteger(s.driver)&&gpDrivers[s.driver]&&models.includes(s.model)&&valid(s.pace)&&valid(s.attackLevel)))return;
     ({slots,count,player,laps}=o)
   }catch{}
 }
 function choices(values,pick){
   return values.map(([v,name])=>'<option value="'+v+'"'+(v===pick?' selected':'')+'>'+name+'</option>').join('')
 }
 function card(title,body){
   panel.innerHTML=`<div class="gpCard"><header><div><div class="gpWord">VALE DOURADO &nbsp; / &nbsp; GRAND PRIX</div><h1 id="gpTitle">${title}</h1></div>
     <div class="gpCircuit"><div>SERRA CIRCUIT<small>${(trackLength/1000).toFixed(3)} KM</small></div>
     <svg viewBox="38 10 164 164"><path d="${path}" fill="none" stroke="#8bd3c9" stroke-width="4"/><circle cx="${start[0]}" cy="${start[1]}" r="6" fill="#ffc05d"/></svg></div></header>
     <div class="gpBody">${body}</div></div>`;
   panel.hidden=false;hud.classList.add('gpMenu');hud.inert=true
 }
 function list(){
   const grid=panel.querySelector('.gpGrid');
   grid.innerHTML=slots.slice(0,count).map((s,i)=>{
     const me=spectator?i===first:i===player;
     const select=(label,key,items)=>`<select class="${key==='model'?'gpModel':''}" data-key="${key}" aria-label="P${i+1} ${label}">${choices(items,s[key])}</select>`;
     return `<div class="gpLine${me?' mine':''}" data-pos="${i}" style="--trim:${gpModels[s.model][2]}"><b>P${i+1}</b>
       ${select('车手','driver',gpDrivers.map((d,j)=>[j,d[1]]).filter(([j])=>!spectator&&me||j))}
       ${select('赛车','model',models.map(k=>[k,gpModels[k][0]+' · '+gpModels[k][1]]))}
       ${me&&!spectator?'<span>手动驾驶</span>':select('驾驶水平','pace',[[0,'入门'],[1,'标准'],[2,'高手']])+select('进攻倾向','attackLevel',[[0,'谨慎'],[1,'均衡'],[2,'积极']])}
       <button data-do="position" aria-pressed="${me}">${spectator?(me?'已选择':'跟随'):(me?'玩家':'我来开')}</button></div>`
   }).join('');
   panel.querySelector('.gpSummary').textContent=(spectator?'全员自动驾驶':'P'+(player+1)+' 出发')+'   /   '+(trackLength*laps/1000).toFixed(2)+' km';
 }
 function setup(){
   mode='setup';
   card('正赛设置',`<div class="gpSettings"><div class="gpMode"><button data-do="drive" aria-pressed="${!spectator}">亲自驾驶</button><button data-do="spectate" aria-pressed="${spectator}">观赛模式</button></div><label>参赛车辆<select id="gpCount">${choices([2,3,4,5].map(n=>[n,n+' 辆']),count)}</select></label>
     <label>正赛圈数<select id="gpLaps">${choices(distances.map(n=>[n,n+' 圈']),laps)}</select></label>
     <button data-do="shuffle">随机分配对手</button></div>
     <div class="gpLine gpHead"><div>顺位</div><div>车手</div><div>赛车 / 年份</div><div>驾驶水平</div><div>进攻倾向</div><div>${spectator?'首个镜头':'驾驶席'}</div></div>
     <div class="gpGrid"></div>
     <p class="gpNotes">${spectator?'所有车手自动完成暖胎圈、停车和正赛。自动导播会优先跟拍超车和近距离争夺。<br>按数字键选择对应发车位的车手，按 C 切换机位，按 O 切换自动导播，按 H 隐藏界面。':'点击「我来开」选择发车位。每位车手只能出场一次，同款赛车可以重复参赛。<br>暖胎圈按车距限制油门，请手动转向、制动并停进青色发车格。五盏红灯全部熄灭后，按 W 起步。'}</p>
     <footer><div class="gpSummary"></div><button data-do="back">${grandPrix?'返回比赛':'自由驾驶'}</button><button class="gpStart" data-do="start">${spectator?'开始观赛':grandPrix?'重新开始暖胎圈':'进入暖胎圈'}　→</button></footer>`);
   list();panel.querySelector('.gpStart').focus({preventScroll:true})
 }
 function open(){
   if(busy||mode||typeof switching!=='undefined'&&switching||options.inspect||options.watch||woodlandTrip||state.started&&!grandPrix)return;
   if(!slots)load();
   previousPause=options.paused;if(!previousPause)actions.pause();
   clearInput();setup()
 }
 function dismiss(){
   mode='';panel.hidden=true;hud.inert=false;hud.classList.remove('gpMenu');
   clearInput();dirty=snap=true;lastTime=acc=0
 }
 function exit(){
   if(old){
     raceCars.detach();grandPrix=null;mountCar(old.selection);
     dynamics=old.dynamics;state=dynamics.state;state.steeringMode=steeringMode;
     options.view=old.view;options.hud=old.hud;old=null
   }
   options.paused=false;dismiss()
 }
 function back(){
   if(mode==='results'){exit();return}
   if(grandPrix?.phase==='results'){results();return}
   dismiss();options.paused=previousPause
 }
 async function startRace(){
   if(busy)return;
   busy=true;const button=panel.querySelector('.gpStart');button.textContent='正在准备赛车…';button.disabled=true;
   const entries=slots.slice(0,count).map((s,i)=>({...s,player:!spectator&&i===player}));
   try{
     // Compact, single-file editions decode only requested cars.
     if(typeof loadCarData==='function')await Promise.all(entries.map(s=>loadCarData(carKeys.indexOf(s.model))));
     if(typeof prepareAudi==='function')await Promise.all(entries.map(s=>prepareAudi(s.model)));
     if(entries.some(e=>e.model==='w17'))await prepareW17();
     if(entries.some(e=>e.model==='mac26'))await prepareMAC26();
     if(entries.some(e=>e.model==='w14'))await prepareW14();
     if(entries.some(e=>e.model==='sf26'))await prepareSF26();
     if(entries.some(e=>e.model==='rb22'))await prepareRB22();
     if(entries.some(e=>e.model==='amr26'))await prepareAMR26();
     if(typeof prepareRB14==='function')
       await Promise.all(['rb14','rb14d'].filter(key=>entries.some(e=>e.model===key)).map(prepareRB14));
     const gp=makeGrandPrix(entries,laps,Math.floor(Math.random()*0x7fffffff));
     if(spectator){
       gp.me=gp.field[first];gp.state=gp.me.p;
       gp.cutAt=0;gp.shotPhase='ready';
       gp.auto=first===0
     }
     await raceCars.prepare(gp);
     old??={selection,dynamics,view:options.view,hud:options.hud};
     mountCar(carKeys.indexOf(gp.me.model));raceCars.attach(gp);
     grandPrix=gp;dynamics=gp;state=gp.state;state.steeringMode=steeringMode;
     options.view=spectator?2:1;options.hud=true;options.paused=true;
     if(spectator&&options.sound)audio.start();
     // Prepare the actual field behind the setup panel. This also decodes
     // the first engine while muted. Keep the race clock and input paused.
     snap=true;paint(0);
     await raceCars.finishLoading();
     options.paused=false;
     try{localStorage.setItem(settingKey,JSON.stringify({slots,count,laps,player}))}catch{}
     dismiss()
   }catch(e){
     console.error(e);button.disabled=false;button.textContent='重新加载赛车'
   }finally{busy=false}
 }
 function movePlayer(n){
   if(player===n)return;
   [slots[player],slots[n]]=[slots[n],slots[player]];player=n
 }
 panel.onchange=e=>{
   const el=e.target;
   if(busy||mode!=='setup')return;
   if(el.id==='gpCount'){count=+el.value;if(player>=count){if(spectator)player=count-1;else movePlayer(count-1)}if(first>=count)first=0}
   else if(el.id==='gpLaps')laps=+el.value;
   else{
     const index=+el.closest('.gpLine').dataset.pos,key=el.dataset.key;
     const value=key==='model'?el.value:+el.value;
     if(key==='driver'){
       const other=slots.findIndex(s=>s.driver===value);
       if(other>=0){
         const prev=slots[index].driver;
         slots[other].driver=prev||gpDrivers.findIndex((d,j)=>j&&!slots.some(s=>s.driver===j))
       }
     }
     slots[index][key]=value
   }
   list()
 };
 panel.onclick=e=>{
   if(busy)return;
   switch(e.target.dataset.do){
     case 'spectate':case 'drive':{
       const next=e.target.dataset.do==='spectate';
       if(next===spectator)break;
       spectator=next;
       if(savedLineup)[slots,savedLineup]=[savedLineup,slots];
       else{
         savedLineup=slots;slots=slots.map(a=>({...a}));
         for(const a of slots)if(!a.driver)a.driver=gpDrivers.findIndex((d,j)=>j&&!slots.some(b=>b.driver===j))
       }
       if(!spectator){
         const own=slots.findIndex(s=>!s.driver);
         if(own>=0)player=own;
         if(player>=count)movePlayer(count-1)
       }
       if(first>=count)first=0;
       setup();break
     }
     case 'position':{
       const i=+e.target.closest('.gpLine').dataset.pos;
       if(spectator)first=i;else movePlayer(i);
       list();break
     }
     case 'shuffle':{
       const pool=gpDrivers.map((d,i)=>i).filter(i=>i&&(spectator||i!==slots[player].driver));
       for(let i=0;i<5;i++)if(spectator||i!==player){
         slots[i].driver=pool.splice(Math.floor(Math.random()*pool.length),1)[0];
         slots[i].model=models[Math.floor(Math.random()*models.length)]
       }
       list();break
     }
     case 'start':startRace();break;
     case 'back':back();break;
     case 'setup':setup();break;
     case 'exit':exit();break
   }
 };
 addEventListener('keydown',e=>{
   if(e.ctrlKey||e.metaKey||e.altKey)return;
   if(mode){
     e.stopImmediatePropagation();
     if(!busy&&!e.repeat&&e.code==='Escape'){e.preventDefault();back()}
   }else if(grandPrix?.spectating&&/^(Digit[1-5]|Numpad[1-5]|Key[COBRWASDX]|Arrow.*|Space|Shift.*)$/.test(e.code)){
     e.stopImmediatePropagation();e.preventDefault();
     if(e.repeat||options.paused)return;
     const gp=grandPrix;
     if(e.code==='KeyO'){gp.auto=!gp.auto;gp.shotPhase='';dirty=true}
     else if(e.code==='KeyC'){
       gp.auto=false;cut(gp,gp.me,views[(views.indexOf(options.view)+1)%views.length])
     }else if(/[1-5]$/.test(e.code))choose(+e.code.slice(-1)-1)
   }else if(e.code==='KeyJ'&&!e.repeat){
     e.preventDefault();open()
   }
 },true);
 function timer(t){
   const ms=Math.round(t*1000);
   return Math.floor(ms/60000)+':'+String(Math.floor(ms/1000)%60).padStart(2,'0')+'.'+String(ms%1000).padStart(3,'0')
 }
 function results(){
   const gp=grandPrix;
   mode='results';options.paused=true;clearInput();
   const winner=gp.order[0];
   card(gp.spectating?'正赛成绩':'正赛成绩　P'+(gp.order.indexOf(gp.me)+1),`<div class="gpResult gpHead"><div>名次</div><div>车手</div><div>赛车</div><div>比赛成绩</div><div>最快单圈</div></div>
     ${gp.order.map((a,i)=>`<div class="gpResult${a.player?' mine':''}"><b>P${i+1}</b><div>${gpDrivers[a.driver][1]}${a.player?' · 你':''}</div>
       <div>${gpModels[a.model][0]}</div><div>${!a.finish?'未完赛':!i?timer(a.finish):a.tour<winner.tour?'落后 '+(winner.tour-a.tour)+' 圈':'+'+(a.finish-winner.finish).toFixed(3)+' s'}</div>
       <div>${a.sessionBest?timer(a.sessionBest):'—'}</div></div>`).join('')}
     <p class="gpNotes">${gp.spectating?'冠军　'+gpDrivers[winner.driver][1]+'　 /　'+gpModels[winner.model][0]:'从 P'+(gp.me.index+1)+' 发车，完成 '+gp.me.tour+' 圈。暖胎圈不计入正赛成绩。'}</p>
     <footer><button data-do="exit">自由驾驶</button><button data-do="setup">调整阵容</button><button class="gpStart" data-do="start">再赛一场　→</button></footer>`);
   panel.querySelector('.gpStart').focus({preventScroll:true})
 }
 function write(el,str){if(el.textContent!==str)el.textContent=str}
 function hide(el,value){if(el.hidden!==value)el.hidden=value}
 const guideTitle=guide.querySelector('strong'),guideHint=guide.querySelector('span'),pitBoard=find('.pitBoard');
 function guidance(gp){
   const a=gp.me,p=a.p,remaining=trackLength+a.slot.s-a.s;
   let title='',hint='',warn=false;
   const lights=gp.phase==='lights',warm=gp.phase==='formation';
   hide(lamps,!lights);hide(dock,gp.spectating||!warm||a.parked||remaining>=170);
   if(gp.phase==='ready'){
     title='暖胎圈  ·  P'+(a.index+1)+' 起步';
     hint='W 出发　 A / D 转向　 S 制动　 C 切换视角'
   }else if(lights){
     for(let i=0;i<5;i++)lamps.children[i].classList.toggle('on',i<gp.lights);
     title='等待红灯熄灭';hint='保持停车，灯灭后按 W 起步'
   }else if(warm&&a.parked){
     title='发车格已停稳';hint='等待其他赛车就位　'+gp.field.filter(b=>b.parked).length+' / '+gp.field.length
   }else if(warm&&remaining<170){
     const dx=a.slot.d-p.d;
     const over=remaining< -1.08,near=Math.abs(remaining)<=1.08;
     const exact=Math.abs(dx)<.62;
     if(!gp.spectating)dock.firstElementChild.style.left=clamp(49-dx*16,0,98)+'%';
     warn=over||p.speed>Math.sqrt(7*Math.max(0,remaining))+1;
     title='P'+(a.index+1)+' '+(a.slot.d<0?'左侧':'右侧')+'　'+(near?'停车':(over?'驶过 ':'还剩 ')+Math.abs(remaining).toFixed(1)+' m');
     const lateral=exact?'位置正确':(dx>0?'向右 ':'向左 ')+Math.abs(dx).toFixed(1)+' m';
     hint=over?'按住 S 倒车，或按 R 重新驶入':near&&(!exact||Math.cos(p.yaw)<=.982)?lateral+'　R 重新驶入':
       lateral+'　'+(warn?'立即制动':near?'按 S 停稳':remaining<18?'轻点 W，按 S 停车':'驶入青色发车格')
   }else if(warm){
     const b=gp.field[a.index-1],gap=b?b.s-a.s:0;
     title='暖胎圈  ·  '+Math.max(0,remaining).toFixed(0)+' m';
     hint=b?(gap<0?'请让前车恢复顺位':gpDrivers[b.driver][0]+' 在前方 '+gap.toFixed(0)+' m'):'领跑车队　保持稳定车速';
     if(b&&gap<8&&p.speed>5){hint='注意前车，保持车距';warn=true}
     if(p.speed>31){hint='请减速，暖胎圈建议低于 105 km/h';warn=true}
     else if(gap>0&&gap<8&&p.speed<1.5)hint='等待前车出发，按住 W 跟车'
   }else if(gp.time<1.7){
     title='发车！';hint='W 加速'
   }else if(!p.pit.lane&&p.finishAge<3){
     title='上一圈　'+timer(p.lastLap);hint='最快圈　'+timer(p.best)
   }
   if(warm&&!a.parked&&a.index&&gp.field[a.index-1].s<=a.s&&remaining<170){
     title='请恢复暖胎圈顺位';hint='按 R 返回前车后方，再驶入自己的发车格';warn=true
   }
   if(!a.parked&&p.wrongWay&&(!warm||Math.abs(remaining)>35)){title='逆向行驶';hint='按 R 恢复车辆';warn=true}
   if(gp.notice>0&&!lights){title=gp.message;hint=''}
   if(gp.spectating){
     warn=false;
     title=lights?'等待红灯熄灭':(gp.auto?'自动导播':'手动镜头')+'　'+gpDrivers[a.driver][1]+'　·　'+names[options.view];
     hint=gp.notice>0?gp.message:'1–'+gp.field.length+' 选车手　 C 机位　 O 导播　 H 隐藏';
     if(gp.phase==='race'&&gp.time<1.6)title='正赛发车';
   }
   hide(guide,!title||!pitBoard.hidden&&gp.phase==='race');
   guide.classList.toggle('caution',warn);write(guideTitle,title);write(guideHint,hint)
 }
 // Only the lens and the detailed car rig change on a cut. Physics, input
 // ownership, starting numbers and the race clock stay with the field.
 const views=[1,0,2,4],names=['跟随','驾驶舱','赛道旁','','空中俯瞰'];
 function cut(gp,a,view){
   if(!a)return;
   if(a!==gp.me){
     gp.me=a;state=gp.state=a.p;
     mountCar(carKeys.indexOf(a.model));raceCars.attach(gp)
   }
   options.view=view;dirty=snap=true;
   gp.cutAt=gp.age;gp.shotPhase=gp.phase
 }
 function choose(i){
   const gp=grandPrix,a=gp?.field[i];
   if(!gp?.spectating||options.paused||!a||a.finish&&gp.time-a.finish>=4)return;
   gp.auto=false;cut(gp,a,options.view)
 }
 function direct(){
   const gp=grandPrix;
   if(options.paused||gp.phase==='results')return;
   const live=gp.order.filter(a=>!a.finish);
   if(!live.length)return;
   const changed=gp.shotPhase!==gp.phase,age=gp.age-gp.cutAt;
   if(gp.me.finish&&gp.time-gp.me.finish>1.5){
     cut(gp,live[0],gp.auto?2:options.view);return
   }
   if(!gp.auto||gp.me.finish)return;
   const leader=live[0];
   if(gp.phase==='lights'){
     if(changed)cut(gp,gp.field[Math.min(2,gp.field.length-1)],1);
     return
   }
   if(gp.phase==='ready'){if(changed)cut(gp,leader,2);return}
   if(gp.phase==='formation'){
     if(leader.s>trackLength-64){
       if(gp.me!==leader||options.view!==2)cut(gp,leader,2)
       return
     }
     if(changed||age>7){
       const shot=Math.floor(gp.age/7);
       cut(gp,gp.field[(shot+1)%gp.field.length],[4,0,1,2][shot%4])
     }
     return
   }
   if(changed){cut(gp,gp.me,0);return}
   // Hold the finish straight for the leader and then cover the next finisher.
   if(leader.tour===gp.laps-1&&gp.laps*trackLength-leader.s<160){
     if(gp.me!==leader||options.view!==2)cut(gp,leader,2);
     return
   }
   if(age<3.8)return;
   let battle=null,best=-Infinity;
   for(let i=1;i<live.length;i++){
     const front=live[i-1],chaser=live[i],gap=front.s-chaser.s;
     if(gap>36)continue;
     const closing=chaser.p.speed-front.p.speed;
     const score=36-gap+clamp(closing,-5,10)+8*Number(chaser.commit>0)+5*(chaser.p.drs||0);
     if(score>best){battle=chaser;best=score}
   }
   if(battle&&battle!==gp.me&&best>23){
     cut(gp,battle,battle.gap<7?4:0)
   }else if(age>7){
     const i=(live.indexOf(gp.me)+1)%live.length;
     const view=views[(views.indexOf(options.view)+1)%views.length];
     cut(gp,battle||live[i],view)
   }
 }
 rows.forEach((row,i)=>row.onclick=()=>{if(grandPrix?.spectating)choose(grandPrix.order[i]?.index)});
 const marker=vec();
 function draw(){
   const gp=grandPrix;
   hud.classList.toggle('gpTv',!!gp?.spectating);
   if(!gp){
     if(hud.classList.contains('gpActive')){
       hud.classList.remove('gpActive');controls.hidden=true;
       for(const pin of pins)pin.style.display='none'
     }
     return
   }
   if(!hud.classList.contains('gpActive'))hud.classList.add('gpActive');
   if(gp.phase==='results'&&!mode){results();return}
   hide(controls,options.paused||!options.hud);
   if(controls.hidden)return;
   const {order,me,phase}=gp,racing=phase==='race',place=order.indexOf(me);
   write(top.firstElementChild,'P'+(place+1)+' / '+order.length);
   write(top.lastElementChild,racing?'L'+state.lap+'/'+gp.laps+'  '+timer(state.lapTime):phase==='ready'?'准备出发':phase==='lights'?'正赛发车':'暖胎圈');
   // Move labels on their own layers. Reading the HUD's inline CSS size
   // preserves its scale on Retina screens without forcing layout.
   const width=parseFloat(hud.style.width)*.01,height=parseFloat(hud.style.height)*.01;
   const labels=[];let activeTags=0;
   for(let i=0;i<5;i++){
     const row=rows[i],pin=pins[i],tag=tags[i],a=order[i];
     hide(row,!a);pin.style.display=!a||a===me||a.finish?'none':'';
     if(!a)continue;
     const p=a.p,trim=gpModels[a.model][2],code=gpDrivers[a.driver][0];
     if(row.trim!==trim){
       row.trim=trim;row.style.setProperty('--trim',trim);tag.style.setProperty('--trim',trim);pin.setAttribute('fill',trim)
     }
     row.classList.toggle('mine',a===me);
     const diff=Math.round(a.s-me.s);
     const text=a.finish?'完赛':a.parked?'就位':a===me?(gp.spectating?'跟拍':'你'):!racing?'P'+(a.index+1):
         (diff>0?'+':'')+diff+' m';
     const data=[String(i+1),gp.spectating?'['+(a.index+1)+'] '+code:code,a.model==='mp421'?'MP4-21':a.model.toUpperCase(),text];
     for(let j=0;j<4;j++)write(row.children[j],data[j]);
     if(a===me||a.finish)continue;
     const [x,z]=hud.racePoint(p.x,p.z);
     const px=Math.round(x*32)/32,pz=Math.round(z*32)/32;
     if(px!==pin.px){pin.px=px;pin.setAttribute('cx',px)}
     if(pz!==pin.pz){pin.pz=pz;pin.setAttribute('cy',pz)}
     if(options.view===2||Math.abs(relative(p.s-state.s))>82||phase==='lights')continue;
     marker.set(p.x,p.y+1.43,p.z).project(camera);
     const u=(marker.x+1)*50,v=(1-marker.y)*50;
     if(marker.z>1||marker.z< -1||u<5||u>95||v<12||v>78||u<22&&v<31||u>77&&v<18)continue;
     if(labels.some(([x,y])=>Math.abs(x-u)<6&&Math.abs(y-v)<4))continue;
     labels.push([u,v]);activeTags|=1<<i;
     tag.style.transform='translate3d('+(u*width).toFixed(2)+'px,'+(v*height).toFixed(2)+'px,0) translate(-50%,-100%)';
     write(tag,'P'+(i+1)+'  '+code+(p.drs>.5?' · DRS':''))
   }
   for(let i=0;i<tags.length;i++)hide(tags[i],!(activeTags&(1<<i)));
   guidance(gp)
 }
 return {open,draw,direct}
})();
if(rb14Duel?.[2]==='race')raceUI.open();
if(location.hash==='#spectate'||rb14Duel?.[2]==='spectate'){
 raceUI.open();
 document.querySelector('#gpPanel [data-do="spectate"]')?.click()
}
