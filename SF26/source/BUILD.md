# SF-26 · 重建与复核

## 环境

在 `SF26` 目录执行命令。交付时使用 Blender 5.2.3 LTS、Python 3.12.13、Node.js 24.17、Playwright Core 1.66.1 与 FFmpeg。依赖版本见 [requirements.txt](requirements.txt) 和 [package-lock.json](../game/package-lock.json)。已经生成的模型、图集和游戏可直接离线打开，无需安装构建工具。

```sh
mkdir -p work
python3.12 -m venv work/.venv
export PYTHON="$PWD/work/.venv/bin/python"
export BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
"$PYTHON" -m pip install -r source/requirements.txt
npm ci --prefix game
export NODE_PATH="$PWD/game/node_modules"
```

在已有项目环境中，也可以设置 `PYTHON="$PWD/../RB22/work/.venv/bin/python"` 和 `NODE_PATH="$PWD/../RB22/work/node_modules"`。这些路径仅用于读取依赖。浏览器验证还需将 `VD_CHROMIUM` 指向本地 Chromium 可执行文件。

## 模型和游戏资产

```sh
sh source/rebuild.sh
```

脚本在新建的 Blender 后台进程中运行，将更新当前 SF26 目录中的同名模型、测量、校验及临时文件。使用 `GAME=0 sh source/rebuild.sh` 可以仅构建原生工程和 GLB。

1. [parts.py](parts.py) 对 [原车](../../Garage/models/ferrari_sf26.glb) 进行 SHA-256 核对。默认重建命令传递 `--cache-only`，保留随包提供的高清贴图。原文件中的坐标依次变换为 `(-x,-z,-y)`，再按缓存的 `(x,-z,y)` 进入 Blender。单位为米。车壳的刚体位移记录在 [survey.json](../checks/survey.json)。
2. [measure.py](measure.py) 使用胎面轴向的 24 个截面、两侧胎壁和轮辋座拟合四个轮位，独立划分前翼的两层活动面。[grip_field.py](grip_field.py) 从握把两面求交，建立手指与按钮的间隙数据。
3. [build.py](build.py) 组织原始车壳、涂装、车轮、制动器、驾驶员和机械部件。[shell.py](shell.py) 根据网格、连通区域和翼面编号归类。保留三角形的原编号和 UV，车漆和透明贴花使用原图。转向机构、四轮拆卸、手指动作和踏板由 [rig.py](rig.py) 连接。着色与场景设置见 [stage.py](stage.py)。
4. 使用 `SAVE=1` 打包原生工程。另起进程以 `RIG=0 EXPORT=1` 生成静止 GLB。[glb_finish.py](glb_finish.py) 逐个三角形恢复原始分离法线，修补少数退化切线，移除 19 号贴图内冗余的标准 sRGB 配置块。像素数据单独核验。
5. [check_geometry.py](check_geometry.py) 同时核对有方向的面集合，以及每个原始三角形的三个角点。[inventory.py](inventory.py) 核对全部 989 个区域。[check.py](check.py) 在关闭自动脚本的情况下重开工程，对驱动器求值并检查运动间隙。[envelope.py](envelope.py) 使用游戏的头盔偏转及侧倾角作 117 组额外检查。
6. [prepare.py](../game/prepare.py) 按实际运动部件与材质合并绘制批次，保留局部旋转四元数。逐顶点法线两侧各采样 64 条射线计算环境遮蔽。车漆和图案以无损 WebP 存储，文字与图案坐标保留 32 位浮点精度。[pack.cjs](../game/pack.cjs) 生成三套索引，防止关键灯具在简化时消失。结果为 `work/ferrari_sf26_44.js`。

复查高清纹理出处时，把已校验的 [F1-Replay 同源文件](https://github.com/k0bekode/F1-Replay/blob/00c95f4679386fa5632ea9dae15795c8270d58ae/assets/cars/2026/manifest.json) 置于 `work/full.glb` 后运行 `"$PYTHON" source/match.py`。匹配是从原始文件到高清文件的单向查询。该步骤仅用于更新或复查贴图，随包已有所需的全部贴图。直接运行不带 `--cache-only` 的 `parts.py` 会用原始分辨率覆盖这些文件。

`ART=1 sh source/rebuild.sh` 还会执行 [artwork.py](artwork.py) 和 [finishes.py](finishes.py)，重画驾驶员图案、仪表、热变色金属及制动盘表面。字体按 macOS 的 Supplemental 字体目录读取，可以通过 `SF26_FONTS` 指定目录。碳纤维、胎面、胶料与微纤维基础图随包提供。

## Cycles 成图与对比

```sh
sh source/photos.sh
sh source/web_assets.sh
```

[photos.sh](photos.sh) 使用 128 采样生成 27 张展车图，包含不同翼片姿态和转向特写。八组对照使用相同的 [studio.py](studio.py)，宽度 2,304 像素，56 采样。两次渲染保存并逐项比对相机矩阵、投影、尺寸、灯光、世界环境、色彩管理、曝光和随机种子。重制版的八项控制器必须全部为零。仅重做对比时使用 `RENDER_HERO=0 RENDER_STEER=0 sh source/photos.sh`。网页预览由 FFmpeg 另行编码，放大查看时读取 PNG 原图。

单张重渲示例

```sh
SPP=128 DEST=previews "$BLENDER" -b --factory-startup --disable-autoexec SF26.blend \
  --python-exit-code 1 -P source/render.py -- Hero:5120
```

## 游戏接入及验证

```sh
"$PYTHON" game/install.py
node game/laps.cjs
sh game/shots.sh
"$PYTHON" game/audit.py
node game/ontrack.cjs
FINE=1 WIDTH=1920 HEIGHT=1080 node game/ontrack.cjs
node game/onboard.cjs
"$PYTHON" source/media.py
```

[install.py](../game/install.py) 默认只生成 `work/site` 下的隔离预览。模型、展示和外观代码都保存在 `SF26/game`。脚本逐一检查主页面和共享源文件的标记，更新车型键、相机、动力、轮位、正赛和进站调用。验证前后对照时可在原项目运行 `node game/isolation.cjs`，再执行 `"$PYTHON" game/preserve.py --record` 记录已有文件摘要。

[shots.sh](../game/shots.sh) 直接打开八个原始入口，并用临时页面副本检测实时转向、能量、双车正赛和换胎。浏览器处于断网状态。`game/poses.cjs` 须在 `game/audit.py` 之前运行。后者回读压缩包内的每个绘制批次，对照 Blender 的姿态算法。`game/ontrack.cjs` 按实际浏览器刷新节奏运行两圈，`game/onboard.cjs` 则以两次 120 Hz 计算生成一帧录像，使用同一时钟渲染引擎和环境声。两种测量互相独立。

发布到完整项目时重新执行 `"$PYTHON" game/install.py` 核对缩略图及最新共享文件。如果共享文件有变化，需要在最新预览上再次验证。执行 `"$PYTHON" game/install.py --publish` 后，使用 `"$PYTHON" game/preserve.py` 核对记录。直接测量正式入口可在各浏览器脚本之前设置 `ENTRY=../index.html`。运行 `node game/gallery.cjs` 检查所有图片、放大、八组对比、视频定位、六种窗口尺寸和本地链接。

[check_rebuild.py](check_rebuild.py) 接受第二份已重建的 SF26 目录作为参数。对照结果见 [rebuild.json](../checks/rebuild.json)。两次构建的游戏数据逐字节一致，GLB 顶点、索引、法线、两套 UV 和图像一致。Blender 导出的 1,795,424 个切线分量中有 22 个出现浮点差异，最大绝对值约 0.00010。

## 离线发布

在原项目的 `SF26` 目录运行 `sh source/release.sh`。脚本生成候选压缩包并解压到独立目录，验证所有 SHA-256、CRC、本地链接、图集和浏览器入口。通过后才替换 `Play/SF26.zip`。压缩包包含当前游戏、模型、贴图、图集、校验与 SF-26 源码。包内暂停菜单指向本车图集，车库省略独立展厅和其他车型的图集。车队与车型选择保持可用。项目内各自的展厅和图集不受影响。
