# 重建 W17 · 63

2026-12-26　|　Codex

本次使用 Windows、Blender 5.3.1、Python 3.12.12、Node.js 22、Chrome 和 RTX 4060。下列命令在 PowerShell 中运行。Blender 和 Chrome 的位置按安装位置设置。游戏与图集日常使用无需安装这些构建依赖。

## 准备

在项目或完整离线包的根目录启动。只克隆到源码时先按根目录说明恢复 `W17`、`RB22/textures`、`Garage/previews` 和主游戏资源。仓库原始发布快照中的主入口与贴图可能早于重制版。原车 SHA-256 应为 `438224636a7894e4c7da03fd07c4ab7e57506ee4a725e90163730b693d81f3cc`。

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$blender = 'D:\professional_software\blender\blender.exe'
$env:VD_CHROMIUM = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$env:PYTHONUTF8 = '1'
uv venv --python 3.12 .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
uv pip install --python $py -r W17/source/requirements.txt
npm ci --prefix W17/game
Set-Location W17
& $py source/parts.py --cache-only
& $py source/calibrate.py
```

`parts.py` 在游戏坐标下拆解源网格，`calibrate.py` 计算轴心、法线、区域归属及运动节点。建模直接读取随包提供的 `textures`。如需重制九张高清图和程序贴图，在此处依次运行以下命令。`match.py` 依赖 `work/full.glb`，验证 SHA-256 和每个位置与 UV 的同源性。`materials.py` 在完整仓库中复用 RB22 的纹理组，在独立包内使用 W17 已带的副本。生成装备文字时字体依赖本机环境。

```powershell
& $py source/match.py
& $py source/materials.py
```

## 工程、导出与校验

游戏坐标中 X 向右、Y 向上、Z 指向车尾，单位米。Blender 映射为 `(x, -z, y)`。轮组关系为 `King → Incline → Spin → Carrier`。方向盘、翼片与镜心使用 [axes.json](../checks/axes.json) 的标定。下列每一行 Blender 调用使用独立进程。可将 `CYCLES_BACKEND` 设为 `OPTIX`、`CUDA` 或 `METAL`，无可用设备时走 CPU。

```powershell
$env:SAVE = '1'
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/build.py
$env:SAVE = $null
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 W17.blend -P source/check.py -P source/clearance.py
$env:EXPORT = '1'
$env:RIG = '0'
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/build.py
$env:EXPORT = $null
$env:RIG = $null
& $py source/glb_finish.py W17.glb
& $py source/check_geometry.py
node source/validate.cjs
```

`glb_finish.py` 仅修补倒角尖端的退化切向量。`check_geometry.py` 在两个方向核对三角面集合，按循环置换保留绕序。它反解轮轴变换、柱管平移和 44 mm 地面偏移，在 `checks/parts.csv` 记录全部 999 个区域。编号 02、04、18、21 的归档 UV 位于第二套坐标中。

## Cycles 图像

```powershell
$env:DEST = 'previews'
$env:SPP = '88'
& $blender -b --disable-autoexec --python-exit-code 1 W17.blend -P source/render.py -- Hero:4096 Left:3000 Right:3000 Ground:2688 Front:2304 RearWing:2304 Rear:2304 Tail:2688 Rim:2304 Tyre:2304 Lock:1920 Service:2400 Driver:2464 Helmet:2304 Halo:2304 Inlet:2304 Shoulder:2304 Outlet:2160 Brake:2160 Top:2560 Suspension:2048 Deck:2304 Controls:2048 Trackside:2688
$env:CARD_SHIFT = '1.85'
$env:PREFIX = 'Glint'
& $blender -b --disable-autoexec --python-exit-code 1 W17.blend -P source/render.py -- Shoulder:2304
$env:CARD_SHIFT = $null
$env:SPP = '72'
$env:PREFIX = 'Active'
$env:STEER = '13'
$env:AERO = '1'
$env:THROTTLE = '1'
$env:UPSHIFT = '1'
& $blender -b --disable-autoexec --python-exit-code 1 W17.blend -P source/render.py -- Front:2304 RearWing:2304 Driver:2464 Trackside:2688
foreach ($n in 'PREFIX','STEER','AERO','THROTTLE','UPSHIFT','DEST') { [Environment]::SetEnvironmentVariable($n,$null,'Process') }
$env:SPP = '18'
$env:WIDTH = '1440'
$env:FOLDER = 'previews'
$env:OUT = 'After'
$env:RIG = '0'
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P source/build.py
foreach ($n in 'SPP','WIDTH','FOLDER','OUT','RIG') { [Environment]::SetEnvironmentVariable($n,$null,'Process') }
```

五张原车基准保留在 `reference/Original*.jpg`。如要另行重现，在相同的 WIDTH 和 SPP 下指定 `FOLDER=work`、`OUT=Recheck`，然后运行 `-P source/reference.py`。原车和重制版共用 `studio.py` 的相机、世界、灯组、色彩映射和压缩参数。游戏对照由 `baseline.cjs` 固定八组看车参数。`Before` 仅在接入前运行，已接入的工作区保留现有前图。

## 游戏、图集和独立包

```powershell
& $py game/prepare.py work
node game/pack.cjs work
& $py game/install.py
node --max-old-space-size=8192 game/check.cjs ../.w17-preview.html
node --max-old-space-size=8192 game/road.cjs ../.w17-preview.html
foreach ($mode in 'PIT','RACE','MEASURE') {
  [Environment]::SetEnvironmentVariable($mode,'1','Process')
  node --max-old-space-size=8192 game/check.cjs ../.w17-preview.html
  [Environment]::SetEnvironmentVariable($mode,$null,'Process')
}
node --max-old-space-size=8192 game/baseline.cjs After ../.w17-preview.html
& $py game/install.py --publish
node game/entry.cjs
$env:FINAL = '1'
node game/gallery.cjs
& $py source/package.py --extract
node game/entry.cjs work/unpacked
node game/gallery.cjs work/unpacked/W17
```

- 预装配只写专用数据与 `.w17-preview.html`。`--publish` 重新读取当前主入口和公共源文件，验证重复装配结果及文件时间，更新 W17 模块、公共挂接点和缩略图。主入口是大型离线文件，修改时保留其他车型的编码资源。
- `check.cjs` 的普通、PIT、RACE、MEASURE 四种模式分别检查查看与切车、后视与换胎、同车对手、索引和运动数据。它与 `road.cjs`、`baseline.cjs` 仅在临时副本上加入读取探针。`entry.cjs` 直接打开分发入口。各组冷启动使用新的本地浏览器上下文。
- `entry.cjs` 保存摄影棚、发车格、驾驶舱、进站入口。其余实拍位于 `work/game`，对应 `straight、duel、service、mirrorL、mirrorR、active、braking、release、steer`。归档时将这些 JPEG 复制到 `previews`，加 `Game` 前缀并将首字母大写。只复现图集时可使用包内已有截图。
- 独立包内 `SHA256SUMS` 覆盖除清单自身外的所有文件。`source/package.py --verify` 验证已有压缩包、完整解压并遍历校验散列。测试不会向外发送数据。
