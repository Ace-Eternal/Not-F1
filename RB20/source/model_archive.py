"""Package the portable editable car, gallery and optional single-file game."""
import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile, ZIP_DEFLATED
from hashlib import sha256

car=Path(__file__).resolve().parents[1]
root=car.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--game',nargs='?',const=root/'Play/RB20.html',type=Path,
                    help='Also include a tested offline RB20 game and front wing film.')
game=parser.parse_args().game
dest=car/('RB20-Launch-Complete.zip' if game else 'RB20-Launch-2024.zip')
prefix=dest.stem+'/'
files=[]
def add(base,names):
    files.extend(base/name for name in names.split())
add(car,'RB20.blend RB20.glb textures/layout.json')
add(car/'source','''build.py cockpit.py finish.py floor.py shell.py suspension.py wings.py
    gallery.py paint.py laminate.py glove_paint.py driver_paint.py rubber.py
    check_wing.py check_blend.py check_clearance.py check_hands.py check_uv.py validate.cjs check_gallery.cjs''')
add(root/'W11/source','arms.py glove.py tyre_profile.py racing_rubber.py')
files.extend(sorted((car/'source/emblems').glob('*.png')))
masters=sorted((car/'textures').glob('*.png'))
assert len(masters)==33
files.extend(masters)
photos=sorted(p for p in (car/'previews').iterdir()
              if p.suffix in {'.png','.jpg'} and p.stem not in {'grid','inspect'})
assert len(photos)==37
files.extend(photos)

# Neither portable edition depends on external folder paths or references
# personal screenshots. The 80 gallery views load directly from disk.
gallery=(car/'livery.html').read_text()
start='href="../Play/RB20.html#rb20">进入游戏'
assert gallery.count(start)==1
gallery=gallery.replace(start,'href="../RB20.html#rb20">进入游戏' if game else 'href="RB20.blend" download>打开工程')
a,b=gallery.index('<a href="compare.html">'),gallery.index('</footer>')
official=gallery[gallery.index('<a href="https://www.formula1.com/',a):].split('</a>')[0]+'</a>'
extra=''
if game:
    extra='''<a href="../RB20.html#rb20-front">游戏内前翼 ↗</a>
<a href="../RB20.html#rb20-studio">整车摄影棚 ↗</a>
<a href="../RB20.html#rb20-wing">赛道光照 ↗</a>
<a href="previews/RB20-FrontWing.mp4">前翼动态特写 ↗</a>'''
else:
    extra='<a href="previews/wing-studio.jpg">游戏内前翼 ↗</a>'
gallery=gallery[:a]+extra+'''
<a href="textures/layout.json">贴图坐标 ↗</a>
<a href="RB20.blend" download>Blender ↓</a>
<a href="RB20.glb" download>GLB ↓</a>'''+official+'\n'+gallery[b:]
assert '../Play' not in gallery and '../Circuit' not in gallery and '.zip' not in gallery
guide=(car/'README.md').read_text()
details=guide[guide.index('打开 Blender 工程，在大纲视图中'):guide.index('## 参考照片与还原范围')]
source=guide[guide.index('## 参考照片与还原范围'):guide.index('游戏采用 3.60 米轴距')]
source=source.replace('银石特别涂装与当时的模型、贴图及游戏保存在独立压缩包中。','')
readme='''# Oracle Red Bull Racing RB20 · 2024 年发布会 · 1 号车

- [Blender 工程](RB20/RB20.blend) 内嵌 33 张贴图，可以直接打开和渲染。
- [GLB 文件](RB20/RB20.glb) 包含整车及中立姿态的虚构车手。
- 使用浏览器打开 [图集与材质查看页](RB20/livery.html)，可以断网浏览 37 张图片和 11 组贴图。滚轮缩放，拖动平移。按数字键 1 查看原始尺寸，按 0 显示全图。
- [贴图目录](RB20/textures/) 包含颜色、法线和材质数据。可按 [分区坐标](RB20/textures/layout.json) 查找对应零件。
- `RB20/source` 包含建模、绘制涂装、渲染和检查模型的脚本。`W11/source` 包含模型使用的四份共用脚本。请保留两个目录之间的相对位置。
- 这个模型包独立于游戏压缩包。引用游戏视角的 JPG 是实际游戏中的静态截图。

![前翼](RB20/previews/wing-studio.jpg)

## 工程控制和材质

'''+details.replace('](previews/','](RB20/previews/')+source.replace('`source/emblems`','`RB20/source/emblems`')+'''## 重新生成

如需修改参数后重建模型，使用 Blender 5.2.3 在解压后的根目录执行下面的命令。示例适用于 macOS。输出写入新建的临时目录，原有工程不受影响。

```sh
set -eu
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
export RB20_OUT="$(mktemp -d)"
RB20_LOD=2 "$BLENDER" -b --factory-startup --python-exit-code 2 --python RB20/source/build.py
for test in check_blend check_wing check_clearance check_hands
do
  "$BLENDER" -b --factory-startup "$RB20_OUT/RB20.blend" --python-exit-code 2 --python "RB20/source/$test.py"
done
echo "$RB20_OUT"
```

使用安装了 NumPy 的 Python 执行 `python3 RB20/source/check_uv.py`，可以检查包内 GLB 的贴图坐标。游戏坐标解码测试 `check.cjs` 保留在游戏开发目录中。

修改 PNG 后需要重建工程，已有的 Blender 文件使用创建时打包的贴图。将 `RB20_LOD` 设为 0 或 1，可以生成另外两档精度的 GLB。

使用 Python 3.12、NumPy 和 Pillow 运行 `python3 RB20/source/paint.py` 可以重新绘制全部贴图。它会覆盖现有的 PNG 和分区坐标。请保留对原图的手动修改。字体默认取自 macOS 补充字体目录，也可以通过 `RB20_FONTS` 指定包含 Arial、Arial Bold、Arial Black、Brush Script 和 Times New Roman Bold 字体的目录。

可以使用 macOS 终端中的 `shasum -a 256 -c SHA256SUMS` 验证解压后的文件。
'''
records={'README.md':readme.encode(),'RB20/livery.html':gallery.encode()}
if game:
    add(car/'source','pack.py')
    add(root/'W11/source','pack.py rotor.py visibility.py')
    version=game.read_bytes()
    assert version.count(b'<script id="rb20-data"')==1 and b'"FrontWing"' in version
    assert json.dumps('RB20 • 2024 launch').encode('ascii') in version
    assert (car/'source/studio.js').read_bytes().strip() in version
    assert b'#rb20' in version and b'garage.rb20' in version
    del version
    instructions='''- 用支持 WebGL 2 的桌面浏览器打开 [RB20.html](RB20.html) 即可离线驾驶。游戏所需的模型、代码和贴图已经内嵌。
- 双击 [前翼近景](RB20-front.html) 直接查看前翼。拖动旋转，滚轮缩放。按 `L` 切换光照，`H` 隐藏界面，`C` 查看其他部位。
- 在发车位置按 `G` 查看前翼，`P` 查看整车。按住 `W` 起步，`A` 和 `D` 转向，`S` 制动，`C` 切换驾驶视角。发车前按 `B` 进入进站练习，沿黄线驶入 12 号工位。
- [前翼动态特写](RB20/previews/RB20-FrontWing.mp4) 展示两种光照中的同一套车身和翼片，时长 20.6 秒。
- 独立的 Blender 和 GLB 文件可供编辑。修改它们不会自动改变 HTML 内嵌的模型。'''
    readme=readme.replace('- 这个模型包独立于游戏压缩包。引用游戏视角的 JPG 是实际游戏中的静态截图。',instructions)
    readme=readme.replace('四份共用脚本','共用脚本和游戏打包工具')
    readme+='''
## 将修改后的涂装放进游戏

在解压目录中修改 `RB20/textures` 里的 PNG，保留原始尺寸和文件名。使用安装了 NumPy 和 Pillow 的 Python 3.12，在包含 `RB20.html` 的目录中执行下面的命令。

```sh
python3 RB20/source/pack.py .rb20-cache --portable --textures-only
```

生成的 `RB20-Custom.html` 包含新的贴图，双击即可离线驾驶。原版游戏和原来的自定义文件都会保留，重名时新文件会加上数字编号。运行时无需保留缓存目录。这个命令只改变游戏里的贴图，工作目录里的 Blender 和 GLB 文件保持原样。

如需把建模脚本的修改一起放进游戏，使用已经设置好的 `BLENDER` 环境变量，在同一个目录中执行下面的命令。请保留游戏使用的部件名称、材质、转向和悬架控制关系。

```sh
set -eu
export RB20_OUT="$(mktemp -d)"
for level in 0 1 2
do
  RB20_LOD="$level" "$BLENDER" -b --factory-startup --python-exit-code 2 --python RB20/source/build.py
done
python3 RB20/source/check_uv.py "$RB20_OUT"/RB20*.glb
python3 RB20/source/pack.py "$RB20_OUT" --portable
```
'''
    records.update({'README.md':readme.encode(),'RB20.html':game,
                    'RB20-front.html':root/'Play/RB20-front.html',
                    'RB20/previews/RB20-FrontWing.mp4':car/'previews/RB20-FrontWing.mp4'})
for f in files:
    assert f.is_file(),f
    name=f.relative_to(root).as_posix()
    assert name not in records
    records[name]=f
def digest(data):return sha256(data if isinstance(data,bytes) else data.read_bytes()).hexdigest()
checks={name:digest(data) for name,data in records.items()}
records['SHA256SUMS']=''.join(value+'  '+name+'\n' for name,value in checks.items()).encode()
with NamedTemporaryFile(suffix='.tmp',dir=dest.parent,delete=False) as f:
    stage=Path(f.name)
try:
    with ZipFile(stage,'w',compression=ZIP_DEFLATED,compresslevel=5) as archive:
        for name,data in records.items():
            if isinstance(data,bytes):archive.writestr(prefix+name,data)
            else:archive.write(data,prefix+name)
    with ZipFile(stage) as archive:
        assert archive.namelist()==[prefix+name for name in records]
        assert archive.read(prefix+'SHA256SUMS')==records['SHA256SUMS']
        for name,sha in checks.items():
            assert sha256(archive.read(prefix+name)).hexdigest()==sha,name
    stage.chmod(0o644)
    stage.replace(dest)
finally:
    stage.unlink(missing_ok=True)
print('Verified',len(records),'files in',dest,dest.stat().st_size,'bytes')
