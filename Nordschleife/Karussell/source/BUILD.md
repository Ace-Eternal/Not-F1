# Karussell 制作与复核

现成的 [Blender 场景](../Karussell.blend) 和 [浏览器预览](../index.html) 各自可以独立使用。原始测绘文件和 Python 环境只用于重新建模。预览页在支持 WebGL 2 的浏览器中可以拖动环视，数字键 1 至 8 选择机位，左右方向键切换视图。点开“航片对比”后可拖动分隔线。PNG 渲染图保存在 [previews](../previews) 中。

## 环境

使用 macOS、Blender 5.2.3、Cycles Metal 和 Python 3.12。Blender 的 Python 直接使用随应用提供的 NumPy。外部环境依赖见 [requirements.txt](requirements.txt)。另需 curl、项目中的 Circuit/ValeDourado.blend、Circuit/textures 和 Nordschleife/research/line.geojson。下载脚本会核验测绘数据以及 Poly Haven 文件。地理数据目录为 current，若测绘部门更换版本，需检查图幅名称及校验值。

以下命令从 Nordschleife/Karussell 运行。重新生成会覆盖同名场景和图片，请将自行编辑过的文件另存。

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
bash source/finalrender.sh
PANO_WIDTH=5120 PANO_SAMPLES=48 "$B" -b Karussell.blend -t 6 --python-exit-code 1 -P source/panorama.py
"$P" source/gallery.py
```

浏览器复核使用 Playwright。可以通过环境变量 CHROMIUM 指定 Chromium 可执行文件，或使用随 Playwright 安装的浏览器。运行 `"$P" source/browser_check.py`。将场景另存到独立目录，以 `"$B" -b /path/to/copy.blend --disable-autoexec --python-exit-code 1 -P source/portable.py` 检查材质图像、库依赖与相机。以上检查的输出保存在 checks 目录。

## 坐标和网格

1. tiles.py 以 356783.2、5581925.4、555 为局部原点，将南北两张 LAZ 图幅的点裁剪至局部坐标 [−140, 180) 米的正方形。点云中地面分类为 2，物体分类为 20。ground.py 由地面点生成 25 cm 间距的地形参考面，由 50 cm 单元格最高回波和地面高度之差估计树冠高度。
2. alignment.py 将航片控制点拟合成参数曲线，建立沿路线里程 s、向驾驶员右侧为正的横向坐标 d。barriers.py 在初始走廊中迭代拟合护栏线，内侧两段单独处理，保持开口。防护网与护栏使用不同高度区间的回波。检查图中的紫线表示防护网估计位置。
3. section.py 留出邻近道路的约 12% 地面点，利用其余点的反射强度追踪路缘和混凝土边界。高度拟合采用 112 个近邻点的局部加权回归，纵向尺度 0.60 m，横向尺度 0.212 m。基函数为 1、u、v、v²，第二次求解依照残差降低离群点权重。每个截面 123 个节点，共 2686 个截面，接缝附近增加截面密度。沿线坐标按局部参考线计算，测量槽长时沿实际三维槽内中线积分。
4. terrain.py 把道路最外圈坐标插入地形三角网，删除道路下的三角形并核验边界段。verge_data.py 从三角面重心插值计算根部位置，检查靠近护栏的灌木。植被种类、外形、材质和光照为视觉估计。
5. make.py 在全新后台场景中组装几何、集合、植物实例、材质、相机和照明。时间线标记将每个帧号绑定到相机。渲染预览时采用 80 次最高采样与自适应采样，独立全景使用等距柱状投影。两类渲染直接来自同一 Blender 场景。
6. verify.py 从重新打开的场景中取得真实网格。在最初研究的 19 个固定方位上，用相同 XY 位置对比点云与网格横向斜率，并对预留点作垂直投射。最终有 13,779 个预留点命中沥青或混凝土板，垂直偏差中位数 17.6 mm，第 95 百分位 39.1 mm。未独立测量现场控制点。clearance.py 使用实际保存的几何节点分布数据检查道路内部的植被顶点。在 175,131 个实例中，46 个包围范围接近行驶面，路面上方 0–4 m 内未发现进入车道的植被顶点。此项检查不覆盖点与点间的三角形穿插。
7. reference.py 用 DOP20 源数据的像素窗口生成正射参考。相机 6 的投影范围为东坐标 356687.2–356892.0，北坐标 5581870.8–5581986.0。gallery.py 将浏览器需要的图像、着色器和脚本全部内嵌，打开时无网络请求。

## 资源

[资料与署名](../README.md) 及 [测绘调查](../../research/README.md)。植物近景使用 Poly Haven 的 Fir Tree 01、Island Tree 02、Tree Small 02、Shrub 03、Grass Medium 01、Grass Bermuda 01。树种只表达针叶与阔叶类型。林缘与下层植物另用 Vale Dourado 的林地资源。局部地表与混凝土使用 Poly Haven 的 Concrete Floor 02、Grass Path 2、Gravelly Sand、Aerial Grass Rock。光照使用 Kloppenheim 03 环境贴图。资源元数据见本目录 JSON 文件。航片与 LAS 点云使用德国州测绘部门的开放数据许可，署名依据 [州测绘局说明](https://lvermgeo.rlp.de/geodaten-geoshop/open-data)。

© GeoBasis-DE / LVermGeoRP 2026, [dl-de/by-2-0](https://geoshop.rlp.de/dl-de_by-2-0.html), [www.lvermgeo.rlp.de](https://www.lvermgeo.rlp.de/) [Daten bearbeitet]
