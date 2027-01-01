// The report works offline. All photos are unmodified browser screenshots.
'use strict';
(()=>{
 const $=id=>document.getElementById(id);
 const fmt=n=>n.toLocaleString('en-US');
 const mib=n=>(n/1048576).toFixed(1)+' MiB';
 const unit=(el,num,suffix)=>{$(el).innerHTML=num+' <small>'+suffix+'</small>'};
 const file=name=>'../previews/game/'+name+'.jpg';
 const data=rb14Report;
 const names={rb14:'33 · Max Verstappen',rb14d:'03 · Daniel Ricciardo',rb22:'RB22',sf26:'SF26',w11:'W11'};
 const catalog=[
  ['赛道',[
   ['onboard','直线加速','按住 W、X 和 Shift 加速。仪表中央显示挡位和车速，顶部显示车手缩写、DRS 状态和圈时。'],
   ['steer','向右转向','右前轮的转角大于左前轮。车手双手随方向盘旋转，肘部与袖口跟随握把移动。'],
   ['chase','车尾追随','按 C 在车尾、驾驶舱与赛道旁机位之间切换。驶过路肩时可以观察悬挂和车身姿态。'],
   ['grid-ui','发车界面','在发车位按 J 设置比赛，按 V 切换车辆，按 K 切换画质。'],
   ['cockpit','驾驶员视野','座舱中的 Halo 和支架保留实体遮挡，两侧后视镜随车辆与赛道更新。'],
   ['demo','自动驾驶','按 O 观看自动驾驶单圈，再按一次可返回自己的驾驶进度。'],
   ['service','进站换胎','按 B 请求进站。车组举升车身并更换四套轮胎与轮毂，制动盘仍留在轮轴上。','pit'],
   ['karussell','回转弯练习','在主游戏发车位按 U，载入 Karussell 练习路段，继续驾驶所选的 RB14。','karussell']
  ]],
  ['驾驶舱',[
   ['dashboard','仪表与按键','方向盘背面有换挡、离合器与 DRS 拨片。屏幕和 15 颗换挡灯由当前车辆独立驱动。','dashboard'],
   ['instruments','仪表近景','在驾驶舱里按住 Z 查看屏幕。BBAL 显示前轴制动分配，CHG 显示电量，ERS 显示电机与回收系统的净功率。'],
   ['right-hand','右手握把','按住 Z 和 E 查看方向盘右侧的手套、握把和按键。'],
   ['driver','座舱布局','观察方向盘、头部保护结构、座舱边缘和安全带的位置。','driver'],
   ['helmet','头盔与面罩','两车使用与车手对应的头盔、手套、赛车服和仪表识别码。','helmet'],
   ['single-drive','离线驾驶','将单文件 HTML 移至空目录，关闭网络后驾驶。游戏通过内嵌数据载入车辆。','single']
  ]],
  ['车身',[
   ['hero','车身全景','游戏摄影棚采用高精度网格和多帧采样。按 P 查看车辆，按 L 切换摄影棚。','studio'],
   ['front','正面','前翼与鼻锥保持固定，车轮通过独立的转向轴改变朝向。','front'],
   ['quarter','斜前方','观察开孔鼻锥、前悬挂与复杂的侧箱导流结构。','studio'],
   ['top','俯视','前后轮宽度分别为 305 mm 与 405 mm。前后轮距分别为 1,695 mm 与 1,595 mm。','top'],
   ['left','左侧','沿着底板外缘查看侧箱收束和后轮位置。','left'],
   ['right','右侧','切换涂装查看另一辆车的同一机位。','right'],
   ['rear','正后方','车尾可见中央雨灯、排气管、扩散器和后悬挂。','rear'],
   ['single-studio','离线摄影棚','两个独立 HTML 文件默认打开各自赛车的摄影棚。按 P 即可进入赛道。','single']
  ]],
  ['机械',[
   ['tyre','轮胎与轮毂','两车均使用 13 英寸轮毂与 P ZERO 光头胎。迷彩版为白色标记，赛季版为黄色标记。','tyre'],
   ['brake','制动系统','移开左前轮，查看通风制动盘、卡钳、轮轴和导风结构。','service'],
   ['wing','前翼','观察前翼各层之间的间隙、端板和鼻锥安装支架。','wing'],
   ['inlet','冷却进气口','侧箱进气口前的多层导流片与车身采用独立的材质。','studio'],
   ['tail','后翼关闭','制动或明显转向时上层翼片回到关闭位置。','tail'],
   ['drs','后翼开启','按住 Shift 检查翼片和作动杆，向下滚动可以拖动分界线比较开闭状态。','tail']
  ]]
 ];
 let car=location.hash==='#rb14'?'rb14':'rb14d',tab=0,shot=0;
 const button=(name,event)=>{
   const b=document.createElement('button');
   b.textContent=name;b.addEventListener('click',event);
   return b
 };
 const active=(id,index)=>[...$(id).children].forEach((b,i)=>b.setAttribute('aria-pressed',i===index));
 const route=view=>'../../index.html#'+car+(view?'-'+view:'');
 const direct=()=> '../../Play/'+car.toUpperCase()+'.html';
 function show(i){
   const list=catalog[tab][1];
   shot=(i+list.length)%list.length;
   const [name,title,caption,view='cockpit']=list[shot];
   const image=file(car+'-'+name);
   $('preview').src=$('lightbox').href=image;
   $('preview').alt=names[car]+' · '+title;
   $('counter').textContent=String(shot+1).padStart(2,'0')+' / '+String(list.length).padStart(2,'0')+'　·　'+(car==='rb14d'?'RIC 03':'VER 33');
   $('shotName').textContent=title;
   $('caption').textContent=caption;
   active('shots',shot);
   $('go').textContent=(view==='karussell'?'进入练习路段':view==='pit'?'练习进站':view==='cockpit'?'进入驾驶舱':view==='single'?'打开单文件':'进入摄影棚')+'　↗';
   $('go').href=view==='karussell'?'../../Play/Karussell.html#'+car+'-chase':view==='single'?direct():route(view)
 }
 function select(i,target=0){
   tab=i;
   active('tabs',i);
   $('shots').replaceChildren(...catalog[i][1].map(([name,title],n)=>{
     const b=button(title,()=>show(n)),img=new Image();
     img.loading='lazy';img.alt='';img.src=file(car+'-'+name);
     b.prepend(img);
     return b
   }));
   show(target)
 }
 for(const [i,[name]] of catalog.entries())$('tabs').append(button(name,()=>select(i)));
 $('next').onclick=()=>show(shot+1);
 $('prev').onclick=()=>show(shot-1);
 document.addEventListener('keydown',event=>{
   if(event.altKey||event.ctrlKey||event.metaKey||event.target.matches('input')||!['ArrowLeft','ArrowRight'].includes(event.key))return;
   if($('drive').getBoundingClientRect().bottom<80)return;
   event.preventDefault();
   show(shot+(event.key==='ArrowRight'?1:-1))
 });
 function choose(key){
   car=key;
   const regular=car==='rb14';
   document.body.classList.toggle('race',regular);
   active('cars',regular?1:0);
   $('driver').textContent=names[car]+(regular?'　/　赛季涂装　·　黄标 P ZERO':'　/　Disruptobull　·　白标 P ZERO');
   $('rawDrive').href='../checks/game/'+car+'-drive.json';
   $('closed').src=file(car+'-tail');
   $('open').src=file(car+'-drs');
   $('goTail').href=route('tail');
   $('goBrake').href=route('service');
   $('goRace').href=route('race');
   $('goTV').href=route('spectate');
   select(tab,shot)
 }
 for(const b of $('cars').children)b.onclick=()=>choose(b.dataset.car);
 $('position').oninput=()=>$('compare').style.setProperty('--pos',$('position').value+'%');
 choose(car);
 const scenes=[
   ['pair','并排起步','正赛 · 起步后 0.85 秒'],
   ['pair-cockpit','车手视角','正赛 · 33 号驾驶舱'],
   ['lights','五盏红灯','正赛 · 发车区'],
   ['setup','选择阵容','五辆赛车 · 一圈正赛'],
   ['result','正赛成绩','正赛 · 五车完赛'],
   ['tv-disruptobull','跟随 03','观战 · Daniel Ricciardo'],
   ['tv-regular','跟随 33','观战 · Max Verstappen'],
   ['air','空中机位','观战 · 俯瞰发车直道'],
   ['tv-live','自动导播','观战 · 比赛计时与排名'],
   ['tv-result','观战成绩','观战 · 五车完赛']
 ];
 function race(i){
   const [name,title,description]=scenes[i];
   $('event').src=$('raceImage').href=file('race-'+name);
   $('event').alt=title;
   $('raceCaption').textContent=description;
   active('events',i);
   const field=data.races[i>4?'tv-result':'result'];
   $('finish').replaceChildren(...field.filter(([key])=>key.startsWith('rb14')).map(([key,time])=>{
     const div=document.createElement('div'),label=document.createElement('span'),strong=document.createElement('strong');
     label.textContent=names[key];
     strong.textContent=Math.floor(time/60)+':'+(time%60).toFixed(3).padStart(6,'0');
     div.append(label,strong);return div
   }))
 }
 for(const [i,[,title]] of scenes.entries())$('events').append(button(title,()=>race(i)));
 race(0);
 const road=data.road;
 unit('sprint',road.to100.toFixed(2),'s');
 unit('run',road.to200.toFixed(2),'s');
 unit('stop',road.stopFrom200M.toFixed(2),'m');
 unit('peak',road.proPeakKph.toFixed(1),'km/h');
 const metrics=[
   ['近景三角面',m=>fmt(m.triangles[2])],['中景三角面',m=>fmt(m.triangles[1])],['远景三角面',m=>fmt(m.triangles[0])],
   ['材质数量',m=>m.materials],['合并前后批次',m=>m.merged+' → '+m.draws],
   ['含共用数据',m=>mib(m.individually)],['单车贴图估算',m=>mib(m.textures)],
   ['单文件大小',m=>mib(m.size)],['单文件启动',m=>(m.startup/1000).toFixed(2)+' s']
 ];
 for(const [label,fn] of metrics){
   const row=$('counts').insertRow(),head=document.createElement('th');
   head.scope='row';head.textContent=label;row.append(head);
   for(const key of ['rb14d','rb14'])row.insertCell().textContent=fn(data.cars[key])
 }
 $('lod').textContent='摄影棚和 FINE 驾驶舱使用近景网格，常规追车使用中景，远处的赛道机位、对手与后视镜使用远景网格。两车共用 '+data.shared+' 组顶点坐标和 '+data.maps+' 张贴图，合计占用 '+mib(data.total)+' 游戏资源。';
 $('memory').textContent='两车同时载入共 '+data.textures+' 张独立贴图。按每像素 4 字节并含多级纹理估算，贴图占 '+mib(data.bytes)+'。仪表、后视镜与赛道需要另外分配内存。';
 $('startup').textContent='单文件内含全部 14 辆赛车与 Vale Dourado 赛道。启动时间为离线浏览器从打开独立文件到进入摄影棚的单次测量，受其他程序负载影响。完整离线包另含车库、展厅和 Karussell 练习路段。';
 if(data.archive){
   $('bundle').hidden=false;
   $('bundle').textContent='离线包 · '+mib(data.archive.zipBytes)
 }
 const tests=Object.keys(data.traces).sort((a,b)=>a.length-b.length||a.localeCompare(b));
 if(!tests.length)return;
 $('timing').hidden=false;
 const modes={0:'追车',1:'驾驶舱',2:'赛道机位',3:'自由视角',4:'空中机位'};
 const phases={ready:'发车区',formation:'暖胎圈',lights:'红灯',race:'正赛',results:'冲线',start:'起步',lap:'计时圈'};
 const svg=$('curve'),range=$('cursor');
 const ns='http://www.w3.org/2000/svg';
 function draw(tag,attrs,text){
   const element=document.createElementNS(ns,tag);
   for(const [k,v] of Object.entries(attrs))element.setAttribute(k,v);
   if(text)element.textContent=text;
   svg.append(element);
   return element
 }
 let series,minimum;
 function plot(reset){
   const {seconds,samplings}=series;
   const width=svg.clientWidth,height=svg.clientHeight;
   const left=42,right=width-14,bottom=height-26,top=15;
   svg.setAttribute('viewBox',[0,0,width,height].join(' '));
   svg.replaceChildren();
   const ceiling=Math.ceil(Math.max(80,...samplings.map(p=>p[1]))/30)*30;
   const x=t=>left+(right-left)*t/seconds,y=v=>bottom-(bottom-top)*v/ceiling;
   for(let v=0;v<=ceiling;v+=ceiling>150?60:30){
     const target=v===60;
     draw('line',{x1:left,x2:right,y1:y(v),y2:y(v),stroke:target?'var(--accent)':'#243045','stroke-dasharray':target?'6 4':'none'});
     draw('text',{x:left-11,y:y(v)+3,'text-anchor':'end',class:target?'target':''},String(v))
   }
   const step=Math.max(5,Math.ceil(seconds/Math.max(2,Math.floor(width/90))/5)*5);
   for(let t=0;t<=seconds;t+=step){
     draw('text',{x:x(t),y:height-7,'text-anchor':'middle'},t+'s')
   }
   draw('polyline',{points:samplings.map(p=>x(p[0]).toFixed(1)+','+y(p[1]).toFixed(1)).join(' '),
     'stroke-width':1.8,'stroke-linejoin':'round',fill:'none',stroke:'var(--accent)'});
   const dips=samplings.filter(p=>p[1]<60);
   if(dips.length){
     draw('path',{fill:'none',stroke:'#ff9b73','stroke-width':2.4,'stroke-linecap':'round',
       d:dips.map(([t,fps])=>'M '+x(t).toFixed(1)+' '+y(fps).toFixed(1)+'h.1').join(' ')})
   }
   const line=draw('line',{class:'guide',y1:top,y2:bottom});
   const marker=draw('circle',{class:'point',r:5});
   range.style.left=left+'px';range.style.width=(right-left)+'px';
   range.max=Math.ceil(seconds*1000);
   function display(i){
     const [t,fps,metre,phase,w,h,view,id,calls]=samplings[i];
     line.setAttribute('x1',x(t));line.setAttribute('x2',x(t));
     marker.setAttribute('cx',x(t));marker.setAttribute('cy',y(fps));
     range.value=Math.round(t*1000);
     const pieces=[t.toFixed(2)+' s',fps.toFixed(2)+' FPS',phases[phase]||phase,names[id]||id,modes[view]||view,metre+' m',w+' × '+h,calls+' 次绘制'];
     $('sample').replaceChildren(...pieces.map((text,j)=>{
       const tag=document.createElement(j<2?'strong':'span');tag.textContent=text;return tag
     }));
     range.setAttribute('aria-valuetext',pieces.join('　'));
     range.dataset.index=i
   }
   function nearest(t){
     let hi=samplings.length-1,lo=0;
     while(lo<hi){const mid=(lo+hi)>>1;if(samplings[mid][0]<t)lo=mid+1;else hi=mid}
     return lo&&Math.abs(samplings[lo-1][0]-t)<Math.abs(samplings[lo][0]-t)?lo-1:lo
   }
   range.oninput=()=>display(nearest(range.value/1000));
   range.onpointermove=e=>{
     if(e.pointerType==='mouse'&&!e.buttons)display(nearest(seconds*(e.clientX-range.getBoundingClientRect().left)/(right-left)))
   };
   range.onkeydown=e=>{
     if(!['ArrowLeft','ArrowDown','ArrowUp','ArrowRight'].includes(e.key))return;
     e.preventDefault();
     const sign=e.key==='ArrowLeft'||e.key==='ArrowDown'?-1:1;
     display(Math.max(0,Math.min(samplings.length-1,Number(range.dataset.index)+sign)))
   };
   $('worst').onclick=()=>display(minimum);
   display(reset?minimum:Number(range.dataset.index)||0)
 }
 function change(i){
   active('traces',i);
   const key=tests[i];
   series=data.traces[key];
   const {host,trace,data:run,seconds,samplings,blender}=series;
   minimum=samplings.reduce((index,p,j)=>p[1]<samplings[index][1]?j:index,0);
   const metrics=run.measured;
   const browser=trace.browser.match(/(?:Headless)?Chrome\/[\d.]+/)?.[0]||trace.browser;
   const chip=(host.cpu||trace.renderer)+(host.cpu&&trace.renderer.includes('Metal')?' · Metal':'');
   const platform=host.os.split('-').slice(0,2).join(' ');
   const memory=host.ram?' · '+Math.round(Number(host.ram)/1073741824)+' GB':'';
   $('machine').textContent=[platform+' · '+chip+memory,browser,trace.css.join(' × ')+' CSS 像素','DPR '+trace.dpr,'输出 '+run.output.join(' × ')].join('　/　');
   unit('average',metrics.fps.toFixed(2),'FPS');
   unit('lowest',metrics.low1s.toFixed(2),'FPS');
   unit('stall',metrics.maxMs.toFixed(1),'ms');
   unit('below',fmt(metrics.below60),'/ '+fmt(metrics.windows));
   $('rates').classList.toggle('dips',metrics.below60>0);
   $('analysis').textContent='共采集 '+seconds.toFixed(1)+' 秒、'+fmt(metrics.frames)+' 帧。'+(metrics.below60?'部分一秒窗口低于 60 FPS。':'全部一秒窗口达到 60 FPS。')+'完整场景每帧平均绘制 '+fmt(run.calls)+' 次、'+fmt(run.triangles)+' 个三角面，以完整输出分辨率绘制的帧占 '+run.fullPercent+'%。';
   const start=series.start.substring(0,16).replace('T',' ');
   const scene=run.field.length===1?'游戏自带的示范驾驶完成一圈。':'五辆车完成暖胎与正赛，驾驶行为的随机种子为 42。';
   $('load').textContent=start+'　'+scene+'采样期间同时存在 '+(blender[0]===blender[1]?blender[0]:blender[0]+' 至 '+blender[1])+' 个 Blender 进程，平均 CPU 占用约 '+blender[2]+'%（一个逻辑核心计为 100%）。帧间隔来自浏览器的 requestAnimationFrame 时间戳，显示器实际输出还受刷新率限制。';
   $('log').href='../checks/game/performance/'+key+'.json';
   $('host').href='../checks/game/performance/'+key+'-host.json';
   plot(true)
 }
 for(const [i,name] of tests.entries()){
   const [id,...rest]=name.split('-');
   const label={race:'五车观战',rb14d:'03 驾驶舱',rb14:'33 追车'}[id]||id;
   $('traces').append(button([label,...rest].join(' · '),()=>change(i)))
 }
 change(0);
 new ResizeObserver(()=>plot(false)).observe(svg);
 if(location.hash==='#timing')requestAnimationFrame(()=>$('timing').scrollIntoView())
})();
