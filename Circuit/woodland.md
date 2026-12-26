# Vale Dourado · 林地与车轮

[林地环视](../Play/Grove.html)　[林间驾驶](../Play/Forest.html)　[轮胎特写](../Play/Tyres.html)　[同机位对比](woodland.html)　[实机短片](previews/Forest-and-rubber.mp4)

## 观察林地

打开游戏后，在发车位按 `N` 进入林地。拖动鼠标或手指环视，使用滚轮、双指或者画面下方的加减按钮缩放。按 `C` 或左右方向键切换机位，按 `R` 复位。按 `H` 隐藏界面，再次按下或轻点画面可以恢复。按 `O` 观看赛车经过附近路段，按 `Esc` 退出环视。

| 机位 | 赛道里程 | 观察位置 |
| --- | ---: | --- |
| [林间左弯](../index.html#rb20-grove-1) | 694 米 | 弯道外侧的树形和护栏下的草丛 |
| [树冠下的光斑](../index.html#rb20-grove-2) | 1,230 米 | 逆光下的叶片、枝梢摆动和树影 |
| [树皮与侧枝](../index.html#rb20-grove-3) | 1,213 米 | 树皮纵纹、树结和分叉的侧枝 |
| [树根与地衣](../index.html#rb20-grove-4) | 1,222 米 | 主根的隆起与潮湿处的地衣 |
| [林下蕨丛](../index.html#rb20-grove-5) | 2,117 米 | 蕨叶、野花、弯曲的草叶和落叶 |
| [苔藓与枯木](../index.html#rb20-grove-6) | 1,070 米 | 树桩表面和灌木下的散射光 |
| [雨后的直道](../index.html#rb20-grove-7) | 1,226 米 | 林间开口在路面积水中的倒影 |
| [逆光上坡](../index.html#rb20-grove-8) | 189 米 | 树冠边缘的透光、林间空隙和远山 |

![林下蕨丛](previews/Fern-bank.png)

赛道沿线使用 16 种乔木和灌木原型。每棵树都有独立的位置、方向、尺度和色调。枝条沿弯曲中心线生长，沿途改变直径和分叉方向。近处的主根沿曲线延伸，树干基部在主根连接处向外隆起。叶簇具有弧度，枝梢另有带折痕的独立叶片。

场景中有 14,677 株乔木和灌木、4,231 株蕨类、91 个树桩、17,272 丛草叶和花草、627 组落叶与断枝。布置位置由固定种子生成。护栏附近按实际赛道路面高度和横坡检查枝干位置。林下土壤使用树冠覆盖范围控制腐殖层的分布。落叶的中央叶脉与几何折痕重合。

游戏会随观察距离切换细节。近景和中景共享枝条走向。远景取自各原型四个角度的正交投影，使用相邻朝向的颜色、透明度和法线进行过渡。后视镜使用同一组投影，路面积水的近景倒影保留立体枝条。Blender 使用可编辑的完整植物原型和实例。选中场景中 `Native vegetation` 集合内的分布对象可以修改植株位置，解除 `Materials & prototypes` 的视口隐藏后可以查看原型。

## 观察轮胎

在发车位按 `Y` 查看当前车辆的车轮。方程式赛车有三个专门的机位。按 `C` 在前轮、胎面和后轮之间顺序切换，按 `P` 返回驾驶。滚轮控制镜头视角，拖动鼠标环绕车辆。

| 车辆 | 细节 |
| --- | --- |
| [RB20](../index.html#rb20-tyre) | 18 英寸轮辋、低胎侧、空气动力学轮罩和中央锁紧件 |
| [W11](../index.html#w11-tyre) | 13 英寸轮辋、高胎侧、分叉轮辐、气门嘴和轮辋饰圈 |
| [Aurora F97](../index.html#f97-tyre) | 四道周向排水槽、52 组斜向排水槽和胎块割纹 |
| [MP4-21](../index.html#mp421-tyre) | 保留该车的四道纵向沟槽，行驶时与车轮同步转动 |

![W11 轮胎测深孔](../W11/previews/tyre-macro.png)

RB20 与 W11 的胎面以 4096 × 768 像素覆盖完整一圈，各个车轮的展开起点不同。颜色、切线空间法线和粗糙度分别记录磨痕、附着胶屑和反光变化。胎侧颜色与法线为 2048 × 2048，粗糙度为 1024 × 1024。胎冠、胎肩和胎侧沿相同的截面计算法线，接缝处保持连续。

每条光头胎沿圆周布置三组测深孔，每组六孔。高、中两档保留孔口倒角、内壁和底面。分组思路参考 [RaceTeq 对测量胎面磨损的介绍](https://www.raceteq.com/en/articles/2025/09/how-tread-wear-is-measured-f1-pirelli) 和 [F1Technical 的轮胎技术说明](https://www.f1technical.net/news/27409)。孔径、深度、橡胶配方标记和胎面形态为美术估算。

驾驶时在随转向机构运动的坐标系内计算接地形变。四个车轮按车速、俯仰和侧倾调整轮心高度及接地形状。旋转曝光只沿轮胎滚动方向积分，胎面横向的磨亮区和纵沟得以保留。路面积水会改变胎面反光。拆装时，旋转的制动盘和轴端留在车轴，备用轮不受行驶车轮的接地形变和转速影响。这些视觉变化不调整抓地力、圈速规则或换胎计时。游戏没有按里程累计轮胎磨损。

对比页使用同机位、同镜头的游戏截图。RB20 对比图与短片拍摄时使用银石特别涂装的红色标线。[银石轮胎大图](previews/woodland/RB20-Silverstone.png) 保留了当时的外观。[发布会涂装的 RB20](previews/woodland/RB20-launch.jpg) 使用黄色标线。

## 公开素材与许可

下表列出的资产来自 [Poly Haven](https://polyhaven.com/)，资产文件按 [CC0](https://polyhaven.com/license) 提供。各下载地址和原始文件的 SHA-256 校验值保存在 [assets.json](source/botany/assets.json)。游戏和 Blender 工程均内嵌了处理后的资源。CC0 适用范围限于这些素材，赛车标识和其他既有资源沿用各自的权利归属。

| 原始素材 | 作者 | 使用方式 |
| --- | --- | --- |
| [bark_brown_02](https://polyhaven.com/a/bark_brown_02) | Rob Tuytel | 阔叶树干和主枝的颜色、法线 |
| [eucalyptus_bark](https://polyhaven.com/a/eucalyptus_bark) | Charlotte Baglioni | 桉树纹理、树节和浅色树皮 |
| [palm_bark](https://polyhaven.com/a/palm_bark) | Charlotte Baglioni | 棕榈树干的环纹 |
| [pine_bark](https://polyhaven.com/a/pine_bark) | Dimitrios Savva | 松树和南洋杉的树皮纹理 |
| [tree_stump_01](https://polyhaven.com/a/tree_stump_01) | Rob Tuytel | 简化网格、保留纹理坐标和表面法线，作为树桩原型 |
| [fern_02](https://polyhaven.com/a/fern_02) | Rob Tuytel、Rico Cilliers | 四个蕨类网格，分别生成近处和中距离的模型 |
| [fir_tree_01](https://polyhaven.com/a/fir_tree_01) | Rob Tuytel、Rico Cilliers | 针叶枝梢和顶端叶片 |
| [island_tree_01](https://polyhaven.com/a/island_tree_01) | Rob Tuytel、Rico Cilliers | 阔叶和枝梢的颜色、法线与透明边缘 |
| [shrub_01](https://polyhaven.com/a/shrub_01) | Rico Cilliers | 灌木与带锯齿的叶片 |
| [shrub_02](https://polyhaven.com/a/shrub_02) | Rico Cilliers | 细长叶和灌木叶簇 |
| [jacaranda_tree](https://polyhaven.com/a/jacaranda_tree) | Rob Tuytel、Rico Cilliers | 羽状叶与小枝 |
| [grass_medium_01](https://polyhaven.com/a/grass_medium_01) | Rob Tuytel、Rico Cilliers | 路边的细草和丛生草叶 |
| [forest_leaves_03](https://polyhaven.com/a/forest_leaves_03) | Rob Tuytel、Dimitrios Savva | 树冠下的落叶与土壤细节 |
| [mossy_rock](https://polyhaven.com/a/mossy_rock) | Rob Tuytel | 树根与树皮表面的地衣 |

## 重新生成和检查

普通游玩只需要解压 [ValeDourado.zip](../Play/ValeDourado.zip)，在支持 WebGL 2 的浏览器中打开 `index.html`。下方命令用于修改资源后重建。所有命令从项目根目录运行。

本次生成使用 Node.js 24、Three.js 0.180.0、sharp 0.35.6、meshoptimizer 0.24.0、Playwright 1.66.1 和 Blender 5.2.3。可通过 `VD_CHROMIUM` 或 `W11_CHROMIUM` 指定 Chromium 可执行文件。Python 图像工具使用 Pillow 和 NumPy。

```sh
set -eu
WORK="$(mktemp -d)"
npm install --prefix "$WORK" --no-save three@0.180.0 sharp@0.35.6 meshoptimizer@0.24.0 playwright@1.66.1
export NODE_PATH="$WORK/node_modules"
"$WORK/node_modules/.bin/playwright" install chromium
node Circuit/source/botany/compile.cjs "$WORK/plant-cache"
python3 Circuit/source/pack.py
python3 Circuit/source/pack.py --check
node Circuit/source/check_woodland.cjs
node Circuit/source/check_details.cjs
node Circuit/source/check_pit.cjs --sweep
node Circuit/source/drive_benchmark.cjs
```

- [compile.cjs](source/botany/compile.cjs) 会校验缓存。缺少文件时通过 `curl` 从清单中的公开地址下载。它更新 [woodland.bin](models/woodland.bin) 和 [textures](textures/) 中的植物贴图。已保存贴图时也可在命令末尾加入 `--geometry`，只重建几何数据和远景投影。
- [growth.cjs](source/botany/growth.cjs) 控制树形、分叉、根系和枝梢。[sprigs.cjs](source/botany/sprigs.cjs) 组织单叶和枝簇。[viewtiles.cjs](source/botany/viewtiles.cjs) 生成 64 个远景投影。[trees.js](source/trees.js) 处理布置、风、视野范围和细节切换。
- [tyre_profile.py](../W11/source/tyre_profile.py) 定义两款光头胎的截面和测深孔。执行 `python3 W11/source/racing_rubber.py` 会重绘 W11 与 RB20 各六张轮胎原图。还需要按 [W11 制作步骤](../W11/README.md) 和 [RB20 制作步骤](../RB20/README.md) 重建各自的 Blender 文件、GLB 和网页模型。车轮上的文字使用相应车型的字体配置。
- [w11.js](../W11/source/w11.js) 处理 W11、RB20 和 MP4-21 的转动、接地和潮湿反光。[wheels97.js](source/wheels97.js) 生成 F97 雨胎。[rotor.py](../W11/source/rotor.py) 规定哪些零件留在车轴上。[pitcrew.js](source/pitcrew.js) 管理拆装和备用轮。
- [check_woodland.cjs](source/check_woodland.cjs) 在三档画质下分别检查 192 个赛道采样位置，核对植被数组容量、投影、模型法线和车道附近的低枝。它还检查四辆方程式赛车的车轮形变与旋转，以及六辆车的实际绘制结果。
- [check_performance.cjs](source/check_performance.cjs) 通过浏览器的实际动画帧回调，测量跟随和驾驶舱视角下的平均帧率、95% 分位帧耗时和超过 24 毫秒的帧数。默认使用 RB20，窗口 1512 × 945，设备像素比为 2，每个视角测量 7.6 秒。使用 `VD_REFERENCE=1 node Circuit/source/check_performance.cjs /path/to/old.html` 可以仅测量旧页面的帧率。
- [drive_benchmark.cjs](source/drive_benchmark.cjs) 使用 W11，默认窗口为 1440 × 810。在七段赛道分别从驾驶舱和后方跟随视角计时，计时前预热并等待显卡完成绘制。结果是离屏连续绘制的吞吐量，实际显示帧率还受屏幕刷新率、浏览器和其他任务影响。
- [Blender 场景导出命令](README.md#修改与检查) 同时更新植被、备用轮与相机。L 至 P 为树林机位。渲染时 [gallery.py](source/gallery.py) 按相机的 `meter_ev` 值补偿林下光照。

## 拍摄画面对比和短片

[实机短片](previews/Forest-and-rubber.mp4) 使用 12 段镜头，共 2,129 帧。每帧以 1/120 秒的步长推进两次行驶模拟。沿途的方向盘、轮胎、树影和水面倒影由游戏计算。视频为 1920 × 1080、每秒 60 帧的无声 H.264 文件。重录时使用当前入口里的车型和涂装。录制工具需要 FFmpeg。

```sh
VD_CONTACT=1 node Circuit/source/forest_film.cjs "$WORK/frames"
node Circuit/source/forest_film.cjs "$WORK/Forest-and-rubber.mp4"
VD_WIDTH=1920 node Circuit/source/field_photos.cjs "$WORK/current"
```

[对比页](woodland.html) 使用 [previews/woodland](previews/woodland/) 下的成对截图。若另有保留的旧版独立网页，可把它的绝对路径作为 `VD_GAME` 环境变量，按同一组机位再次运行 [field_photos.cjs](source/field_photos.cjs)。[comparison.cjs](source/comparison.cjs) 接收两个截图目录，按旧版、新版的顺序输入，保留原始分辨率并单独生成缩略图。该操作会替换对比页的图片。
