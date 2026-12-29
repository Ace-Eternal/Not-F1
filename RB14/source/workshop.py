"""Portable modelling and asset rebuild kit; exclude all race photos and game data."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import json,hashlib,os
rb=Path(__file__).resolve().parents[1]
top=rb.parent
bundle=rb/'RB14-Workshop.zip'
readme="""# Red Bull RB14 · 2018

直接在 Blender 5.2.3 或兼容版本打开 RB14/RB14.blend（33 号）或 RB14/RB14D.blend（3 号）。两份工程都包含贴图与摄影棚。根空对象 RB14 的 Steer、Aero、Roll、Service、Brake、Throttle、Upshift、Downshift、Clutch 和 RPM 属性控制姿态。GLB 为中立姿态，含完整贴图和活动部件的轴心。

3 号车采用发布照片中的白标 P ZERO 光头胎、Ricciardo 车手装备与银石迷彩。33 号车为 Verstappen 赛季常规涂装，使用黄标光头胎。照片无法确认的隐藏结构、喷涂交界、文字、服装及运动机构由作者推测补全。

## 涂装和重建

迷彩源图为 RB14/livery/artwork/Disruptobull.svg。透明标识图层为 RB14/livery/Disruptobull_Film.png。车身与标识使用不同坐标，保存时请保留画布尺寸。源文件与程序均使用项目相对位置。RB22、W11 目录提供共享的手部、运动、橡胶和碳纤维工具及纹理。

如需用已有图稿重新导出，请在解压后的副本中执行以下命令。运行会覆盖同名模型。该工具包只用于建模，不依赖任何游戏文件。

```sh
cd RB14
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r source/requirements.txt
bash source/portable.sh
CAR=RB14D SPP=48 bash source/render.sh Hero:3840
```

## 许可

[2018 Redbull RB14](https://sketchfab.com/3d-models/2018-redbull-rb14-65e1f548c47247cd932d2c751c413601) 由 [Dave Love SketchFab](https://sketchfab.com/Tyler_Dave) 发布，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。1996uno 对模型进行机械拆分、尺寸修订和迷彩重绘，重制驾驶舱、车手、悬挂、轮组、制动与运动机构。保留原作链接、许可和改动说明。项目代码的 Apache 2.0 许可见 LICENSE。商标和赞助商标识属各自权利人，项目未获官方背书。
"""
files={top/'LICENSE'}
for f in ['RB14.blend','RB14D.blend','RB14.glb','RB14D.glb','original/2018-redbull-rb14.zip','original/2018_redbull_rb14.glb','original/metadata.json','original/SHA256SUMS','livery/Disruptobull.png','livery/Disruptobull_Film.png','livery/photos.json']:
 files.add(rb/f)
for folder in ['textures','livery/artwork','crew/maps','crew/marks']:
 files.update(p for p in (rb/folder).rglob('*') if p.is_file() and not p.name.startswith('.'))
for name in ['portable.sh','base.py','build.py','blender.sh','assemble.sh','finish.py','audit.py','assetio.py','extract.py','check.py','interference.py','stage.py','camera_install.py','cameras.json','render.sh','render.py','shell.py','wheels.py','tyre_profile.py','hardware.py','links.json','linkage.py','markings.py','rubber.py','drs.py','requirements.txt']:
 files.add(rb/'source'/name)
for f in ['__init__','articulation','build_crew','clothing','controls','helmet','palette','seat','ink','controls_art','lid_art','wear_art','clearance','reopen']:
 files.add(rb/'source/crew'/(f+'.py'))
for f in ['build','flanks','lenses','nose','panels','project','regions','studio','survey','transfer','vector']:
 files.add(rb/'source/paint'/(f+'.py'))
for f in ['RB22/source/arms.py','RB22/source/glove.py','RB22/source/glb_finish.py','W11/source/paint.py','W11/source/racing_rubber.py']:
 files.add(top/f)
for pattern in ['RB22/textures/Carbon*.png','RB22/textures/Microfibre*.png','W11/textures/Slick*.png']:
 files.update(top.glob(pattern))
tmp=bundle.with_suffix('.tmp')
with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=3) as z:
 z.writestr('RB14-Workshop/README.md',readme)
 for p in sorted(files):
    z.write(p,'RB14-Workshop/'+p.relative_to(top).as_posix(),compress_type=ZIP_STORED if p.suffix.lower() in ('.zip','.png','.blend') else ZIP_DEFLATED)
with ZipFile(tmp) as z:
 assert not z.testzip()
 assert len(z.namelist())==len(files)+1
 if os.getenv('CHECK_EXTRACT'):z.extractall(rb/'work/kit')
tmp.replace(bundle)
with open(bundle,'rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
(rb/'checks/workshop.json').write_text(json.dumps(dict(sha256=sha,bytes=bundle.stat().st_size,files=len(files)+1),indent=2))
print(bundle,len(files)+1,sha,flush=True)
