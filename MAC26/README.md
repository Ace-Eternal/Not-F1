# Cadillac MAC-26 · 11 号

2026-12-26 · Codex · Vale Dourado

[打开图集与对照](index.html) · [游戏摄影棚](../Play/MAC26.html) · [直接驾驶](../Play/MAC26.html#grid) · [第一人称](../Play/MAC26.html#cockpit) · [检查报告](checks/REPORT.md)

[![Cadillac MAC-26 左前整车](previews/Hero.png)](previews/Hero.png)

## 从这里开始

离线包请先完整解压，保持目录结构。在桌面 Chrome 或 Edge 中打开 [Play/MAC26.html](../Play/MAC26.html)，进入 11 号摄影棚。按 P 返回赛道，按 W 起步。需要支持 WebGL 2 的浏览器并启用图形加速。图集、游戏和工程均可离线打开。

| 文件 | 用途 |
| --- | --- |
| [MAC26.blend](MAC26.blend) | Blender 5.3.1 可编辑工程，内嵌 32 张文件贴图，含 34 个相机与原生属性驱动 |
| [MAC26.glb](MAC26.glb) | 中立展示姿态、完整贴图、分层轴心和来源信息。游戏实时仪表、材质着色器与 Blender 属性驱动分别保留在游戏及工程中 |
| [index.html](index.html) | 46 张整车、细节及实机图，30 组可拖动对照。点图放大，方向键翻页，Esc 关闭 |
| [原车](../Garage/models/cadillac_mac26.glb) · [原版加载代码](reference/game/legacy-cars.js) | 原车基准、旧通用加载器和 [旧版车库图](reference/game/Garage.jpg) 均保留 |
| [部件归属表](checks/parts.csv) · [建模和测试](source/BUILD.md) | 从原始区域、材质和轴心回查导出结果，或重新生成整套项目 |
| [变更及署名](CREDITS.md) | 模型、贴图、照片参照、授权与近似范围 |

## 摄影和对照

[左前 4096 × 2003](previews/Hero.png) · [右前 4096 × 2003](previews/Right.png) · [左侧](previews/Port.png) · [右侧](previews/Starboard.png) · [俯视](previews/TopDeck.png)

- 车身保留左右各自的网格、车号、黑白分界、灰阶过渡和独立贴花。原来 UV 全为零的碳板使用定向编织纹路。左右轮圈保留原外表面，胎侧沿用同源高清胎标。
- [拆下左前轮](previews/Brake.png)可检查碳纤维制动罩。[卸下罩体](previews/Service.png)后可见中空轴、螺纹、浮动连接和卡钳。[盘体近景](previews/Disc.png)展示冷却通道与衬片。
- [驾驶舱](previews/Driver.png)保留原方向盘和开关标识。观察[转向手势](previews/TurnDriver.png)、[拨片背面](previews/Paddle.png)、[头盔](previews/Lid.png)和[肩带调节扣](previews/Belt.png)。拨片与肩带的拆解图分别隐藏了周围的遮挡部件。
- 对照页把 12 组同光照 Cycles 棚拍、10 组赛道实拍、5 组原交接机位复拍及 3 组翼片动作分开。主图采用独立棚拍灯光，画面比较请使用对照页。

## 驾驶

| 场景 | 操作 |
| --- | --- |
| 查看模型 | V 选车，P 进入或退出查看模式，L 切换摄影棚和赛道，C 切换镜头，拖动旋转，滚轮缩放 |
| 看翼片 | G 交替查看前后翼。看车时按住 Shift 打开，松开还原 |
| 驾驶 | W 加速，A / D 转向，S 制动。直道满足速度与转向条件时按住 Shift，按住 X 请求更多电功率 |
| 仪表与视野 | C 切换驾驶视角。第一人称按住 Q / E 观察左右后视镜，按住 Z 查看挡位、速度、转速、SOC 和能量回收 |
| 进站与比赛 | B 进入进站练习，按住 W 跟随引导。J 开启正赛，可让玩家与电脑同时驾驶 MAC-26。H 切换界面 |

[赛道实拍](previews/GameGrid.jpg) · [直线加速](previews/GameStraight.jpg) · [换胎](previews/GamePit.jpg) · [双车同场](previews/GamePair.jpg)

## Blender 操作

选择根对象 **MAC26**，在对象属性的自定义属性中调整下列数值。中立姿态全部为零。驱动器采用 Blender 原生表达式，关闭自动脚本也可用。

| 属性 | 范围与用途 |
| --- | --- |
| Steer | −18 至 +18 度。两前轮分别转向，方向盘、双手和袖口跟随 |
| Roll | −36,000 至 +36,000 度。滚动轮圈、轮胎和制动盘，卡钳不随轴滚动 |
| Aero | 0 至 1。两片前翼及后翼联动，贴花随对应翼面，右拇指操作按键 |
| Throttle / Brake | 各 0 至 1。两脚、踏板和制动灯 |
| Upshift / Downshift | 各 0 至 1。左右拨片及食指 |
| Service | 0 至 1。四组车轮分别向外移至 0.67 米，制动盘和卡钳留在车上 |

轮组集合为 10，制动器和罩体为 11 与 11b，各自以 FL、FR、RL、RR 区分左前、右前、左后和右后。拆轮近看时再隐藏对应的 11b 罩体。车手、手套与头盔可在大纲视图通过 15 号集合一并隐藏。游戏第一人称自动隐藏头盔与躯干。

## 精度与边界

游戏按观察距离和画质选择 **1,165,206 / 543,831 / 334,138** 个三角面。原始网格的面集合、UV 及法线逆查针对中立 GLB。游戏资源另有顶点量化记录。

制动通道数量、连接机构、悬架接头、液压线路、焊缝、手部和头盔纹样为视觉复原。保留原始接合区域的局部重叠。驾驶性能和圈速使用项目赛道、空气动力和 2026 混动设定，不能作为实车数据。整车仅按本项目授权使用，车库中另有非商业许可车型，详见 [车库署名](../Garage/CREDITS.md)。
