# 北环建模调查 · 2026-12-27

## 可复核的来源

核查 [LibreCorsa 99bcadb](https://github.com/librecorsa/librecorsa/tree/99bcadb40aca068b91a5cbe5d64cdaca2f125643) 的 scripts/tracks 和 [北环合并](https://github.com/librecorsa/librecorsa/commit/22efb1bd)。[作者声明](https://github.com/librecorsa/librecorsa/blob/99bcadb/CREDITS.md#nürburgring-nordschleife-publictracksnordschleife)记载了莱茵兰－普法尔茨州公开测绘数据、OSM、Poly Haven 和 ambientCG。未找到作者使用的原始批次清单或从州测绘文件生成北环的专用脚本。

- [lidar.py](https://github.com/librecorsa/librecorsa/blob/99bcadb/scripts/tracks/lidar.py) 读取预处理的 NPZ 栅格，通过仿射变换、带有效值权重的高斯平滑和双线性插值查询高程。无法据此确定北环使用了该模块。
- [建模后的转换](https://github.com/librecorsa/librecorsa/commit/8b5c74aa)支持保留路肩高度、路外地面和护栏线。[own_ground](https://github.com/librecorsa/librecorsa/blob/99bcadb/scripts/tracks/port_ac_track.py#L6826) 注释记录了简化碰撞面比草地低 3 cm、比路肩凹处高达 8 cm 的问题。建议用同一份路面三角网格生成显示和轮胎接触数据。
- [场景渲染](https://github.com/librecorsa/librecorsa/commit/e7b4e330)按区域管理图块，远景共用资源，单棵树切换细节，护栏等设施也支持分级。
- [新增赛道](https://github.com/librecorsa/librecorsa/commit/d077a167)提交了目录、轮廓、署名和发车等配置。游戏代码及资源适用范围见[仓库声明](https://github.com/librecorsa/librecorsa#license--credits)。本目录不含其代码或模型。

## 数据清单与复核方法

[line.geojson](line.geojson) 是按共享端点拼接的 53 段 OSM 道路，闭合，起点任意，未标定计时线。© OpenStreetMap contributors，2026-12-27，按 [ODbL 1.0](https://www.openstreetmap.org/copyright) 提供。发布衍生数据库时保留署名并遵循相同许可要求。

[tiles.csv](tiles.csv) 每行提供官方 URL、文件字节数和 SHA-256。取自 Ahrweiler 县 07131 的 Metalink 清单，覆盖中心线采样点，不含沿途景观缓冲范围。current 链接会更新。下载后检查摘要，若有变动请重新获取官方清单。目录入口为 [DGM1](https://geoshop.rlp.de/opendata-dgm1.html)、[DOM1](https://geoshop.rlp.de/opendata-dom1.html)、[DOP20](https://geoshop.rlp.de/opendata-dop20.html)、[LoD2](https://geoshop.rlp.de/opendata-geb3dlo.html)。[地面和物体点云](https://lvermgeo.rlp.de/produktinformationen/geotopografie/3d-geodaten/laserpunkte-gelaende-lpg-laserpunkte-objekte-lpo)另行选区，清单不含 LAZ。

© GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://geoshop.rlp.de/dl-de_by-2-0.html), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]

将坐标从 EPSG:4326 投影到 EPSG:25832，沿折线平面弧长等距取 20,783 点，读取所在 DGM1 像元。21 张 2025 年地形图均通过 SHA-256 校验，无缺值。平面长 20,782.78 m，高程范围 331.82–627.55 m。高程按 5、15、25、45 点循环移动平均后，按相邻点水平距离与高度差计算三维长度，分别为 20,835.46、20,830.31、20,826.35、20,822.18 m。仅用于评估敏感性，不能用目标里程选择平滑参数。投影尺度、线路定义、桥面缺失和数据年代都会影响结果。

最大相邻高差约 1.10 m，位于 OSM 41395681 桥梁附近。41395647 也存在异常。桥梁需要单独提取上层路面，保留下方地形。2023 年航片与 2025 年地形需核对铺装变化。用航片校正两侧边线，在道路法向截面内拟合地面点，分离路肩、护栏和植被。卡鲁塞尔弯采用分段横断面，核对混凝土槽边界、槽底和外侧沥青高度。未经实测的细节应标记为估计值。
