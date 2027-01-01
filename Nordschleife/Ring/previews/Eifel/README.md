# 纽北全圈 · 干燥路面摄影版

2026-12-29 · Codex · Blender 5.3.1 / Cycles

## 查看图集

在项目中打开 `work/studio/Eifel-Album.blend` 即可查看场景和内嵌照片。初始工作区「赛道摄影」显示观众弯，「路面细节」显示 Fuchsröhre。鼠标放在图像上按 Home 可适配窗口。其余照片可在图像编辑器中搜索 `Nordschleife  /`。工程使用原来的「全圈俯视」和「三维场景」工作区，保留 32 个时间线机位。

| PNG 帧号 | 地点 | 观察重点 | 镜头 |
| --- | --- | --- | --- |
| 240 | Brünnchen | 弯外的彩漆、行车线上磨掉的白漆和干燥沥青 | Road 240 |
| 250 | Pflanzgarten | 纵坡、刹车痕与路面明暗变化 | Road 250 |
| 160 | Fuchsröhre | 低机位看路肩颗粒、起伏与树荫 | Road 160 |
| 020 | Karussell 入口 | 赛道轮廓涂鸦、护栏投影与逆光 | Road 020 |
| 170 | Adenauer Forst | 轮胎接地、漆层与车底反射 | 主机位 |
| 050 | Karussell | 车后视角看混凝土板缝及内倾过渡 | 主机位 |

外置成图在 `previews/Eifel`，每张 2160 × 1440，16 位 RGB，采样上限 48。离线打开 `Compare.html` 可在观众弯主机位对比原版与优化版。对比图以相同参数另行渲染，均为 1440 × 960、24 采样的预览。正式 240 使用更近的镜头。

进入「三维场景」并定位到表中帧号，选择 15 号集合里的副机位，再按 Ctrl + 小键盘 0 使用该相机。切换帧可能回到时间线主机位。F12 使用原工程保留的 3840 × 2560 高采样设置。16 和 17 号集合分别控制近处的散落橡胶粒和草丛。修改材质后需重新渲染才能更新照片。

## 美术处理范围

- 43 个道路区段共用相同的日光和物理尺度。保留原来的扫描纹理，按世界坐标叠加石料、孔隙、压实带和不同批次的色差。补缝和短轮迹影响颜色与粗糙度。大回旋弯继续使用独立的板缝、局部路绘与磨损遮罩。
- 路面题字的大致分布和大十字等轮廓参考工程里的 DOP20 航片遮罩。用 157 个带重叠区的图块绘制 602 组题字和图案，每米 64 像素。文字、笔迹、橡胶沉积、修补和天气均为视觉复原，无法据此确定某日的现场状态。
- 西南偏西的下午光照采用方位角 259.66°、高度角 39.13°。太阳、环境反射和树影同向。保留原始道路位置、横坡、物理接触与动画。这次改动限于 Blender 工程，网页驾驶版本保持原样。

## 参考与署名

观察笔画分布、树荫和干沥青时参考了 [Motor-Kritik 的 Brünnchen 照片](https://www.motor-kritik.de/node/2612) 和 [Cars4starters 的赛道日照片](https://cars4starters.com.au/the-nurburgring-its-about-adapting-not-racing/)。这些照片仅用于观察。所有成图均在本地工程中用 Cycles 渲染。

测绘使用 © GeoBasis-DE / LVermGeoRP 2026，dl-de/by-2-0，[LVermGeoRP](https://www.lvermgeo.rlp.de) [Daten bearbeitet]，以及 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL 1.0）。沿用工程中由 Dave Love / Tyler_Dave 创作的 [Ferrari SF-26](https://sketchfab.com/3d-models/2026-ferrari-sf-26-e5ca6cecdc42449283f4bed27360f2a7)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)），车手、轮胎与姿态经项目调整。扫描材质、植物和 Kloppenheim 03 环境来自 [Poly Haven](https://polyhaven.com/license)（CC0）。完整说明在工程文本「000 / 北环摄影与场景」中。
