# 北环驾驶视点的沿线建筑

2026-12-29 · Codex

[blender_village.py](blender_village.py) 负责集合 22 的纽堡城堡、游客入口与 Breidscheid 沿坡建筑，以及集合 24 的 T13 西侧车库和 Kallenhard 通信塔。桥梁、跨线架、T13 主体另由 [blender_gates.py](blender_gates.py) 负责。

## 坐标和复核位置

沿用 [blender_road.Ribbon](blender_road.py) 的 20,832 米整圈里程 `s`。平面坐标为 EPSG:25832 减去东 355,000、北 5,580,000 米，高程减去 480 米。横距从左右路缘的中点量起，正值在驾驶方向右侧。表中的建筑中心取测绘外框中心，塔取塔心。长轴为相对网格北顺时针方向，长宽为旋转外接矩形。经纬度便于查图，末位数字只用于配准。

| 地物及 LoD2 编号末四位 | 北纬、东经 | 最近里程及横距（米） | 测绘外框、长轴或直径 | 建议驾驶视点（米） |
| --- | --- | --- | --- | --- |
| T13 西侧车库 `44CZ` | 50.338605, 6.949047 | 144.1，−15.2 | 9.10 × 6.46 米，145.5° | 83、105 |
| Adenau 1025 塔 `5i3I` | 50.374125, 6.936720 | 6,275.7，+91.0 | 塔脚八边形约 2.56 × 2.52 米 | 6,090、6,128 |
| Cockpit Apartments `5hWQ` | 50.376554, 6.950479 | 8,015.9，+47.8 | 24.0 × 17.17 米，133.8° | 7,774、7,921 |
| Trierer Straße 山墙住宅 `5hXu` | 50.376391, 6.951242 | 8,026.1，+103.7 | 13.27 × 10.04 米，144.9° | 7,774、7,884 |
| Bistro Cockpit `5hXX` | 50.376701, 6.950951 | 8,046.1，+68.2 | 20.25 × 10.40 米，100.2° | 7,884，主要露出屋顶 |
| Hotel an der Nordschleife `5hXx` | 50.376785, 6.951714 | 8,066.7，+112.3 | 17.41 × 11.81 米，145.3° | 7,774、7,884、7,944 |
| 桥边小吃店 `5hWS` | 50.377103, 6.950785 | 8,071.8，+37.8 | 15.72 × 12.78 米，49.3° | 7,884，主要露出屋顶 |
| NringRooms `5hXz` | 50.377021, 6.951450 | 8,076.5，+85.5 | 29.36 × 10.54 米，144.5° | 7,774、7,884 左转 24°、7,944 |
| 八角亭 `4bHx` | 50.346636, 6.966382 | 19,285.9，+50.1 | 9.70 × 9.67 米，149.2° | 19,228 |
| Devil’s Diner `4bHw` | 50.346489, 6.966194 | 19,305.7，+43.4 | 17.14 × 14.0 米，59.1° | 19,252 右转 34° |
| 闸口附房 `4bH3` | 50.346084, 6.965635 | 19,363.5，+26.5 | 12.52 × 6.58 米，59.4° | 19,341 右转 26° |
| 西侧谷仓 `4bGT` | 50.345785, 6.963726 | 19,496.1，+70.7 | 20.30 × 8.90 米，19.7° | 19,405 |
| Nürburg 主塔，外墙 `44wH` | 50.346626, 6.953584 | 19,931.5，+557.1 | 主塔直径 9.60 米 | 18,350、18,785、19,345 |

整圈里程和 [landmarks.py](landmarks.py) 所用的 OSM 参考桩号 `q` 在此处相差约 55 米。请通过 `Ribbon.at_q` 换算。驾驶预览实际眼高 0.846 米，普通站点朝行进方向，指定侧视角见 [GLANCES](blender_views.py)。最近点通常已经错过向前看见地标的时机。

## 测绘控制与外观判断

- **城堡**的 LoD2 只提供外墙和一块平顶。利用 [DOP20 正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=800&HEIGHT=700&BBOX=354320,5579110,354480,5579250)、[地面高程 DGM1](https://geobasis-rlp.de/data/dgm1/current/tif/dgm1_32_354_5579_1_rp_2025.tif) 和 [地表高程 DOM1](https://geobasis-rlp.de/data/dom1/current/tif/dom1_32_354_5579_1_rp_2025.tif) 定位主塔及六座角塔。原远景地面在主塔处约 184.63 米，DGM1 为 196.06 米，据此按 6 米间距提取 21 × 19 个地面样点重建峰顶，并将外围埋入原山坡。主塔外径取自 [欧洲城堡研究所 EBIDAT](https://www.ms-visucom.de/cgi-bin/ebidat.pl?id=180&m=o)，主体约 20 米高，参考[当地旅游局](https://www.hocheifel-nuerburgring.de/pois/aussichtsturm-burgruine-nuerburg)。带栏杆的最高点为场景 219.21 米，DOM1 塔冠最高样点约 219.33 米。浅色石墙、圆形观景台和深色锥顶参考[州文物部门航拍，第 23 页](https://gdke.rlp.de/fileadmin/gdke/Service/Broschueren_und_Flyer/2024_Imagebroschuere_DT_web.pdf#page=23)。主塔保留开放平台、连续石压顶和轻型栏杆。
- **游客入口**依据[现场正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1200&HEIGHT=1000&BBOX=355165,5579010,355405,5579210)和 [LoD2 建筑](https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_354_5578_2_RP.gml) 配准两座筒拱和八角亭。[餐厅](https://www.openstreetmap.org/way/68276586)、[八角亭](https://www.openstreetmap.org/way/297050750)和[闸口附房](https://www.openstreetmap.org/way/68276584)各有独立轮廓。[售票办公室](https://www.openstreetmap.org/way/437726514)在更北边。餐厅金属拱顶、外露桁架、红灰墙体、白色立柱和红伞参考 [Eifel 旅游局](https://www.eifel.info/nl/gastro/devils-diner)及 [2025 年末停车场照片](https://www.motuba.net/en/home/one-final-lap-at-the-nurburgring-in-2025)。拱顶以测得的脊高与檐高拟合，钢件、玻璃分格、平台、舷窗和楼梯按照片估算。地面沿原三角网裁切，停车格为示意。
- **信息屏和三条闸道**分别按 [OSM 屏幕位置](https://www.openstreetmap.org/node/14281197179)和[外道](https://www.openstreetmap.org/node/7179480528)、[中道](https://www.openstreetmap.org/node/7179480525)、[内道](https://www.openstreetmap.org/node/370475173)定位。杆体偏到各车道侧面，屏顶约 97.8 米。栏杆姿态、设备外壳和显示文字按[公开入口照片](https://www.wochenspiegellive.de/kreis-ahrweiler/artikel/die-gruene-hoelle-erwacht-im-maerz)估计，屏幕不展示实时信息。谷仓依据[西侧正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=700&HEIGHT=700&BBOX=355065,5578990,355205,5579130)表现双坡屋面和两排采光带。墙面和开窗按远景处理。
- **Breidscheid**用 [LoD2](https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_354_5582_2_RP.gml)、[正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1500&HEIGHT=1300&BBOX=354100,5582490,354400,5582750)和 [Cockpit Apartments 点位](https://www.openstreetmap.org/node/8093483186)确认桥头 L 形公寓。屋脊和斜切端墙取简化测绘轮廓。灰墙、红色腰线和挑台参考[旅馆外观照片](https://www.booking.com/hotel/de/guesthouse-cockpit-adenau.de.html)，窗数、檐口、字牌和烟囱为估计。驾驶位主要透过树隙看见屋面，保留桥壁后方低矮小店的原模型。

## 纽堡城堡的长焦复核

用[州测绘局 2025 年机载激光数据](https://geobasis-rlp.de/data/las/current/las/lpolpg_32_354_5579_1_rp.laz)检查 18,350 米驾驶眼位。当地坐标为东 1,147.19、北 −425.54、高 69.94 米。该处距构图中心约 1,791 米，朝西偏南约 13°。[长焦机位](blender_finish.py)采用 266 毫米镜头和 36 毫米传感器，摄影帧号为 270。普通驾驶视图采用 21.5 毫米镜头，在 800 像素宽的画面中城堡约占 22 像素。

按激光断面分别还原东北外墙、东侧入口、东南折返墙、北侧残墙和六座圆塔。东北两座小塔间的墙顶标高约 190.7 米。东南内墙升至 200.3–201.2 米，北侧高墙为 206.5–207.0 米，两段断墙之间留出高差。主塔外另有成排等高回波，超出航片和 [EBIDAT](https://www.ms-visucom.de/cgi-bin/ebidat.pl?id=180&m=o) 标示的圆形塔身。其性质无法确定，未据此扩建主塔。北塔只有细杆回波，未加具体旗帜。

石墙使用有厚度的开口、深色窗洞、过梁和高低错落的压顶石。石缝、石色、雨渍、箭窗的确切位置、瓦片层数和小型铁件均按远摄辨识度估计。六座锥顶按测绘半径和檐高拟合，庭院内部从简。6 米地面网格用 2 米间隔细分，测点之间以插值和小幅凹凸表现自然坡面。城堡地面与墙体使用源码中的精选样点，装配时无需下载激光点云。

## 下坡视线和入口地面

- **Trierer Straße 三栋主楼**以[航片](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=750&HEIGHT=900&BBOX=354285,5582410,354435,5582590)和 [DOM1 地物高程](https://geobasis-rlp.de/data/dom1/current/tif/dom1_32_354_5582_1_rp_2025.tif)复核。北楼 [NringRooms](https://www.openstreetmap.org/node/8093483160) 坡顶前后各有两组凸窗，中楼 [Hotel an der Nordschleife](https://www.openstreetmap.org/node/8093483161) 靠路一侧有连续外廊，南楼为灰色屋面和浅墙山尖。三栋屋脊的 LoD2 场景标高依次为 −136.01、−134.59、−134.41 米。[酒店官网](https://hotel-an-der-nordschleife.de/en/home/)和[入口实拍说明](https://alavigne.net/Miscellaneous/CommonUtils/Presentation/show_image.jsp?id=58203-74604)可核对地址与两栋楼的相对位置，外观可对照[酒店相册](https://hotel-an-der-nordschleife.de/galerie/)。窗格、雨水管、栏杆、局部外廊玻璃顶与字牌按驾驶视距估计。檐下用实体窗套、内衬和玻璃分层，墙面在原灰泥纹理上叠加纵向雨渍。背坡遮蔽立面从简，未建室内。
- **桥下小屋**在 800 × 450 的驾驶预览里主要露出 1–6 像素高的轮廓。保留测绘底模，给 [Bistro Cockpit](https://www.openstreetmap.org/node/6840837948) 的双八角顶补上浅锥面，两个峰值标高取 DOM1 的 −141.56 和 −141.48 米。沿[桥边小吃店](https://www.openstreetmap.org/way/363297692)的实测折线补单坡和收边。小屋与车棚 `5hXO`、`5hXN`、`RqbR`、`5hXC`、`5hXJ`、`5hYH`、`5hXK`、`5hXL` 只补屋面覆层与压顶，颜色及接缝为估计。
- **餐厅露台与停车场**对照[入口地面高程](https://geobasis-rlp.de/data/dgm1/current/tif/dgm1_32_355_5579_1_rp_2025.tif)和已装配的地形三角网。露台约 92.93 米，低侧停车场约 90.10 米。按此高差拟合东侧台阶，踏步数量和扶手位置为估计。临赛道一排车位止于坡肩，路缘石下埋，沿当地三角网逐米定高。树木、护栏和原有进出车道保留。

## 依赖和重建

从 `Nordschleife/Ring` 运行。已在 Blender 5.3.1 工厂空场验证模块，使用其内置 NumPy、bpy、bmesh、mathutils 以及本仓库 [furniture.py](furniture.py) 和 [blender_road.py](blender_road.py)。建筑安装直接读取同批次的 `work/edge.npz`、`work/edge-bars.npz` 和 `work/landscape/terrain.npz`。装配时无需联网或另装 GIS 软件。整套 `scenery` 还会加载桥梁、草带及林木，需先恢复相应资源和林木缓存。

下例从已完成 `finish` 且尚未装配驾驶场景的工程生成新文件。替换本机 Blender 路径和已还原的输入文件名即可。预览输出单独放在新目录。

```powershell
$blender = 'D:/professional_software/blender/blender.exe'
& $blender -b work/studio/Eifel-Dry.blend --disable-autoexec --python-exit-code 1 -P source/blender_ring.py -- scenery --ribbon work/edge.npz --file work/studio/Eifel-Track.blend
& $blender -b work/studio/Eifel-Track.blend --disable-autoexec --python-exit-code 1 -P source/blender_ring.py -- render --drivers 105,6090,7774,7884,7944,18350,19252,19341 --width 1600 --height 900 --samples 32 --out work/finish/village-review
```

[apply_scenery](blender_finish.py) 先调用 `apply_village(scene, r)`，再装配桥梁和 `apply_landmarks(scene, village)`。集合 22 的 `MANAGED` 保留八栋替换建筑和城堡的完整编号。原始网格按 225 米分组，每个盒体独占 8 个顶点，每片三角形独占 3 个顶点。按实测旋转包围框、共墙檐高与完整构件判定，合计替换 423 个盒体、327 个独立三角形。山墙住宅 `5hXu` 跨两个分区，保留共墙附房、相邻门窗和原顶点色。只补屋面的十处小屋不参与删除。若重新生成过建筑缓存或改过共墙，应先用原文件重验替换范围。

## 测绘署名

©GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de [Daten bearbeitet]。见[莱茵兰-普法尔茨州开放数据说明](https://lvermgeo.rlp.de/geodaten-geoshop/open-data)及[德国数据许可 2.0](https://www.govdata.de/dl-de/by-2-0)。DGM1、DOM1 与 LoD2 的原始下载地址和 SHA-256 见 [rlp.csv](manifests/rlp.csv)。长焦复核另按需读取上文链接的 354/5579 激光切片，使用文件头记录日期为 2025-07-28 的版本。

© OpenStreetMap contributors，[ODbL 1.0](https://www.openstreetmap.org/copyright)。文字按通用字体重排，未嵌入参考照片、专有字体或原始标志图形。

## T13 西侧车库和 Kallenhard 塔

- `DERPLP03000044CZ` 的四个檐角和 150.51 米平屋面来自 [354/5578 地籍切片](https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_354_5578_2_RP.gml)，位置可由 [T13 正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1500&HEIGHT=1300&BBOX=353990,5578130,354290,5578390)核对。三个门位沿用 `work/edge-bars.npz` 已建的原始门板中心和轴向。地籍本身未提供门洞实测，原门洞分布见 [landmarks.architecture](landmarks.py)。分片门、透光条、轨道、压顶和落水管为艺术复原。
- `DERPLP0300005i3I` 在 [352/5582 地籍切片](https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_352_5582_2_RP.gml)中有八边形塔脚，基底 −10.397 米，已有塔身截止 14.67 米。[Adenau 1025 的 OSM 记录](https://www.openstreetmap.org/node/3505083802)标明混凝土结构和 54 米总高。[DOM1 切片](https://geobasis-rlp.de/data/dom1/current/tif/dom1_32_353_5582_1_rp_2025.tif)塔心附近最高点 44.56 米，与塔脚相差约 54.96 米。模型由原八角塔身向上续接，采用 DOM1 顶标高。平台、支架、天线、抛物面轮廓和细杆为驾驶视距内的外观估计。

## 游客入口的长焦复核

2026-12-30 · Codex

- 100 号从 19,252 米驾驶眼位用 81 mm 看向餐厅。以[停车区正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1200&HEIGHT=1000&BBOX=355165,5579010,355405,5579210)和[入口地面高程](https://geobasis-rlp.de/data/dgm1/current/tif/dgm1_32_355_5579_1_rp_2025.tif)约束露台、停车场、八角亭与临赛道路缘的位置。挡墙圆角、石材、叠砌方式、排水孔及花台轮廓按驾驶视角估计。踏步侧墙和防滑条随 17 级踏面布置。花台外轮廓距八角亭外墙线最近约 0.43 米。
- 57 块沿石保留原有平面位置，按每米一处的剖面高程，用 13 点汉宁窗平顺纵坡。外侧窄草坡沿原三角网取剖面，仅覆盖停车场边缘。沿石底角埋入原坡面 0.24–0.49 米，最低一级踏面高出停车场约 0.10–0.15 米。原地形网格、赛道、服务车道和护栏均不改动。
- 290 号从 19,341 米用 43 mm 看向闸口。西侧农舍 `4bGU`、`4bGW`、`4bGX`、`4bGY`、`4bGZ` 保留[地籍底模](https://geobasis-rlp.de/data/geb3dlo/current/gml/LoD2_32_354_5578_2_RP.gml)，以原屋脊和檐高控制覆面。[西侧正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=700&HEIGHT=700&BBOX=355065,5578990,355205,5579130)能分辨灰色双坡屋面之间红褐色的单坡附屋。东立面门窗参考原场景推定门位，外框、百叶、检票设备和玻璃透光程度属艺术复原。
- 在 Blender 5.3.1 工厂空场中，原批量网格的砌块面会跨直角平滑法线，导致每块砖边缘发暗。餐厅和入口两组构件仅对石材槽启用平面着色，保留金属扶手和钢柱的原有处理。现场草叶用透射与漫反射混合，降低沿坡面看去的镜面高光。
- 局部测试只装配相关建筑、原地形局部与驾驶相机，以 Cycles CPU 核对遮挡、接地及反光。生产场景按上文的 `scenery` 步骤重建，复核时采用 [install_landscape](blender_finish.py) 中的 100、290 号机位。普通驾驶镜头视角更宽。
