'use strict';
(()=>{
 const $=s=>document.getElementById(s);
 const views=[
  ['整车',[
   ['Hero','左前全景',5120,'细长的柔光沿着车身肩线展开，红白交界处保留了原车的色带与字标。'],
   ['Ground','贴地视角',4096,'镜头降低到鼻锥附近，从前翼下缘观察底板、轮胎接地和悬架。'],
   ['Flank','左侧全景',4096,'保留原始侧箱的上沿、下切面和白色发动机盖。前后轴间距按原模型测得 3.533 米。'],
   ['Tail','右后全景',4096,'后轮内侧的悬架、扩散器与尾灯下方的碳纤维在侧光中显现。'],
   ['Rosso','车身肩线',4096,'从高处观察座舱两侧向车尾收窄的曲面，以及红白车漆上的连续反光。'],
   ['Pitwall','右前全景',3680,'从驾驶员右侧观察前轮外倾、底板边缘和反光镜。'],
   ['HeadOn','正面',3440,'从鼻锥中线检查前翼、两侧风道和 Halo 的轮廓。'],
   ['Spine','发动机盖',3120,'白色发动机盖沿中线延伸，鲨鱼鳍两侧保留原车的 44 号。']
  ]],
  ['空气动力',[
   ['Front','前翼 · 弯道',3240,'前翼主平面、鼻锥支架和端板保持固定。上方两片翼面共用一根转轴。'],
   ['open/Front','前翼 · 直道',2640,'上方翼片旋转 7.5°，铰链处的伸缩杆跟随移动。'],
   ['Foils','前翼细节',2880,'从左侧端板观察翼片之间的槽缝、调节杆、固定座和表面的斜纹碳纤维。'],
   ['Rear','尾翼 · 弯道',3120,'蓝色标识分布在上下两片翼面，端板后缘嵌有竖排灯珠。'],
   ['open/Rear','尾翼 · 直道',2640,'尾翼活动面旋转 20°，主翼、端板和支柱保留原位。'],
   ['Inlet','侧箱进气口',3240,'红色进气口上沿、裸碳导流面与下方的底板保留了原车轮廓。'],
   ['HotEnd','排气与雨灯',2560,'焊缝附近由金棕色过渡到蓝紫色。下方环形雨灯由独立发光元件和反射杯组成。']
  ]],
  ['轮组与制动',[
   ['Rim','左前轮',3000,'保留原轮辐与色环，重建连续胎肩、胎侧铸字、胎面磨耗孔和擦痕。'],
   ['Lock','中心锁',2304,'靠近轮轴，可以看到中心锁齿、保险销、螺纹和原轮毂上的定位标记。'],
   ['Brake','拆轮',2880,'轮胎、轮辋和中心锁沿轮轴移开。制动盘、卡钳和碳纤维风道留在车上。'],
   ['Service','制动总成',2880,'移除左前轮，查看包覆制动盘的碳纤维罩、浮动连接件与轴头。'],
   ['Vent','盘内风道',2560,'隐藏左前轮及外罩，露出制动盘通风孔和卡钳活塞。内部结构为视觉近似。'],
   ['Suspension','前悬架',2720,'从轮胎内侧查看悬架、碳纤维包覆和紧固件。'],
   ['steer/Ground','前轮转向',3120,'转向输入为左转 7°。左右前轮围绕各自的轴线转动，内侧车轮转角更大。']
  ]],
  ['驾驶舱',[
   ['Driver','方向盘',3200,'保留原车旋钮和按键布局。握把换用微纤维材质，方向盘中央是 44 号车的仪表。'],
   ['steer/Driver','转向与升挡',2720,'左转时右臂抬起，食指扣动升挡拨片。手腕跟随方向盘，衣袖随肘部弯曲。'],
   ['Helmet','头盔与镜片',2880,'虚构车手使用黄色头盔、红黑饰带和深色镜片，红色手套与赛车服配有 44 号图案。'],
   ['Halo','驾驶舱保护结构',2880,'从左前方查看 Halo、前挡风片、后视镜和机载摄像头。'],
   ['Onboard','车手视线',3200,'从驾驶员眼位观察 Halo 中柱与仪表。赛道中的后视镜和仪表会实时更新。']
  ]]
 ];
 const photos=views.flatMap(([group,rows],i)=>rows.map(([file,title,width,legend])=>({
  file,title,width,legend,group:i,full:'previews/'+file+'.png',web:'previews/frames/'+file+'.webp',thumb:'previews/thumbs/'+file+'.webp'
 })));
 const races=[
  ['Salon','游戏摄影棚'],['Nose','前翼与鼻锥'],['Tyre','左前软胎'],
  ['Helmet','发车位视野'],['Dash','实时仪表'],['Gloves','原地转向'],
  ['Straight','直道加速'],['Pit','进站换胎'],['Race','双车发车']
 ].map(([file,title])=>({file,title,full:'previews/game/'+file+'.jpg'}));
 const pairs=[
  ['Hero','整车','车身、鼻锥、侧箱、端板和原始贴花保持原位。重制图加入车手、轮组和新的材质。'],
  ['Side','侧面','观察轮辋色环、橡胶表面与侧箱肩线的反光。'],
  ['Plan','俯视','沿车身中线比较两辆车的轮廓，以及原车轮辋与拟合轮轴之间的偏差。'],
  ['Nose','前翼','上下翼片沿原来的边界划分。留意两侧翼片之间的调节机构和紧固件。'],
  ['Pod','侧箱','检查红白涂装、字标与下方碳纤维在同一组灯光下的反射。'],
  ['Cockpit','驾驶舱','原车方向盘的旋钮与按键保持原位。重制车加入双手、微纤维握把和仪表。'],
  ['Rim','轮胎','比较胎肩弧度、胎侧铸字、辐条、气门嘴和中心锁的结构。'],
  ['Tail','车尾','排气管口增加内壁和热变色焊缝，尾灯补入反射杯与独立灯珠。']
 ];
 let current=0,active=-1,lightList=photos,lightIndex=0,request=0,pairRequest=0;
 const wrap=(n,l)=>(n%l+l)%l;
 function button(box,label,fn){
    const b=document.createElement('button');b.type='button';b.textContent=label;b.addEventListener('click',fn);box.append(b);return b
 }
 function select(box,n){[...box.children].forEach((e,i)=>e.setAttribute('aria-pressed',String(n===i)))}
 function strip(group){
    active=group;select($('groups'),group);const bar=$('negatives');bar.replaceChildren();
    const items=photos.filter(row=>row.group===group);
    bar.style.setProperty('--n',items.length);
    for(const item of items){
       const b=button(bar,'',()=>go(photos.indexOf(item)));
       b.title=item.title;b.setAttribute('aria-label',item.title);
       const img=new Image();img.src=item.thumb;img.alt='';img.draggable=false;b.append(img)
    }
 }
 function preload(src){const im=new Image();im.src=src;return im.decode().then(()=>im)}
 async function go(n){
    current=wrap(n,photos.length);const row=photos[current],mark=++request;
    if(active!==row.group)strip(row.group);
    const local=current-photos.findIndex(s=>s.group===active),bar=$('negatives');select(bar,local);
    const pick=bar.children[local];
    if(bar.scrollWidth>bar.clientWidth){
       const rel=pick.getBoundingClientRect().left-bar.getBoundingClientRect().left;
       bar.scrollLeft+=rel+pick.offsetWidth/2-bar.clientWidth/2
    }
    $('counter').innerHTML=String(current+1).padStart(2,'0')+' <span>/ '+photos.length+'</span>';
    $('source').href=row.full;$('source').querySelector('span').textContent=row.width.toLocaleString('en-US')+' px';
    $('legend').textContent=row.legend;$('shot-title').textContent=row.title;
    $('see').setAttribute('aria-label','放大'+row.title);
    await preload(row.web);if(mark!==request)return;
    $('scene').classList.toggle('secondary',current!==0);
    $('hero').src=row.web;$('hero').alt='SF-26 · '+row.title
 }
 views.forEach(([name],i)=>button($('groups'),name,()=>go(photos.findIndex(row=>row.group===i))));
 $('prev').onclick=()=>go(current-1);$('next').onclick=()=>go(current+1);
 $('enlarge').onclick=$('see').onclick=()=>show(photos,current);
 let tx,ty;
 $('see').addEventListener('touchstart',e=>{tx=e.touches[0].clientX;ty=e.touches[0].clientY},{passive:true});
 $('see').addEventListener('touchend',e=>{
   const dx=e.changedTouches[0].clientX-tx,dy=e.changedTouches[0].clientY-ty;
   if(Math.abs(dx)>55&&Math.abs(dx)>1.6*Math.abs(dy)){e.preventDefault();go(current-Math.sign(dx))}
 },{passive:false});
 function seek(x){
   const cut=Math.round(Math.max(0,Math.min(100,x)));
   $('split').style.setProperty('--cut',cut+'%');
   $('split').setAttribute('aria-valuenow',cut);
   $('split').setAttribute('aria-valuetext','原车 '+cut+'%，重制版 '+(100-cut)+'%');
   $('split').querySelector('.original').hidden=cut<18;
   $('split').querySelector('.rebuilt').hidden=cut>82
 }
 let pairIndex=5;const split=$('split');
 async function compare(n){
   const [key,title,note]=pairs[n],mark=++pairRequest;
   pairIndex=n;select($('choices'),n);split.setAttribute('aria-busy','true');
   const links=['Before','After'].map(kind=>'previews/'+kind+key+'.png');
   await Promise.all(links.map(preload));if(mark!==pairRequest)return;
   $('before').src=$('old').href=links[0];$('after').src=$('new').href=links[1];
   $('before').alt='原车 · '+title;$('after').alt='重制版 · '+title;
   $('change').textContent=note;split.dataset.pair=key;split.removeAttribute('aria-busy')
 }
 pairs.forEach((row,i)=>button($('choices'),row[1],()=>compare(i)));
 const pointer=e=>{const b=split.getBoundingClientRect();seek(100*(e.clientX-b.left)/b.width)};
 split.onpointerdown=e=>{if(e.isPrimary&&e.button===0){split.setPointerCapture(e.pointerId);pointer(e)}};
 split.onpointermove=e=>{if(split.hasPointerCapture(e.pointerId))pointer(e)};
 split.onkeydown=e=>{
   const x=+split.getAttribute('aria-valuenow');
   const value={ArrowLeft:x-2,ArrowRight:x+2,Home:0,End:100,PageUp:x+10,PageDown:x-10,Enter:50}[e.key];
   if(value!==undefined){e.preventDefault();seek(value)}
 };
 split.ondblclick=()=>seek(50);
 const box=$('lightbox'),stage=$('lightstage'),image=$('lightimage');
 let start=null,dragged=false;
 function resize(large,u=.5,v=.5){
   stage.classList.toggle('enlarged',large);$('zoom').textContent=large?'适应屏幕':'放大细节';
   stage.scrollLeft=large?stage.scrollWidth*u-stage.clientWidth/2:0;
   stage.scrollTop=large?stage.scrollHeight*v-stage.clientHeight/2:0
 }
 function toggleZoom(e){
   if(!e||stage.classList.contains('enlarged'))return resize(!stage.classList.contains('enlarged'));
   const b=image.getBoundingClientRect(),scale=Math.min(b.width/image.naturalWidth,b.height/image.naturalHeight);
   const w=image.naturalWidth*scale,h=image.naturalHeight*scale;
   resize(true,(e.clientX-b.left-(b.width-w)/2)/w,(e.clientY-b.top-(b.height-h)/2)/h)
 }
 function show(list,n){
    lightList=list;lightIndex=wrap(n,list.length);const row=list[lightIndex];
    $('lighttitle').textContent=row.title+'　'+String(lightIndex+1).padStart(2,'0')+' / '+list.length;
    $('original').href=row.full;image.alt=row.title;image.src=row.full;
    if(!box.open)box.showModal();resize(false)
 }
 $('closebox').onclick=()=>box.close();
 $('lightprev').onclick=()=>show(lightList,lightIndex-1);$('lightnext').onclick=()=>show(lightList,lightIndex+1);
 $('zoom').onclick=()=>toggleZoom();
 stage.onpointerdown=e=>{
   dragged=false;if(e.pointerType!=='mouse'||!stage.classList.contains('enlarged'))return;
   stage.setPointerCapture(e.pointerId);start=[e.clientX,e.clientY,stage.scrollLeft,stage.scrollTop]
 };
 stage.onpointermove=e=>{
   if(!start)return;const dx=e.clientX-start[0],dy=e.clientY-start[1];
   if(Math.hypot(dx,dy)>3)dragged=true;
   stage.scrollLeft=start[2]-dx;stage.scrollTop=start[3]-dy
 };
 stage.onpointerup=stage.onpointercancel=()=>start=null;
 stage.onclick=e=>{if(!dragged)toggleZoom(e)};
 for(const [i,row] of races.entries()){
   const b=button($('captures'),'',()=>show(races,i)),img=new Image(),txt=document.createElement('span');
   img.loading='lazy';img.alt='';img.src=row.full;txt.textContent=row.title;b.append(img,txt)
 }
 const navigation=[...document.querySelectorAll('nav a')];
 function highlight(){
   let current=navigation[0];
   for(const a of navigation)if($(a.hash.slice(1)).getBoundingClientRect().top<=innerHeight*.37)current=a;
   if(scrollY+innerHeight>=document.documentElement.scrollHeight-4)current=navigation.at(-1);
   for(const a of navigation){
     if(a===current)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')
   }
 }
 window.addEventListener('scroll',highlight,{passive:true});window.addEventListener('resize',highlight);
 document.addEventListener('keydown',e=>{
   if(e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.target.tagName==='VIDEO')return;
   const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(!d||e.target===split)return;
   if(box.open)show(lightList,lightIndex+d);
   else if($('compare').getBoundingClientRect().top<innerHeight*.36&&$('track').getBoundingClientRect().top>innerHeight*.4)compare(wrap(pairIndex+d,pairs.length));
   else if($('studio').getBoundingClientRect().bottom>innerHeight*.58)go(current+d);
   else return;
   e.preventDefault()
 });
 window.addEventListener('load',()=>{if(location.hash&&$(location.hash.slice(1)))$(location.hash.slice(1)).scrollIntoView();highlight()});
 go(0);seek(45);compare(5);highlight()
})();
