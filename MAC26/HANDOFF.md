# Cadillac MAC-26 · 11 号 精细化建模交接文档

在 1996uno 项目中继续完成 Cadillac MAC-26 · 11 号。用户要求保留现有车身造型、原始车号和全部涂装，达到项目 RB20 和重制版 RB22 的近景精度，重视真实光泽、驾驶舱和机械结构。请直接完成 Blender 建模、游戏接入、实机验证、渲染对照和离线交付。只处理本车型与必要的公共接入点。其他会话可能同时修改项目，保留各自工作。

![原车左前视角](reference/OriginalHero.jpg)

[右前视角](reference/OriginalRight.jpg) · [前轮](reference/OriginalWheel.jpg) · [驾驶舱](reference/OriginalCockpit.jpg) · [车尾](reference/OriginalTail.jpg)

## 接手状态

截至本次交接，已经完成网格分析、贴图提取和部件缓存。新 Blender 工程及专用游戏模型仍待制作。以下路径相对仓库根目录，原工作区为 /Users/masaka/iscas2026/code/1996uno。若从 GitHub 克隆，请按根目录 README 还原资源。

- 原文件 Garage/models/cadillac_mac26.glb，共 29 个网格、28 个材质，原始索引计数 259,715 个三角形。导入器可能合并重复面。SHA-256 为 `cdfd23ddf1d2c0466a776ba4a90729cce5c67f46048418d8ad5a44385d909263`。
- [2026 Cadillac MAC-26](https://sketchfab.com/3d-models/2026-cadillac-mac-26-95bcd37aa7c649779efc33b90b6c023e) — Dave Love SketchFab. [CC Attribution](http://creativecommons.org/licenses/by/4.0/). Local file: cadillac_mac26.glb.
- 原版游戏截图在 Garage/previews/mac26.jpg。改动前用主游戏 #mac26-inspect 保存两侧整车、轮胎、驾驶舱、前后翼和车尾的基准图。保存初始 GLB 和旧的通用加载路径作为对照。
- MAC26/checks/parts.log 每个编号行依次列出网格号、材质号、材质名、三角形数、连通区域数、最小和最大坐标。MAC26/work/islands 行首是网格号.区域号，后面是面数及 x、y、z 最小值和最大值，单位毫米。work/info.json 保存材质参数。数字开头的 .npz 依次存 pos、norm、tri、uv、uv1 和 index。
- source/parts.py 已应用节点矩阵及车头方向变换。缓存采用游戏坐标，X 横向、Y 向上、Z 指向车尾，写入 Blender 为 (x,−z,y)。下文尺寸按缓存数值，轴心估值来自边界框。用实际轮圈拟合校准，保留原车前后悬长度和车宽。新 GLB 导入游戏时避免重复变换。
- 同源高清文件已放在 MAC26/work/full.glb，来自 [F1-Replay 固定提交](https://github.com/k0bekode/F1-Replay/blob/00c95f4679386fa5632ea9dae15795c8270d58ae/assets/cars/2026/cadillac-mac-26.glb)。文件摘要已校验。source/match.py 核对了 8 个材质，原文件每个顶点的位置及 UV 都能在高清文件找到相同记录。结果在 checks/maps.json，高清图已写入 textures。保留原始网格。需要重新生成时运行 source/parts.py --cache-only。若用不带参数的命令重提低分辨率图片，随后要再运行 source/match.py。

## 黑白非对称涂装

这辆车必须单独检查左右两侧。保留原模型的黑白分区、灰色过渡和车身标识。左右外壳即使具有相似曲面，也不可镜像覆盖另一侧的贴花。用左前、右前、左右正侧及车顶机位核对中线和交界。白漆在高光下要保留曲面层次，黑漆、轮毂与裸碳在暗部要能互相区分。

特别注意网格序号与材质号并不相同。03 主车漆使用材质 2，29,667 面、46 个连通区域；04 贴花使用材质 3，07 车号使用材质 6。对应 gm_cadillac_paint_02.png、gm_cadillac_decals_03.png、gm_cadillac_number_11_06.png。01、02 共用材质 1，02 位于尾部翼架附近，切勿合并后误随翼片旋转。05、10 为后视镜，09 为玻璃，00 是灯具。安装两侧镜面时分别校准方向与视野。

## MAC-26 专属机械数据

- 12 轮毂、13 制动盘、14 胎面、15 胎壁。刹车盘源文件仅 136 面，重建盘体、冷却通道、浮动铆接与卡钳。保留轮圈外表面的黑白设计和原胎标。
- 胎面前轴约 z=−1.604，后轴 z=1.796，横向中心约 ±0.773、±0.734，半径约 0.354，最低高度约 −0.040。按原车宽度重建轮胎截面，切勿用另一辆 2026 赛车的轴心直接替代。
- 18 是方向盘碳板，19 方向盘含 90 个区域，范围 x ±0.144、y 0.538–0.705、z −0.637 至 −0.504。20–26 包含转速指示、屏幕和开关标识。22 屏幕中心约 (0,0.662,−0.516)。27 是束带，28 是车手标识色。按 11 号车设计车手服装、手套和头盔，单独处理接近白色车身的手套轮廓。

## 建模和材质

1. 参照 RB22/source/BUILD.md、build.py、shell.py、parts.py 与 check_geometry.py。以 MAC26/source/parts.py 的结果为准，建立本车型的部件归属表，逐件记录网格、区域、材质、父级和轴心。保留车身、鼻锥、进气口、底板边缘、导流片和前后翼原型面，保留原顶点、法线、UV 接缝、贴花透明度和车号位置。只对确有必要的部件增加几何细节。独立车体变换应可逆，便于导出后反查。
2. 参照 RB22/source/wheels.py、brakes.py、tyre_profile.py。胎冠到胎肩使用连续曲率，增加胎唇、模线、磨耗测量孔与真实滚动磨痕。轮辋剖面、气门嘴、中心锁齿、保险销、空心轴、螺纹、刹车浮动连接、风道、卡钳和液压管线要能承受拆轮镜头。轮胎和轮圈随轴旋转，转向节和卡钳只随转向，拆轮时制动器留在轴上。随车速、湿度和载荷调整胎面反射、接地变形和运动模糊。
3. 参照 fittings.py。利用原网格射线定位紧固件，按实际表面法线制作埋头螺钉、槽缝、调节机构、翼片连接片、镜壳、镜面、尾灯反光杯、灯珠、排气内外壁和热变色焊缝。运动翼面上的每张贴花跟随同一轴心，避免错位。为典型特写选择可辨认的实车照片核对，区分确定结构和视觉近似。
4. 参照 driver.py、helmet.py、arms.py、glove.py、instruments.py、rig.py。以实际握把坐标求手腕、肘和肩的位置；手指包住握把，食指跟随拨片，拇指按键，袖口转向不断开。制作符合原车年代的头盔、镀膜面罩、手套、肩带、头枕、踏板、线束与旋钮。移除模板里的红牛标记、03 车号和旧车序列号。第一人称避免头盔遮挡，外景保留车手。游戏实时显示速度、挡位、转速、能量和换挡提示。
5. 用 Principled BSDF 区分底漆、清漆、贴花、树脂、编织碳纤维、拉丝金属、橡胶与织物。底色按 sRGB，法线和粗糙度按 Non-Color。使用长条柔光箱、轮廓灯和暗旗控制反射。确保暗部有结构，亮部的白字可读，碳纤维近看有编织方向、远看不闪烁。保留原涂装，在不同光线下分别检查。
6. 在 Blender 根对象提供 Steer、Roll、Aero 或 DRS、Throttle、Brake、Upshift、Downshift、Service 属性。给场景设置独立机位和可隐藏的车手、轮组、刹车罩集合。嵌入全部文件贴图。GLB 使用中立姿态和清晰的轴心层级，保留署名。

## 接入游戏

- 在 MAC26/game 下适配 RB22/game 的 prepare.py、pack.cjs、decoder.js、flex.js、arms.js、vehicle.js、studio.js 和 install.py。保留车型键 `mac26`，用独立资源名 `cadillac_mac26_detail`。按项目 2026 混动逻辑实现前后主动翼和电力加速，分别求出前后翼转轴和运动方向。独立记录圈速。轮距、接地点、车身碰撞范围、驾驶视点、镜面摄像机和进站换胎点采用本车实际尺寸。
- RB22 高精度为 968,372 个三角形，RB20 为 936,200。按相同机位的可见细节评估质量，避免无意义增加面数。按运动节点与材质合批，烘焙遮蔽，建立看车、驾驶、远景三档精度，保证切换时号码和贴花稳定。
- 修改前重读 index.html、Garage/source/cars.js、Garage/index.html、Circuit/source 中的 dynamics、acoustics、pitcrew、rendering、grandprix 和 raceui。检查 Hall/src/collection.json 对应条目。用唯一标记更新，发布前检查文件时间和差异。保留其他会话的新增车型、源码及离线入口。旧模板中的数组序号、资源名、车型判断和贴图名逐项重配。
- 保留 V 选车、P 查看、L 摄影棚、G 翼片、C 镜头、W 加速、B 进站和 J 正赛。按本车年代提供 Shift 与 X 的适用动作。更新车库缩略图、图集和驾驶入口。支持玩家与电脑同时驾驶该车，避免共享可变的转向、车灯与轮胎状态。

## 验收与交付

- 导出后逆变换核查原车壳、车号和赞助贴花的三角面集合、顶点位置与 UV，记录误差和例外。运行 glTF Validator，关闭自动脚本后重载 Blender，检查缺图和驱动器。全转向范围按 1° 间隔检查轮胎与固定件干涉，测试全行程翼片、手套、袖口、面罩、换挡与拆轮。
- Cycles 输出至少 3840 像素宽整车主图，再制作左右侧面、低机位、翼片、尾部、轮组、拆轮制动器、方向盘、头盔、侧箱特写。原车和新版使用相同曝光、光照、机位和画幅，交付可拖动的对照页。另保存游戏实拍。
- 离线浏览器实测直接进入、切换车辆、起步、加速、制动、转向、灯光、翼片、仪表、进站及双车同场，核对加载错误和画面遮挡。校验离线包可完整解压并运行。输出 MAC26/MAC26.blend、MAC26/MAC26.glb、MAC26/index.html、MAC26/README.md、MAC26/CREDITS.md、重建脚本和检查记录，以及 Play/MAC26.html 与 Play/MAC26.zip。向用户展示成图、实机截图与链接，说明近似结构及未验证之处。

## 原始相机复现

本目录 reference 下的原始基准图由 Blender Cycles 直接读取 Garage/models 的 GLB 生成。使用 source/reference.py 中的机位和光照，设置 WIDTH=1440、SPP=18。重制后将输出名称设为另一个前缀，保留原图供逐像素比较。参考图中的噪点只用来判断画面，不作为纹理绘制依据。
