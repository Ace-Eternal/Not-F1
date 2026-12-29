# Karussell 制作与复核

[精细化 Blender 场景](../Karussell-HD.blend)和[离线查看器](../index.html)可以各自打开。原始大文件 `Karussell.blend` 和 `previews/Karussell-*.png` 保留上一次测绘成果，用于同一机位对比。精细化输出写入 `Karussell-HD.blend` 和 `previews/HD`。运行重建前，请把自己编辑过的同名文件另存。

## 浏览

- [摄影版](../Karussell-Photo.blend)中有九个独立曝光机位，时间线间隔为 10 帧。默认显示第 10 帧原图，工作区「三维场景」打开可编辑视图。「路面细节」中保存了第 20 帧的无车成图。
- 查看页的「赛道摄影」包含 9 张 Cycles 静帧与 1 张游戏内拍摄的图片。「路面对比」展示同机位的材质变化，分隔线左右分别为旧版和新版。两组 WebGL 比较图的相机、车身位置和视场角相同，另有两组 Blender 空场镜头。

- 「模型机位」包含十二个视角，方向键和缩略图可以切换。第 9 张展示第 17 与 18 块板交界处，第 10 张展示护栏接头。
- 「游戏驾驶」使用同一辆 SF-26、同一套按键序列和相同的截图时刻。第 3 张位于混凝土槽内。
- 点击「精修前后」或按 B 可以拖动新旧画面间的分隔线。也可用 `#changes` 或 `#drive-compare` 直接进入对比。
- 「航片对比」为正北朝上的正射投影。分隔线只用于观察平面位置。「360° 环视」可以拖动、缩放和恢复方向。环视需要浏览器支持 WebGL 2。
- 游戏需要保持相对目录结构。[驾驶与游戏资源构建](../game/README.md)说明如何从已保存的 Blender 网格生成浏览器版本。

## 重新生成

在 macOS 上使用 Blender 5.2.3、Cycles Metal 和 Python 3.12。Blender 使用内置 NumPy。外部 Python 依赖见 [requirements.txt](requirements.txt)。还需 curl、Circuit/ValeDourado.blend、Circuit/textures、Nordschleife/research/line.geojson 与原版场景和预览。以下命令在 Nordschleife/Karussell 下执行。

```sh
uv venv --python 3.12
uv pip install -r source/requirements.txt
export P="$PWD/.venv/bin/python"
export B=/Applications/Blender.app/Contents/MacOS/Blender
mkdir -p work checks previews
"$P" source/fetch.py
"$P" source/trees_fetch.py
"$P" source/materials_fetch.py
"$P" source/sky_fetch.py
"$P" source/tiles.py
"$P" source/ground.py
"$P" source/barriers.py
bash source/data.sh
bash source/build.sh
bash source/check.sh
"$B" -b Karussell-HD.blend --disable-autoexec --python-exit-code 1 -P source/compare_mesh.py
"$B" -b Karussell-HD.blend --disable-autoexec --python-exit-code 1 -P source/portable.py
bash source/finalrender.sh
```

`source/finalrender.sh` 渲染 12 幅 2560 × 1440 图像、6144 × 3072 全景，另在原版场景中临时创建 4 个相同机位并渲染。不会保存对原版的修改。用 `FRAMES`、`WIDTH`、`SAMPLES`、`PANO_WIDTH`、`PANO_SAMPLES` 可以覆盖默认设置。浏览器检查使用 Playwright，环境变量 CHROMIUM 可指定 Chromium 可执行文件。

生成比较页时，`source/gallery.py` 优先读取 `game/checks/` 中的新截图和 `work/photographic/base/checks/` 中的旧截图。缺少原始游戏截图时，脚本会读取现有离线查看器中已保存的对应帧。修改车型或按键序列后，应重新采集两组截图并更新脚本中的时间标签。若要让浏览器的加载画面采用新俯瞰图，生成查看器后执行 `python3 game/source/build.py`。浏览器仅在进入驾驶页面时需要相邻的本地资源文件。

## 摄影工程与实时光照

在 Karussell 目录使用上述 P 和 B。原场景和 Karussell-HD.blend 会保持原样。摄影工程还需要当前项目的 SF26/SF26.blend，材质来源见上级目录的 README。关卡内的固有日照方向和天空变换由 daylight.py 指定，未用现场光照计校准。

```sh
mkdir -p work/photographic previews/Photo
"$P" source/road_scans.py
"$P" source/steel_scan.py
"$B" -b --factory-startup --python-exit-code 1 -P source/tyre_bake.py
RAYS=48 SIZE=4096 "$B" -b Karussell-HD.blend --disable-autoexec --python-exit-code 1 -P source/irradiance.py
RAYS=40 WIDTH=2048 "$B" -b Karussell-HD.blend --disable-autoexec --python-exit-code 1 -P source/probe.py
SAVE_SCENE=work/photographic/negatives.blend SKIP_RENDER=1 "$B" -b Karussell-HD.blend --disable-autoexec --python-exit-code 1 -P source/photography.py
"$B" -b work/photographic/negatives.blend --disable-autoexec --python-exit-code 1 -P source/photoprint.py
"$B" -b work/photographic/negatives.blend --disable-autoexec --python-exit-code 1 -P source/album_blend.py
"$B" -b Karussell-Photo.blend --disable-autoexec --python-exit-code 1 -P source/verify_photography.py
```

- road_scans.py 对 13 个来源文件逐个校验。已经有工作缓存时可以指定 `--offline`。steel_scan.py 仅从扫描钢板提取局部纹理和粗糙度变化，重建的锌层颜色和磨损由场景控制。tyre_bake.py 输出的轮胎数据与 Blender 材质使用的无损贴图一致。
- irradiance.py 在东西 −68 至 188 米、南北 −70 至 186 米范围内逐点追踪日照、天空遮蔽及近处遮蔽。日照数据的地面采样间距为 6.25 厘米。probe.py 在局部里程 268 米、距地面 1.1 米的位置计算浮点环境光。WebGL 将间接光与实时车身反射、车辆投影分开处理。
- Blender 使用 36 毫米传感器宽度，渲染 3840 × 2560 像素，16 位 RGB PNG。Cycles 启用自适应采样，单个像素上限为 192 次。曝光时间为 1/640 秒，快门期间的车速为 19.7 米每秒。渲染其中几张时给 photoprint.py 指定环境变量 `EXPOSURES=10,20,80`。指定 `RESUME=1` 可跳过已经生成的照片。
- 在 game 目录执行 [游戏资源构建与检查](../game/README.md#构建与复核)。树冠处理需要 C++17 编译器和上级目录的植物库。非默认 Blender 路径请设置 `BLENDER="$B"`。着色器与镜头的修改仅用于 Karussell。
- 返回此目录运行 `"$P" source/gallery.py` 与 `"$P" source/browser_check.py`。查看器会优先读取当前照片及工作目录中的成对截图。没有参考截图时会从现有 index.html 中保留比较样本。随后在 game 目录运行 `"$P" source/build.py` 和 `"$P" source/build.py --check`，使加载图与校验值同步。
- [接触与图像核查](../checks/photography.json) 来自禁用自动脚本后重新打开保存的工程。finish_check.py 根据 work/photographic/texture-check 中的相机矩阵投影网格，排除接缝、路缘和车身长度内的区域，在其余混凝土上计算像素与 1.45 像素标准差高斯均值的绝对差。记录中的 P75 反映局部亮度变化。road_pair.sh 从同目录的两张空场照片裁取相同区域并加上说明文字，使用 FFmpeg 与 STHeiti 或环境变量 KAR_FONT 指定的中文字体。

## 坐标与测量

1. `tiles.py` 以 ETRS89 / UTM 32N 东坐标 356783.2、北坐标 5581925.4 和高程 555 米为局部原点。南北两张 LAZ 在本地裁剪至 [−140,180) 米。地面分类为 2，物体分类为 20。`ground.py` 用 25 厘米间距的地形参考面和 50 厘米间距的最高回波估计冠层高度。
2. `alignment.py` 定义沿参考线的里程 s 和向驾驶员右侧为正的横向坐标 d。`barriers.py` 在初始走廊中拟合外侧与两段内侧护栏，保留内场开口。
3. `section.py` 留出约 12% 的候选地面点。其余样本按反射强度追踪路缘和板块边界。采用 112 个近邻点拟合局部加权曲面，纵向尺度 0.60 米、横向尺度 0.212 米，基函数为 1、u、v、v²。共 2,686 个截面，每个截面 123 个节点。槽长另沿槽体三维中线积分。
4. `terrain.py` 把道路外围坐标插入地形三角网，核对所有接缝。`verge_data.py` 用地形三角形的重心坐标计算根部位置。`understory.py` 增加林下草木并从八张 DGM1、DOM1 栅格推算远处山脊和林冠。原始文件与缓存保存在 `game/work/growth/relief`。该背景不参与轮胎或护栏碰撞。
5. `paving_data.py` 按板归一化扫描带间的相对反射偏差，生成路面、草地及树冠遮挡数据。测绘反射强度用于判断相对差异，未对可见光亮度作绝对标定。`paint.py` 仅用两条航带共同出现的反射特征约束部分磨耗。白漆、补丁、槽缝崩角与轮迹采用局部米制坐标绘制。两张 15,488 × 1,280 遮罩采用非颜色数据。
6. `edge_relief.py` 生成路缘排水石、橡胶颗粒和碎石，`edge.py` 在原有嵌缝中放置不规则封缝材料。`daylight.py` 为环境光、地面遮蔽和游戏动态阳光提供相同方向。`hardware.py` 负责镀锌钢板、紧固件和围网。
7. `verify.py` 将 13,779 个留出点投射到重新打开的 Blender 沥青和混凝土面，垂直差中位数为 17.6 毫米，第 95 百分位为 39.1 毫米。结果描述网格对同批测绘数据的拟合程度。没有独立现场控制点核验。
8. `clearance.py` 从文件中读取植物原型三角面及实例变换，按包含两侧白线的路面边缘筛选，再检查投影与保守高度范围的交叠。静态 Blender 场景共 186,561 个实例，48 个靠近边缘，未发现侵入路面上方 4 米范围的植物三角面。测试不覆盖游戏中的风动形变。
9. [对比记录](../checks/mesh-comparison.json)保存了原场景与精细化场景的道路、地形顶点和索引摘要。还核对了里程、横向偏移、板号和最初八个机位的位置与镜头。

## 资源

[资料与署名](../README.md)及[测绘调查](../../research/README.md)。近景植物使用 Poly Haven 的 Fir Tree 01、Island Tree 02、Tree Small 02、Shrub 03、Grass Medium 01、Grass Bermuda 01。林地和地表另沿用 Vale Dourado 的植物与地表资源。地面使用 Grass Path 2、Gravelly Sand、Aerial Grass Rock 和程序生成的骨料贴图。环境光使用 Kloppenheim 03。地理数据下载目录为 current，版本变化时应复核图幅和文件摘要。

© GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://geoshop.rlp.de/dl-de_by-2-0.html), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]
