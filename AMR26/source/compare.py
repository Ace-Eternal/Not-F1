"""Codex 2026-12-26 · 离线对照沿用 R26 的滑动和并排操作方式。"""
from pathlib import Path
base=Path('../R26/compare.html').read_text(encoding='utf8')
css=base.split('<style>')[1].split('</style>')[0].replace('#ff4b24','#d3f548').replace('#090a0d','#081511')
html="""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AMR26 · 上海站实车、主动翼与车漆对照</title>
<style>
"""+css+"""
main{max-width:1700px}header b{font:bold italic 34px Arial;color:var(--red)}
h1{font-weight:650}h1 small{font-size:.65em;letter-spacing:.04em;font-weight:400;color:#aec2b8}
header a{color:#e6f0e6}button.active{background:#d3f548;color:#0a271e}button{white-space:nowrap}
#stage{width:100%;max-height:none;background:#13251f}
#stage:not(.pair){width:min(100%,calc((100dvh - 290px) * 1.77778));min-width:55%}
figure,img{min-height:0;max-height:100%}figure{overflow:hidden}
img{object-fit:cover}#blade{background:var(--red)}#blade::after{color:var(--red)}
footer{gap:16px}footer p{line-height:1.85}#note{color:#d9e9e2}
.gallery{margin-top:50px;border-top:1px solid var(--line)}
.gallery>header{position:sticky;top:0;background:#081511ed;z-index:8;backdrop-filter:blur(12px)}
.gallery h2{font-size:22px;margin:0 auto 0 0}.gallery a{text-decoration:none}
#grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px 14px;padding:22px 0}
#grid img{aspect-ratio:16/9;height:auto;background:#14241e;border-radius:4px}
#grid a:hover img{outline:1px solid var(--red)}
#grid span{display:block;padding:10px 0 0;font-size:14px}#grid em{font:12px monospace;color:#a7b9b1;margin-right:12px}
#filters{padding:0}#filters button{font-size:13px;padding:7px 12px}
#filters [aria-pressed=true]{background:#d3f548;color:#092820}
#grid [hidden]{display:none}
.film{margin-top:48px;padding-top:22px;border-top:1px solid var(--line)}
.film h2{font-size:22px;margin:0 auto 0 0}
.film header{padding:0 0 16px;border:0}.film small{color:#a0bcb1;font:12px monospace}
.film video{width:100%;max-height:78dvh;aspect-ratio:16/9;background:#030907;display:block}
.film nav{padding:12px 0}.film button{font-size:13px;padding:8px 11px}
.film button[aria-current=true]{color:var(--red);border-color:#d3f54852}
.film p{font-size:13px;color:#a4b8af;line-height:1.75;margin:0}
@media(max-width:820px){#filters{order:3;width:100%;gap:2px}#filters button{font-size:12px;padding:7px 8px}.gallery h2,.film h2{font-size:18px}}
.credit{font-size:12px;line-height:1.65}.credit a{font-size:inherit}nav button[data-key="3"]{margin-left:10px}
@media(max-width:890px){nav button[data-key="3"]{margin:0}button,select{font-size:13px;padding:7px 9px}}
@media(max-width:760px){#grid{grid-template-columns:repeat(2,minmax(0,1fr))}header b{display:none}#stage:not(.pair){width:100%}footer a{font-size:12px}nav{gap:4px}select{margin-left:0}}
@media(max-height:670px) and (min-width:761px){header{padding:11px 0}nav{padding:9px 0}#stage:not(.pair){width:calc((100dvh - 225px) * 1.77778);min-width:46%;max-width:100%}aside{padding:9px 0}}
</style>
<main>
<header><b>14</b><h1>AMR26 <span>/</span> 上海站 <small>2026 · FERNANDO ALONSO</small></h1><a href="#gallery">精修图集 ↓</a><a href="index.html">离线三维展厅 ↗</a></header>
<nav aria-label="机位"><button data-key="2">排位 · 日照</button><button data-key="1">一练 · 阴影</button><button data-key="0">车库 · 正面</button>
<button data-key="3">前翼行程</button><button data-key="4">尾翼行程</button><button data-key="5">金属漆</button>
<select id="layout" aria-label="对照方式"><option value="">滑动对照</option><option value="pair">并排查看</option><option value="solo">仅看模型</option></select></nav>
<div id="stage">
<figure id="copy"><img id="render" alt="AMR26 Blender 渲染"><figcaption>BLENDER　/　模型</figcaption></figure>
<figure id="real"><img id="ref" alt="上海站阿隆索 14 号实车"><figcaption>上海站　/　实车</figcaption></figure>
<div id="blade"></div>
</div>
<aside><span>模型</span><input id="ratio" type="range" value="50" min="0" max="100" aria-label="实车所占比例"><span>实车</span></aside>
<p id="network" hidden>左侧图像加载失败，请检查 reference 和 renders 目录。</p>
<footer><p><span id="note"></span><br><span class="credit" id="photo">摄影 <a href="#" id="outside">Liauzh · Wikimedia Commons</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>，按画幅缩放。　</span><span class="credit">原作 <a href="https://sketchfab.com/3d-models/a50d1c7bc086455c9412470d93fc3fc7">Dave Love</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>，Codex 改制与渲染。<a href="CREDITS.md">来源</a></span></p><a id="raw" target="_blank">实车原图 ↗</a><a id="full" target="_blank">渲染原图 ↗</a></footer>
<section class="gallery" id="gallery">
<header><h2>近看 14 号车</h2>
<nav id="filters" aria-label="图集筛选">
<button data-filter="all" aria-pressed="true">全部</button>
<button data-filter="print" aria-pressed="false">4K</button>
<button data-filter="body" aria-pressed="false">车身</button>
<button data-filter="running" aria-pressed="false">机械</button>
<button data-filter="aero" aria-pressed="false">主动翼</button>
<button data-filter="cabin" aria-pressed="false">驾驶舱</button>
</nav><a href="#">返回实车对照 ↑</a></header>
<div id="grid"></div>
</section>
</main>
<script>
const sources=[
'2026_Chinese_GP_-_Aston_Martin_-_AMR26.jpg',
'2026_Chinese_GP_-_Aston_Martin_-_Fernando_Alonso_-_FP1.jpg',
'2026_Chinese_GP_-_Aston_Martin_-_Fernando_Alonso_-_Qualifying.jpg']
const notes=[
'对照卸下前轮后的轴头、鼻锥下颏、前翼和推杆安装点。实车另有测流耙与蓝色封盖。',
'检查侧箱下切和发动机盖收束。实车使用黄边胎，车尾有流场显示漆。模型统一保留排位红边胎。',
'核对荧光线、鼻锥 14 号和侧箱入口。实车有车手和运动模糊。模型静止，按照片推测采用直道翼位。',
'观察前翼上层襟翼、中央弧形连接件和固定销。两幅均为模型渲染，演示转角约 8.6°。',
'观察上方双层翼面的姿态和连杆伸展。两幅均为模型渲染，演示转角约 14.3°。',
'同一机位与车漆材质。比较日照和阴影中的绿色金属底漆、透明清漆高光及荧光膜。两幅均为模型渲染。']
const pairs=[
 ['Joint','Joint+Open','弯道','直道'],
 ['Beam','Beam+Open','弯道','直道'],
 ['Launch+Sun','Launch+Shade','日照','阴影']]
"""+base.split('<script>')[-1].split('</script>')[0]
html=html[:html.index(" $('full').href")]+"""
 const photo=n<3
 const [a,b,left,right]=photo?['','shanghai'+n,'实车','模型']:pairs[n-3]
 $('full').href=$('render').src='renders/'+b+'.png'
 $('raw').href=$('ref').src=photo?'reference/shanghai'+n+'.jpg':'renders/'+a+'.png'
 $('ref').alt=photo?'上海站实车照片':'AMR26 模型 · '+left
 $('render').alt='AMR26 模型 · '+right
 $('photo').hidden=!photo
 if(photo)$('outside').href='https://commons.wikimedia.org/wiki/File:'+sources[n]
 $('real').querySelector('figcaption').textContent=(photo?'上海站':'BLENDER')+'　/　'+left
 $('copy').querySelector('figcaption').textContent='BLENDER　/　'+right
 $('raw').textContent=left+'原图 ↗'
 $('full').textContent=(photo?'渲染':right)+'原图 ↗'
 $('layout').options[2].textContent='仅看'+right
 ratio.previousElementSibling.textContent=right
 ratio.nextElementSibling.textContent=left
 ratio.setAttribute('aria-label',left+'所占比例')
 $('note').textContent=notes[n]
"""+html[html.index(' for(let b of buttons)'):]
html=html.replace("set('39')","set('2')")+"""
const list=[
 ['Hero','整车 · 4K'],['Profile','低机位 · 4K'],['Number','14 号与碳纤维 · 4K'],['Cutback','侧箱与清漆反射 · 4K'],
 ['Beauty','右前 · 14 号'],['RearThreeQuarter','后侧 · 收腰与排气'],
 ['Front','正面'],['Side','侧面'],['Rear','尾部'],['Top','俯视'],['Nose','鼻锥与荧光线'],['Pod','侧箱进气口'],
 ['Shoulder','发动机盖与冷却出口'],['Pushrod','推杆与前叉臂'],['Rim','左前轮与轮锁'],
 ['Service','卸轮与轴头'],['Fin','背鳍与尾翼端板'],['Diffuser','排气管、雨灯与扩散器'],
 ['Wing','前翼 · 弯道'],['Wing+Open','前翼 · 直道'],['Joint','前翼连杆 · 弯道'],
 ['Joint+Open','前翼连杆 · 直道'],['Tail','后翼 · 弯道'],['Tail+Open','后翼 · 直道'],
 ['Beam','尾翼连杆 · 弯道'],['Beam+Open','尾翼连杆 · 直道'],['RearHinge','后翼支点'],
 ['team3','后侧 · 车队照片参考机位'],
 ['Cockpit','驾驶舱与 Halo'],['Seat','座椅和安全带'],['EyeWide','双镜广角'],
 ['Eye+Left','左满舵'],['Eye','车手眼位'],['Eye+Right','右满舵'],
 ['WheelFront','方向盘正面'],['WheelDetail','上沿、按键与旋钮'],['WheelBack','拨片与快拆接口'],
 ['Launch+Sun','直射阳光'],['Launch+Shade','天空漫反射'],['Onboard','头盔上方视角'],
 ['Onboard+Shade','维修区 · 车载'],['Eye+Shade','维修区 · 眼位'],
 ['EyeWide+Sun','维修区 · 广角'],['Lens+Shade','维修区 · 机身镜头位置']]
for(const [i,[name,label]] of list.entries()){
 const a=document.createElement('a'), img=document.createElement('img')
 a.href=img.src='renders/'+name+'.png'
 a.dataset.group=/^(Wheel|Cockpit|Eye|Onboard|Lens|Seat)/.test(name)?'cabin':
   /^(Beam|Joint|Wing|Tail|RearHinge)/.test(name)?'aero':/^(Rim|Pushrod|Service|Diffuser)/.test(name)?'running':'body'
 if(label.endsWith('4K'))a.dataset.print='true'
 a.target='_blank';img.alt=label;img.loading='lazy';a.append(img)
 const span=document.createElement('span')
 span.innerHTML='<em>'+String(i+1).padStart(2,'0')+'</em>'+label
 a.append(span);$('grid').append(a)
}
for(const button of $('filters').children)button.onclick=()=>{
 const selected=button.dataset.filter
 for(const b of $('filters').children)b.setAttribute('aria-pressed',String(b===button))
 for(const a of $('grid').children){
   a.hidden=selected!=='all'&&!(selected==='print'&&a.dataset.print)&&selected!==a.dataset.group
 }
 $('gallery').scrollIntoView()
}
</script></html>"""
if Path('renders/AMR26-14.mp4').is_file():
    film="""
<section id="motion" class="film">
<header><h2>机械演示</h2><small>CYCLES　/　20 s　/　24 fps</small><a href="renders/AMR26-14.mp4">打开视频 ↗</a></header>
<video id="film" aria-label="AMR26 机械演示，无声" controls playsinline preload="metadata" poster="renders/Profile.png" src="renders/AMR26-14.mp4"></video>
<nav id="cuts" aria-label="跳转镜头">
<button data-start="0">整车</button><button data-start="3">轮组与推杆</button><button data-start="5.5">前翼</button>
<button data-start="8">侧箱</button><button data-start="10.25">尾翼</button><button data-start="12.75">拨片</button>
<button data-start="14.5">模拟升挡</button><button data-start="17.25">车身收束</button>
</nav><p>直接选择镜头可跳到相应片段。车辆固定在摄影棚内，转向、翼位与仪表数值为联动演示。全片无声。</p>
</section>
"""
    html=html.replace('<a href="#gallery">精修图集','<a href="#motion">机械演示 ↓</a><a href="#gallery">精修图集')
    html=html.replace('<section class="gallery"',film+'<section class="gallery"')
    html=html.replace('</script></html>',"""
const film=$('film'),cuts=[...$('cuts').children]
for(const b of cuts)b.onclick=()=>{film.currentTime=Number(b.dataset.start);film.play().catch(()=>{})}
film.ontimeupdate=()=>{
 const current=cuts.filter(b=>Number(b.dataset.start)<=film.currentTime).at(-1)
 for(const b of cuts)b.setAttribute('aria-current',String(b===current))
}
</script></html>""")
Path('compare.html').write_text(html,encoding='utf8')
