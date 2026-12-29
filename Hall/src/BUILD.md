# 展厅工程制作与验证

可直接打开 `Hall/Vale-Dourado.blend` 编辑场景，或双击 `Hall/index.html` 离线参观。网页文件不需要 Node、Python 或 Blender。展厅使用本项目中的 14 份模型，入口设在主游戏暂停界面、车库和 `Play/Hall.html`。

## 编辑

- `collection.json` 保存来源、顺序、色彩、极角、展台高度和赛车朝向。所有长度按米计算。展厅原点在入口，Blender 使用 Z 轴向上，网页使用 Y 轴向上。平面坐标从 Blender 的 (x, y) 映射为网页的 (x, -y)。
- `geo.mjs` 根据实际网格统一方向、比例和地面。W14 原件的 0.785 缩放已在生成 `W14/W14.glb` 时应用，展厅按米直接读取。静止陈列时隐藏独立的车手与手套组件，保留 X-01 封闭座舱内部。网格和纹理来源见 `../credits.html` 及 [W14 署名](../../W14/CREDITS.md)（2026-12-26 · Codex）。
- `architecture.py` 生成弧形阶梯、展台、铭牌、灯带与墙面。主厅、二层和三层地面高度分别为 0、1.36 和 3.16 米。变更建筑边界时同步修改 `walk.mjs` 中的步行范围、楼梯与展台半径，并重新运行 `walking-test.mjs`。
- `build.py` 设置灯光和展厅机位。`portraits.py` 根据车长与朝向设置单车摄影机位。`spatial.py` 写入实时展厅的建筑网格、材质参数、相机与照片点击区域。`panels.py` 安装入口技术图与楼梯指示牌。
- `room.mjs`、`world.mjs`、`walk.mjs`、`map.mjs` 与 `app.mjs` 实现实时灯光、车辆加载、移动、导览和照片浏览。`bundle.mjs` 生成离线脚本。单独修改界面代码时执行 `node src/bundle.mjs` 即可。网页入口和样式在 `../index.html` 与 `../exhibit.css`。
- `occlusion.mjs` 输出车身网格供 Embree 使用，`bake.py` 计算顶点环境遮蔽和每辆车的地面接触阴影。`drawings.py` 按正投影生成入口工程图。`pack.mjs` 将车辆整理为静态网格，远处使用 meshoptimizer，近处保留完整展示三角面，纹理压缩为 WebP。网页在本地文件下使用脚本载入 gzip 数据。装载单车时分批上传贴图。
- `photos.py` 导出摄影图和目录缩略图。`package.py` 核对成图尺寸、显示网格和压缩包完整性。`links.py` 可以重新添加主游戏和车库入口，已有链接会保留。

## 完整重建

以下命令从 `Hall/` 运行。制作环境为 Apple Silicon、Blender 5.2.3、Node 24、Python 3.12。字体使用 macOS 的 Arial、Arial Bold 和 DIN Alternate Bold。Blender 可执行文件默认为 `/Applications/Blender.app/Contents/MacOS/Blender`。重建会写入同名输出文件。手工编辑后的工程请另存。

```sh
npm ci --prefix src
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r src/requirements.txt
export HALL_WORK="$PWD/work"
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
node src/geo.mjs
src/blender.sh import_cars
node src/occlusion.mjs
python src/bake.py
python src/drawings.py
node src/pack.mjs
SAVE="$PWD/Vale-Dourado.blend" src/blender.sh build
node src/bundle.mjs
python src/print.py
python src/package.py
```

摄影母版默认位于 `work/masters`。指定 `OUT` 可改变母版目录。重复运行会跳过已有母版，修改相机后可以设置 `REDO=1` 重新生成指定画面。

```sh
REDO=1 python src/print.py 4096 64 Hall Arrival Balcony
REDO=1 python src/print.py 3200 48 w11_portrait
```

在 Blender 文件中，按场景集合可以独立选择建筑、灯光、各辆赛车、相机和入口技术图。网页和摄影使用不同的绘制方式，保留了相同的展位及展示比例。实时展厅采用环境反射与地面反射，摄影采用 Cycles 光线追踪。仅修改 Blender 文件不会自动改写网页数据。

## 检查

```sh
"$BLENDER" -b --factory-startup --disable-autoexec Vale-Dourado.blend --python-exit-code 1 -P src/inspect_scene.py
node src/walking-test.mjs
npx --prefix src playwright install chromium
node src/verify.mjs all
node src/entry-test.mjs
node src/compatibility.mjs
node src/traversal.mjs
```

可通过 `CHROMIUM` 指定已安装的 Chromium 测试程序，`TEST_OUT` 指定截图目录。浏览器测试使用离线环境。结果保存在 ../checks 中。traversal.json 记录两段快走路线的浏览器帧间隔，具体数值会随设备和后台负载而变化。


## 重建两座 RB14 展台

在项目根目录运行 `RB14/source/hall.sh`。脚本从已经打包的展厅工程里提取其余 12 辆车的展厅版本，在没有 W14、W17 和 MAC26 独立作者文件时也能完整保留旧展车。两款 RB14 的新模型由各自的 GLB 导入，车身、轮组和驾驶舱布置采用中立姿态。展台在地面层左右 33°，距展厅原点 11.75 米。网页的 `walk.mjs` 根据展台高度区分所在楼层。

按照 `RB14/source/requirements.txt` 准备 Python 环境，使用 `npm ci --prefix Hall/src` 安装浏览器构建依赖。运行 `RB14/source/museum-photos.sh` 生成新增机位和受影响的全景照片。需要替换已有摄影原图时设置 `REDO=1`。浏览器交付共 14 辆赛车、92 个摄影机位和 14 张目录缩略图。
