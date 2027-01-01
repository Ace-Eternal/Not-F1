# RB14 Disruptobull · 3 号车涂装

[逐区校对](index.html) · [实车与成车同角度对照](../compare.html) · [车身矢量源稿](artwork/Disruptobull.svg) · [前翼印字源稿](artwork/Wing_Print.svg) · [车身贴图](Disruptobull.png) · [透明贴花](Disruptobull_Film.png)

## 实车位置与照片

2018 年 2 月 19 日，Daniel Ricciardo 在银石驾驶蓝黑色 RB14。交付车辆的白标光头胎参照当日棚拍，赛道照片中的蓝标雨胎用于核查首跑当天的实车状态。车身取自 [Dave Love 的原始 RB14](https://sketchfab.com/3d-models/2018-redbull-rb14-65e1f548c47247cd932d2c751c413601)，授权及改编内容见 [CREDITS.md](../CREDITS.md)。摄影作品权利归原权利人，照片保存在本机研究目录，游戏贴图不包含照片中的照明、地面和环境画面。

| 机位 | 主要证据 | 使用区域 |
| --- | --- | --- |
| L | [银石左侧](https://www.f1mania.net/wp-content/uploads/2018/02/AP-1UTN4924H2111_news.jpg) · [左侧近景](https://www.f1mania.net/wp-content/uploads/2018/02/AP-1UTN48H8N2111_news.jpg) | 公牛、侧箱碎边、进气口、阶梯状蓝色色块、导流板 |
| R | [银石右侧](https://media.formula1.com/image/upload/content/dam/fom-website/manual/Misc/2018_cars/AP-1UTKZFZP12111_hires_jpeg_24bit_rgb_news.jpg) | 右侧白色图形、3 号、后翼端板、赞助商排列 |
| F | [棚拍正面](https://media.formula1.com/image/upload/content/dam/fom-website/manual/Misc/2018_cars/AP-1UTJ7T1VD1W11_hires_jpeg_24bit_rgb%20(1).jpg) | 车鼻 3 号字形、前翼分层、中心线两侧异形色块 |
| A | [棚拍左上](https://media.formula1.com/image/upload/content/dam/fom-website/manual/Misc/2018_cars/RB14%20B.jpg) | 进气口上翼、镜座、驾驶舱边缘、头枕、气箱、尾翼 |
| Q | [棚拍左前](https://media.formula1.com/image/upload/content/dam/fom-website/manual/Misc/2018_cars/AP-1UTJ7SW1H1W11_hires_jpeg_24bit_rgb.jpg) · [银石左前](https://media.formula1.com/image/upload/content/dam/fom-website/manual/Misc/2018_cars/AP-1UTM89KT91W11_hires_jpeg_24bit_rgb.jpg) | 鼻锥侧面图案、白牛破边、翼端板、Halo、镜壳 |
| B | [银石后方](https://media.formula1.com/image/upload/content/dam/fom-website/manual/Misc/2018_cars/AP-1UTKZGHM12111_hires_jpeg_24bit_rgb.jpg) | 机盖向排气口收窄的位置、TAG Heuer、Aston Martin、后翼开启面 |

[车队介绍](https://www.redbull.com/gb-en/red-bull-racing-rb14-reveal) · [F1 发布报道](https://www.formula1.com/en/latest/article/red-bull-2018-car-livery-rb14-special.61Kf4qlxQWksmoS4wsYgkQ) · [F1 银石图库](https://www.formula1.com/en/latest/article/ricciardo-shakes-down-rb14-at-silverstone.3HUKBuDNxYk8kS46AU0KSC) · [FormulaPassion 局部图集](https://www.formulapassion.it/motorsport/formula-1/tutte-le-foto-della-nuova-red-bull-rb14) · [F1Mania 图集](https://www.f1mania.net/f1/galeria-confira-as-primeiras-imagens-do-red-bull-rb14/)。[照片地址](photos.json) 和 [尺寸与校验值](references.json) 共记录 45 份图像，包括同一机位的不同裁切与分辨率。

## 绘制与表面

- [flanks.py](../source/paint/flanks.py) 按左右两张银石照片分别描绘大色块。两侧主图案相互呼应，文字阅读方向、局部破边、号码和技术赞助商位置分别处理。左右具有独立的 UV 区域。
- [trace_marks.py](../source/paint/trace_marks.py) 在实车轮廓内提取白色印刷区域，补偿弯曲侧箱的阴影，再拟合贝塞尔曲线。[stencils.json](artwork/stencils.json) 保存可复用的白牛、侧箱字、号码和赞助商轮廓。前翼按七个字母分别校正方向和高度，跨越主翼与多层襟翼。
- [project.py](../source/paint/project.py) 沿鼻锥中心线展开两侧。[nose.py](../source/paint/nose.py) 将原车贴图中的公牛外形映射到鼻锥，按左前与右侧实车照片重绘白色碎边。进气口上翼、头部保护区域和小翼采用独立投影。[cameras.json](artwork/cameras.json) 保存三个棚拍机位的拟合结果。
- [panels.py](../source/paint/panels.py) 分别绘制前翼、左右端板、侧箱导流板与肩部小翼。[transfer.py](../source/paint/transfer.py) 重新安排透明印字，保留可确认的安全标记。车手装备和轮胎由整车工程独立管理。
- 主贴图尺寸为 8192 × 4096，透明贴花为 4096 × 4096。[charts.json](artwork/charts.json) 记录各区域的坐标、范围和处理时的三角面数。头枕与驾驶舱内缘在主车身分配后单独覆盖，分区数字存在交集。
- 蓝黑底色使用 sRGB `#161925`，暗蓝为 `#152337`，钴蓝为 `#1B3E82`，白色印刷为 `#F4F6FB`。颜色依据棚拍和雨天照片的共同特征估计。车漆粗糙度 0.54，透明印刷粗糙度 0.49。实际材质参数与现场照明均无原厂测量数据。

## 校对结果与限制

[校对页](index.html) 可按方向键切换区域，点击图片同步放大。中央图由原始车身几何和交付 UV 直接投影，关闭灯光影响。完整游戏与 Blender 外观见[整车展厅](../index.html)。

| 检查区域 | 左侧 L | 右侧 R |
| --- | ---: | ---: |
| 机盖公牛 | 0.979 | 0.975 |
| 侧箱字样 | 0.952 | 0.946 |
| 车手号码 | 0.986 | 0.992 |
| 侧箱上部蓝色块 | 0.849 | 0.825 |

数字为局部二值轮廓的交并比。照片同时参与描图和校准，这些数据只能说明指定位置在该机位上的重合程度。棚拍正面车鼻 3 号重合度为 0.876，鼻锥钴蓝色块为 0.706。左上机位侧箱文字为 0.579，左前机位车鼻号码为 0.599，鼻锥公牛为 0.664。左前机位剔除了浅灰色地面，原矩形窗口分别为 0.490 和 0.441。逐项阈值、窗口、未去除地面的数值及像素偏移见[测量记录](registration.json)。

斜视时的误差来自镜头拟合、模型与首发车曲面差别、翼片遮挡和图案展开。公开图像未能确认完整垂直俯视图、右侧进气口上翼全部边界、气箱顶部转折、侧箱下切面、翼片相互覆盖处和驾驶舱内侧的全部细节。这些区域结合相邻图案、可见的对应侧和原车 UV 补全。前翼字母破边采用实车侧箱轮廓转移，个别破边和接缝仍有差别。姓名与网站字样使用近似字体。保留气箱高压三角、N 与 E 安全标志及澳大利亚国旗中的少量红黄颜色。

[独立重建验证](rebuild-all.json) 从现有 SVG、分区绘制脚本和照片轮廓分别重建，输出图像校验值和逐面 UV 全部相同。验证还检查了两个 GLB 的涂装图像隔离，以及特别版中两张 PNG 与交付源图的字节一致性。[离线页面测试](inspector-test.json) 覆盖四种屏幕宽度与全部 15 处区域。

## 本地重建

在 `RB14` 目录中使用项目的 Python 3.12 环境。编辑主车身时，在 [Disruptobull.svg](artwork/Disruptobull.svg) 中保留原画布和分区坐标。修改前翼文字时编辑 [Wing_Print.svg](artwork/Wing_Print.svg)。下面的命令会更新两张 PNG 和 `work/camo.npz`。

```sh
.venv/bin/python source/extract.py
.venv/bin/python source/paint/build.py --from-svg --film
```

去掉 `--from-svg` 会根据分区脚本重新生成主 SVG，覆盖手工编辑。透明贴花中的小字使用本机 macOS 字体 Arial Bold。只复用已经保存的透明贴花时可省略 `--film`。

```sh
.venv/bin/python source/paint/refs.py --all
.venv/bin/python source/paint/verify.py
.venv/bin/python source/paint/check_rebuild.py
node source/paint/check_inspector.cjs
```

照片脚本复用已验证的本地文件，仅在缺失时下载。校对图使用 C++17 编译器与项目中的 OpenCV。页面测试使用 Hall 的 Playwright 依赖，可以通过 `VD_CHROMIUM` 指定浏览器可执行文件。要复核照片描边，在包含项目依赖的 Python 环境中额外安装 `potracer==0.0.4`，运行 `source/paint/check_rebuild.py --retrace`。重建验证在独立临时目录中运行。
