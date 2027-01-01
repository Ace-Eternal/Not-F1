"""Extend the existing live track chooser without replacing the other links."""
from pathlib import Path
top=Path(__file__).resolve().parents[2]
p=top/'Garage/index.html'
old=p.read_text()
if "['rb14d'," not in old:
 out=old.replace("['rb22','Red Bull','RB22 · 03',2026],","['rb22','Red Bull','RB22 · 03',2026],['rb14d','Red Bull','RB14 Disruptobull · 3',2018],['rb14','Red Bull','RB14 · 33',2018],")
 out=out.replace('${id==="sf26"?\'<a href=', '''${id==="rb14"||id==="rb14d"?'<a href="../RB14/index.html#'+id+'">图集</a>':id==="sf26"?'<a href=''')
 out=out.replace('12 辆展车','14 辆展车').replace('W14 使用 2023','两款 RB14 共用 2018 年八挡混动参数与后翼 DRS。W14 使用 2023')
 assert out.count("['rb14d',")==1 and '../RB14/index.html#' in out
 assert p.read_text()==old
 p.write_text(out)
p=top/'Garage/CREDITS.md'
if '65e1f548c47247cd932d2c751c413601' not in p.read_text():
 with p.open('a') as f:f.write("""
- [2018 Redbull RB14](https://sketchfab.com/3d-models/2018-redbull-rb14-65e1f548c47247cd932d2c751c413601) · [Dave Love SketchFab](https://sketchfab.com/Tyler_Dave) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。1996uno 重制 33 号与 Disruptobull 3 号的轮组、悬挂、驾驶舱与驾驶员，按发布照片重绘迷彩。游戏使用 `rb14_shared.js`、`rb14_03.js`、`rb14_33.js`。详见 [RB14 授权说明](../RB14/CREDITS.md)。
""")
