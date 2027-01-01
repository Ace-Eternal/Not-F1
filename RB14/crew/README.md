# RB14 驾驶舱与车手装备

[驾驶舱图集](index.html)　[3 号驾驶舱](../../index.html#rb14d-cockpit)　[33 号驾驶舱](../../index.html#rb14-cockpit)　[整车图集](../index.html)　[来源与许可](../CREDITS.md)

## 方向盘

[正面](checks/RB14D-Wheel.png)　[旋钮](checks/RB14D-Macro.png)　[背面](checks/RB14D-Reverse.png)　[升挡](checks/RB14D-Pull.png)　[DRS](checks/RB14D-Reach.png)　[离合](checks/RB14D-Clutch.png)

在图集中切换到升挡、DRS 或离合视图，拖动滑块，便可将相同机位下的自然握持姿态和拨片动作叠放比较。

[作者模型](https://sketchfab.com/3d-models/2018-redbull-rb14-65e1f548c47247cd932d2c751c413601)里的方向盘握把总宽约 281 毫米，装配总高约 205 毫米。建模保留握把、复合材料外壳、前面板和顶部铭牌的几何轮廓及分离法线。对应几何分组编号为 678、679、680、753 和 808，编号由 [extract.py](../source/extract.py) 按作者原始 GLB 生成。其余控制部件依据下列参考重新制作。

| 部位 | 实车依据 | 模型细节 |
|---|---|---|
| 正面 | Nicolas Carpentiers 在 2018 年 10 月发布的 [F1i 方向盘特写](https://f1i.com/magazine/magazine-technical/322525-tech-f1i-mexico-a-look-at-the-work-place-of-max-verstappen.html) | 五组旋钮、四只带数字刻度的滚轮、十二枚按键、侧灯与换挡灯。图集可以逐个定位报道中标注的 18 组控制器。 |
| 背面 | [F1i 三对拨片图解](https://f1i.com/magazine/magazine-technical/322525-tech-f1i-mexico-a-look-at-the-work-place-of-max-verstappen.html/2) | 上方的薄拨片负责 DRS，中间的拨片负责换挡，下方的拨片控制离合。快拆接头带有花键、固定环和定位螺栓。背面铭牌采用参考照片中可见的 RB14-CN-00005 与 #102。 |
| 仪表 | [McLaren Applied 的 PCU-8D 技术资料](https://cdn.mclarenapplied.com/media/Catalogue/PCU-8D.pdf#page=2) | 可视区域宽 95 毫米、高 54 毫米，采用实体边框与独立 LCD。屏幕和贴图按原始 480 × 272 的纵横比例绘制。游戏的 [显示代码](../game/display.js) 提供实时数据，Blender 和 GLB 使用同一段代码生成的 1024 × 580 静态图。 |
| 驾驶舱 | [F1i 座椅和内壁特写](https://f1i.com/magazine/magazine-technical/322525-tech-f1i-mexico-a-look-at-the-work-place-of-max-verstappen.html/3) | 保留原车座椅与内壁，增加编织内衬、左侧电源开关和灭火按钮、右侧饮水管、头部衬垫、肩带、腰带、HANS 颈托和快拆扣。线路图取自 Vale Dourado 的三维中心线，图中数字为沿途选取的 12 个位置标记。 |

车队没有公开仪表配置文件。数字页面采用游戏实际提供的车速、挡位、转速、圈速、能量、制动分配和 DRS 数据。图集中的控制器用途来自实车资料，游戏保留 Vale Dourado 的操作方式。燃油、差速器、无线电及饮水开关用于展示。背面序列号、刻度位置和拨片行程参照单件实物和车内间隙估算，无法证明两辆赛车在每一站都使用同一组件。

### 方向盘位置复核

[测点对照图](checks/wheel-survey.svg)　[数据与标注](checks/wheel-survey.json)　[比较脚本](../source/crew/wheel_survey.py)

在 [F1i 的 710 × 534 像素方向盘照片](https://f1i.com/wp-content/uploads/2018/10/F1-technique-cockpit-red-bull.jpg)上标记屏幕四角，用平面透视变换将两份导出 GLB 中的控制器中心投影到照片坐标。18 组控制器中有两组左右成对，共计 20 个测点，两车对应位置相同。测点偏差中位数约 4.4 像素，最大值约 15.8 像素，出现在左上方 DIFF 滚轮。

比较采用手工标记的屏幕边界，忽略了按键与屏幕间的高度差及镜头畸变。当四个角点沿横纵坐标分别偏移 ±2 像素时，256 种组合下的偏差中位数约为 3.9 至 14.2 像素。请结合图片查看相对布局，不宜将这个结果直接换算成实车毫米精度。

## 车手装备

### 3 号 · Daniel Ricciardo

[护目镜](checks/RB14D-Helmet.png)　[左侧](checks/RB14D-HelmetL.png)　[右侧](checks/RB14D-HelmetR.png)　[顶部](checks/RB14D-Crown.png)　[背面](checks/RB14D-HelmetRear.png)　[迷彩赛车服](checks/RB14D-Harness.png)

[2018 年 2 月 19 日银石图库](https://www.formula1.com/en/latest/article/ricciardo-shakes-down-rb14-at-silverstone.3HUKBuDNxYk8kS46AU0KSC)、[车手正面特写](https://www.f1mania.net/wp-content/uploads/2018/02/AP-1UTMZ46FH1W11_news.jpg)、[车队的首跑记录](https://www.youtube.com/watch?v=19fHze4G0fM)和[赛服照片](https://storage.googleapis.com/fp-media/1/2018/02/AP-1UTMZK62N2111_hires_jpeg_24bit_rgb.jpg)用于确定护目镜标志、白蓝冠部、下颌进气口、深色手套和迷彩赛服。头盔外表保留黄色圆形图案、红色公牛与 Red Bull 文字，和特别版车身使用的白色公牛有区别。

其他角度参考 2018 年 3 月 22 日澳大利亚站的 [左侧照片](https://www.gettyimages.dk/detail/news-photo/the-helmet-of-daniel-ricciardo-of-australia-and-red-bull-news-photo/937555204)、[右侧照片](https://www.gettyimages.dk/detail/news-photo/the-helmet-of-daniel-ricciardo-of-australia-and-red-bull-news-photo/937555206)和[背面照片](https://www.gettyimages.dk/detail/news-photo/the-helmet-of-daniel-ricciardo-of-australia-and-red-bull-news-photo/937555184)。头盔顶部文字参考[车队的头盔介绍](https://www.youtube.com/watch?v=iZ51-aq5pno)。银石照片未完整展示背面，白色数字、蜜獾徽记及小字采用同年澳大利亚站的设计推断。顶部俚语按可见图形和文字密度重新编排，无法逐字确认。迷彩赛服以胸前照片中的色块为依据，遮挡处、背面和袖口图案作了补绘。

### 33 号 · Max Verstappen

[护目镜](checks/RB14-Helmet.png)　[左侧](checks/RB14-HelmetL.png)　[右侧](checks/RB14-HelmetR.png)　[顶部](checks/RB14-Crown.png)　[背面](checks/RB14-HelmetRear.png)　[赛季赛车服](checks/RB14-Harness.png)

[车手官网的 2018 头盔图集](https://news.verstappen.com/en/gallerydetail/328)提供正面、左右侧面、顶部和背面五个角度。赛季版使用深蓝底、红色狮子和白色个人标记、两侧公牛、红色下颌装饰及背面 33 号。奥地利站的[黄色特别头盔](https://racingnews365.nl/max-verstappen-met-speciale-gele-helm-in-actie-tijdens-gp-oostenrijk)属于单站设计，整车照片对照中会看到配色差异。

[2018 年比赛手套正反面](https://hofcollection.com/products/2018-max-verstappen-race-worn-red-bull-f1-gloves)和银石特写共同支持深蓝底、橙红滚边、TAG Heuer、Puma、Esso 和 Red Bull 印花。两套装备共用手套裁片和随指节弯曲的几何结构。手指背面的微型标识在共享的指片纹理上重复。护目镜采用深色反射材质，内部省略面部细节。

## 操作与视野

[换挡手势](checks/RB14D-Pull.png)　[DRS 手势](checks/RB14D-Reach.png)　[左转极限](checks/RB14-LeftLock.png)　[右转极限](checks/RB14-RightLock.png)

[F1 官方的 2018 年摩纳哥车载画面](https://www.formula1.com/en/video/onboard-daniel-ricciardos-monaco-pole-lap.6060941583001)可观察 Halo 横梁、中央立柱、后视镜和轮胎位置。电视摄像机位于车手头顶附近，无法由该机位直接测出双眼坐标。模型根据头盔、护目镜、方向盘和座舱开口确定视野。图集的仪表相机位于模型坐标 `(0, 0.779, -0.286)` 米，方向盘中心在 `(0, 0.590, -0.634)` 米。游戏为了同时看见两个后视镜，将相机微调到 `(0, 0.790, -0.238)` 米，具体比赛和画幅调整见 [camera.js](../../Circuit/source/camera.js)。

打开 [RB14.blend](../RB14.blend) 或 [RB14D.blend](../RB14D.blend)，选择根对象 `RB14`，在自定义属性中调整下表参数。导出的 GLB 保留中性姿态与运动轴心，游戏由 [vehicle.js](../game/vehicle.js) 和 [flex.js](../game/flex.js) 控制。

| 属性 | 范围 | 模型动作 |
|---|---|---|
| `Steer` | −18 至 18 度 | 方向盘最大约 89.81°，双手跟随握把转动。两侧袖口通过固定转向柱的手臂姿态表变形。 |
| `Upshift`、`Downshift` | 0 至 1 | 对应手部食指带动背面中间拨片。 |
| `Aero` | 0 至 1 | 右侧上拨片动作，右手食指抬高约 30 毫米。过渡中沿拨片外缘横移，避开换挡拨片。 |
| `Clutch` | 0 至 1 | 离合拨片转动并靠近小指。 |
| `Throttle`、`Brake` | 0 至 1 | 踏板和脚踝分别转动。 |
| `RPM` | 0 至 15,000 | 检查 15 盏换挡灯的点亮顺序。游戏按动力系统实时转速驱动。 |

## 工程复核

[33 号贴图与分组](checks/RB14-packed.json)　[3 号贴图与分组](checks/RB14D-packed.json)　[33 号动作检查](checks/RB14-clearance.json)　[3 号动作检查](checks/RB14D-clearance.json)　[离线图集验收](checks/gallery.json)

- 在独立的 Blender 5.2.3 后台进程中重新打开两份工程，禁用自动执行脚本。逐一比较专用贴图的 SHA-256，确认头盔、赛服、手套、控制器和仪表随工程打包。单份工程的 `SeatFrame` 组下含 605 个网格和 486 个变形目标，车身内衬与头枕单独归入 `Chassis`。
- 每隔 1° 检查一次 `Steer`，覆盖 37 个指令角。使用形态键和驱动器求值后的实际网格，检测双臂、双手、头盔、方向盘及选定外壳和内衬的相交情况，并检查袖口始终连接手套。
- 对拨片采样 41 组工况，包括单独换挡、DRS、离合以及保持 DRS 时换挡。抽样中没有发现所检查部件之间的穿透或失效驱动器。完全拉动时，指尖顶点到换挡拨片、DRS 拨片和离合拨片表面的最小采样距离分别约为 0.21、0.07、0.54 毫米。这些数字反映模型配合，不能视为实车工程公差。
- 离线 Chromium 逐一打开了两辆车的 58 张 1920 像素宽渲染图，复核 6 种视口宽度、18 组控制器说明和 6 组动作对比。可查看[桌面头盔页](checks/helmets-1512.jpg)、[手机控制器图解](checks/panel-393.jpg)及[拨片对比](checks/paddle-compare.jpg)。
- 图集为独立 Cycles 摄影棚机位。拍摄零件特写时隐藏部分车身、头盔或手套。近景材质、光照、曝光和浏览器中的实时渲染会有区别。

## 重新生成

在 1996uno 根目录执行。常规整车重建直接读取 `crew/maps/`。只有需要修改图案时才需要运行贴图脚本。使用整车说明中的 Python 环境、Pillow、NumPy 和 macOS 系统字体。游戏仪表静态图依赖项目的 Playwright 与 Chromium。若 Chromium 位于自定义路径，可通过 `VD_CHROMIUM` 指定其可执行文件。

```sh
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
export NODE_PATH="$PWD/RB14/game/node_modules"
RB14/.venv/bin/python RB14/source/crew/controls_art.py
RB14/.venv/bin/python RB14/source/crew/lid_art.py
RB14/.venv/bin/python RB14/source/crew/wear_art.py
node RB14/game/lcd.cjs
cp RB14/work/game/lcd-03.png RB14/work/game/lcd-33.png RB14/crew/maps/
```

`source/crew/guide.json` 保存赛道标注的中心线抽样。如赛道发生更改，运行 `"$BLENDER" -b Circuit/ValeDourado.blend -P RB14/source/crew/circuit_guide.py`，再重建控制器贴图。两套高分辨率头盔贴图为 [3 号](maps/Arai-03.png) 和 [33 号](maps/Arai-33.png)，方向盘共用[印花图集](maps/RB14-controls.png)和[区域坐标](maps/panels.json)。

按照整车说明重建并保存两份带驱动器的 Blender 工程后，可以重新拍摄图集和运行验收。

```sh
GPU=1 WIDTH=1920 SAMPLES=28 sh RB14/source/crew/plates.sh
for car in RB14 RB14D
do
  STRICT=1 CHECK=full "$BLENDER" --disable-autoexec -b "RB14/$car.blend" \
    --python-exit-code 1 -P RB14/source/crew/reopen.py
done
RB14/.venv/bin/python RB14/source/crew/wheel_survey.py
node RB14/source/crew/check_gallery.cjs
```

[控制器测点脚本](../source/crew/wheel_survey.py)直接读取两份 GLB 的实体控制器位置。浏览器验收脚本使用本地文件地址和离线模式，验证图集、部件标注、动作比较与导航。

[几何辅助函数](../source/base.py)及[手臂](../../RB22/source/arms.py)、[手指](../../RB22/source/glove.py)的运动基础来自本项目。手部装配点各向内移动 24 毫米，并根据 2018 方向盘的实际几何表面调整手套内侧。车身贴花来自作者源文件。手套和头盔中使用的公牛及字样轮廓沿用 [RB20 项目的工作图形](../../RB20/README.md)。图案和文字通过本地脚本重新绘制。商标、车队标志及参考照片的权利归各自权利人。
