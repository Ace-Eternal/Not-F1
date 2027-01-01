# 纽北驾驶位混交林

2026-12-29 · Codex · Blender 5.3.1

## 工程里怎么找

道路沿线的林木仍在 **12 号集合**。选择 `LiDAR / disjoint crown peaks` 或 `Laser returns / undergrowth` 下的点云，几何节点里的 `Camera woodland` 分支会随活动相机距离换用新的欧洲树种。**21 号集合**存放共享植物原型和补植的林下小斑块和测绘远景。原型集合默认隐藏，直接显示会让全部模型重叠在原点。原始回旋弯、护栏、路面、肩部草带和远山林线各自独立。

建议先看 Fuchsröhre 下坡 4.3–4.8 km 左侧、Lauda-Links 8.6–8.9 km 右侧、Senkenlinks 至 Kesselchen 9.7–10.3 km、Hohe Acht 12.6–12.9 km 右侧以及 Tiergarten 20.1–20.3 km 左侧。切换活动相机后按 F12 可查看实际林线密度、树影和逆光叶片。编辑视口保留原工程的稀疏抽样，画面中人为留出的空隙会比最终渲染多。

## 变化与测绘边界

- 原 13 组近路点云中，38,309 个乔木、39,655 个灌木和 12,375 个地被点具备近景换型条件。各自保留原根坐标、主高度、植被类别和 `Population`。冠幅、冠偏与倾角根据邻冠遮阴、偏向及原有净空调整。镜头离开后回到原有模型。对面山坡的一些林木靠近赛道另一段，在可见密林中适当增大 18,666 株的冠幅，最高约 32%。
- 在 DGM 地形原三角面上补入 7,486 丛榛树和幼云杉、14,192 丛蕨和越橘。新增点位于护栏外约 1.45–49 m。筛选采用航片和林冠覆盖遮罩、边缘投影、结构物平面轮廓、服务区和标牌退距。回旋弯保留区及实测开阔地不按统一间距填树。新增组另标 `Woodland accents`。原点云中有 25 丛灌木和 30 丛蕨位于有效护栏内侧，已在几何节点隐藏，原始点位仍保留。
- 原 6 组远景点云中有 28,829 株位于可见山坡，换用与近景共享的无自发光简化树冠。其余远景保留原网格。林木色差随坡面成片变化，针阔树种交错。依据 1,376 个驾驶视点、2025 年 DGM1 地形及 DOM1 高度估计视线。在 14,953 个原始树峰与 11,951 个有实测树冠覆盖的位置补入次冠层，均离原路带至少 29 m，设计树顶比该位置实测高度低至少 2.45 m。城堡和长直道看向城堡的区域另设通视检查。新增中层树木最远显示到 2,130 m，末段 135 m 渐隐。
- 林底色覆盖 55,155 个地形顶点，距离原路带至少 14.3 m。沿镜头距离 74–155 m 逐步显示，从对面山坡望去保持色彩连续，近距离仍能看清腐殖质。原有路肩草带、土石的法线链保持不变。
- 26,904 个次冠层点中有 736 个取自[长直道东坡的林带](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1100&HEIGHT=540&BBOX=354750,5579200,355300,5579470)，226 个取自[Breidscheid 右侧密林](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1500&HEIGHT=1300&BBOX=354100.0%2C5582490.0%2C354400.0%2C5582750.0)。对应 270 和 190 号机位，林带间实测空地保留草色。两处另有 440 个地形顶点参与局部草甸和林下色差调整，镜头距地面 74 m 以内保持原材质。城墙方向的 45 株原树保留原冠幅和实测高度，允许有枝梢自然伸到墙头。
- 180 号镜头从 7,884 m 驾驶位以 93 mm 长焦观察村庄。旧图右侧棕色坡面 1,336 个抽样点的实测冠高中位数为 14.8 m，中部绿色林下 6,246 个抽样点为 17.2 m。位于车棚外缘的硬地标记插值到相邻三角面，压掉实际林线。对照[Breidscheid 村庄后坡 DOP20](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1000&HEIGHT=900&BBOX=354310,5582450,354510,5582630)，沿原林地补 378 丛灌木及次生树，避让镇区、车棚和东侧林道。129 株现有乔木按遮阴调节树干亮度，在约 410–505 m 以内切至同树种的中等细节网格。72 个地形顶点参与林底修色，保持路肩与停车区原材质。
- 250 号镜头北侧林缘依据 [Pflanzgarten DOP20](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?SERVICE=WMS&VERSION=1.3.0&REQUEST=GetMap&LAYERS=rp_dop20&CRS=EPSG%3A25832&STYLES=&FORMAT=image%2Fjpeg&WIDTH=1500&HEIGHT=1950&BBOX=357610,5580940,357910,5581330) 和 DOM1 核对。原近林 151 株与远林 77 株延长中档树冠的显示距离，并降低林下树皮的亮度。新增 384 丛林下植被，高度上限 7.6 m，根部全部在判读林缘内侧至少 4.08 m。246 个新增着色顶点仅影响林内 599 个三角面，保留草甸、两支土路及公路。
- 乔木的两次网格简化距离以 86 m、207 m 为中心，约 545 m 后恢复原模型。灌木分别为 47 m、104 m、235 m。地被原型在约 69 m 内换型。各点有固定、细小的距离差，降低同一排树同时跳变的概率。新增灌木和地被最远可见距离为 246 m 和 80 m，末段逐渐缩小。航拍沿用旧工程全冠规则。
- 20 份共享网格共 246,023 个三角形。三个网格层级复用同一套原生分辨率贴图。树皮使用切线法线和根部湿色变化，叶片保留透明遮罩、薄层散射、顶点遮阴及每株色差。成树树皮或叶片主纹理的最长边为 2,048 像素，部分林下和小树原始贴图较小。所有 28 张图片在载入时打包，不需要安装导入插件。

## 远山与低空

在 21 号集合的 `Eifel skyline` 下增加四片远景，共 785,355 个顶点和 1,551,822 个三角面。赛道原地形三角网和已有点云都保留。西侧 3,450–3,860 m、东南 14,130 m 及长直道南侧 18,063–18,101 m 采用 10 m 网格表现地表和林线，北、东坡在原三角网外露的实测林区补入 4 m 冠层。后者距原路带至少 151 m，随坡面位置在 950–1,770 m 外开始显示，过渡宽度 350 m。远景面不投重复阴影，原近景树木、观众区和城堡的光照保持独立。

部分低空原先显示了 [Kloppenheim 03](https://polyhaven.com/a/kloppenheim_03) 自带的异地地平线。仅在以上三个方向的局部相机范围内，将低仰角相机射线平滑移到同一环境图的低云区。原太阳方位、HDRI 比例与旋转、非相机照明和反射不变。近距离飞到这些远山上会看到简化地貌，不能按逐棵树解读林顶。

外圈采用 [124 份补充高程资料](../work/finish/forest-research/western.csv)，含 50 对 2025 年与 12 对 2024 年的 RLP DGM1、DOM1，原始瓦片的 URL 和 SHA-256 逐项记录于清单。

## 林相与素材来源

[Adenau 林业局](https://www.wald.rlp.de/forstamt-adenau/wald)把当地主要树种列为云杉、道格拉斯杉、栎树与山毛榉。形态与空间关系参考 [Aremberg 与 Fuchsröhre 之间的现场照片](https://www.komoot.com/highlight/341496) 和 [Brünnchen 停车场报道](https://www.motor-kritik.de/node/2612)。林木与灌木的种类分配属于视觉推断，现有原型不能逐一分辨现场的栎树和道格拉斯杉。真实空地、树高和针阔分布以工程已有测绘衍生数据为基础。照片只用于观察，未写入材质。

新增物种来自 [Tevy 公开模型目录](https://tevy.dev/models.json)，采用 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。下列 v1 模型的网格与源贴图均可由源文件重建。

| 林层 | 模型 |
| --- | --- |
| 乔木 | [欧洲山毛榉](https://tevy.dev/models/european-beech)、[欧洲云杉](https://tevy.dev/models/norway-spruce)、[欧洲白桦](https://tevy.dev/models/silver-birch)、[欧洲花楸](https://tevy.dev/models/rowan) |
| 林缘与林下 | [普通榛](https://tevy.dev/models/hazel-shrub)、[幼云杉](https://tevy.dev/models/young-spruce)、[蕨](https://tevy.dev/models/bracken-fern)、[欧洲越橘](https://tevy.dev/models/bilberry-bush) |

林冠、色彩和地形的原始署名沿用工程约定。© GeoBasis-DE / LVermGeoRP 2026，数据经加工，[dl-de/by-2-0](https://www.govdata.de/dl-de/by-2-0)，[提供方](https://www.lvermgeo.rlp.de/)。CC0 只涵盖上述新增植物模型与对应贴图。

## 从已还原的工程加载

森林模块只需原版 `work/studio/edge.blend` 或由它生成且未装配本层的路面成品、`work/edge.npz`、工程现有源码及完整的 `work/finish/forest-research/baked/`。该目录约 58 MB，共 52 个文件，包含 `library.json`、`stands.npz`、`ridge.npz`、`skyline.npz`、20 个网格 NPZ 及 28 张 PNG。请连同资产包保存该目录。打开已经完成并保存的 Blender 工程时，实例和图片均已内嵌。更新森林时请从未装配本层的底稿重建。重复调用会保留现场已有森林。

综合场景请按[主文档](FINISH.md)操作。单独检查森林可在 `Nordschleife/Ring` 目录运行以下 PowerShell 命令，输出为独立的 `Study-Forest.blend`。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$forest = @'
import bpy, sys
from pathlib import Path
root = Path.cwd()
sys.path.insert(0, str(root / "source"))
from blender_road import Ribbon
from blender_woodland import apply_woodland
apply_woodland(bpy.context.scene, Ribbon(root / "work/edge.npz"))
bpy.ops.wm.save_as_mainfile(filepath=str(root / "work/studio/Study-Forest.blend"), compress=True)
'@
& $blender -b work/studio/edge.blend -t 2 --disable-autoexec --python-exit-code 1 --python-expr $forest
```

程序检查赛道抽样点和原 19 组根坐标。若原点云或测绘版本改变，应重新烘焙 `stands.npz`、`ridge.npz` 和 `skyline.npz`。准备步骤和检测记录见 [forest-research/README.md](../work/finish/forest-research/README.md)。无需在 Blender 中安装 SciPy、GIS 库或 Node.js。

## 验证和局限

在 Blender 5.3.1 空白场景恢复 19 组点位，接入路肩材质后再装配混交林。Fuchsröhre、Metzgesfeld、Breidscheid 的 7,774 m、7,884 m、Pflanzgarten 和长直道六处测试视点分别评估出 25,532、37,387、42,381、43,229、34,920 和 19,249 个实例，逐种、逐档均与 NumPy 计算一致，航拍退回 100,606 个原近路及远坡乔木。20 份新网格全程实例化，原型、贴图和驾驶位依赖图评估新增约 336 MiB 工作集，含航拍测试峰值增量约 345 MiB。这个数值不包含 Cycles 正式渲染、车模、原场景与其他增强层。

林缘筛查以 4 m 采样间隔、近似驾驶位视线及地形和护栏遮挡估算。12,600 个可见树林采样点中，离灌木冠缘超过 2 m 的点从 800 个降到 437 个，离低矮地被超过 3 m 的点从 4,545 个降到 1,807 个。此结果描述投影间距，无法代替逐帧像素、树冠相互遮挡或任意摄影机下的通视验证。树叶采用透明枝叶片，快速运动、极低采样或远距逆光下仍可能看到细枝闪烁和网格切换。拍摄密林时建议将 Cycles 透明反弹上限设为 32–40，过低时高密度叶片易出现黑色散点。改动仅用于 Blender 工程，网页驾驶版本沿用原植被。
