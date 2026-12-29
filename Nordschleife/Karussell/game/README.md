# Karussell · 纽北大回旋弯

[直接驾驶](../../../Play/Karussell.html)　[选择赛道与赛车](../../../Garage/index.html#karussell)　[主游戏](../../../index.html)　[实测模型与航片](../index.html)

首次打开默认驾驶 Ferrari SF‑26 44 号车。按住 W 给油进入左弯。第一次驾驶时参考线默认关闭，按 L 可以显示黄色箭头。接近混凝土槽时减速，入弯后用短促的左转控制车身位置。出槽时逐渐回正，沿右弯驶过方格旗。按 O 可以观看完整示范。

## 赛道摄影

[打开弯心摄影](../../../Play/Karussell-Photo.html)可让示范控制器沿实际道路行驶到局部里程 234 米。按 Esc 继续示范，按 R 可以回到起点手动驾驶。也可以在任何正常驾驶过程中按 J 进入摄影。拍摄时暂停计时，离开后恢复此前的机位、辅助选项和画质。

- 按 C 在迎面、路肩、追焦和高位之间切换。拖动画面环视，滚轮或加减按钮改变焦距。B 切换光圈，H 隐藏摄影面板。
- 按 S 或选择「保存 4K」可输出 3840 × 2160 PNG。导出时用 48 次略微不同的镜头位置采样，累积线性亮度，并在赛车处保持焦点。实际最大尺寸还受显卡纹理上限限制。
- 按 K 可切换画质。新打开的浏览器默认采用摄影画质，保留已保存的选项。高画质使用实测地形上的日照与天空遮蔽、局部动态反射和四倍多重采样抗锯齿。具体采样数受浏览器能力限制。场边机位模拟跟拍时背景的相对运动。驾驶舱和跟车画面保留可见道路细节。

## 赛道与操作

主游戏自由驾驶发车位和暂停菜单都提供「纽北 · Karussell」按钮，快捷键为 U。进入练习时带入当前车型，保留驾驶舱或跟车视角。进入另一条赛道会重新起步。路段内按 Esc 可选择返回 Vale Dourado、车库或航片页面。

| 操作 | 按键 |
| --- | --- |
| 加速、制动、停稳后继续按住制动倒车 | W、S 或上下方向键 |
| 转向、手刹 | A、D 或左右方向键，空格 |
| 重新出发、选车、暂停 | R、V、Esc 或 P |
| 跟车、驾驶舱、场边和俯视机位 | C 循环切换 |
| 驾驶舱内左右环顾、查看仪表 | Q、E 或鼠标拖动，按住 Z |
| 制动辅助、参考线、示范驾驶 | G、L、O |
| 画质、声音、仪表、全屏 | K、M、H、F |
| 对应车型的主动翼面和动力控制 | Shift、X |

触摸屏左侧控制转向，右侧控制油门与制动，支持同时按下两个按钮。暂停菜单可以调整转向响应。触屏测试采用浏览器模拟。高分辨率屏幕上可以使用 K 调低渲染分辨率。

计时从给油或倒车起步开始。计时段沿局部参考线从 28 米延伸至 480 米，合计 452 米。到达终点后会显示总用时、弯道用时和最高车速。最佳成绩按车型和制动辅助状态分别保存在当前浏览器的本地存储中。四轮离开道路、跳过计时点或途中改变制动辅助会使成绩失效。示范驾驶不参与排名。浏览器禁用本地存储时仍能驾驶，刷新后记录可能丢失。

G 默认开启。持续给油时系统会根据前方弯道减速，驾驶员负责转向。关闭后需要自行制动。参考线红色箭头提示减速，黄色标出低速区域。示范驾驶使用油门、刹车和转向指令，和玩家使用同一套车辆运动计算。

V 菜单提供 W11、RB20、MP4‑21、X‑01、W17、MAC‑26、W14、E20、SF‑26、RB22 和两辆 R26。可直接打开 [SF‑26 驾驶舱](../../../Play/Karussell.html#sf26-cockpit)、[W17 跟车](../../../Play/Karussell.html#w17-chase) 或 [SF‑26 示范](../../../Play/Karussell.html#sf26-demo)。

## 测绘与物理

- [Blender 精细化网格](../Karussell-HD.blend) 按米制 1∶1 导出。局部里程 10–516 米，共 2,686 个截面、330,378 个路面顶点。两端预留起步与终点缓冲距离。练习覆盖 Karussell 入口、完整混凝土槽与出口，范围限于这段开放道路。没有维修区、正赛或整圈计时。
- 车辆保留主游戏的轴距、转向、轮胎、传动和制动计算，以每秒 120 次的频率运行。四个车轮分别查询网格高度和材质，再计算车身俯仰、倾斜和载荷。仪表上的横坡为车轮接地推算的车身横向倾斜角。槽内选定截面的测绘横坡中位数为 18.59°，途中读数随线路变化。
- 游戏按实测护栏走向检查车体与三段钢护栏的接触，保留内场开口。护栏采用刚性碰撞，围网和植物用于显示。立柱、螺栓、填缝与植被外观含估算部分。路面摩擦和赛车动态使用游戏参数，未用现场行车遥测校准。测绘精度、航片、植被及接缝的依据见[场景说明](../README.md)。
- 游戏沿用项目车辆、引擎声、轮胎声与环境资源。使用测绘路面和树冠分布重新构建赛道，草叶和树木按距离分级显示。场景入口与方格线用于本地计时。

### 查看精细化场景

按 L 切换参考线，按 H 隐藏仪表，暂停后可以通过实测模型链接打开[十二个机位与同机位对比](../index.html)。新的路面着色器分别处理混凝土骨料、板缝、沥青、补丁、涂漆路肩与胎痕。近处显示路缘倒角、排水石和散落颗粒。远处的林冠与山脊由 DGM1、DOM1 高程约束。不同画质使用同一份四轮接地网格。

## 本地还原

已有完整项目时直接打开驾驶页面即可。请保留目录结构。新下载的主分支可在项目根目录运行以下命令，使用支持 WebGL 2 和 DecompressionStream 的浏览器打开 `Play/Karussell.html`。

```sh
python3 restore_assets.py --game
python3 restore_assets.py --verify --game
```

还原工具校验主游戏发布文件，加入 Karussell 入口，并从中提取八个共用文件。上一份完全匹配发布校验值的页面可以自动升级。检测到其他本地修改时原样保留。无需安装 Blender 即可驾驶。

## 构建与复核

主游戏的构建命令是 `python3 Circuit/source/pack.py --js`。该命令会重建根目录 index.html。修改游戏逻辑或车型后，在本目录运行以下命令刷新驾驶页面与共用资源。几何和纹理未修改时可直接使用已生成的赛道资源。

```sh
python3 source/share.py
python3 source/build.py
python3 source/build.py --check
```

需要重建测绘资源时，按 [Blender 制作说明](../source/BUILD.md) 生成上级目录中的场景与工作文件，并执行其中的摄影版材质和光照命令。使用说明中的 Blender 可执行文件 B 和外部 Python 环境 P，在本目录执行以下命令。

```sh
mkdir -p work checks
"$B" -b ../Karussell-HD.blend --disable-autoexec -t 5 --python-exit-code 1 -P source/extract.py
"$P" source/bake.py
"$P" source/build.py
```

复核需要 Node.js，以及安装了 [Python 依赖](../source/requirements.txt) 和 Chromium 的 Playwright 环境。环境变量 CHROMIUM 可指定本机浏览器。浏览器测试请逐个运行，避免同时占用显卡。

```sh
node source/contact_test.cjs
node source/demonstration.cjs
node source/keyboard.cjs
"$P" source/photocheck.py
"$P" source/navigation.py
"$P" source/fleet.py
"$P" source/playcheck.py
"$P" source/mobile.py
"$P" source/cadence.py
"$P" source/restore_test.py
"$P" source/stills.py
```

| 记录 | 检查内容 |
| --- | --- |
| [车轮与护栏](checks/contacts.json) | 每个网格顶点的高度回查，12 种车辆共 4,416 次护栏冲击，另检查倒车边界、重置与捷径。网格回查只衡量计算一致性。 |
| [车辆控制](checks/keyboard.json) · [示范驾驶](checks/demonstration.json) | 12 种车分别开启和关闭制动辅助，共 24 次按键模拟。另以连续控制输入驾驶每款车。 |
| [浏览器实跑](checks/playthrough.json) | 在离线 Chromium 中按预先计算的键盘序列驾驶 SF‑26，关闭制动辅助，按固定时间步推进。包括计时、个人最佳、示范隔离、倒车和选车。 |
| [赛道切换](checks/navigation.json) · [车型](checks/fleet.json) · [触屏](checks/touch.json) | 检查游戏入口、车型保留、实际加载、加速、转向、机位、暂停、重新开始和模拟双指输入。 |
| [帧间隔](checks/timing.json) | 1920×1080 窗口中以浏览器原生动画回调执行四次全程示范。pixels 表示实际画布尺寸。帧率取决于设备和画质。 |
| [安装测试](checks/restore.json) | 使用本地缓存的原发布页重建、校验、升级和保护用户修改，无需网络。 |



浏览器测试会检查[摄影模式导出](checks/photomode.json)的图像尺寸、暂停计时、机位切换和状态恢复。用于查看页的六个场景截图由 `source/stills.py` 根据项目的 SF‑26 按键序列独立采集。

## 资料与署名

© GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://geoshop.rlp.de/dl-de_by-2-0.html), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]

[测绘与材质来源](../README.md#资料及授权) · [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) · [Poly Haven](https://polyhaven.com/license) · [Vale Dourado 林地](../../../Circuit/woodland.md)

[车辆署名和许可](../../../Garage/CREDITS.md) · [SF‑26](../../../SF26/CREDITS.md) · [RB22](../../../RB22/CREDITS.md) · [项目许可](../../../LICENSE)。W14 和 E20 及相应改编模型采用 CC BY-NC-SA 4.0，仅供非商业用途。第三方模型、音效、标识和商标保留各自的授权条件。
