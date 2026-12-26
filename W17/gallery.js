// 2026-12-26 · Codex。使用普通脚本和相对路径，支持直接打开本地文件。
'use strict';
const byId=id=>document.getElementById(id);
const icon=id=>'<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
const preview=(key,ext='png')=>'previews/'+key+'.'+ext;
const picture=(key,title,caption,ext)=>({src:preview(key,ext),title,caption});
const cover=[
 ['Hero','左前视角'],['Left','左侧面'],['Right','右侧面'],['Ground','低机位'],['Tail','右后视角'],['Top','俯视图'],['ActiveTrackside','转向姿态']
].map(([key,name])=>picture(key,name));
const parts={
 '轮组与制动':[
  ['Rim','七辐轮辋','沿用原轮辋，分离胎体、气门嘴和中心锁。'],
  ['Tyre','胎肩与磨耗孔','连续胎冠过渡到胎肩，胎面带有沿滚动方向的磨痕。'],
  ['Lock','中心锁','锁齿、保险销和空心轮轴分层装配。'],
  ['Brake','卸下左前轮','车轮沿轴线移出，碳纤维制动罩保留在转向节上。'],
  ['Service','罩内机构','隐藏罩壳，查看浮动连接、刹车盘与固定卡钳。'],
  ['Suspension','悬挂与前轮','转向主销、外倾轴和滚动轴分别控制。']
 ],
 '驾驶舱':[
  ['Driver','车手视点','方向盘、拨片、换挡灯和原有按钮标识。'],
  ['Helmet','头盔与面罩','浅蓝壳体、蓝色镀膜和独立面罩锁点。'],
  ['Halo','座舱保护结构','保留原始标识和座舱边缘的碳纤维层。'],
  ['Controls','仪表与旋钮','近看方向盘面板、碳板与两侧握把。'],
  ['ActiveDriver','转向与升挡','双手随转向盘运动，右手食指拉动拨片。'],
  ['Deck','驾驶舱俯视','从上方核对头盔、双肩、进气口与车身的相对位置。']
 ],
 '车身与翼片':[
  ['Front','前翼','左右翼片各自沿斜轴转动，贴花跟随翼面。'],
  ['Inlet','侧箱进气口','银黑分界沿侧箱转折，青绿色线条连接肩部。'],
  ['Shoulder','发动机罩','原有星纹、63 号和赞助标识保持原位置。'],
  ['RearWing','后翼','上翼片、执行叉和端板灯组独立装配。'],
  ['Outlet','排气与警示灯','尾管内壁、热变色接缝和中央环形灯珠。'],
  ['Rear','扩散器上方','观察悬挂、尾部支架及两侧端板。']
 ]
};
const drive=[
 ['Straight','直道加速','按住 W 加速。直线车速达到 120 km/h 且满足油门条件后，按住 Shift 开翼，按 X 调用额外电力。'],
 ['Studio','摄影棚','按 P 进入看车模式，L 切换布光，拖动旋转，滚轮变焦。'],
 ['Grid','发车格','同一辆赛车在赛道自然光下的银黑分区和轮胎侧壁。'],
 ['Cockpit','驾驶舱','按 C 切换第一人称。屏幕实时显示挡位、速度、能量与转速。'],
 ['MirrorL','左后视镜','第一人称下按 Q 向左看，镜中可见护墙与后轮。'],
 ['MirrorR','右后视镜','第一人称下按 E 向右看，镜面按车手位置和法线计算反射。'],
 ['Service','进站换胎','起步前按 B 进入练习，按住 W 跟随辅助线驶入车位。'],
 ['Duel','双车同场','按 J 进入正赛，玩家和电脑可同时选择 W17。']
].map(([key,title,caption])=>picture('Game'+key,title,caption,'jpg'));
function choose(node,index){
 Array.from(node.children).forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)));
}
function tabs(node,labels,select,initial=0){
 node.replaceChildren();
 labels.forEach((label,i)=>{
  const b=document.createElement('button');
  b.textContent=label;b.type='button';b.setAttribute('aria-label',label);
  b.onclick=()=>{choose(node,i);select(i)};
  node.append(b)
 });
 choose(node,initial);
}
function swipe(node,fn){
 let from=null;
 node.addEventListener('touchstart',e=>{from=e.touches.length===1?e.touches[0]:null},{passive:true});
 node.addEventListener('touchend',e=>{
   if(!from||e.touches.length)return;
   const dx=e.changedTouches[0].clientX-from.clientX,dy=e.changedTouches[0].clientY-from.clientY;
   if(Math.abs(dx)>54&&Math.abs(dx)>1.4*Math.abs(dy))fn(dx<0?1:-1);
   from=null
 },{passive:true});
}
const viewer=byId('viewer');
let sequence=[],current=0;
function show(list,index){
 sequence=list;current=(index+list.length)%list.length;
 const shot=list[current];
 byId('zoomTitle').textContent=(current+1)+' / '+list.length+'　'+shot.title;
 byId('full').src=shot.src;byId('full').alt=shot.title;
 byId('original').href=shot.src;
 if(!viewer.open)viewer.showModal();
}
byId('close').onclick=()=>viewer.close();
byId('back').onclick=()=>show(sequence,current-1);
byId('forward').onclick=()=>show(sequence,current+1);
swipe(byId('full'),d=>show(sequence,current+d));
let heroIndex=0;
function heroAt(index){
 heroIndex=(index+cover.length)%cover.length;
 const shot=cover[heroIndex];
 byId('hero').src=shot.src;byId('hero').alt='W17 · '+shot.title;
 byId('count').textContent=String(heroIndex+1).padStart(2,'0')+' / '+String(cover.length).padStart(2,'0');
 byId('shotLabel').textContent=shot.title;
 choose(byId('rail'),heroIndex);
}
tabs(byId('rail'),cover.map(x=>x.title),heroAt);
Array.from(byId('rail').children).forEach(b=>{b.title=b.textContent;b.textContent=''});
byId('heroPrev').onclick=()=>heroAt(heroIndex-1);
byId('heroNext').onclick=()=>heroAt(heroIndex+1);
byId('heroOpen').onclick=byId('heroZoom').onclick=()=>show(cover,heroIndex);
swipe(byId('hero'),d=>heroAt(heroIndex+d));
document.addEventListener('keydown',e=>{
 if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
 const d=e.key==='ArrowRight'?1:-1;
 if(viewer.open){e.preventDefault();show(sequence,current+d)}
 else if(e.target.tagName!=='INPUT'&&byId('hero').getBoundingClientRect().bottom>0){e.preventDefault();heroAt(heroIndex+d)}
});
const titles={Hero:'左前方',Left:'左侧',Right:'右前方',Wheel:'前轮',Cockpit:'驾驶舱',Front:'前翼',Rear:'后翼',Tail:'尾部',RearWing:'后翼',Driver:'方向盘',Trackside:'转向',Shoulder:'肩线'};
const modes=[
 ['Cycles 渲染','原版','重制',['Hero','Right','Wheel','Cockpit','Tail'],'原车与重制版均使用同一套正交机位、四盏柔光灯和 AgX 曝光。'],
 ['游戏实拍','原版','重制',['Hero','Left','Right','Wheel','Cockpit','Front','Rear','Tail'],'使用相同的看车镜头参数，离线实拍 1600 × 900。'],
 ['机构动作','中立','动作',['Front','RearWing','Driver','Trackside'],'转角 13°，前翼打开 8°，后翼打开 16°，右侧升挡拨片拉到底。'],
 ['灯光变化','原灯位','移动后',['Shoulder'],'保持同一机位和曝光，将三盏条形灯沿车身纵向移动 1.85 米。']
];
const slider=byId('ratio'),frame=byId('compareFrame');
function split(){
 frame.style.setProperty('--cut',slider.value+'%');
 slider.setAttribute('aria-valuetext','左图 '+slider.value+'%，右图 '+(100-slider.value)+'%');
}
slider.oninput=split;
byId('reset').onclick=()=>{slider.value=50;split()};
function mode(n){
 const [,left,right,keys,note]=modes[n];
 byId('before').textContent=left;byId('after').textContent=right;
 function choosePair(i){
   const key=keys[i],name=n===1&&key==='Right'?'右侧':titles[key];
   const [a,b]=n===0?['reference/Original'+key+'.jpg',preview('After'+key,'jpg')]:
    n===1?[preview('GameBefore'+key,'jpg'),preview('GameAfter'+key,'jpg')]:
    [preview(key),preview((n===2?'Active':'Glint')+key)];
   frame.style.aspectRatio=n===0||n===1?'16 / 9':({Front:2,RearWing:1.97,Trackside:2.2,Driver:1.78,Shoulder:1.86})[key];
   byId('old').alt=left+' · '+name;byId('new').alt=right+' · '+name;
   byId('old').src=a;byId('new').src=b;
   byId('description').textContent='拖动分隔线查看'+name+'。'+note;
 }
 tabs(byId('angles'),keys.map(k=>n===1&&k==='Right'?'右侧':titles[k]),choosePair);
 choosePair(0);
}
tabs(byId('types'),modes.map(m=>m[0]),mode);
mode(0);split();
function category(i){
 const list=Object.values(parts)[i].map(row=>picture(...row));
 const grid=byId('details');grid.replaceChildren();
 list.forEach(({src,title,caption},j)=>{
  const b=document.createElement('button');
  b.className='card';b.innerHTML='<span class="frame"><img decoding="async" loading="lazy" src="'+src+'" alt="'+title+'">'+icon('expand')+'</span><strong>'+title+'</strong><small>'+caption+'</small>';
  b.onclick=()=>show(list,j);grid.append(b)
 });
}
tabs(byId('categories'),Object.keys(parts),category);
category(0);
function gameAt(i){
 const shot=drive[i];
 byId('live').src=shot.src;byId('live').alt=shot.title;
 byId('liveTitle').textContent=shot.title;byId('liveNote').textContent=shot.caption;
 byId('liveOpen').onclick=()=>show(drive,i)
}
tabs(byId('gameTabs'),drive.map(x=>x.title),gameAt);gameAt(0);
