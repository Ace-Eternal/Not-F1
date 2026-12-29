# Caracciola-Karussell · 北环大回旋弯

[查看赛道摄影](index.html)　[对比路面材质](index.html#surface)　[游戏弯心拍照](../../Play/Karussell-Photo.html)　[从起点驾驶](../../Play/Karussell.html)

## 摄影场景

打开 [Karussell-Photo.blend](Karussell-Photo.blend)，默认工作区显示第 10 帧的完整渲染图。「路面细节」工作区显示相同工程的空场路面。「三维场景」工作区可以检查网格、修改灯光和相机。视窗使用便于编辑的实体显示，按 F12 使用 Cycles 重新渲染。两张内嵌成图保留保存时的内容。

时间线的第 10、20、30、40、50、60、70、80、90 帧各有一个独立机位。第 20 帧和第 80 帧专门用于观察路面。其余机位使用同一辆 SF‑26 的车身、方向、车手及车轮，按实测网格求取轮胎接地点。关键帧之间的运动仅用于计算曝光期间的转动和跟拍。请使用标记帧查看各个独立构图。

摄影场景保持实测车道的尺度、位置与材质分区。较光滑的车轮行驶带、混凝土中的细小孔隙、积灰和橡胶屑根据位置模拟。森林种类、车辙、白漆损耗和日照时刻都包含推测。另见[近景前后对照](previews/Photo/Road-comparison.png)、[几何复核](checks/photography.json)和[同机位纹理对比](checks/road-finish.json)。最后一项只衡量图像中细节的亮度变化，不能据此推算实物摩擦系数。

游戏首次使用摄影画质。驾驶时按 J 可以暂停拍照，按 C 切换机位，按 B 调节光圈，拖动画面改变角度，用滚轮调焦距，按 S 保存无仪表的 PNG。Esc 或 J 离开摄影模式。游戏摄影入口通过示范驾驶程序到达里程 234 米，退出摄影后继续示范，按 R 可从起点重新驾驶。

## 早期场景

打开 [Karussell-HD.blend](Karussell-HD.blend) 可直接编辑精细化场景。保留 [原始测绘场景](Karussell.blend) 用于同机位比较。使用 Blender 5.2.3 制作，长度单位为米，场景比例为 1。渲染所需的网格、植物原型、贴图和天空已打包。点击 [十二机位预览、同机位对比与航片比较](index.html) 查看 Cycles 渲染。

[直接驾驶](../../Play/Karussell.html)　[车库选车](../../Garage/index.html#karussell)　[操作、计时和实测记录](game/README.md)

游戏采用同一份米制道路网格。计时段从局部里程 28 米延伸到 480 米，覆盖入口、混凝土槽和出口。在主游戏自由驾驶发车位或暂停菜单按 `U` 即可进入。

## HD 场景的查看与编辑

在时间线选择第 1 至 12 帧可切换固定相机。按 F12 渲染当前机位，按小键盘 0 进出相机。视口只显示部分植物，渲染会使用完整分布。只需要检查路面几何时，可在右侧大纲中隐藏集合 04 和 05。隐藏的 09 和 10 集合保存植物原型。

| 帧 | 机位 |
|---|---|
| 1 | 从南面俯瞰弯道、林缘和内场 |
| 2 | 即将驶入第一块混凝土板 |
| 3 | 混凝土槽内，水平相机 |
| 4 | 从内场上方观察外侧护栏和弯心 |
| 5 | 混凝土槽出口与沥青衔接处 |
| 6 | 正北朝上，正交投影，与航片范围一致 |
| 7 | 内侧排水边缘低机位 |
| 8 | 弯前红白路肩 |
| 9 | 第 17、18 块板交界，近距离观察露出骨料与嵌缝 |
| 10 | 外侧钢护栏接头、垫圈及镀锌表面 |
| 11 | 弯前沥青上的北环轮廓和刹车痕 |
| 12 | 从弯心高侧观察内槽、路面题字和树影 |

集合 01 内主体网格包含沥青、倾斜混凝土、路肩、侧沟和标线。用顶点组选择分区，用面属性 `Slab index` 选择对应板块。顶点属性 `Station m` 与 `Offset m` 为局部参考线里程和向驾驶员右侧的有符号偏移，单位均为米。参考线从入口前方起算，与官方计时里程无关。集合 03 内外护栏、内侧两段护栏及围网可独立编辑。集合 04 和 05 使用几何节点实例，每个分布顶点携带朝向、尺度及色调。

## 可见细节

- [各板测量记录](checks/slabs.json)列出 51 和 52 两条航测带的相对偏差、点数与反射强度中位数。共采用 8,021 个板内点估计 37 块混凝土的相对明暗。红外回波只用于区分板面，颜色、骨料与表面粗糙度结合现场照片解释。
- 另以稍宽的板内范围提取 8,473 个回波，交叉检查两条航带共同出现的磨耗区域。沥青、接缝、涂漆路肩和混凝土分别设置反光、磨耗和凹凸细节。内侧 122 块排水石沿实测边缘布置，另生成碎石和橡胶颗粒。板端填缝轮廓、破损、修补、涂鸦文字及色块为外观推测。
- 内场围网设有斜撑、检修门与设备箱。护栏保留开口，增加波形板接头、螺栓垫圈、镀锌风化和局部补漆。门、箱体、钢板断面、轻微压痕与涂装细节按影像估计。
- 地面以正射影像区分湿润草地、干土和养护通道。新增林下落叶、细枝、酢浆草、草穗与雏菊共 6,844 组。远处山体和树线上采样了当地地面与地表高程，外围仅用来显示背景。光照模拟偏南的午后阳光，显示树冠遮挡和空气透视。
- 计时范围及车辆参数维持原状。游戏保留板缝实际凹陷，远距离用像素覆盖率显示窄缝。Blender 还包含单独的密封材料几何。赛车仍按同一份接地网格计算运动。[原版与精细化版的坐标复核](checks/mesh-comparison.json)涵盖路面、地形和原来八个机位。

## 尺寸与证据

局部原点对应 ETRS89 / UTM 32N（EPSG:25832）东坐标 356783.2、北坐标 5581925.4，Z 原点为测绘高程 555 m。X 向东，Y 向北，Z 向上。按测绘坐标直接使用米制距离，没有为了视觉效果放大坡度。高密度区域约 320 × 320 m，道路沿参考线从 10 m 延伸至 516 m。模型在两端截断。

- 参考 [2023 年 DOP20 航片](checks/DOP20.png) 描绘道路走向，再根据 LAS 地面点的反射强度细化路缘和槽体分界。按横向二次、纵向一次的局部加权曲面拟合实测高度。局部宽度变化保留在网格内。槽中线三维长度约 140.3 m，混凝土横向投影宽约 2.95–3.23 m。
- [位置检查](checks/Plan.png) 中青色为路缘，黄色为混凝土边界，红色为护栏，紫色为内侧围网。外护栏和两段内护栏从激光回波拟合。对遮挡或稀疏区域做了插值。围网局部位置与高度、钢板断面、螺栓、立柱节距依据影像和常见结构估计。
- 用地表高度峰值确定主要树冠位置，用地面测量值确定根部。树种、实际树干位置、冠幅、次生树木和草丛为近似。混凝土板按反射率差异划分为 37 块，难辨认的接缝按局部间距补齐。嵌缝深度、排水石块、细碎石、标线磨损、涂鸦、胎痕、材质及光照为美术重建。
- [19 个截面](checks/bank.csv) 比较同一水平位置的激光点与重新打开后的 Blender 网格。混凝土槽横坡角中位数为 18.59°，外侧沥青为 7.25°。这两个数值是选定样区的统计值。入口、出口及两种材料交界处有连续过渡。
- [几何检查](checks/verification.json) 向网格投射未参与路面高程拟合的 LAS 点，分别统计各材质的垂直差。键 0–6 依次对应沥青、混凝土板、涂色路肩、侧沟、接缝、白线和草缘。抽样与拟合使用同一批航测数据，分区边界及参数经检查调整。差值仅用于评估模型对测绘数据的拟合程度。州测绘元数据给出的通常平面精度约 30 cm，开阔地高程精度约 15 cm。植被检查使用静态三角面和保守高度范围，包含两侧白线，未覆盖游戏中的风动。

## 资料及授权

© GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://geoshop.rlp.de/dl-de_by-2-0.html), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]

- [激光点云](https://geoshop.rlp.de/opendata-laserpunkte.html) 32_356_5581、32_356_5582，及 [DOP20](https://geoshop.rlp.de/opendata-dop20.html) 32_356_5580、32_356_5582。下载地址与原始摘要在 [fetch.py](source/fetch.py)。
- 外围高程来自 2025 年 [DGM1](https://geobasis-rlp.de/data/dgm1/current/tif/) 和 [DOM1](https://geobasis-rlp.de/data/dom1/current/tif/) 各四张图幅，范围为东向 356–357、北向 5581–5582。下载地址与校验值见 [understory.py](source/understory.py)。
- 外观参考包括[保时捷的 Karussell 航拍](https://newsroom.porsche.com/de/2020/motorsport/porsche-nuerburgring-nordschleife-caracciola-karussell-22454.html)和 [Road & Track 车内视角](https://www.roadandtrack.com/motorsports/a20745890/mastering-the-nurbugrings-most-famous-corner/)。参考照片的拍摄时期不同，画面不限定于某一场比赛。
- 入口地面上的赛道轮廓由 [OpenStreetMap 贡献者](https://www.openstreetmap.org/copyright) 的道路数据绘制，[原始路线](../research/line.geojson) 按 ODbL 1.0 提供。
- [Poly Haven CC0](https://polyhaven.com/license) 的树木、灌木、草叶、材质及 Kloppenheim 03 环境贴图见 [植物文件](source/trees.json)、[表面贴图](source/surfaces.json) 和 [环境光](source/sky.json)。另使用本项目 [Vale Dourado 林地](../../Circuit/woodland.md) 中的植物原型及地表贴图。现场照片仅用于观察外观，模型未嵌入赛事照片。
- 摄影版使用 [Dave Love SketchFab / Tyler_Dave 的 Ferrari SF-26](https://sketchfab.com/3d-models/2026-ferrari-sf-26-e5ca6cecdc42449283f4bed27360f2a7)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 获得授权。在[项目 SF‑26 改编版](../../SF26/CREDITS.md)的基础上加入赛道姿态、轮胎磨损、车漆细纹、制动灰和快门运动。商标和赞助标识归各自权利人所有。
- 摄影版的路面使用 Poly Haven 的 [Gravel Embedded Concrete 02](https://polyhaven.com/a/gravel_embedded_concrete_02) 和 [Cracked Concrete 02](https://polyhaven.com/a/cracked_concrete_02)（Charlotte Baglioni）、[Concrete Floor 01](https://polyhaven.com/a/concrete_floor_01)（Rob Tuytel）、[Concrete Floor Worn 02](https://polyhaven.com/a/concrete_floor_worn_02) 与 [Asphalt Pit Lane](https://polyhaven.com/a/asphalt_pit_lane)（Dimitrios Savva）、[Worn Asphalt](https://polyhaven.com/a/worn_asphalt)（Amal Kumar）。护栏使用 [Metal Plate 02](https://polyhaven.com/a/metal_plate_02)（Rob Tuytel）的局部纹理变化。上述素材按 [CC0](https://polyhaven.com/license) 提供。
- [Blender 制作说明](source/BUILD.md) 和 [游戏构建说明](game/README.md#构建与复核) 分别记录场景与游戏资源的生成过程。
