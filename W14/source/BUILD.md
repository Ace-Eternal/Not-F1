# W14 · 本地重建与回归

2026-12-26 · Codex · Windows / PowerShell 7

游戏、图集与内嵌贴图的 Blender 工程可以独立打开。以下步骤供需要重新建模、渲染或打包的人使用。建议在完整离线包的解压副本中编译，避免覆盖已经验收的模型、图片或共享入口。

## 环境

实测 Blender 5.3.1、Python 3.12.12、Node.js 22.22.0、Chrome 159.0.8154.113、PowerShell 7 和含 libwebp 的 FFmpeg。Cycles 使用 RTX 4060 的 OptiX。脚本也可选择其他可用的 Cycles 设备，无 GPU 时回退到 CPU。设备枚举出现 HIPEW 提示后会打印实际选用的后端。本地生成文字优先使用 Arial Bold、Arial Bold Italic 和 Consolas Bold。安装的字体不同会影响装备与仪表贴图。

在项目根目录或压缩包的解压根目录打开 PowerShell。设置可执行文件路径并安装锁定依赖。已有项目环境时跳过创建环境的命令。

```powershell
$env:PYTHONUTF8 = '1'
$env:BLENDER = 'D:\professional_software\blender\blender.exe'
$env:VD_CHROMIUM = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
uv venv --python 3.12 .venv
$py = (Resolve-Path '.venv\Scripts\python.exe').Path
uv pip install --python $py -r W14/source/requirements.txt
npm.cmd ci --prefix (Resolve-Path W14/game).Path --ignore-scripts --no-audit --no-fund
npm.cmd ci --prefix (Resolve-Path Hall/src).Path --ignore-scripts --no-audit --no-fund
Get-Command node,pwsh,ffmpeg
```

网络只用于初次准备开发依赖，游戏和浏览器验收使用本地文件。缓存完备时安装命令也可增加 `--offline`。Blender 自带的 Python 运行 bpy 代码，外部 Python 负责拟合、图像、遮蔽与导出数据的反查。Khronos Validator、meshoptimizer 和 Playwright Core 使用 W14/game 的锁文件。展厅读取器使用 Hall/src 的 Three.js。

## 分阶段执行

以 [rebuild.py](rebuild.py) 为入口，每条命令独立可运行。上一步的产物或相应的随包文件需已存在。进程的完整输出写入 [checks](../checks/)，中间文件写入 W14/work。

| 命令 | 作用及核对点 |
| --- | --- |
| `& $py W14/source/rebuild.py inputs` | 验证原 GLB 的 SHA-256，重建 180 个网格的 NumPy 缓存、502 行部件表、材质清单及轮辋和握点校准。 |
| `& $py W14/source/rebuild.py model` | 包含 inputs。生成新增贴图，分别制作中立 GLB 和带绑定的 Blender 工程，修正导出切线及原法线，运行 Validator、逐面检查、Blender 重载和动作检查。 |
| `& $py W14/source/rebuild.py render` | 读取 W14.blend，按 5 批输出 30 张成品 PNG、车库图和页面缩略图。 |
| `& $py W14/source/rebuild.py compare` | 用原始相机渲染 5 组 2560 × 1440 对照及 5 张 1440 × 810 精修图。再读取 W14.blend，在原棚光下渲染 30 张与成品尺寸完全相同的原件图。 |
| `& $py W14/source/rebuild.py game` | 烘焙 AO、合批、生成三档索引，写入 Garage/data/mercedes_w14_detail.js 和根目录 .w14-preview.html，运行载荷、动力、浏览器和展车读取测试。 |
| `& $py W14/source/rebuild.py film` | 从已接入的主游戏生成 42 秒 WebGL 视频。按每秒 60 帧采集，使用 FFmpeg 的 libx264 编码，无音轨。中间帧写入 W14/work/film。 |
| `& $py W14/source/rebuild.py all` | 按上述流程重建，演示使用预览入口，并增加图集测试。更新游戏数据文件，主页面和公共源码保留到 publish 步骤。 |
| `& $py W14/source/rebuild.py publish` | 将 W14 模块按标记装入当前本地 index.html，更新公共源码、车库与展车清单，验证实际驾驶入口。不会上传到远端。 |
| `& $py W14/source/rebuild.py check` | 复核当前交付的 GLB、Blender、已接入的主游戏、图集与展车读取器。会重新拍摄游戏画面和生成缩略图。 |
| `& $py W14/source/rebuild.py package` | 由现有成品与检查记录生成 Play/W14.zip、摘要和本地清单。解压到独立目录，复核校验值，重开工程、导回 GLB，再运行车库、实驾、双车比赛及图集。 |

全套重建可依次执行 `all`、`publish`、`package`。只复核已有成品时可直接执行 `check`。装包以完整交付树为输入，保留原始证据、许可和重建复验记录。包内的根入口不含独立展厅跳转，影响范围见 [package.py](package.py)。文件摘要在重新渲染、写入测试报告或调整模型后会变化，应在所有工作完成后重新打包。

## 原件和坐标

- 原件为 `Garage/models/mercedes_w14.glb`，哈希由 [parts.py](parts.py) 固定。使用 `--cache-only` 保留 textures 中的 73 张原图。[check_geometry.py](check_geometry.py) 直接解码原件，再与原图逐像素比对。额外 24 张图由 [instruments.py](instruments.py) 生成。
- 缓存中 X 向右、Y 向上、Z 向后。将坐标乘以 0.785，再将高度下移 0.028 m。Blender 使用 (x, −z, y)。[calibrate.py](calibrate.py) 拟合前后外倾和轮心，保存转向、束带与 DRS 限位块的可逆装配数据。禁止再次缩放成品。
- [build.py](build.py) 按原型面、轮胎、制动、固定件、车手和绑定依次装配。`RIG=0 EXPORT=1` 生成中立 GLB，[glb_finish.py](glb_finish.py) 写回源法线并修复退化切线。`SAVE=1` 的独立进程创建 30 个相机、软光箱与暗旗，内嵌图像。工程无需启用自动执行。
- 原版 14 张游戏实拍在 [reference/game](../reference/game/)。在根目录运行 `node W14/game/baseline.cjs` 会从 `#w14-original` 复拍到 W14/work/baseline-replay。初次接入前的页面可额外传入旧页面路径与 `--before`。交接图 Original*.jpg 始终保留。
- [reference.py](reference.py) 定义原始基准灯光和 5 个正交视角。原件复拍时设置 `WIDTH=1440`、`SPP=18` 和新的 `OUT` 前缀。基准图的 2560 版本两边均采用 36 个采样上限。摄影棚 30 对使用同一份工程的 9 盏灯、相机、背景、景深与曝光，96 个采样上限。原版为 JPEG 98，精修版为 PNG。原车未安装动作机构，拆轮展示时对原网格整组作刚体平移或隐藏。
- [prepare.py](../game/prepare.py) 在中立姿态按材质和运动节点合批，并用 Embree 双面各 64 条射线烘焙遮蔽。场景不含重建依赖。meshoptimizer 只减少索引，不对车号、透明印刷、仪表等受保护批次简化。

## 单项检查

以下命令从根目录执行。单独重拍写到 work，避免改动已装包的原片。

```powershell
$env:SPP = '96'
$env:DEST = 'work/retake'
& $env:BLENDER -b W14/W14.blend --disable-autoexec --python-exit-code 1 -P W14/source/render.py -- Hero:4096 Driver:3840 Service:3200
$env:DEST = 'work/retake-original'
& $env:BLENDER -b W14/W14.blend --disable-autoexec --python-exit-code 1 -P W14/source/studio_reference.py -- Hero:4096 Driver:3840 Service:3200
Remove-Item Env:DEST,Env:SPP
node W14/game/launch.cjs
node W14/game/road.cjs
node W14/game/road.cjs Play/W14.html --performance
node W14/game/physics.cjs index.html --sweep
node W14/game/gallery.cjs
Get-FileHash Play/W14.zip -Algorithm SHA256
Get-Content Play/W14.zip.sha256
```

[check.cjs](../game/check.cjs) 只在临时 HTML 中以 120 Hz 驱动原游戏，采集仪表、正赛、轮胎与换胎的可重复状态。临时副本用后删除。[entry.cjs](../game/entry.cjs)、[launch.cjs](../game/launch.cjs) 与 [road.cjs](../game/road.cjs) 直接在离线 Chrome 中打开原页面，不装入测试代码。图集按实际解码尺寸、合成画面和手势检查。

在保留有 Play/W14.zip 及其同目录 SHA-256 文件的开发树，运行 `& $py W14/source/package.py --verify` 可独立解压并逐文件复验。解压包内部有单独的根目录 SHA256SUMS，按包内相对路径记录每个内容文件。工作区 W14/SHA256SUMS 对应项目原入口，不能代替包内清单。

[验收结果](../checks/REPORT.md) · [模型与操作](../README.md) · [素材授权](../CREDITS.md)
