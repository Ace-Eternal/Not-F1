# Ferrari SF-26 · 44 号车

## GitHub 下载

[完整离线包](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26.zip)　·　[Blender 工程](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26.blend)　·　[GLB 模型](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26.glb)　·　[车载录像](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26-Onboard.mp4)　·　[整车原图](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26-Hero.png)

## 打开游戏与图集

离线包需要完整解压并保持目录结构。游戏使用 WebGL 2，推荐使用开启硬件加速的桌面版 Chromium 或 Chrome。首次打开时会解码本地赛车与赛道数据。

| 入口 | 操作 |
| --- | --- |
| [驾驶舱起步](../Play/SF26-Cockpit.html) | 按住 W 加速，按住 Z 查看方向盘 |
| [摄影棚](../Play/SF26.html) | 拖动鼠标环绕赛车，滚动滚轮调整视野 |
| [发车位](../Play/SF26-Grid.html) | 从车后观察整车，按 C 切换视角 |
| [前翼](../Play/SF26-Wing.html) | 按 G 切换前后翼，按住 Shift 展开活动翼片 |
| [左前轮](../Play/SF26-Tyre.html) | 按住 A 或 D，观察车轮转向 |
| [方向盘](../Play/SF26-Controls.html) | 原地转向、按住 Shift，观察手臂和右手拇指 |
| [进站练习](../Play/SF26-Pit.html) | 按住 W 进入维修区，抵达 12 号车位后等待换胎，再驶出维修区 |
| [正赛设置](../Play/Race.html) | 主车、对手都可以选择 Ferrari SF-26 · 44 |
| [摄影棚图集](index.html) · [同机位对比](index.html#compare) | 选择机位，拖动分界线。点击图片可以放大，在大图上拖动查看细节 |
| [完整车载录像](previews/SF26-Onboard.mp4) | 1,920 × 1,080，60 fps。使用游戏的车辆、输入、120 Hz 物理计算和引擎环境音，关闭音乐 |

### 键盘

- 驾驶时使用 W 加速、S 制动、A 和 D 转向。直道按住 Shift 调整前后翼，按住 X 请求额外电力。仪表显示挡位、时速、转速、电池电量、输出或回收功率、圈数、翼片模式和换挡灯。
- 在驾驶舱按住 Q 或 E 侧看，按住 Z 低头。按 C 切换驾驶视角，按 H 隐藏或显示界面。
- 发车前按 P 查看模型，按 L 在摄影棚与赛道间切换。按 C 轮换 21 个细节机位，按 G 查看前后翼，按 Y 查看轮胎。再次按 P 返回驾驶。
- 发车前按 V 切换赛车，按 B 进入或退出进站练习，按 J 设置正赛，按 O 观看自动驾驶。按 K 切换画质，按 Esc 暂停，按 R 重置。
- 在图集按左右方向键翻页。对比分界线获得焦点后，方向键移动分界线，Home 与 End 显示整张重制图和原车图，回车恢复居中。手机可以横向滑动摄影棚大图切换机位。

## Blender 工程

打开 [SF26.blend](SF26.blend)，选中层级根对象 `SF26`，在对象属性的自定义属性中调整控制器。场景使用米制单位，默认相机为 `Hero`，已打包 41 张贴图。可以关闭脚本自动执行后使用控制器。

| 控制器 | 取值和动作 |
| --- | --- |
| `Steer` | −18° 至 18°。左右前轮分别转向，方向盘带动手套和衣袖 |
| `Roll` | 以度数表示车轮转动。制动盘随轴转动，卡钳和冷却风道随转向节运动 |
| `Aero` | 0 至 1。前翼活动面最大转动 7.5°，尾翼活动面最大转动 20°，八套伸缩机构跟随翼片 |
| `Throttle`、`Brake` | 0 至 1。分别带动右脚油门和左脚制动踏板，制动增强雨灯亮度 |
| `Upshift`、`Downshift` | 0 至 1。分别联动右侧和左侧拨片及食指 |
| `Service` | 0 至 1。四个轮组各沿轮轴向外移动 670 毫米，制动盘留在轴上 |

`Driver` 和 `Onboard` 相机位于车手视点。渲染脚本在这两个机位隐藏头盔和上身，在 `Vent` 机位移除左前轮与碳纤维外罩，在 `Service` 机位仅移除左前轮。`Brake` 机位展示四轮沿轴移出的状态。相机名称及其构图见 [stage.py](source/stage.py)。

[SF26.glb](SF26.glb) 保存静止姿态、部件层级、源网格标识、法线、材质和贴图。动作控制器保存在 Blender 工程，实时仪表、镜面、轮胎受力变形和环境反射由游戏运行时计算。

## 车身与机械部件

- 原车采用 [Dave Love SketchFab 提供的 SF-26](https://sketchfab.com/3d-models/2026-ferrari-sf-26-e5ca6cecdc42449283f4bed27360f2a7)。原始模型保存在 [Garage/models/ferrari_sf26.glb](../Garage/models/ferrari_sf26.glb)。[来源和改编说明](CREDITS.md) 记录了 CC BY 4.0 授权、高清纹理出处与照片参考。
- 33 个源网格划分为 989 个连通区域。原始三角形共 272,038 个，保留其中 215,728 个。保留件记录 `source_index`，面属性记录 `source_triangle` 和 `component`，顶点属性记录 `source_vertex` 和 `source_normal`。[逐区域清单](checks/islands.csv) 记录保留、局部替换与整体替换的面数。
- 车壳 22.000 的 21,278 个三角形和整个 22 号网格的 30,900 个三角形均保留。车漆、车号及赞助商贴花按源 UV 读取。车漆、两组主要贴花各使用 4,096 × 4,096 贴图。原车的 20.000、20.006 两块驾驶舱标记跟随方向盘。
- 缓存坐标为 X 向右、Y 向上、Z 向车尾。原车坐标转换后，车身整体升高 26.8 毫米。轮组根据胎面和轮辋分别拟合。前轴 Z 为 −1.521979 米，后轴 Z 为 2.010998 米，前后轮距为 1.600250 米和 1.527138 米。半径 0.35763 米，前轮负外倾约 2.005°，后轮近似直立。
- 底漆金属度 0.514、粗糙度 0.201，清漆权重 0.827、粗糙度 0.088。原材质名 `sf25_carbon1_white` 的底色图逐通道最高值为 45/255，实际是深色编织纹。碳纤维、握把与仪表另设材质 UV，原 UV 接缝另存供检查。
- 更换了轮胎、制动器、部分轮辋与中心锁、执行机构、排气管末端、仪表静态能量条和若干小密封片。保留原轮毂辐条、凹面与色环，按轮轴重新定位。尾翼四片固定密封条的隐藏内缘最多调整 3.82 毫米，避免与活动面交叉。
- 头盔、手套与服装用于虚构车手。刹车内部、排气、线束、执行机构、驾驶姿态和活动范围为视觉近似。几何尺寸以授权模型为基准，驾驶参数使用本项目的物理模型。没有使用车队制造图纸或实测遥测数据。

## 游戏与验证

游戏车型键保留 `sf26`，加载 `Garage/data/ferrari_sf26_44.js`。原有低精度数据保留在项目中。状态字段 `sf26` 识别这辆车，`r26` 是项目共用的 2026 混动开关。单车计时使用 `vale-dourado.1997.3134.v2.sf26`。自动演示驾驶员使用独立的过弯速度系数 1.28。

| 检查 | 记录 |
| --- | --- |
| 原始位置、三角形绕序、UV、分离法线与贴图像素 | [几何](checks/geometry.json) · [输入](checks/inputs.json) · [贴图匹配](checks/maps.json) |
| 535 个驱动器、41 张内嵌贴图与 27 台相机 | [Blender](checks/blend.json) · [glTF 验证](checks/validate.log) |
| 73 个转向姿态、81 个主动翼位置、21 个踏板和手指行程位置 | [部件间隙](checks/clearance.json) · [头盔 117 种姿态](checks/helmet.json) |
| 车身紧固件定位、轮轴与接地测量 | [定位记录](checks/fittings.json) · [测量记录](checks/survey.json) |
| 381 个绘制批次，三档分别为 1,194,626、481,919、240,422 个三角形 | [压缩数据回读](checks/bundle.json) · [游戏手臂动作](checks/poses.log) |
| 固定步长连续 20 圈、浏览器两个画质设置各驾驶两圈 | [物理计算](checks/laps.json) · [AUTO](checks/ontrack.json) · [FINE](checks/fine.json) |
| 离线选车、动力、换挡、摄影棚、进站、双车正赛 | [直接入口](checks/entries.log) · [驾驶](checks/road.log) · [机位](checks/studio.log) · [进站](checks/pit.log) · [正赛](checks/race.log) |
| 其他车型一致性、项目接入及既有资产 | [11 辆车的物理对照](checks/isolation.json) · [接入文件](checks/integration.json) · [保留文件](checks/preserved.json) |

碰撞检查覆盖脚本列明的部件组合与采样点，排除同一总成的装配接触。双车正赛使用键盘输入和自动控制脚本完成暖胎、发车与一圈比赛，两车均完赛，比赛记录中双方各有一次接触。浏览器性能受硬件、后台负载和动态分辨率调节影响。录像按固定时间步输出，实际帧率以浏览器测量为准。

[重建和复核步骤](source/BUILD.md)　·　[车库授权](../Garage/CREDITS.md)　·　[离线选车](../Garage/index.html)
