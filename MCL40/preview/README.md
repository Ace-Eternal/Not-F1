# MCL40 1 号离线展厅

2026-12-26 制作，2026-12-30 更新 · Codex

双击上一级的 `index.html`。影棚图集从左侧面开始，另有正前、正后、俯视、车手眼位及方向盘正反面。每张图的预览与原图共用同一份 PNG。点「交互 3D」后，浏览器才会从同目录的 `preview` 读取 Three.js 和模型。图集、模型、材质与控制器全部本地运行。实车对照从顶部进入 `comparison.html`。三部有声影片、四部技术短片和 30 张摄影见 [影片页](../film.html)。另有六幅 8K 原图可在[机舱](../film.html#workshop)固定视角切层。展厅有 55 个三维机位和 7 个基准棚拍机位。作者和许可的外部链接需要联网。

推荐使用开启硬件加速，且支持 WebGL 2 和 DecompressionStream 的 Chrome 或 Edge。打开「操作与署名」可查看本次载入耗时。浏览器无法创建三维上下文时仍可用图集。

## 浏览

| 操作 | 效果 |
| --- | --- |
| 点击渲染图、滚轮、双指缩放 | 查看局部，放大后拖动平移。原图按钮打开母版 PNG |
| 左右方向键，Home / End | 上一个或下一个机位，首个或末个机位 |
| C | 打开当前模式的机位列表，方向键移动，回车确认。3D 可按整车、驾驶舱、车身与翼面、机械筛选 |
| + / − | 在图集或交互 3D 中缩放 |
| 图集 1 至 7 | 按底栏顺序选图 |
| 3D 1，2，3，4 | 左前全景、车手眼位、方向盘正面、方向盘背面 |
| 3D 5，6，7，8 | 前翼、后翼、拆轮检视、底板仰视 |
| V，R | 切换图集与三维，恢复当前机位 |
| H，F，I | 隐藏界面，全屏，操作与署名 |
| 交互 3D 中拖动、右键、滚轮 | 绕车、平移、推近。车手眼位固定眼点，拖动改为转头 |
| Q，E | 车手看左镜或右镜，再按一次回正 |
| T，P | 操作台，播放或暂停机构演示。独立制动机位慢转盘体，其余机位演示 16 秒循环 |
| A / D | 前轮转向 |
| G，Shift+G | 同步切换前后翼，按住 Shift 则以十分之一速度慢放 |
| W / S，Z / X | 加速或减速，左拨片降挡或右拨片升挡 |

三维控制台可旋转车轮、调节主动翼行程、拆装轮组、切换制动罩、压下离合拨片或调节尾灯。踏板机位还可分别调整制动和油门行程。仪表页可调示例车速、电池电量、电机功率和转速。改变车速或挡位会恢复转速联动。旗灯自检仅用统一的浅黄色点亮两侧各三枚灯。方向盘正反面与特写仅显示 Rack 子树。[车上制动器](../index.html#3d/Brake)移开左前轮组和内层盘罩，保留外侧风道、卡钳与车身。

按 G 或点「切至直道」「切至弯道」，前后翼共用一条 190 毫秒的全行程曲线。16 秒演示也采用该曲线。按 Shift+G 或点「慢放翼面」可把全程放慢到 1.9 秒。拖动滑块可在中途停下。系统启用「减少动态效果」时，翼面直接到达目标角度。

[McLaren 的规则问答](https://www.mclaren.com/racing/formula-1/2026/answering-your-questions-about-f1-regulations/)中，Jake Johnson 解释了 0.4 秒的切换窗口，单片翼的动作可能用不到一半时间，前后翼还可以错时动作。这里的 190 毫秒与同步起动均为展厅演示设定，问答没有提供车队实测时序。

### 检查印刷与制动盘

- [侧箱字标](../index.html#3d/ClubProof)对准右侧 Club Avolta。[Halo 跃豹](../index.html#3d/HaloProof)对准右侧支臂上的 PUMA 标识。两处都可以继续放大或转动观察。
- [左前盘罩](../index.html#3d/Shield)单独展示制动总成。点「转盘」或按 P 以 20 秒一周的速度检查盘体，卡钳和盘罩保持固定。点「移开盘罩」可在原位看盘罩下面的间隙，再点「装回盘罩」恢复。
- [制动盘贯孔](../index.html#3d/Rotor)移开固定件，放大盘缘的真实孔道。点「返回总成」切回带罩视角。
- [左后制动器](../index.html#3d/RearBrake)从后轮低处观察导流罩的窗口和卡钳散热针。点「移开盘罩」可看清卡钳与盘缘的间隙。「切到左前」和「切到左后」可直接切换前后总成。

三个独立机位均移开轮胎和轮辋。进入时前轮回正，离开时恢复此前的转向和制动罩设置。左后盘罩模型开有八扇窗口，卡钳模型有 97 根散热针。孔道尺寸、数量与内部布局含推定。

首次进入 3D 从左前全景开始。三维和图集分别记住最后选中的机位。加载三维时，仍可在图集中浏览。按 Esc 可留在图集，让本地模型继续准备。拆轮检视按渲染机位预设将轮组移到 78% 行程，离开时恢复先前的外移量。底板仰视采用正交投影，车头在左，使用摄影棚原有的三盏底灯并隐藏地面。

3D 机械组可直接查看动力单元、侧箱散热芯、[中央冷却器](../index.html#3d/UpperCooler)和排气歧管。它们显示 Powertrain 子树和单体壳防滚结构。进气口下侧支撑片随外罩收起，返回整车或进气口机位可恢复。排气歧管机位另隐藏 CoolerL 与 CoolerR 两个冷却分支。拆解时切换到 137 毫米高的工作台，接地和倒影随之升高。两面补光灯的位置和尺寸来自 `source/stage.py` 的 Bench 灯组。动力单元、侧箱散热芯和中央冷却器按照去掉车壳后的零件单独计算遮蔽，排气歧管再按移除冷却器的状态计算。三种状态切换时只更新相应顶点的可见度。公开影像能核对的部件和内部推定见 [机械资料](../reference/README.md)。

可用 `index.html#3d/Driver`、`index.html#3d/WheelBack`、`index.html#3d/FrontWing` 等直达三维机位。图集链接如 `index.html#Side` 或 `index.html#Driver`。仅有三维机位的链接若移除 `3d/`，会回到左侧面。

## 物理与显示边界

- 机构坐标为 glTF 米制右手系，+Y 向上，−Z 朝车头。取景来自 `checks/cameras.json`，机构行程来自 `checks/axes.json` 和 GLB 的节点属性。使用项目既有转向几何，连杆按两侧球铰跟随。后翼与两侧前翼绕各自局部轴转动，六个推杆零件用最短旋转追踪锚点。默认取景使用几何凸包约束拆轮和打满方向时的边界，手动改变轨道后让位给用户取景。
- 速度、挡位、转速、回收、能量和示例踏板联动仅供机构展示。轮转慢放为示例车速的 1/32，展示行程与杆长不代表实车标定或仿真数据。灯列从 9,300 RPM 起，每 200 RPM 点亮下一颗。仪表的回收条向左，输出条向右，独立竖条表示荷电量。
- 车手眼位使用两台后视相机。镜片顶点的真实法线和眼点决定反射射线，画面投到原镜片。按后轴深度近似补偿视差，近距离遮挡与 Cycles 光线追踪可能有细微差异。两面镜在演示中交替刷新，远景时保留原镜片材质。
- 环境光箱经 PMREM 预滤波，三盏高光灯使用矩形面光源。以鼻锥面积近似暖色反弹。环境遮蔽和固定表面的灯箱可见度取自中立姿态，接地深度和主光阴影随姿态更新。外景透视机位用 Three.js Reflector 投影车身与灯板，用两种宽度的高斯滤波近似粗糙反射。演示时每 100 毫秒至多更新一次静止镜头下的倒影，移动镜头时同步刷新。实时光照、景深和抗锯齿与 Cycles 成图有差异。
- 车尾三组灯各自通过灯芯的实际面中心显示微弱红晕，沿观察角逐渐减弱。GLB 若仅保留纯白绒面反射色，在 Three.js 中按本车 `materials.py`、`cockpit.py` 还原 Microfibre 与 Harness twill 的绒面权重。报告中 `model.fabric` 列出实际还原项。
- 运动轴、透明片、镜片和独立灯组保留分离。同一 Spin 或 Camber 下的多材质紧固件，先展开加载器生成的空容器，再按同一转轴、材质、顶点属性和拆装状态合并。静态原图若被多个采样器共用，在全部上传 WebGL 后释放解码副本，仪表底图长期保留。预览模型保留母版几何、UV、透明度、图片和原始二进制区段，额外加入四通道可见度与局部取景凸包。浏览器中替换 LCD 画布、镜面反馈和灯光强度。

## 重建与验收

在 `MCL40` 打开 PowerShell。构建沿用相邻工程的 Node 和 Python 环境。需要 Node 22 和能导入 NumPy、SciPy、embreex、Pillow 的 Python。默认 Python 为 `../.venv/Scripts/python.exe`，可用环境变量 `PYTHON` 指向现有解释器。首次安装构建依赖时如无缓存，npm 需要联网。直接浏览已有展厅无需安装。

```powershell
npm ci --prefix preview --cache .\work\web-npm --no-audit --no-fund
node .\preview\assemble.cjs
node .\preview\check.mjs
node .\preview\browser.cjs
$env:CHROMIUM='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
node .\preview\browser.cjs --mobile
Remove-Item Env:CHROMIUM
node .\source\comparison_test.cjs
node .\source\film_page.cjs
```

- `assemble.cjs` 读取 `MCL40.glb`、两份机位与轴心 JSON，以及 `renders/` 内的 `Side.png`、`Front.png`、`Rear.png`、`Top.png`、`Driver.png`、`WheelFront.png` 和 `WheelBack.png`。生成 `index.html`、`preview/live.min.js`、`preview/model.js` 和 `preview/build.json`。任一模型、配方或灯位哈希变化会重做遮蔽。在 Windows 上计算遮蔽的 Python 子进程只用两个逻辑处理器。每个资源的 URL 带内容摘要。其余机位用三维镜头和文字按钮，构建时不生成任何图像。草稿加 `--draft --full-ao` 可在 `work/web-draft` 使用正式的 48 个半球方向和每灯 24 条光线。草稿模型、机位与七张图从 `work/web-draft/` 读取。草稿缓存只写入其下的 `work/web/`，不影响正式缓存。
- `check.mjs` 从实际分发的 `model.js` 解码预览 GLB，与母版比对二进制前缀、材质、纹理、节点、UV、相机、转轴及取景凸包。运行运动函数、部件显隐和转速阈值测试，再对两个 GLB 做 Khronos 验证。报告在 `checks/web/integrity.json`。其中 `prints` 从 GLB 内贴花纹理读取非透明像素范围，逐三角裁剪 UV 后核验桌面和竖屏的投影边界。`brake` 和 `rearBrake` 将母版各分支的三角面数量与 Three.js 合批后的可见数量核对，记录转动 73° 后的盘体、盘罩、卡钳及后轮散热针参考点位移。`projection` 用轨道控制器检查四种画幅下每隔 30° 的实际顶点，`rearBrake.sight` 用射线确认带罩时相机仍看得见散热针和透气材料，`motion` 逐毫秒核对展开和收回时的控制量。
- `browser.cjs` 使用 Playwright 在本地浏览器的离线上下文打开 file URL。桌面输出 `checks/web/report.json`，手机触摸模拟输出 `checks/web-mobile/report.json`。仅保留数值报告。`detailLinks` 检查五个直接入口，`prints` 核对实际浏览器中的印刷投影，`brake` 和 `rearBrake` 核对盘罩开合、总成切换和慢转动作。`wings` 核对正常、慢放与减少动态效果的动作，实际帧间隔会影响画面显示到位的时刻。`luminance` 统计画面中央的亮度分布。用现有仪表像素的加权合计判断切换是否改变显示。测试专用 URL 参数 `?verify=1` 提供检查及采样接口，常规访问不启用。验收时用两点测试靶核对镜像的左右关系，再对比同侧后轮外移前后的镜内像素。测试结束立即复原。`memory` 记录浏览器调试接口采样的脚本堆和底层缓冲区。Windows 桌面完整测试还用系统性能计数器读取本次浏览器进程树的私有内存、专用和共享显存。数值包括浏览器自身及合成开销，各项统计不宜相加。`bitmaps.releasedBytes` 是已关闭位图按 RGBA 每像素四字节折算的体积。
- 图集首次加载计时截至首图解码和两次动画帧回调完成。3D 首次加载另计，包含本地脚本、分块解包、纹理装配、着色程序准备及首次绘制。帧率统计采用演示运行中实际绘制的主视图帧数和测量时长，每个机位约 3.2 秒。数值受同机渲染负载和浏览器刷新策略影响。手机测试模拟视口与输入，硬件仍为本机显卡。

## 短片与照片

`film.html` 通过本地相对路径读取 MP4、封面和缩略图，不加载 GLB。三部有声影片共有 21 个章节，点击章节可以定位到相应机件动作。按 K 播放或暂停，按 S 改变速度，按逗号或句号逐帧检查。帧号链接可直接定位到[方向盘通电](../film.html#F0638)、[右侧贴花](../film.html#B0101)或[制动回收](../film.html#D0143)。浏览照片时按左右方向键切换，按 1 看原始像素，按 0 适应窗口，按 Esc 关闭。打开本地页面不需要启动服务器。

[机舱](../film.html#workshop)按车手坐向左右分组。三层图中每个编号都沿同一条相机视线指向当前表面。点选标记、层次或侧别即可复制当前地址，如[右侧缸体](../film.html#workshop/R/Engine/2)。点「相关 3D」可旋转对应部位。读数只对应模型的视线深度。

`source/comparison_test.cjs` 和 `source/film_page.cjs` 分别运行桌面与触摸模拟，覆盖 16 组滑动对照和短片图集。第 13 至 16 组展示[前翼](../comparison.html#AeroFront)、[前推杆](../comparison.html#AeroFrontLink)、[后翼](../comparison.html#AeroRear)和[后推杆](../comparison.html#AeroRearLink)的弯道与直道姿态。推杆机位可点「销轴轨迹」，核对两个极限位置和实际动画的投影。双击复位只统计当前图中的点击。放映页测试在三部有声成片、30 张 PNG、30 张预览图及海报就位后执行。图集完整的文件清单见 [摄影检查记录](../checks/cinema/prints.json)。

## 来源

原车作者为 [Dave Love SketchFab](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7)，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。模型精修、着色和运动机构的完整说明见上级 `CREDITS.md` 及 `HANDOFF.md`。模型来源核对见 `AUDIT.md`。

展厅沿用 `R26/source/showroom.js`、`R26/source/bundle.cjs`、`R26/source/browser.cjs`、`W17/game/prepare.py`、`W17/game/decoder.js` 的本地工作流。几何、光箱和仪表以本车 `source/stage.py`、`source/rig.py`、`source/controls_art.py` 为准。Three.js r180 的 MIT 许可保存在 `live.min.js` 文件头。矩形光照使用 Three.js 发行版的 RectAreaLightUniformsLib，其 LTC 数据由 Eric Heitz、Jonathan Dupuy、Stephen Hill、David Neubelt 的[公开研究](https://github.com/selfshadow/ltc_code/)提供。
