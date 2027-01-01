# 纽北全圈 · 路面、林地与沿途建筑

2026-12-30 · Codex · Blender 5.3.1 / Cycles · 基线 5a7331f

## 从哪里看

- 打开 [Nordschleife-Photo.blend](../work/studio/Nordschleife-Photo.blend)。工程已打包使用的图像资源，含 21 幅赛道摄影和 22 幅驾驶视角高清原图。选「赛道摄影」看 Brünnchen 弯外的字迹，选「路面细节」看 Fuchsröhre 的林影，选「驾驶图集」到 Aremberg 桥头。在图像编辑器中按 Home 适配窗口，搜索 `Nordschleife` 或 `Driver` 切换成图。
- [离线图集](../previews/Nordschleife/index.html) 同时包含 83 处驾驶机位巡看和 8 组同机位对照。可直接打开。使用 ZIP 时先完整解压，保留同级 PNG、`lap` 和 `compare` 两个子目录。
- 在「三维场景」中切换右上角场景菜单。原场景保留 32 个摄影标记和 SF-26，场景「路面摄影」用同一帧号替换其中 14 个镜头，场景「驾驶视线」按里程连续排列 83 个标记。选定帧后可用 F12 查看当前渲染效果。后两条时间线共用主场景的实体与材质，驾驶场景不带赛车。内嵌照片保留出片时的效果。
- `work/studio/Nordschleife-Studio.blend` 是内嵌图集前的可编辑全景工程。三个场景的机位索引也写在成品内部文本「000   /   北环摄影与场景」。驾驶镜头取 0.846 m 眼高、21.5 mm 焦距和 36 mm 传感器宽度。侧看角以行进方向为基准，画面不含座舱。离地高度沿路面法线量取。
- 范围限于 Blender。`edge.blend`、游戏页面、运行时资源和资产清单均保持原状。原始资源可由仓库还原，新增图集和复建包在本地 `previews` 目录。

| 观察内容 | 推荐里程或帧 | 在工程中定位 |
| --- | --- | --- |
| 干燥沥青、修补、胎痕、漆层 | 摄影 020、140、210、240、250 | 道路在 11，近景橡胶和草梢在 16、17 |
| 砾石、弯外缓冲、路肩 | 3,860、3,980、15,401 m | 27 号集合的石粒和 Ring verge 材质 |
| 混交林与林下切坡 | 4,772、8,810、10,211、12,676 m | 原始点云在 12，草甸与林下在 19，树种和远山在 21 |
| 跨线桥、测试中心、门架 | 4,029、18,081、19,813、20,763、20,818 m | 23 号集合，细部见 [GATES.md](GATES.md) |
| 旅馆、城堡、餐厅、入场闸口 | 摄影 180、270、100、290 | 在驾驶眼位换镜头取景，分别对应 7,884、18,350、19,252、19,341 m |
| 弯名、公里牌、观众区、游客草带与 T13 反坡 | 7,884、14,516、19,341、54 m | 25、26、26B、26C |

## 复原依据和边界

- 道路基于原 20,832 m 标定里程、22,566 条实测横断面和 43 段网格。检查了 2,752,930 个道路四边面、材质索引、地形接缝和 88 处轮胎接触。保留原大回旋弯的板缝和独立涂鸦图。
- 全圈漆膜图为 15,360 × 12,544，157 个有效图块，每米 64 像素，含 614 组手绘字迹和符号。路面轮迹和修补图为 12,288 × 12,096。近景使用扫描的骨料与孔隙、橡胶沉积、漆膜剥蚀和 93,572 粒橡胶碎屑。旧漆按运动路径及局部磨损露底。题字分布和几个大轮廓来自航片，文字内容、磨损、胎印与细小补缝经过艺术处理。
- `wear.py` 中 5 段翻铺影响区采用近似起止里程和过渡强度。参考赛道官方的[第一批冬季施工](https://nuerburgring.de/news/bauarbeiten-am-nuerburgring-haben-begonnen?locale=de)、[完工说明](https://nuerburgring.de/news/bauarbeiten-am-nuerburgring-erfolgreich-abgeschlossen)与[近期施工范围](https://nuerburgring.de/news/winterbauarbeiten-auf-nordschleife-und-grand-prix-strecke?locale=en)。这些视觉分区不能反推出实际铺装工期或精确边界。
- 太阳方位 259.66°、高度 39.13°，光盘角 0.56°，日光强度 6.46，曝光 +0.074 EV，AgX 中高反差。校准 HDRI 与方向光的投影误差为零像素。四片远景根据 DGM1、DOM1 和地表资料补齐山脊。少量低空背景用同一环境图的云层避开异地地平线，仅作用于相机视线。
- 90,339 个原点云位置按相机距离选用树种或地被模型，另有 21,678 处近路林下补植。草带、蕨、越橘、草穗、枯叶与枯枝贴合原地形三角网。林冠和坡脚按测绘资料复原，植株形态、发育状态和枝叶密度有估计成分。远景服务于从赛道上看到的轮廓。详见 [WOODLAND.md](WOODLAND.md)。
- 四处砾石床分别在 3,866–4,055、14,571–14,637、15,407–15,514 m 的左侧，以及 16,793–16,909 m 的右侧。参考 [LVermGeoRP DOP20](https://geo4.service24.rlp.de/wms/rp_dop20.fcgi?service=WMS&request=GetCapabilities) 颜色分界，沿路带法线估计两侧退距，再用当处护栏收口。地面材质处理耙痕和细料，170,687 粒立体石子补近景。T13、Brünnchen 和 Pflanzgarten 的路径与草坪按独立分类重绘。
- 地标按驾驶可见面细化。LoD2 建筑、实测屋顶和占地决定主要轮廓，窗格、砌块、设备、涂层、玻璃和广告细节依据照片重构。广告、施工、涂鸦与树木状态可能来自不同年份。没有建设建筑内部或还原某一比赛日的全部临时设施。资料和来源见 [VILLAGE.md](VILLAGE.md)、[GATES.md](GATES.md) 和[赛道官方弯名牌说明](https://www.nuerburgring.de/news/falken-neuer-partner-fuer-legendaere-nordschleifen-schilder-und-highspeed-passage?locale=de)。

## 在独立副本中重建

在仓库根目录按 [HANDOFF.md](../../../HANDOFF.md) 还原资料，执行 `python restore_assets.py Nordschleife` 和 `python restore_assets.py Nordschleife --verify`。把 `Nordschleife-Rebuild.zip` 按其相对路径解压到根目录。复建包包含增量代码、图文与轮迹图、烘焙植物和地形。旧仓库提供 `edge.blend`、`edge.npz`、`edge-bars.npz`、`landscape/terrain.npz`、原扫描贴图和原有脚本。无需重新下载原始点云。

以下 PowerShell 命令从 `Nordschleife/Ring` 运行。使用新的文件名和空输出目录便于与交付版对照。命令按顺序执行，首个非零退出码表示应先查看 Blender 输出。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$entry = @('--disable-autoexec', '--python-exit-code', '1', '-t', '10', '-P', 'source/blender_ring.py', '--')
$base = 'work/studio/Study-Base.blend'
$studio = 'work/studio/Study-Studio.blend'
$album = 'work/studio/Study-Photo.blend'
$out = 'previews/Study'
& $blender -b work/studio/edge.blend @entry finish --ribbon work/edge.npz --file $base
& $blender -b $base @entry scenery --ribbon work/edge.npz --file $studio
& $blender -b $studio @entry verify --ribbon work/edge.npz --report work/finish/Study-Studio-check.json

$frames = '240,150,160,250,170,20,50,140,210,190,180,220,230,120,130,270,100,290,280,110,260'
$drivers = '31,105,4029,4310,4772,6090,7884,7944,8810,10211,12676,14516,14539,15401,18081,18350,19252,19341,19813,20012,20763,20818'
& $blender -b $studio @entry render --frames $frames --road-cameras --width 2304 --samples 64 --device CPU --skip-existing --out $out
& $blender -b $studio @entry render --drivers $drivers --width 2304 --height 1296 --samples 64 --device CPU --skip-existing --out $out
& $blender -b $studio @entry album --plates $out --lead 240 --detail 160 --extra '150,250,170,20,50,140,210,190,180,220,230,120,130,270,100,290,280,110,260' --road-cameras --drivers --file $album
& $blender -b $album @entry verify --ribbon work/edge.npz --photos --plates $out --report work/finish/Study-Photo-check.json
```

只需单图时，可将 `--frames` 或 `--drivers` 的参数改成一个数。用户编辑后的工程请另存，使用独立输出目录。`--skip-existing` 会比对项目时间、相机、输出设置和已有 PNG 的 SHA-256。分批渲染时保留分组的首个编号，便于找到原批次记录。`--persistent` 连续渲染时会保留更多内存。

### 复建全圈巡看和对照

有完整原图包时，打开其中的 `index.html` 即可看图。要用新的工程完整出图，在上一步的同一 PowerShell 窗口中运行下列命令。先独立渲染对照组，再补齐另外 61 个驾驶视点。`$out` 仍指向前一步输出的 `previews/Study`。如有必要，把打包的 `previews/Nordschleife/README.md` 复制为 `previews/Study/README.md`。

```powershell
foreach ($view in @('original', 'final')) {
    $scene = if ($view -eq 'original') { 'work/studio/edge.blend' } else { $studio }
    $pair = "$out/compare/$view"
    & $blender -b $scene @entry render --frames 240 --width 1440 --samples 24 --device CPU --preview --persistent --skip-existing --out $pair
    & $blender -b $scene @entry render --drivers '4029,4772,7884,10211,14516,19252,20818' --width 1440 --height 810 --samples 24 --device CPU --preview --persistent --skip-existing --out $pair
}
$lap = @(
    '0,54,83,120,160,529,929,1030,1668,1950,2454,2850'
    '3450,3860,3980,4040,4105,4500,4884,5020,5350,5728,6128,6530'
    '6981,7470,7710,7774,7786,8260,9344,9870,10690,11168,11408,11992'
    '12128,13260,13720,14130,14490,15030,15369,15890,16331,16962,17400,17982'
    '18063,18101,18785,19130,19258,19345,19603,19775,19829,20480,20660,20735,20822'
)
foreach ($meters in $lap) {
    & $blender -b $studio @entry render --drivers $meters --width 1600 --height 900 --samples 32 --device CPU --preview --persistent --skip-existing --out "$out/lap"
}
uv run --no-project --python 3.12 --with numpy --with opencv-python-headless python work/finish/book.py Study-Studio $out
```

所有成图均在本地以 CPU 渲染。图集的路线、地图坐标和里程来自 `work/edge.npz` 及相应 `verify` 报告，摄影视角与车手视角分别使用独立机位表。修改照片的分组时需一起核对 `book.py` 的标题、说明及编号。

## 路面阶段的六张存档

2026-12-29 · Codex · 以下数值记录初版拍摄时的状态。后续精修请看文首的工程。在当前源码上单独运行路面阶段会得到更新后的 614 组笔迹。

打开 `work/studio/Eifel-Album.blend` 即可查看场景和内嵌照片。初始工作区「赛道摄影」显示观众弯，「路面细节」显示 Fuchsröhre。鼠标放在图像上按 Home 可适配窗口。其余照片可在图像编辑器中搜索 `Nordschleife  /`。工程使用原来的「全圈俯视」和「三维场景」工作区，保留 32 个时间线机位。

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

### 路面阶段的范围

- 43 个道路区段共用相同的日光和物理尺度。保留原来的扫描纹理，按世界坐标叠加石料、孔隙、压实带和不同批次的色差。补缝和短轮迹影响颜色与粗糙度。大回旋弯继续使用独立的板缝、局部路绘与磨损遮罩。
- 路面题字的大致分布和大十字等轮廓参考工程里的 DOP20 航片遮罩。用 157 个带重叠区的图块绘制 602 组题字和图案，每米 64 像素。文字、笔迹、橡胶沉积、修补和天气均为视觉复原，无法据此确定某日的现场状态。
- 西南偏西的下午光照采用方位角 259.66°、高度角 39.13°。太阳、环境反射和树影同向。保留原始道路位置、横坡、物理接触与动画。这次改动限于 Blender 工程，网页驾驶版本保持原样。

### 单独复建路面阶段

以下 PowerShell 命令从 `Nordschleife/Ring` 运行。使用已还原的 `edge.blend`、`work/edge.npz` 及 `work/surface` 中三张遮罩，无需补下载测绘原片。生成遮罩用外部 Python，后续操作用 Blender 自带的 Python。示例另存到新文件，避免覆盖成图。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$entry = @('--disable-autoexec', '--python-exit-code', '1', '-P', 'source/blender_ring.py', '--')
$dry = 'work/studio/Study-Dry.blend'
$album = 'work/studio/Study-Album.blend'
$photos = 'previews/Study'

uv run --no-project --python 3.12 --with numpy --with pillow --with opencv-python-headless --with scipy python source/wear.py --ink
uv run --no-project --python 3.12 --with numpy --with pillow --with opencv-python-headless --with scipy python source/wear.py --rubber
& $blender -b work/studio/edge.blend @entry finish --ribbon work/edge.npz --file $dry
& $blender -b $dry @entry render --frames '240,250,160,020,170,050' --road-cameras --width 2160 --samples 48 --device CPU --out $photos
& $blender -b $dry @entry album --plates $photos --lead 240 --detail 160 --extra '250,020,170,050' --road-cameras --file $album
& $blender -b $album @entry verify --ribbon work/edge.npz --photos --plates $photos --report work/finish/Study-check.json
```

其他电脑请将第一行改为本机 Blender 路径。可在 `render` 添加 `--persistent` 以加快连续出图，但会占用更多内存。单独渲染一张时只需传对应的帧号。去掉 `--road-cameras` 即可按原有机位渲染，打包时使该选项与出图时一致。

## 参考与署名

观察笔画分布、树荫和干沥青时参考了 [Motor-Kritik 的 Brünnchen 照片](https://www.motor-kritik.de/node/2612) 和 [Cars4starters 的赛道日照片](https://cars4starters.com.au/the-nurburgring-its-about-adapting-not-racing/)。这些照片仅用于观察。所有成图均在本地工程中用 Cycles 渲染。

测绘使用 © GeoBasis-DE / LVermGeoRP 2026，dl-de/by-2-0，[LVermGeoRP](https://www.lvermgeo.rlp.de) [Daten bearbeitet]，以及 [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright)（ODbL 1.0）。沿用工程中由 Dave Love / Tyler_Dave 创作的 [Ferrari SF-26](https://sketchfab.com/3d-models/2026-ferrari-sf-26-e5ca6cecdc42449283f4bed27360f2a7)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)），车手、轮胎与姿态经项目调整。扫描材质、植物和 Kloppenheim 03 环境来自 [Poly Haven](https://polyhaven.com/license)（CC0）。完整说明在工程文本「000 / 北环摄影与场景」中。
