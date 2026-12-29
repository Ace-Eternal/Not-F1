'use strict';
const byID=id=>document.getElementById(id);
const views={
  head:[
    ['Portrait','前侧','银石首跑的白色头盔带有蓝色顶部图案。33 号采用赛季常规深蓝红色头盔。'],
    ['Helmet','正面','两面护目镜都印有 Red Bull、Aston Martin 和 Mobil 1。两侧还能看到支点和防撕膜固定柱。'],
    ['HelmetL','左侧','两顶头盔的公牛都朝向前方。下缘分别带有车手姓氏和 Arai 标记。'],
    ['HelmetR','右侧','观察可单独辨认的侧面公牛、HANS 锚点和镜片固定螺丝。'],
    ['Crown','顶部','3 号的蓝色区域内填入澳大利亚俚语，33 号顶部为红色狮子和白色个人标记。'],
    ['HelmetRear','后部','白色 3 号下方绘有蜜獾。33 号使用两道分开的红色数字和银色收尾线条。']
  ],
  driver:[
    ['Eye','仪表','驾驶员眼点','从两只手套之间观察方向盘，视线经过控制器上方的 Aston Martin 字样。'],
    ['Hands','双手','握把与袖口','手指分别包住弯曲握把，虎口留出拇指滚轮的空间。袖口沿手腕转动。'],
    ['LeftLock','左转','左转极限','前轮收到 −18° 转向指令。方向盘向左转动约 89.8°，右臂抬起，左臂收回。'],
    ['RightLock','右转','右转极限','前轮收到 +18° 转向指令。方向盘向右转动约 89.8°，左臂抬起，右臂收回。'],
    ['Grip','手套','手背印花','根据 2018 年 Puma 手套绘制 TAG Heuer、Esso、白色标记和橙红色包边。'],
    ['Gauntlet','袖口','加长护腕','手背和护腕分别展开纹理，布料的接缝随腕部姿态变化。']
  ],
  wheel:[
    ['Wheel','正面','五组旋钮','轮胎、能量、燃油、显示和发动机模式旋钮位于主屏幕下方。左右两侧各保留两只带数字的滚轮。'],
    ['Oblique','斜侧','复合材料外壳','哑光按键面板嵌入碳纤维外壳，圆弧形上沿印有 Aston Martin。'],
    ['Macro','旋钮','机械刻度','每组选择器都有单独的滚花外缘、颜色标记和数字刻度。'],
    ['Reverse','背面','三对拨片','轮毂中央为转向柱快拆接头，左右两侧从上至下依次安装 DRS、换挡和离合拨片。'],
    ['Release','握持','食指准备换挡','从方向盘背面查看右手食指与拨片的位置。'],
    ['Pull','升挡','向后拉动换挡拨片','食指沿换挡拨片的弧线弯曲，其他手指仍然握住方向盘。'],
    ['Reach','DRS','上方的 DRS 拨片','右手食指离开换挡拨片，向上移动约 30 毫米，触及单独的 DRS 拨片。'],
    ['Clutch','离合','起步时的离合拨片','两只下方拨片向握把靠近，触点贴近手套小指。']
  ],
  gear:[
    ['Halo','头部保护','Halo 与头枕','观察钛合金保护结构、头盔冠部和座舱边沿之间的相对高度。'],
    ['Frame','正前方','中央立柱','从车头正面观看，Halo 中央立柱挡住护目镜中心。'],
    ['Elevation','侧视','侧面视线','观察驾驶员坐姿、侧面头枕和车镜的高度。'],
    ['Top','俯视','头盔与双臂','左侧为电源与灭火开关，右侧为饮水软管。'],
    ['Seat','座舱','舱沿与姓名标记','观察左右车镜之间的座舱开口、头盔与驾驶员姓名标记。'],
    ['Empty','空座','碳纤维内衬','隐藏车手后，可以观察原车座椅、两侧衬垫和壁板。'],
    ['Harness','安全带','车手固定装置','独立查看赛车服、肩带、腰带、金属调节件与中央快拆扣。'],
    ['Card','线路图','左侧线路图','座椅左侧贴纸使用 Vale Dourado 赛道的实际中心线。'],
    ['Cutoff','电源','电源和灭火装置','留意两只电源开关与红色灭火器按钮。']
  ]
};
const state={head:0,driver:0,wheel:0,gear:0};
let car='RB14D';
function plate(id,model,view,caption){
  const anchor=byID(id),src='checks/'+model+'-'+view+'.png';
  let img=anchor.firstElementChild;
  if(!img){img=document.createElement('img');anchor.append(img)}
  img.alt=(model==='RB14D'?'3 号':'33 号')+' · '+caption;
  anchor.href=src;img.src=src
}
const parts=[
 ['DIFF · 差速器','左上方滚轮用于调整差速器。',[[100,126,49]]],
 ['N · 空挡','绿色按键让变速箱进入空挡。',[[181,126,67]]],
 ['−10 / +1 · 调整数值','成对的白色按键用于向下或向上调整已选参数。',[[246,157,54],[713,157,54]]],
 ['RADIO · 无线电','车手按下左侧红色按键与工程师通话。',[[277,238,53]]],
 ['BBAL · 制动分配','左侧拇指滚轮调整前后轮制动力分配。',[[229,323,53]]],
 ['DRINK · 饮水','启动小型水泵，通过软管供水。',[[298,402,54]]],
 ['BB− / BB+ · 制动微调','左右两枚浅蓝色按键也能调整制动力分配。',[[298,349,54],[662,349,54]]],
 ['TYRE · 轮胎工况','根据轮胎所处的使用阶段调整相关设定。',[[400,393,135]]],
 ['CHARGE · 能量管理','改变混动系统充电和放电的策略。',[[560,393,134]]],
 ['FUEL · 燃油','底部白色标记的旋钮用于选择燃油混合设定。',[[354,506,112]]],
 ['DISP · 显示页面','切换轮胎、燃油或制动等仪表页面。',[[480,487,125]]],
 ['MODE · 发动机模式','右下方粉色标记的旋钮选择发动机工作模式。',[[606,506,111]]],
 ['REV · 黄色按键','实拍图可确认按键标记。其具体功能尚无足够公开证据。',[[662,401,54]]],
 ['MID · 弯中差速器','右侧拇指滚轮调整弯道中段的差速器设定。',[[730,323,54]]],
 ['FAIL · 故障保护','橙色按键用于启用保护设定。',[[683,238,54]]],
 ['PIT · 维修区限速','右上方红色按键控制维修区限速器。',[[779,126,67]]],
 ['PC · 维修区确认','确认收到车队信息，省去一次语音回复。',[[857,190,53]]],
 ['TORQ · 扭矩','右上方滚轮用于调整扭矩设定。',[[860,126,49]]]
];
function markPart(){
  const value=byID('choosePart').value;
  const reticle=byID('reticle');reticle.replaceChildren();
  const active=views.wheel[state.wheel][0]==='Wheel';
  byID('instrumentData').hidden=!active;
  reticle.hidden=!active||value==='';
  byID('partCaption').textContent=value===''?'使用左右箭头或下拉菜单查看 18 组控制器。':parts[+value][1];
  if(reticle.hidden)return;
  for(const [x,y,size] of parts[+value][2]){
    const i=document.createElement('i');
    i.style.setProperty('--x',(x/9.6)+'%');i.style.setProperty('--y',(y/6.715)+'%');
    i.style.setProperty('--size',(size/9.6)+'%');
    reticle.append(i)
  }
}
const chooser=byID('choosePart');
parts.forEach(([title],i)=>chooser.add(new Option(String(i+1).padStart(2,'0')+'   '+title,String(i))));
chooser.onchange=markPart;
for(const d of [-1,1])byID(d<0?'prevPart':'nextPart').onclick=()=>{
  const v=chooser.value===''?(d===1?-1:0):+chooser.value;
  chooser.value=String((v+d+parts.length)%parts.length);markPart()
};
function changeTravel(){
  const value=byID('stroke').value;
  byID('ghost').style.setProperty('--travel',value+'%');
  byID('stroke').setAttribute('aria-valuetext','自然握持画面占 '+value+'%')
}
function compare(view){
  const active=['Pull','Reach','Clutch'].includes(view);
  const holder=byID('ghost');
  holder.hidden=byID('motionCompare').hidden=!active;
  if(active){
    let old=holder.firstElementChild;
    if(!old){old=document.createElement('img');old.alt='';holder.append(old)}
    old.src='checks/'+car+'-Release.png';
    byID('stroke').value=0;
    byID('poseName').textContent=({Pull:'升挡',Reach:'DRS',Clutch:'离合'})[view];
    changeTravel()
  }
}
byID('stroke').oninput=changeTravel;
function update(section){
  const i=state[section], [view,title,desc,caption]=views[section][i];
  if(section==='head'){
    plate('camo','RB14D',view,title);plate('race','RB14',view,title);
    byID('headCaption').textContent=desc
  }else{
    plate(section+'View',car,view,title);
    if(section==='wheel'){markPart();compare(view)}
    byID(section+'Title').textContent=desc;
    byID(section+'Caption').textContent=caption
  }
  Array.from(byID(section+'Choices').children).forEach((b,j)=>b.setAttribute('aria-pressed',j===i))
}
function choose(){
  car=location.hash.toLowerCase()==='#rb14'?'RB14':'RB14D';
  document.body.classList.toggle('race',car==='RB14');
  document.querySelectorAll('[data-id]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.id===car));
  byID('driverName').textContent=car==='RB14D'?'3   /   DANIEL RICCIARDO':'33   /   MAX VERSTAPPEN';
  byID('alternate').textContent=car==='RB14D'?'切换至 33 号':'切换至 3 号';
  byID('drive').href='../../index.html#'+car.toLowerCase()+'-cockpit';
  byID('blend').href='../'+car+'.blend';
  Object.keys(views).forEach(update)
}
for(const [k,items] of Object.entries(views)){
  const parent=byID(k+'Choices');
  for(const [j,item] of items.entries()){
    const b=document.createElement('button');b.textContent=item[1];
    b.onclick=()=>{state[k]=j;update(k)};
    parent.append(b)
  }
}
document.querySelectorAll('[data-id]').forEach(b=>b.onclick=()=>{
 location.hash=b.dataset.id.toLowerCase();
 byID('cockpit').scrollIntoView({block:'start'})
});
byID('alternate').onclick=()=>{location.hash=car==='RB14D'?'rb14':'rb14d'};
byID('backTop').onclick=()=>window.scrollTo(0,0);
window.addEventListener('hashchange',choose);choose();

