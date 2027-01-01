# 纽北跨线设施与 T13 驾驶视野

2026-12-29 · Codex · Blender 5.3.1

`blender_gates.apply_gates(scene, r)` 在集合 `23   /   Bridges, gantries and T13` 中建立四处跨线设施、T13 测试中心、前侧隔墙和从 Hohenrain 可见的酒店立面。入口在 `blender_finish.apply_scenery`。道路、车辆接触、护栏碰撞和网页资源均沿用原数据。

## 从驾驶位检查

里程取工程的 20,832 米闭环，零点在 T13 计时线。使用 `blender_views.driver_views` 的 0.846 米眼高和 21.5 毫米镜头。以下机位便于观察上沿、下缘与轮廓之间的遮挡关系。

| 驾驶里程（米） | 可见细节 | 模型尺度与位置 |
| --- | --- | --- |
| 4029 | Aremberg 黑底字牌、淡色翼墙、桥下管线、潮线 | 正面约 4056 米。旧梁宽 6.85 米，墩中心距 21.90 米 |
| 18081 | Döttinger Höhe 黑底红字的 Audi Sport 门架、桁架和接线箱 | 正面约 18115 米。原支柱间距 30.80 米 |
| 19813 | Antoniusbuche 的双侧 BILSTEIN 小牌、中部口号及浇筑接缝 | 正面约 19843 米。旧梁宽 7.16 米，墩中心距 24.04 米 |
| 20763 | 计时桁架和左侧远处的 Dorint 东北端 | 正面约 20791 米。原支柱间距 31.60 米 |
| 20818 | 计时标牌、浅色隔墙、充电区及光伏下缘 | 低视线从广告带起点之前掠过墙顶，可看见 AVIA VOLT |
| 31 | 右望三色漆面、广告板拼缝与五组灯杆 | 广告带原立柱对应约 4.2 至 134.3 米，近墙会挡住测试中心下层 |

这些位置按原工程测绘坐标投影，细部尺寸由 `work/edge-bars.npz` 的结构向量计算。它们描述模型中的构造，不能用作工程测量或限高依据。

另可用摄影机 `Track 110` 检查近端门窗、充电桩及场坪。该机位的眼高约 2.47 米，镜头越过隔墙，能看到驾驶位被挡住的墙脚和台阶。检查时注意门槛与地面的斜度、T13 牌对充电桩的遮挡、上层金属压条在斜阳下的亮边。

## 结构与估计范围

- **跨线设施**。保留 `landmarks.py` 拟合的桥面、桥台、基础、原有桁架和背面文字。用牌面前方的独立面板表现包边、螺栓、刷漆、标记和接缝。桥台的水线依据邻近护栏脚高估算，叠加低饱和度的表面污迹。手写笔画与封涂离新增水泥表面 1.4 至 4.2 毫米。线缆、限高牌数字、摄像头、字形与局部涂写按照片解释，未逐件测量。
- **T13 测试中心**。原看台五跨，每跨 23 米，沿原 25.27° 倾面布板。每跨四排各 18 块、两排各 15 块，三列缺口保留原通道。共 510 块，表面面积约 1,006 平方米。数量来自赛道公告，排数、间距及电池栅格为拟合。临赛道第一跨配铝框深色玻璃，第二跨放置两台 400 kW 充电桩，底座按旧场坪三角形插值。字牌和标线用 Blender 字体与几何色块绘制。
- **测试中心立面与维修通道**。按正面照第一跨四组三扇窗和中央开间的宽度比例布置分格，靠近白墙的一扇为服务门。窗扇、低门阶、灭火器、箱体、禁停牌以及卷门的细部按照片估计。充电设施在正对建筑时第二跨的右半部，距跨中约 2.49 和 8.48 米。当地坪、门阶和防撞桩相接时，采用原结构网格 2012 和 2013 较高的一层。场坪预留米制坐标 `T13 Apron`，在原几何上分别表现深灰沥青和浅色铺块。四个充电位的白线与红底插头图案为简化图形。铺块尺寸、灰渍、施工缝、排水槽与车位线位置没有逐一测量。
- **T13 隔墙**。利用原 45 根竖杆的落点布设上部黑色板带。三色涂装只覆盖对应混凝土段朝向赛道的一面。入口及末端浅色墙另加约 39 毫米外覆面，使用分段色差、混凝土细孔、压边和小垫片。保留原有背面、护栏网格与其他路段。
- **酒店**。20763 米画面左侧建筑对应 LoD2 `DERPLP03000044Di`、`44Dv` 与 `44Dh`。东北角距该相机约 180 米。按原三角形增补上层斜窗、压条、端墙字牌和窄塔。酒店官方外景帮助辨认立面语言，东北侧字牌位置、玻璃分格和窗数为视觉推断。没有扩建背面和室内。
- **时间差异**。本次结合不同年份的照片。Aremberg 按 2025 年小米版本，Audi 与 BILSTEIN 参考 2022 年驾驶记录，T13 按 2025 至 2026 年改造资料。广告版式、污迹和设备会变动，未核验每处在同一天的状态。

## Brünnchen 观众区

2026-12-29 · Codex。集合 `26   /   Brünnchen spectator bank` 由 `apply_parking(scene, ground)` 独立建立，返回集合。先运行 `apply_verge` 取得 `ground`，在 `apply_woodland` 建好林地原型后调用。函数只读原地形的 `v`、`f`，在局部三角网中竖直投射取高，借用 `grove.specimen` 及已有的蕨、越橘两种模型。此处的分隔设施不改变路面、场地材质和防撞护栏。地面分区由 `blender_verge.spectator_ground` 设置。

- **位置**。参照 [LVermGeoRP DOP20 正射图](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1850&HEIGHT=1650&BBOX=358080%2C5581510%2C358450%2C5581840)。工程坐标左上角为 `(3080, 1840)`，每像素 0.20 米。中间两条长形绿带由 `(3197,1681)` 至 `(3251,1670)`、`(3258,1668)` 至 `(3314,1658)`，中间留出通道，另有一段东南侧斜向边界。西侧沿原影像分三段布网，保留两处人行缺口。东侧林道的短横杆没有横跨 B412。
- **按照片估计**。依据 [2023 年焊接网近照](https://motor-kritik.de/node/2278)、[2025 年施工与现场照片](https://www.motor-kritik.de/node/2612)及[双排坐凳近照](https://motor-kritik.de/sites/default/files/field/image/2025090508.JPG)，临赛道一侧补低扶栏、深绿焊网、木柱禁露营标志及白色混凝土坐凳。坐凳的位置和数量按可见构造与通道拟合。网高、挡石尺寸、入口引导板和灌草高度也为近似。航片上的临时车辆、人员、帐篷和广告没有加入。
- **机位**。使用 `Study 210 / Brünnchen`，29 毫米，坐标约 `(3141.77,1534.67,65.47)`。实测坡脊挡住部分绿带，画面上缘以栅网、白色坐凳与局部草丛为主。250 帧为另一处 Pflanzgarten，不使用此集合布设构件。
- **重建依赖**。本集合使用原 `work/landscape/terrain.npz` 和 `work/finish/forest-research/baked` 的地被原型。来源 [Tevy 蕨](https://tevy.dev/models/bracken-fern)与 [Tevy 越橘](https://tevy.dev/models/bilberry-bush)，许可详见该库 `library.json`。正射图沿用下方 GeoBasis-DE 署名，摄影照片仅供观察。

## 重建和回退

从 `Nordschleife/Ring` 运行。需要已完成路面处理的 `work/studio/Eifel.blend` 和同批 `work/edge.npz`、`work/edge-bars.npz`。组件使用 Blender 自带的 NumPy、bmesh、`furniture.py` 和 `blender_road.Ribbon`。专用材质复用 `blender_finish.py` 导入的 `../Karussell/source/studio.py` 节点工具，保留项目原目录结构即可。无需在线地图、航片、外部字体或标志位图。全场景命令会同时运行村镇、林地和路缘等模块，需要对应依赖。

```powershell
$blender = 'D:/professional_software/blender/blender.exe'
$env:RING_RAILS = (Resolve-Path 'work/edge-bars.npz').Path
& $blender -b work/studio/Eifel.blend --disable-autoexec --python-exit-code 1 -P source/blender_ring.py -- scenery --ribbon work/edge.npz --file work/studio/Eifel-Gates-Check.blend
& $blender -b work/studio/Eifel-Gates-Check.blend --disable-autoexec --python-exit-code 1 -P source/blender_ring.py -- render --drivers 4029,18081,19813,20763,20818,31 --width 1280 --height 720 --samples 12 --device CPU --preview --out work/finish/gates/check
```

装配时按八个 float32 角点精确识别 699 个估算装饰箱体。其中 640 个是待重排的旧光伏板及支架，25 个封住了旧通道，34 个属于原先位置错误的充电桩。只替换这些独立面，保留同一 225 米分组中的其他对象。**要完整回退，请重新打开装配之前的 `Eifel.blend`**。单独隐藏 23 号集合无法恢复被替掉的旧箱体。重复运行入口会识别已有集合并返回。

若重新生成 `structIndex` 且记录顺序改变，需一并校准 `survey`、`old_units` 及原构件 ID。当前前面板锚点为 263、428、528、704，T13 五跨的旧字牌为 1091、1306、1521、1736、1951。场景属性 `Gates / solar modules` 应为 510，`Gates / dated units removed` 应为 699，`Gates / apron surfaces` 应为 2。若旧部件缺失，先核对读取的是同一批工程和测绘文件。场坪替换会先核对全部原始顶点坐标，保留原顶点顺序和 Tint。隐藏 23 号集合时原场坪仍保有新材质。

## 资料与署名

测绘资料采用 © GeoBasis-DE / LVermGeoRP 2026，[dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0)，[LVermGeoRP](https://www.lvermgeo.rlp.de) [Daten bearbeitet]。道路名称与建筑位置交叉检查使用 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，[ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。工程内原始测绘来源和坐标约定见 `source/landmarks.py` 与 `source/manifests/rlp.csv`。

- 赛道官方的 [T13 光伏与充电设施公告](https://nuerburgring.de/news/photovoltaik-und-schnelllader-bringen-gruene-energie-an-die-nordschleife?locale=en) 和[测试中心改造说明](https://www.nuerburgring.de/news/ehemalige-tribuene-wird-zum-test-performance-center-t13?locale=en)用于核对项目规模。[2025 年正面照](https://s3nbrg01prod.s3.eu-central-1.amazonaws.com/media_manager_uploads/store/image/8222/file/medium-077b3d3a7be2ddd1366e934ab2562322.jpg)与[充电桩近景](https://www.nordschleife1927.de/news/nuerburgring/ausgangspunkt-fuer-entwicklung-und-rekorde)提供立面细节。
- [小米和纽北合作公告](https://nuerburgring.de/news/xiaomi-erster-industriepartner-bei-neuausrichtung-des-ring-werk?locale=en)及 [Aremberg 现场照片](https://news.mydrivers.com/1/1046/1046526.htm)提供赞助版本和桥台色彩。[Oversteer48 的 BTG 驾驶视角](https://oversteer48.com/how-long-is-the-nurburgring-nordschleife/)提供 Audi 和 BILSTEIN 的正面布局。
- 酒店参考 [OSM 建筑 33007230](https://www.openstreetmap.org/way/33007230)、[Dorint 官方外景](https://hotel-eifel-nuerburgring.dorint.com/de)和 [2025 年资料页](https://hotel-eifel-nuerburgring.dorint.com/fileadmin/user_upload/912901_FACT_SHEET_2025_screen.pdf)。

网页照片仅作观察参考。没有把照片、外部图标文件或网页截图嵌入工程。品牌名称及标识归各自权利人所有。
