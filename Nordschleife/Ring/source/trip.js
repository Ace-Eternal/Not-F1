function makeHUD(){
 const map=el('minimap'),ctx=map.getContext('2d'),outline=shapeMap();
 const k=Math.min((map.width-40)/outline.width,(map.height-40)/outline.height);
 const convert=([x,z])=>[(map.width-outline.width*k)*.5+k*(x-outline.left),(map.height-outline.height*k)*.5+k*(z-outline.top)];
 const coords=outline.points.map(convert);
 const trace=new Path2D();
 for(const [x,y] of coords)trace.lineTo(x,y);
 ctx.lineCap='round';ctx.lineJoin='round';
 const base=document.createElement('canvas');base.width=map.width;base.height=map.height;
 const paint=base.getContext('2d');paint.lineCap=paint.lineJoin='round';
 paint.strokeStyle='#071111ee';paint.lineWidth=10;paint.stroke(trace);
 paint.strokeStyle='#f0f6e6c0';paint.lineWidth=5.6;paint.stroke(trace);
 const [a,b]=coords[0];
 paint.fillStyle='#fff';paint.fillRect(a-5,b-5,10,10);
 let lastMap=-1;
 function drawMap(p,ms){
    if(ms-lastMap<38&&!dirty)return;
    lastMap=ms;
    ctx.clearRect(0,0,map.width,map.height);ctx.drawImage(base,0,0);
    const at=clamp(Math.round(p.s/8),0,coords.length-1);
    ctx.beginPath();
    const start=run.timing?0:Math.min(at,Math.floor(run.spawn/8));
    for(let i=start;i<=at;i++)ctx.lineTo(...coords[i]);
    ctx.lineWidth=5.2;ctx.strokeStyle='#dfff78';ctx.stroke();
    const [x,y]=convert([p.x,p.z]);
    ctx.beginPath();ctx.arc(x,y,9.5,0,Math.PI*2);ctx.fillStyle='#d9ff69';ctx.fill();ctx.strokeStyle='#101b17';ctx.lineWidth=4;ctx.stroke();
 }
 const labels={grass:'草地',asphalt:'沥青',kerb:'路肩',concrete:'混凝土'};
 const text=(id,v)=>{const item=el(id);if(item.textContent!==v)item.textContent=v};
 text('carName',carMeta[1]+' · '+carMeta[2]);
 let latest=0;
 return (v,ms)=>{
   if(!options.hud||ms-latest<18&&!dirty)return;
   latest=ms;drawMap(v,ms);
   text('speed',String(Math.round(Math.abs(v.speed)*3.6)));text('gear',v.started?(v.gear<0?'R':String(v.gear)):'N');
   text('camName',padNames[options.view]);
   text('elapsed',fmt(run.timing?run.elapsed:0));
   text('remaining',(v.s/1000).toFixed(2)+' km');
   text('mode',options.watch?'示范驾驶':!run.timing?'分段练习':'第 '+run.lap+' 圈'+(assist?'　辅助':''));
   text('personal',run.timing&&!run.valid&&!options.watch?'本圈无效':'最佳 '+(run.best?fmt(run.best):'—'));
   text('bank','横坡 '+(Math.abs(v.bank)*180/Math.PI).toFixed(1)+'°');
   text('material',labels[v.material]??'沥青');
   text('zone',sectorList[activeSector(v.s)].name);
   el('rev').style.transform='scaleX('+clamp(v.rpm/dynamics.chassis.limitRPM,0,1)+')';
   el('gas').style.width=Math.round(v.throttle*100)+'%';el('brake').style.width=Math.round(v.brake*100)+'%';
   el('timeBar').style.width=clamp(v.s/trackLength*100,0,100)+'%';
   el('pilot').hidden=v.started||options.watch;
   let msg=ms<helpUntil?help:'';
   if(v.rail||v.impact>.34)msg='碰到护栏　·　R 复位';
   else if(v.wrongWay)msg='逆向行驶';
   else if(v.offWheels===4)msg='驶离赛道　·　R 复位';
   else if(!msg&&run.showTime>0&&run.last)msg='第 '+(run.lap-1)+' 圈　'+fmt(run.last)+(run.record?'　·　个人最佳':run.lastValid?'':'　·　未计入最佳');
   else if(!msg&&v.started&&!assist&&!options.watch&&v.speed>guide.at(v.s+4).speed+2)msg='减速　·　S';
   else if(!msg&&!options.watch&&v.started&&v.s>=K.joints[0]-38&&v.s<K.joints[0]-4)msg='靠左进入混凝土槽';
   if(touchLayout.matches)msg=msg.replace('R 复位','暂停可复位').replace('减速　·　S','请制动');
   el('hint').hidden=!msg;text('hint',msg);
 };
}
