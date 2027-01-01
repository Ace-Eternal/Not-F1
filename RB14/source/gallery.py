"""Register the 2018 pair in the physical gallery, including ground-level walk collision."""
from pathlib import Path
import json
home=Path(__file__).resolve().parents[2]
hall=home/'Hall'
def change(path,*pairs):
    path=hall/path
    old=out=path.read_text()
    for a,b in pairs:
        if b in out:continue
        assert a in out,(str(path),a)
        out=out.replace(a,b)
    if out!=old:
        assert old==path.read_text()
        path.write_text(out)
path=hall/'src/collection.json'
if '"rb14d"' not in path.read_text():
    s=path.read_text().rstrip()[:-1].rstrip()
    for key,name,tag,shade,a,t in [('rb14','RB14 · 33','MAX VERSTAPPEN','ffc333',-33,68),('rb14d','RB14 · 3','DISRUPTOBULL','74bfff',33,-68)]:
        s+=',\n '+json.dumps(dict(key=key,team='Red Bull',name=name,variant=tag,year='2018',color=shade,file='RB14/'+key.upper()+'.glb',angle=a,turn=t,r=11.75,z=.17),ensure_ascii=False,separators=(',',':'))
    path.write_text(s+'\n]\n')
change('src/architecture.py',('3.014 if i<=5','2.90 if c["z"]<1 else 3.014 if i<=5'),('        if i:\n            # Metallic','        if i and z>1:\n            # Metallic'),("'XII'","'XIV'"))
change('src/walk.mjs',('i<=5?3.014','c.z<1?2.90:i<=5?3.014'),('base:i===0?0','base:c.z<1?0'),('this.floor(i===0?0','this.floor(p.base===0?0'))
change('src/map.mjs',("'RB22','MAC-26'","'RB22','MAC-26','RB14/33','RB14/3'"))
change('src/app.mjs',("图案。'\n]","图案。',\n '2018 赛季，Max Verstappen 驾驶的 33 号赛车。沿着前翼向后看，留意侧箱前方的导流板和轮胎的黄色软胎标识。',\n '2018 年 2 月 19 日，Daniel Ricciardo 在银石驾驶 3 号赛车首次出场。这辆展车使用发布照片中的白色标识 P ZERO 光头胎。'\n]"),(' / 12     ·',' / ${cars.length}     ·'),('   /   XII','   /   XIV'),('中央是 X-01，','中央的 X-01 两侧陈列着两辆 RB14，'),('n===13?', 'n===total-1?'))
change('src/geo.mjs',('const report={}\n for(const car of list){',"""const report=process.argv[2]?JSON.parse(fs.readFileSync(root+'Hall/checks/geometry.json')):{}
 for(const car of list){
    if(process.argv[2]&&!process.argv.slice(2).includes(car.key))continue"""))
change('src/pack.mjs',('const brand=/body|','const brand=/disruptobull|racing blue|race transfers|body|'))
change('index.html',('十二辆赛车','十四辆赛车'),('<small>12</small>','<small>14</small>'))
change('credits.html',('12 辆展车','14 辆展车'),('<li><a href="https://sketchfab.com/3d-models/2026-redbull','<li><a href="https://sketchfab.com/3d-models/2018-redbull-rb14-65e1f548c47247cd932d2c751c413601">2018 Redbull RB14</a> · 33 号及 3 号 Disruptobull，重新制作涂装、驾驶舱、悬挂与轮组。</li>\n<li><a href="https://sketchfab.com/3d-models/2026-redbull'))
change('src/inspect_scene.py',("['cameras'])==80","['cameras'])==8+6*len(cars)"),("['models'])==12","['models'])==len(cars)"))
change('src/package.py',('len(cars)==12 and len(cameras)==80','len(cars)==14 and len(cameras)==8+6*len(cars)'),('len(files)==125','len(files)==17+9*len(cars)'))
for f in ('verify','compatibility','entry-test','traversal'):
    file='src/'+f+'.mjs'
    for a,b in [('data-exhibits="12"','data-exhibits="14"'),('count(),12)','count(),14)'),('Set(visited).size,80','Set(visited).size,92')]:
        if a in (hall/file).read_text():change(file,(a,b))
change('src/links.py',('12 辆展车','14 辆展车'))
