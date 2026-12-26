# Oracle Red Bull Racing RB20 · 1 号车 · 2024 年发布会涂装

[下载游戏与模型合集](RB20-Launch-Complete.zip)　解压后打开 `RB20-front.html` 查看前翼，打开 `RB20.html` 驾驶，打开 `RB20/livery.html` 查看整车和材质。合集还包含 Blender 工程、GLB、建模脚本、贴图原图和前翼动态特写。

修改合集中的贴图时，请保留 PNG 的原始尺寸和文件名。使用安装了 Pillow 和 NumPy 的 Python 3.12，在解压后的 `RB20.html` 所在目录执行 `python3 RB20/source/pack.py .rb20-cache --portable --textures-only` 即可生成 `RB20-Custom.html`。原游戏会保留。若要修改车身形状，合集中的说明也给出了从建模脚本重新生成三档模型和游戏的方法。

[直接驾驶](../Play/RB20.html)　[下载离线压缩包](../Play/RB20.zip)　[驾驶舱起步](../index.html#rb20-cockpit)　[查看涂装和贴图](livery.html)　[游戏内环绕视频](previews/RB20-360.mp4)　[驾驶舱完整一圈](previews/RB20-onboard.mp4)

[进站练习](../Play/Pit.html)　[进站录像](../Circuit/previews/RB20-pit.mp4)　[赛道画面对比](../Circuit/track.html#compare)

[前翼对照](compare.html)　[前翼动态特写](previews/RB20-FrontWing.mp4)　[游戏内前翼近景](../Play/RB20-front.html)　[赛道光照](../Play/RB20.html#rb20-wing)　[整车左前方](../Play/RB20.html#rb20-studio)　[整车正面](../Play/RB20.html#rb20-head-on)

前翼对照页内嵌两张用户提供的截图和两张新模型的游戏画面。图片按前翼宽度等比例显示，鼻锥下缘居中。在对照页按 `V` 可以切换滑动对照和上下对照。选择鼻锥、连接件或端板等部位，用滚轮同步放大，拖动查看细节。两张参考截图只保存在本地对照页中。

前翼动态特写使用游戏渲染器逐帧录制。第 4 秒开始，镜头从左侧翼片经过鼻锥，移动到右侧端板。第 12.4 秒切换为赛道光照，第 16.1 秒转到左前方观察整车。视频为 2160 × 900 像素，每秒 30 帧，时长 20.6 秒，无声。

![游戏内的前翼和鼻锥，摄影棚光照](previews/wing-studio.jpg)

[前翼正面原图](previews/wing-front.png) · [斜前方细节](previews/wing-angle.png) · [整车渲染](previews/launch.png) · [前翼贴图](livery.html#2-10-0) · [银石特别涂装存档](Silverstone-2024.zip)

## 在 Vale Dourado 驾驶

用支持 WebGL 2 的桌面浏览器打开 `Play/RB20.html`。压缩包解压后也可以直接打开其中的 HTML 文件。赛车、赛道、贴图和声音程序都在文件内，可以断网使用。首次进入此版本默认选择 RB20，以后会记住上次选车。

[原游戏入口](../index.html) 保留原有的默认车辆和选车记录。从 W11 在发车位置按一次 `V` 可切换到 RB20。[指定驾驶 RB20](../index.html#rb20) 可以直接进入发车位置。每辆车单独保存最快圈速。

| 操作 | 按键与鼠标 |
| --- | --- |
| 前翼近景 | 选择 RB20，起步前按 `G`。按一次 `C` 转到左前方，再按一次查看整车正面 |
| 摄影棚 | 查看车身时按 `L` 切换摄影棚与赛道光照。按 `P` 退出查看，按住 `W` 也能直接起步 |
| 查看涂装 | 起步前按 `P`，拖动鼠标旋转，滚轮缩放。按 `H` 隐藏或恢复界面 |
| 检查细节 | 按 `C` 依次切换 20 个视角。进入查看模式后按 5 次查看侧箱，按 6 次查看发动机盖，按 7 次查看方向盘，按 11 次查看前翼 |
| 查看尾翼 | 进入查看模式后按 8 次 `C` 转到后方。点击 DRS 按钮可保持开启，再次点击关闭。也可以按住 `Shift` 查看翼片和推杆联动 |
| 起步和倒车 | `W` 加速，`A`、`D` 转向，`S` 制动，停稳后继续按住可倒车。方向键同样有效 |
| 进入维修区 | 发车前按 `B` 切换进站练习与发车位置。跑圈时按 `B` 预约或取消进站。按住 `W` 沿黄线进站，按 `A` 或 `D` 可以接管转向 |
| 切换驾驶视角 | `C` 切换车尾跟随、驾驶舱和赛道旁视角。在驾驶舱内可拖动鼠标环视，按住 `Q` 或 `E` 向左右观察 |
| 直线减阻 | 在铺装路面的直线上，时速达到 120 公里且油门足够大时，按住 `Shift` 开启 DRS。松开按键、收油、制动或明显转向都会使尾翼复位 |
| 能量管理 | 游戏自动控制能量回收和电机助推。方向盘显示速度、挡位、转速、能量和尾翼状态 |
| 演示与恢复 | `O` 观看或退出自动驾驶，`R` 恢复车辆位置，`Esc` 暂停，`M` 切换声音，`F` 切换全屏 |

## 驶入 12 号工位

在最后一个弯道前按 `B` 预约。出弯时看到右侧的 PIT IN 标牌，松开方向键并按住 `W`，辅助驾驶会根据剩余距离制动、转向、停车。距离不足时，画面提示 BOX NEXT LAP，车辆仍由你控制。通过维修通道时游戏限速为 60 km/h，进入车库后为 30 km/h。

手动驾驶时，沿小地图的黄线转入车库，在黄色停车框内回正车头并按 `S` 停稳。八名技师更换四个车轮，红灯倒计时 3.4 秒。绿灯亮起后向左转出车库，经 PIT OUT 回到赛道。也可以沿白色虚线左侧直接通过维修通道。

![RB20 在 12 号工位换胎](../Circuit/previews/Box12-service.jpg)

[入口标线](../Circuit/previews/Box12-approach.jpg) · [驾驶舱](../Circuit/previews/Box12-driver.jpg) · [维修墙机位](../Circuit/previews/Box12-side.jpg) · [绿灯放行](../Circuit/previews/Box12-exit.jpg)

## 赛道与车身细节

![游戏中的红牛 RB20，前翼在赛道上的反光](previews/wing-track.jpg)

[发车位置](previews/in-game.jpg) · [摄影棚左前方](previews/launch-game.jpg) · [整车正面](previews/launch-front.jpg)

[赛道追拍](livery.html#3-0-0) · [林间直道](previews/pass.jpg) · [左侧追拍](previews/profile-speed.jpg) · [弯道入口](previews/bend.jpg) · [右侧追拍](previews/right-speed.jpg) · [尾翼与扩散器](previews/exit.jpg)

追拍使用游戏的场景、驾驶模型和赛道光照。相机跟随赛车，按快门时间累积多个时刻的画面，车轮、背景和路面倒影因此呈现运动模糊。

[鼻锥与前翼](previews/nose.jpg) · [轮胎与轮辋](previews/wheel.jpg) · [侧箱与底板](previews/pod.jpg) · [发动机盖](previews/cover.jpg) · [方向盘](previews/controls.jpg) · [尾翼](previews/wing.jpg) · [扩散器](previews/diffuser.jpg) · [驾驶舱](previews/cockpit.jpg)

## 编辑模型与材质

[可编辑模型压缩包](RB20-Launch-2024.zip)　[Blender 工程](RB20.blend)　[GLB 模型](RB20.glb)　[33 张 PNG 贴图](textures/)　[完整贴图压缩包](RB20-textures.zip)　[贴图分区坐标](textures/layout.json)

可编辑模型压缩包包含 Blender 工程、GLB、贴图原图、建模脚本和可离线打开的材质查看页。解压后打开 `RB20/livery.html` 查看 37 张图片和 11 组材质。游戏压缩包单独提供，解压后直接打开 `RB20.html`。

[本地材质查看页](livery.html#2-0-0) 可切换 11 组贴图，支持放大、平移，以及单独查看粗糙度和金属度。按方向键切换部位，按数字键 `1` 查看原始尺寸，按 `0` 恢复全图。查看页使用相邻的 `textures` 和 `previews` 文件夹。游戏本身只需要单个 HTML 文件。

打开 Blender 工程，在大纲视图中选择 `RB20` 根对象，展开对象属性中的自定义属性。工程内嵌全部贴图，保留摄影棚、灯光、摄像机和动作控制。按 `F12` 可以渲染。隐藏名称以 `15  •  Driver` 开头的集合可以查看空座舱。

| 控制属性 | 范围 | 联动部件 |
| --- | --- | --- |
| `Steer` | −31 至 31 度 | 左右前轮、方向盘、手套和衣袖 |
| `Roll` | −36,000 至 36,000 度 | 轮胎、轮辋和制动盘旋转，卡钳保持固定 |
| `Flap` | 0 至 1 | DRS 按钮、右手拇指、尾翼上翼片和推杆 |
| `Throttle`、`Brake` | 各为 0 至 1 | 油门踏板、制动踏板及对应脚踝 |
| `Upshift`、`Downshift` | 各为 0 至 1 | 右侧升挡拨片、左侧降挡拨片和食指 |

GLB 保留中立姿态、零件层级、轴心、1,909 个网格和 39 种材质。Blender 的驱动器保存在工程内，游戏用 JavaScript 驱动各个部件。三档模型分别有 936,200、434,768 和 138,730 个三角形。查看模式使用最高精度，驾驶中根据视角、镜头距离和画质切换精度。

| 贴图名称 | 颜色贴图尺寸 | 材质细节 |
| --- | --- | --- |
| `Body_L`、`Body_R` | 各 4096 × 2048 | 左右侧箱和发动机盖独立排版，包含公牛图案、车号、赞助商、红色细线和底部碳纤维 |
| `Nose` | 6144 × 3072 | 鼻锥黄色区域、公牛、车号及纵向排列的标识，沿鼻锥顶面和两侧连续展开 |
| `FrontWing` | 4096 × 4096 | 前翼四层翼片的复合材料、红色 Red Bull 与白黄色 BYBIT 跨翼片文字 |
| `Markings` | 4096 × 4096 | 尾翼、端板、底板导流片、轮罩、进气口、后视镜、方向盘、按键和仪表 |
| `Carbon`、`Microfibre` | 各 512 × 512 | 碳纤维斜纹及方向盘握把表面 |
| `Slick`、`Sidewall` | 4096 × 768、2048 × 2048 | 轮胎磨痕、胎壁文字、模具纹路及中性胎黄色标线 |
| `Nomex1`、`Glove1` | 各 2048 × 2048 | 赛车服和手套的织物、缝线及印字 |

前翼由四层弯曲翼片、上下表面、封闭后缘、两侧端板和 14 个桥形连接件组成。鼻锥下方的碳纤维曲面连接到主翼。前翼的 4096 × 4096 颜色贴图配有两张 2048 × 2048 数据贴图。`layout.json` 的 `MainL`、`MainR`、`FoilL` 和 `FoilR` 指向 `FrontWing.png`，其余区域指向 `Markings.png`。每个区域的四个数字依次表示左上角横坐标、纵坐标、宽度和高度，单位为像素。

游戏内查看车身时，前翼、车身、鼻锥、标识和碳纤维使用 16 位顶点法线。树脂高光和纤维纹理分别随视角和环境光变化。摄影棚根据模型底面的深度计算接触阴影，镜头静止后用 13 个采样位置消除锯齿，旋转、缩放或开启尾翼时重新采样。

前翼外侧的三道缝隙随弯曲半径改变。对高精度工程进行双侧采样时，相邻翼片的最小间隙分别约为 6.80、7.35 和 8.46 毫米。这些数值仅描述当前模型。检查脚本还会检查翼面是否相交、连接件两端是否贴合，以及前轮在七个转向位置能否避开翼片和端板。

每组颜色贴图都配有切线空间法线贴图 `_N`。五组车身和翼面贴图使用 `_MR`，绿色通道存放粗糙度，蓝色通道存放金属度。其余六组用 `_R` 单独记录粗糙度。颜色贴图使用 sRGB，法线、金属度和粗糙度使用线性数据。游戏以原尺寸无损 WebP 内嵌贴图。设备可显示的最大纹理尺寸取决于显卡和浏览器。

[左侧](previews/profile.png) · [右侧](previews/right.png) · [俯视](previews/top.png) · [前方](previews/front.png) · [右后方](previews/aft.png) · [座舱特写](previews/steering.png)

方向盘外沿、刹车导流板和尾翼调节机构的侧面按周长展开，端面单独使用平面坐标。发动机盖的贴图沿着弯曲的肩部和下缘延伸，手套贴图跟随每根手指弯曲。对压缩时容易丢失细节的三角面，游戏单独保存原始浮点贴图坐标。

`check_uv.py` 会检查 GLB 里有实际面积的三角面，`check.cjs` 会运行游戏内的坐标解码代码。两个检查都针对贴图坐标退化为一条线或一个点的情况。检查通过的三角面仍然可能有透视变化或局部拉伸。

## 参考照片与还原范围

前翼轮廓、黄色鼻锥、1 号车的图案位置、端板、侧箱、发动机盖和黄色轮胎标线参照 [Formula 1 的 RB20 发布会图集](https://www.formula1.com/en/latest/article/gallery-check-out-every-angle-of-red-bulls-new-f1-car-the-rb20.5DopaBmqEY9SvzsrEbWrJt)。前翼正面也参照了用户提供的近景截图。银石特别涂装与当时的模型、贴图及游戏保存在独立压缩包中。

涂装按模型的纹理坐标重新绘制。公牛和文字轮廓参考 [Red Bull 标识](https://en.wikipedia.org/wiki/File:RedBullEnergyDrink.svg) 及 [Oracle 标识](https://commons.wikimedia.org/wiki/File:Oracle_logo.svg)，工作用图形保存在 `source/emblems`。照片只用于目视参考。各商标及标识的权利归相应权利人所有。

没有车队的原始 CAD、贴花文件、材料测量数据和遥测数据。车身曲面、涂装边缘、部分字体与标识位置、遮挡部位及材质反光根据照片估算。动力单元内部没有逐件建模。驾驶时使用游戏自有的虚构车手，查看模式隐藏车手，方便观察方向盘和座椅。

游戏采用 3.60 米轴距、0.36 米车轮半径、798 千克质量、八个前进挡和一个倒挡。动力、齿比、空气阻力、轮胎抓地力、能量管理和 DRS 启用条件按 Vale Dourado 赛道调校。[V6 引擎声](../Audio/Previews/RB20.mp3)使用 Sound 生成的 RB20 专用采样。浏览器根据转速、油门和挡位实时混音，并叠加变速箱和轮胎音效。

## 验证和重新生成

在项目根目录执行命令。使用现有游戏或模型无需重新生成文件。开发环境使用 Blender 5.2.3、Python 3.12、Pillow、NumPy 和 Node.js 24。项目复用 `W11/source` 中的手臂、手套、环境遮蔽和压缩代码，并使用 `Circuit/source` 的赛道、驾驶视角和音效代码。

下列检查会核对三档网格、33 张贴图的每个有效通道、两份 HTML、压缩包和 20 圈自动驾驶。Blender 检查包括 63 个转向位置、21 个尾翼开度以及每只手的 21 个姿势。GLB 检查需要 Node.js 的 `gltf-validator` 模块，浏览器检查需要 `playwright` 和 Chromium。可用 `W11_CHROMIUM` 指定浏览器可执行文件。

```sh
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
python3 RB20/source/check_textures.py
python3 RB20/source/check_uv.py
python3 Circuit/source/pack.py --check
node Circuit/source/check_pit.cjs --sweep
node Circuit/source/check_pit_browser.cjs --release
node RB20/source/check.cjs
node W11/source/check.cjs
node RB20/source/validate.cjs
node RB20/source/check_gallery.cjs
for test in check_blend check_wing check_clearance check_hands
do
  "$BLENDER" -b --factory-startup RB20/RB20.blend --python-exit-code 2 --python "RB20/source/$test.py"
done
node RB20/source/check_browser.cjs
node RB20/source/check_browser.cjs "$PWD/Play/RB20.html"
node W11/source/check_browser.cjs
```

重新生成时，下列命令将覆盖贴图、模型和游戏文件。若想保留手工修改过的 PNG，请跳过 `paint.py`。重绘标识使用 macOS 的 Arial、Arial Bold、Arial Black、Brush Script 和 Times New Roman Bold 字体，可用 `RB20_FONTS` 指定字体目录。

```sh
set -eu
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
WORK="$(mktemp -d)"
python3 RB20/source/paint.py
for level in 0 1 2
do
  RB20_OUT="$WORK" RB20_LOD="$level" "$BLENDER" -b --factory-startup --python-exit-code 2 --python RB20/source/build.py
done
python3 RB20/source/check_uv.py "$WORK"/RB20*.glb
cp "$WORK/RB20.blend" "$WORK/RB20.glb" RB20/
python3 Circuit/source/pack.py --js
python3 RB20/source/pack.py "$WORK"
python3 RB20/source/release.py --textures-only
python3 MP421/source/release.py
```

重新渲染摄影棚图片和录制游戏视频时，使用以下命令。视频录制还需要 FFmpeg。可在第一条命令前设置 `RB20_METAL=1` 启用 Metal 渲染。

`compare.cjs` 从现有本地对照页保留两张参考截图，更新两张游戏画面。首次生成时可以依次传入发布会截图和旧版游戏截图的 PNG 路径。便携模型包不包含这两张截图。运行 `node RB20/source/check_gallery.cjs 解压后的工程根目录` 可以单独验证包内图集与材质查看页。

```sh
"$BLENDER" -b --factory-startup RB20/RB20.blend --python-exit-code 2 --python RB20/source/gallery.py
node RB20/source/showcase.cjs
node RB20/source/wing_film.cjs
node RB20/source/panning.cjs
node RB20/source/compare.cjs
python3 RB20/source/model_archive.py
python3 RB20/source/model_archive.py --game
VD_CAR=rb20 node Circuit/source/onboard.cjs
VD_PIT=1 node Circuit/source/onboard.cjs
```
