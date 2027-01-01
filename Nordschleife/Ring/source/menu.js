// Clockwise circuit locations use the same survey station as the tyres.
// A section spawn is a practice start, the next passage of T13 begins timing.
const ringQuery=new URLSearchParams(location.search);
let sectorList=[];
function nearSector(s){
 let i=0;
 while(i+1<sectorList.length&&s>=sectorList[i+1].s)i++;
 return i;
}
// The last label marks the approach to the same T13 line. A practice
// start is deliberately before a corner, so name the requested turn.
function activeSector(s){
 const at=nearSector(s);
 if(!run.timing&&s>=run.spawn-.1){
   const index=sectorList.findIndex(t=>t.spawn===run.spawn);
   if(index>0&&s<sectorList[index].s)return index;
 }
 return at===sectorList.length-1?0:at;
}
function slug(s){
 return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss').replace(/[^a-z0-9]+/g,'-');
}
function initialPoint(){
 const id=slug(ringQuery.get('section')||'t13');
 const where=sectorList.find(p=>slug(p.name)===id)||sectorList[0];
 const amount=Number(ringQuery.get('m'));
 return {s:ringQuery.has('m')&&isFinite(amount)?wrapStation(amount):where.spawn,where};
}
function shapeMap(){
 const points=guide.path.filter((p,i)=>i%8===0).map(p=>[p.x,p.z]);
 const x=points.map(p=>p[0]),y=points.map(p=>p[1]);
 const left=Math.min(...x),top=Math.min(...y),width=Math.max(...x)-left,height=Math.max(...y)-top;
 return {points,left,top,width,height};
}
function getCourseMarkup(){
 const map=shapeMap(),path=map.points.map(x=>x.map(v=>v.toFixed(1)).join(',')).join(' ');
 const sel=activeSector(state.s);
 const p=guide.at(state.s);
 const items=sectorList.slice(0,-1).map(({s,name},i)=>{
   const pos=guide.at(s);
   const key=(s*.001).toFixed(2);
   return '<button data-do="sector-'+i+'" data-id="'+i+'" title="从 '+name+' 附近出发" data-x="'+pos.x+'" data-y="'+pos.z+'" aria-current="'+(sel===i)+'"><span>'+name+'</span><b>'+key+'</b></button>';
 }).join('');
 return '<div class="routeLayout"><div class="routeSide">'+
  '<svg viewBox="'+[map.left-230,map.top-230,map.width+460,map.height+460].join(' ')+'" role="img" aria-label="北环全程平面图">'+
  '<polyline points="'+path+'" stroke="#adb7b0" stroke-width="43" fill="none" stroke-linejoin="round"/>'+
  '<circle fill="#fff" stroke="#101513" stroke-width="40" cx="'+p.x+'" cy="'+p.z+'" r="102"/>'+
  '<circle fill="none" stroke="#dcfc69" stroke-width="52" id="destination" cx="'+p.x+'" cy="'+p.z+'" r="154"/>'+
  '</svg><p id="stopName">'+sectorList[sel].name+'</p><small>20.832 km　·　顺时针</small>'+
  '<p>选择 T13 从起点计圈。其他路段从弯前出发，正向通过 T13 后开启完整计时。</p>'+
  '<div class="actions">'+b('return','返回')+b('sector-0','T13 起步','primary')+'</div></div>'+
  '<div><div class="routeHead"><span>进入路段</span><span>里程　km</span></div><div class="sectorRows">'+items+'</div></div></div>';
}
function menu(page='pause'){
  if(switching)return;
  syncPaused(true);
  const body=el('panelBody'),title=el('panelTitle'),sheet=el('sheet');
  sheet.hidden=false;sheet.dataset.kind=page;
  if(page==='sectors'){
    title.textContent='选择路段';
    body.innerHTML=getCourseMarkup();
    const pin=el('destination'),subtitle=el('stopName');
    function preview(){
      pin.setAttribute('cx',this.dataset.x);pin.setAttribute('cy',this.dataset.y);
      subtitle.textContent=sectorList[Number(this.dataset.id)].name;
    }
    for(const row of body.querySelectorAll('.sectorRows button')){
      row.addEventListener('pointerenter',preview);
      row.addEventListener('focus',preview);
    }
    const current=body.querySelector('[aria-current=true]');
    if(current){
       current.parentNode.scrollTop=current.offsetTop-current.parentNode.offsetTop-52;
       if(!touchLayout.matches)current.focus({preventScroll:true});
    }
  }else if(page==='cars'){
    title.textContent='选择赛车';
    body.innerHTML='<p>选择其他赛车会重新驶入当前出发路段。</p><div id="cars">'+catalog.map(([key,brand,name,year])=>
       b('car:'+key,'<small>'+brand+'　'+year+'</small><strong>'+name+'</strong>',key===model?'active':'')
      ).join('')+'</div><div class="actions">'+b('return','返回')+'<a href="../Garage/index.html#nordschleife">打开车库</a></div>';
  }else{
    title.textContent=options.watch?'示范暂停':'暂停';
    const km=(state.s*.001).toFixed(2);
    const lap=run.last?'　·　上一圈 '+fmt(run.last):'';
    body.innerHTML='<p class="location">'+sectorList[activeSector(state.s)].name+'　·　'+km+' / 20.832 km'+lap+'</p>'+
    '<p class="keyHelp">W 加速，S 制动，停稳后按住 S 倒车。A / D 或方向键转向，空格为手刹。Shift 与 X 沿用车型控制。</p>'+
    '<p class="keyHelp">C 切换跟车、驾驶舱、场边和俯视机位。驾驶舱内可按 Q / E 或拖动环顾，按住 Z 查看仪表。</p>'+
    '<p class="touchHelp">左手转向，右手加速或制动，停稳后按住制动倒车。</p>'+
    '<div id="settings">'+b('sectors','<kbd>N</kbd>选择路段')+b('photo','<kbd>J</kbd>赛道摄影')+
    b('brake','<kbd>G</kbd>制动辅助<b>'+(assist?'开':'关')+'</b>')+b('line','<kbd>L</kbd>参考线<b>'+(lineOn?'开':'关')+'</b>')+
    b('audio','<kbd>M</kbd>声音<b>'+(options.sound?'开':'关')+'</b>')+b('graphics','<kbd>K</kbd>画质<b>'+['流畅','均衡','摄影'][quality]+'</b>')+
    b('steer','转向响应<b>'+['柔和','标准','直接'][speedProfile]+'</b>')+b('fullscreen','<kbd>F</kbd>全屏')+
    '</div><p class="policy">按车型与制动辅助分别保存最佳成绩。中途起步、跳过计时点、逆行、四轮出界和示范驾驶均不能刷新纪录。</p>'+
    '<div class="actions">'+b('resume','Esc　继续','primary')+b('reset','R　重置')+b('cars','V　选车')+b('auto',options.watch?'O　切回手动':'O　示范驾驶')+'</div>'+
    '<p class="mini">H 隐藏仪表　·　<a href="../Play/Karussell.html#'+model+(options.view===1?'-cockpit':'-chase')+'">练习大回旋弯</a>　·　<a href="../Nordschleife/Ring/index.html">查看全圈</a>　·　<a href="'+toVale()+'">Vale Dourado</a>　·　<a href="../Nordschleife/Ring/README.md">资料与署名</a></p>';
  }
  if(touchLayout.matches){
    for(const btn of body.querySelectorAll('.actions button'))btn.textContent=btn.textContent.replace(/^(Esc|[VOR])　/,'');
  }else if(page!=='sectors'){
    (body.querySelector('button.primary')||body.querySelector('button'))?.focus({preventScroll:true});
  }
  sheet.querySelector('.panel').scrollTop=0;
}
function driveFrom(i){
  const sector=sectorList[i];
  const url=new URL(location.href);url.searchParams.delete('m');
  if(i===0)url.searchParams.delete('section');else url.searchParams.set('section',slug(sector.name));
  url.hash=model;
  try{history.replaceState(null,'',url)}catch{}
  restart(false,sector.spawn);
  note(sector.name+'　·　'+(i===0?'完整计圈':'分段练习'),2.55)
}
