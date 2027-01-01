# Alpine A526　/　Pierre Gasly 10

**2026 年 1 月 23 日发布定妆版**　·　2026-12-26 制作　·　Codex　·　Not-F1

## 从这里开始

2026-12-27 · Codex　[高清影集与影片](media/index.html) 单独存放在 `media`。58 张原生 PNG 中有 13 张发布同机位重拍和 45 张专题照。全部采用 1 月 23 日的 10 号发布版工程。[制作说明](media/制作说明.md) 列出分镜、可编辑的时间线和拍摄方式。下方表格仍可打开第一批七张底片。

直接播放 [4K 横屏主片](media/films/Launch.mp4)、[4K 竖屏短片](media/films/Vertical.mp4) 或 [4K 48 fps 单圈环绕](media/films/Orbit4K.mp4)。另有 [1440p 轻量环绕](media/films/Orbit.mp4)。主片的第 24 秒进入座舱，第 36 秒开始展示主动翼。两版环绕片均可静音循环。

打开 [实车对照](index.html) 查看 13 个发布机位和方向盘参考，或直接双击 [离线 3D 展厅](Showroom.html)。使用压缩包时请先解压。展厅是单个文件，可以单独移动，建议用支持 WebGL 2 的桌面浏览器打开。对照页请保留整个目录的相对位置。

| 交付物 | 用法 |
| --- | --- |
| [A526.blend](A526.blend) | Blender 5.3.1 工程，贴图内嵌。打开主场景编辑车身，右上角切换到 01 至 07 查看定妆照构图 |
| [A526.glb](A526.glb) | 以米为单位的完整中立姿态模型，保留轮组、方向盘、主动翼及作动机构的层级 |
| [A526-Studio.blend](media/source/A526-Studio.blend) | 主棚与 13 个发布机位。切换场景可调整灯管、门、墙、地面材质、光学滤片和曝光 |
| [A526-Photos.blend](media/source/A526-Photos.blend) | 45 个专题摄影场景。按图片文件名选场景，按 F12 重拍。相机、光源和输出尺寸可分别调整，车身与绑定共用 |
| [动画工程](media/source) · [分镜表](media/source/production) | 横版、竖版与单圈环绕各自有独立工程。请将动态仪表所需的 telemetry 目录保留在相邻位置 |
| [实车对照](index.html) | 拖动分界线或切换并排模式，滚轮同步放大两边，拖动画面平移。Z 放大主体，R 复位，C 切换并排，F 全屏 |
| [驾驶位](Showroom.html?shot=Pilot) · [方向盘](Showroom.html?shot=Panel) · [盘后](Showroom.html?shot=Paddles) | 也可在展厅按 2 切换眼点，按 3 查看方向盘，G 选择更多机位，T 打开机械控制 |
| [游戏脚本](game/A526.js) · [接入文档](game/README.md) · [坐标与参数](game/model.json) | Three.js r180 适配器及内嵌资产。仅在 A526 下交付，未修改主游戏或注册车队 |
| [来源](CREDITS.md) · [制作期记录](verification.md) | 底模授权、图源、已知近似与本地检查的适用版本 |

## 首批七个主机位

左栏为本次制作的 Cycles PNG，分辨率 3072 × 2048。对照文件直接嵌入对应原片和 PNG，左侧实拍，右侧三维重制。比较时保留原图的留白、低机位和近景裁切。使用浏览器打开 SVG 即可并排放大。机位焦距来自 36 mm 横向画幅拟合。

| Cycles 成片 | 发布原片 | 并排图 | 焦距 | 观察部位 |
| --- | --- | --- | ---: | --- |
| [01　左前方](previews/Studio.png) | [F1 图集](reference/F1-4.jpg) | [Studio](comparisons/Studio.svg) | 37.6 mm | 前翼端板、侧箱、底板外缘 |
| [02　正面](previews/HeadOn.png) | [F1 图集](reference/F1-1.jpg) | [HeadOn](comparisons/HeadOn.svg) | 34.5 mm | 前翼凹口、正面进气口、轮胎肩部 |
| [03　粉雾](previews/Pink.png) | [Alpine 原图](reference/Alpine.jpg) | [Pink](comparisons/Pink.svg) | 35.7 mm | 同一车漆在粉色光源下的反射 |
| [04　鼻锥](previews/Nose.png) | [F1 图集](reference/F1-3.jpg) | [Nose](comparisons/Nose.svg) | 33.8 mm | 双侧 BWT、鼻尖图形、天线与翼面 |
| [05　尾翼](previews/Wake.png) | [F1 图集](reference/F1-5.jpg) | [Wake](comparisons/Wake.svg) | 41.4 mm | 内侧端板、作动机构、尾管 |
| [06　座舱肩部](previews/Crown.png) | [F1 图集](reference/F1-2.jpg) | [Crown](comparisons/Crown.svg) | 46.8 mm | 标志与饰条、接缝、进气口 |
| [07　Halo](previews/Halo.png) | [F1 封面](reference/F1-6.jpg) | [Halo](comparisons/Halo.svg) | 37.6 mm | Halo 弧度、粉黑交界与支柱 |

## 同日补充机位

[正侧](index.html#Profile)、[左后 10 号](index.html#Ten)、[高位前翼](index.html#Bow)、[尾翼上面](index.html#Airfoil)、[斜前](index.html#Gantry) 和 [合影](index.html#Collection) 对应同日另一组官方照片。追加的摄影棚使用拟合机位重建了厂房、灯架和两种门。实拍中的其他车型不在本工程中。整车双侧统一为加斯利的 10 号。

新一轮棚拍的 PNG 和 SVG 放在 [高清图片](media/photos) 和 [实拍对照](media/comparisons)。对照页优先选择影集内同名成片，仍可切换实时模型。上面的首批图像保留原先灯光，供比较两个版本。

[方向盘斜拍](index.html#OnboardDetail) 使用已有的 1600 × 900 制作期盘体画面及赛季初照片。可切换到实时版本，拖拽模型后双击回到拟合视角。

## 编辑与操纵

工程的主场景名为 **Alpine A526 • Pierre Gasly / 10**。默认选中根对象 `A526`。在物体属性底部展开自定义属性。主场景为中性摄影棚，01 至 07 场景共享车体网格、材质与机构，自有布景、相机和灯光。各张定妆照在三维场景内搭建灯管、墙面、地坪和镜头滤光片，没有将实拍赛车叠加到 Cycles 输出。F12 使用当前场景的摄影设置。对照页展示的是随附的静态文件和实时模型。

| A526 属性 | 范围 | 作用 |
| --- | ---: | --- |
| Steer | −18 至 18° | 车轮按内外轮差转向，带动拉杆、驾驶舱方向盘及转向柱。正值右转 |
| Roll | ±36000° | 四轮滚动角，正值向前 |
| Aero | 0 至 1 | 两侧前翼绕各自斜轴展开，尾翼绕横轴转动，液压杆跟随销轴，方向盘实体按键联动 |
| Brake | 0 至 1 | 改变后部警示灯发光强度 |
| Upshift / Downshift | 0 至 1 | 右 / 左换挡拨片 |
| Clutch | 0 至 1 | 双离合拨片 |
| Service | 0 至 1 | 四轮分别沿轮轴拉出至 0.69 m，保留制动与固定风道 |
| Display | 0 至 2 | 仪表背光。实时仪表、灯珠和旋钮交互见展厅 |

**坐标和比例**　Blender 使用 Z 向上、+Y 向前。GLB 和游戏使用 Y 向上、−Z 向前，+X 为车手右侧。前、后轮心纵坐标分别为 −1.70 m、+1.70 m，轴距 3.40 m。模型外包尺寸约为长 5.402 m、宽 1.900 m、高 1.219 m，用于游戏配准。公开照片无法确认完整实车尺寸。

**材质和涂装**　蓝漆与粉漆的金属度、清漆粗糙度和微表面分别设置。碳纤维、胎面、侧壁、制动磨痕和握把有各自的纹理。转印位于独立曲面上，可在大纲中搜索 `Ink  /`。色块、数字与字标在 [4096 图集](textures/Transfers.png)，[区域表](textures/layout.json) 给出 70 个矩形。更换外部 PNG 后须在 Blender 中重新载入或重新构建。GLB 保留可移植的 PBR 部分，程序微表面和镜头灯光保留在 Blender。

**座舱**　`Chassis → WheelIncline → Rack` 为方向盘层级。手握区倾角 16°。正面有 12 个按键、4 个指轮、5 个选择器、15 颗换挡灯、左右状态灯及独立 1280 × 704 LCD。背面有双换挡与双离合拨片、快拆接头和转向轴。空座使用六点式安全带。按 V 演示模拟遥测，Q、E 换挡，按住 Shift 开翼，A、D 临时转向。按 1 返回整车。

**实时资产**　完整模型为 2,298,922 个三角面、1,452,991 个导出顶点，21 张内嵌贴图。展厅按材料和动作分为 385 批，提供 487,326、1,202,595、2,298,922 三档三角面数和 38 个机位。GLB 采用中立姿态，运动描述见节点 extras 和 `game/model.json`。Blender 驱动表达式不会通过 GLB 自动变成游戏逻辑。

## 版本范围

- 车身造型依据 1 月 23 日定妆照。同日左后片为 10 号，右后片带 43 号。右侧只沿用可见结构和色块，车身两侧均用正读的 10 号。鼻锥保留发布图中的 Alpine 图形。
- 车库、烟雾、金属反射、极小图形及部分曲率只能近似。车体几何、不可见的翼片行程和制动风道为摄影重建。没有使用车队 CAD、工厂色值、私有遥测或车手控制软件。
- 驾驶舱保留空座，不含车手或独立脚踏板。看不见的旋钮档位、背面机构、座椅内部和屏幕内容按可见证据补全。赛季初照片只补座舱和隐藏机械区域。
- 原车模型、GLB 和浏览器回归测试仍按要求暂停。新增照片与影片做了拍摄检查和成片审看，适用范围见 [制作期记录](verification.md)。

## 重建流程

日常编辑只需打开 `A526.blend`。重建使用 [source](source) 内的项目式脚本，图像和底模都在本目录。Windows 环境用 Python 3.12、NumPy、SciPy、Pillow、OpenCV 和 Blender 5.3.1。以下命令将模型写到 `work/rebuild`，不会覆盖交付文件。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
python source/survey.py
$env:DEST = 'work/rebuild'
$env:A526_LOD = '2'
& $blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P source/build.py
python source/glb_finish.py work/rebuild/A526.glb
```

[source/assets/FW48.glb](source/assets/FW48.glb) 是测绘输入。[source/survey.py](source/survey.py) 生成连通区数据。修改图案才需要运行 `python source/artwork.py` 和 `python source/wheel_art.py`，前者需要 Windows 字体。相机参数已经写入 [source/cameras.json](source/cameras.json)，调整地标后由 `python source/calibrate.py` 更新。更换实时模型时同时更新 GLB 和对应的 `game/model.json`，按 [游戏资料](game/README.md) 重新打包。

制作期缓存、旧试片及本机依赖都在 `work`，对成品运行没有依赖。详细分工和版本记录见 [verification.md](verification.md)。
