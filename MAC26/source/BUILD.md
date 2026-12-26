# MAC-26 复现与验收

2026-12-26 · Codex

[交接要求](../HANDOFF.md) · [模型使用](../README.md) · [检查结果](../checks/REPORT.md) · [署名与素材](../CREDITS.md)

## 环境

交付在 Windows、PowerShell 7.7、Python 3.12、Blender 5.3.1、Node.js 22 和桌面 Chrome 上核查。Blender 自己运行建模代码。外部 Python 负责解析、保存缓存、对比、光照烘焙与打包。浏览器验收使用 Playwright Core 调用本地 Chrome。所有验收均在本机执行。

已交付的游戏与画册可直接离线使用。需要重建时，在项目根目录或完整解压后的根目录准备开发依赖。首次安装需联网或已有依赖缓存。若已有项目环境，可跳过安装。

```powershell
py -3.12 -m venv .venv
$env:PYTHON = (Resolve-Path .venv/Scripts/python.exe).Path
& $env:PYTHON -m pip install -r MAC26/source/requirements.txt
npm ci --prefix MAC26/game
$env:BLENDER = 'D:/professional_software/blender/blender.exe'
$env:VD_CHROMIUM = 'C:/Program Files/Google/Chrome/Application/chrome.exe'
```

## 重建命令

```powershell
# 从随包贴图重建模型并执行 Blender、GLB、干涉和 glTF 检查
pwsh -File MAC26/source/rebuild.ps1

# 重建三档游戏资源，输出预览，保留当前主页面
pwsh -File MAC26/source/rebuild.ps1 -Game -Test

# 同步模型到当前游戏，运行全部实机检查
pwsh -File MAC26/source/rebuild.ps1 -Game -Publish -Test

# 在现有模型和发布页面上单独复跑浏览器测试
pwsh -File MAC26/source/rebuild.ps1 -Existing -Test

# 包含贴图重提、全套渲染、游戏、实测、打包与解压检查
pwsh -File MAC26/source/rebuild.ps1 -Textures -Images -Game -Publish -Test -Package
```

脚本会更新对应输出，建议在完整项目副本上重建。默认只处理 MAC26 目录。使用 `-Game` 时还会写入根目录的 `.mac26-preview.html` 及 `Garage/data/cadillac_mac26_detail.js`。只有 `-Publish` 更新主页面、车库、赛道源码、展厅清单和缩略图。装配器在写入前检查时间戳，并对同一份源码连续应用两次补丁核对幂等性。

`-Existing` 跳过网格重建，搭配 `-Test` 或 `-Package` 可直接复查成品。重新烘焙游戏或渲染对照需要先有建模缓存。完整重建使用已有的原车与同源高清文件，离线包内包含二者。需要校准字体时可将 `MAC26_FONTS` 指向本机字体目录。使用预制贴图的默认重建不依赖文字重新排版。

## 输入和坐标

- [原车 GLB](../../Garage/models/cadillac_mac26.glb) 的 SHA-256 为 `cdfd23ddf1d2c0466a776ba4a90729cce5c67f46048418d8ad5a44385d909263`。不得用另一辆车的中心点替代。
- 同源高清文件为 `MAC26/work/full.glb`，SHA-256 为 `53ac923f13fc53571b7086c7941da335ce85703751fda14ed75605abb3c923b9`。[match.py](match.py) 按原始位置与 UV 校验 8 种同源材质。[原始和高清贴图尺寸](../checks/maps.json)。
- [parts.py](parts.py) 的 `--cache-only` 不覆盖纹理。若不带此开关，须再执行 [match.py](match.py) 恢复高清图。[rubber.py](rubber.py) 从原胎标生成法线和粗糙度。服装、手套、仪表和头盔由 [instruments.py](instruments.py) 绘制。
- 解析坐标为横向 X、向上 Y、向后 Z，单位米。Blender 映射到 (x, −z, y)。车身升高 40 毫米，游戏再沿 Z 减去 95.9995 毫米，使前后轴位于约 ±1.7000355 米。前轮外倾导致轮心较标称半径高约 2.859 毫米。
- [shell.py](shell.py) 分别处理车身、贴花与 11 号。01.000 使用原始索引共边划分。08.050、051、053、054 为前翼上连接片。02 固定在车身。后翼两张贴花合计 136 面，与上翼共用 RearFlap。
- 中立模型层级依次为 King、Camber、Spin、Carrier。前轮绕 King 转向，Camber 保持外倾。盘体属于 Spin，轮组属于 Carrier。进站适配在游戏实例中把两组显示名分别改为 Rotor 和 Spin，脚本仍按原有键访问，轮轴与制动盘不会随轮组移走。

## 工序和验证

1. [build.py](build.py) 依次载入原件、轮组、制动、紧固件、车手、头盔和驱动器。保存工程时嵌入材质贴图，GLB 独立以中立姿态导出。[glb_finish.py](glb_finish.py) 修正倒角处的少量奇异切线。
2. [check.py](check.py) 在禁用自动脚本的 Blender 中重新打开工程。[clearance.py](clearance.py) 用 BVH 扫描转向、罩体、头盔和翼片固定区域。[check_geometry.py](check_geometry.py) 通过逆变换检查原件有向三角形、UV 和法线，再调用 [glTF Validator](validate.cjs)。
3. [prepare.py](../game/prepare.py) 在最终空间按运动节点、材质与特殊功能分组，前后两面各采样 64 条遮蔽射线。[pack.cjs](../game/pack.cjs) 复用顶点并简化索引。车号、贴花、灯珠、仪表与镜面保留完整索引。[unit.cjs](../game/unit.cjs) 逐批复查，构建目录存在浮点缓存时还会验证压缩误差。
4. [reference.py](reference.py) 读取原版 GLB，[studio.py](studio.py) 统一对照机位和曝光。原交接的 5 张基准保留，复拍使用独立前缀。主图与机械特写来自 [render.py](render.py) 和 [stage.py](stage.py)。[reference.cjs](../game/reference.cjs) 的新版实拍只加拍摄机位。旧版实拍取自首次修改前保留的游戏快照，包内保留基准图与旧加载代码，未重复附带整份旧主页面。
5. [entry.cjs](../game/entry.cjs) 直接打开启动页。[check.cjs](../game/check.cjs)、[road.cjs](../game/road.cjs)、[pit.cjs](../game/pit.cjs)、[lap.cjs](../game/lap.cjs) 只在临时测试副本中暴露状态。退出后清理副本。运行 [gallery.cjs](../game/gallery.cjs) 复查图集链接、视口、键盘、触摸与原图。
6. 在项目根目录运行 `& $env:PYTHON MAC26/source/package.py` 可单独打包，再加 `--unpack` 校验归档和每个解压文件。解压位置记在 `MAC26/checks/package.json`。压缩包内部的选车页只保留本车图集，暂停面板通往随包车库。步行展厅只更新 [collection.json](../../Hall/src/collection.json) 中的车辆路径，展厅场景由其自身的制作流程生成。

代码与资产来源见 [CREDITS.md](../CREDITS.md)。脚本使用项目 RB22、RB20 和 W17 已有的几何、打包与检验方式。渲染器、字体和依赖版本可能改变二进制内容，复现结果应以几何、贴图与动作测试为准。
