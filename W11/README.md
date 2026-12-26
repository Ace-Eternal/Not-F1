# Mercedes-AMG F1 W11 EQ Performance · 44 号银箭

[进入游戏](../index.html#w11)　[Blender 工程](W11.blend)　[通用 GLB 模型](W11.glb)　[27 张原始贴图](textures/)　[游戏内环绕视频](previews/W11-360.mp4)

![银色发布涂装，左前方视角](previews/W11.png)

## 在游戏里查看和驾驶

用支持 WebGL 2 的桌面浏览器打开 `index.html`，可以断网使用。第一次打开默认选择 W11。如果浏览器记住了其他车辆，在发车位置按 `V` 切换，或者打开 `index.html#w11`。六辆车分别保存最快圈速。从 W11 按一次 `V` 可切换到 [RB20](../RB20/README.md)。

| 操作 | 按键或鼠标 |
| --- | --- |
| 查看车身 | 起步前按 `P`，拖动鼠标旋转，使用滚轮缩放，按 `C` 切换 14 个预设视角 |
| 查看机械动作 | 点击查看界面底部的 DRS、DAS 按钮可以保持开启，再次点击关闭。也可以分别按住 `Shift`、`X` |
| 查看方向盘 | 进入查看模式后连续按 7 次 `C`，点击 DAS 观察方向盘前后移动 |
| 查看尾翼 | 进入查看模式后连续按 2 次 `C` 查看右后方，或者连续按 8 次查看正后方，点击 DRS 开合翼片 |
| 驾驶 | `W` 加速，`A`、`D` 转向，`S` 制动，停稳后继续按住可倒车。方向键同样有效 |
| 进入维修区 | 发车前按 `B` 练习进站，跑圈时按 `B` 预约进站。按住 `W` 沿黄线进入 [12 号工位](../Circuit/track.html)，按 `A` 或 `D` 可以接管转向。绿灯亮起后继续加速 |
| 驾驶视角 | `C` 切换车尾跟随、驾驶舱和赛道旁视角，`H` 隐藏或显示界面 |
| 混合动力 | 能量回收和电机助推自动控制。仪表左上角显示 ERS 余量，方向盘显示挡位、速度、转速及能量状态 |
| 直线减阻 | 直线行驶达到 120 km/h 并保持较大油门时，按住 `Shift` 开启 DRS。松开按键、收油、制动、较大幅度转向或驶离路面都会关闭尾翼 |
| 双轴转向 | 直线行驶约 80 km/h 以上，按住 `X` 拉动方向盘并减小前轮向外张开的角度。制动或明显转向时复位 |
| 演示与恢复 | `O` 观看或退出自动驾驶，`R` 恢复车辆位置，`Esc` 暂停并查看操作说明，`M` 切换声音 |

![游戏内的 W11](previews/in-game.jpg)

[正面](previews/front.png) · [侧面](previews/profile.png) · [右后方](previews/aft.png) · [方向盘特写](previews/steering.png) · [驾驶舱实机截图](previews/cockpit.jpg)

## 13 英寸车轮

[查看轮胎模型](../index.html#w11-tyre)　[轮辋与胎侧](previews/tyre.png)　[胎面近景](previews/tyre-macro.png)　[对比原画面](../Circuit/woodland.html#W11-tread)　[林间驾驶](../index.html#w11-forest)

![白色字标、高胎侧与分叉轮辐](previews/tyre.png)

细看模式下，每条光头胎的胎面有三组测深孔，每组六个。高胎侧向轮辋过渡处保留胎圈起伏和模具细纹。轮辋带有分叉轮辐、气门嘴、中央锁紧件和轴端螺纹。行驶时轮胎会随载荷改变接地形状，进站后制动盘留在车轴上。

## 模型与材质

- `W11.blend` 已内嵌 27 张贴图，并设置 Cycles 摄像机、无缝背景和柔光灯。打开后选择名称为 `W11` 的根对象，在对象属性的自定义属性中调节动作。按 `F12` 渲染当前造型。隐藏名称以 `15` 开头的车手集合可拍摄空座舱。
- `W11.glb` 保留独立部件、材质和运动轴心，共 2,296 个网格、671,244 个三角形、33 种材质。GLB 保存静态中立姿态，Blender 的驱动器保存在工程文件里。游戏通过 JavaScript 驱动车轮、悬架、方向盘、手臂、尾翼和推杆。
- 游戏按视角切换三档模型。整车查看和发车前的驾驶舱使用 671,244 个三角形，常规驾驶使用 328,538 个，流畅模式的外部跟随视角和远处赛道镜头使用 85,590 个。游戏把同一运动部件上的网格按材质合并，并内嵌压缩纹理。原始贴图保留在 `textures` 文件夹。
- 轮胎几何和材质分别由 [tyre_profile.py](source/tyre_profile.py) 与 [racing_rubber.py](source/racing_rubber.py) 生成。详见[制作方法](../Circuit/woodland.md)。

| Blender 属性 | 范围 | 作用 |
| --- | --- | --- |
| `Steer` | −22 到 22 度 | 联动左右前轮、方向盘、手套和衣袖 |
| `Rack pull` | 0 到 1 | 沿转向柱拉动方向盘，改变前轮前束角 |
| `Flap` | 0 到 1 | 开合尾翼上翼片，推杆随连接销伸缩和摆动 |
| `Roll` | −36,000 到 36,000 度 | 旋转轮胎、轮辋与制动盘，卡钳保持固定 |

| 原始 PNG | 用途 |
| --- | --- |
| `Body_L`、`Body_R` | 左右车身各 4096 × 1024。银黑渐变、星群、红星、44 号和赞助商标识分别绘制，文字方向独立 |
| `Nose` | 2048 × 8192。鼻锥、前部车号、三叉星和纵向标识。游戏内的压缩副本为 1024 × 4096 |
| `Markings` | 4096 × 4096。翼面、端板、进气口、后视镜、侧箱导流板、驾驶舱按键等，分区见 [layout.json](textures/layout.json) |
| `Body_L_MR`、`Body_R_MR`、`Nose_MR`、`Markings_MR` | 绿色通道保存粗糙度，蓝色通道保存金属度。银漆、露出的复合材料、印刷图案分别处理 |
| `Carbon`、`Slick`、`Sidewall` 及各自的 `_N`、`_R` | 碳纤维、光头胎胎面、轮胎侧壁各自的颜色、切线空间法线和粗糙度，共 9 张。整圈胎面使用 4096 × 768 的贴图，胎侧颜色和法线使用 2048 × 2048 的贴图 |
| `Nomex44`、`Glove44`、`Microfibre` 及各自的 `_N`、`_R` | 赛车服、手套、方向盘包覆材料的颜色、切线空间法线和粗糙度，共 9 张 |
| `Flake_N` | 银漆微粒的法线贴图 |

## 参考和精度

按 [车队对银色涂装的说明](https://www.mercedesamgf1.com/news/5-questions-about-our-new-2020-f1-livery-answered) 和 [RaceFans 刊载的 2020 年发布图](https://www.racefans.net/2020/02/14/first-pictures-mercedes-reveals-its-new-f1-car-for-2020/) 重建车身。发布图里有 44 号和 77 号两种车号，此模型统一使用 44 号。游戏里的车手为虚构人物，查看模式和画册隐藏车手。

[梅赛德斯公开的车辆技术资料](https://media.mercedes-benz.com/en/article/95002cb8-fdee-4190-82fb-c2b00feaf8db) 用于设置车宽、质量、1.6 升 V6 混合动力、八个前进挡和电机功率等参数。[F1 对双轴转向的介绍](https://www.formula1.com/en/latest/article/tech-insight-have-mercedes-just-changed-the-game-with-new-steering-wheel.78KDOPX7xRy9YtaFZPCKC4) 用于参考方向盘运动和前轮角度变化。

车身曲面、3.726 米轴距、翼片截面、隐藏结构和细小标识由公开视图估算或重绘。未取得车队 CAD、原厂贴花文件、动力曲线或遥测数据。游戏使用估算的齿比、空气动力、轮胎和能量管理参数，[V6 引擎声](../Audio/Previews/W11.mp3)使用 Sound 生成的 W11 专用采样，浏览器根据转速、油门和挡位实时混音。DRS、DAS 的启用条件和行程为本赛道的游戏设定。车辆内部没有逐件重建动力单元。

## 验证与重新生成

在项目根目录执行下列命令。运行游戏无需安装开发依赖。这里使用 Blender 5.2.3、Python 3.12、Pillow 13、NumPy 2.3 和 Node.js 24。只有重新绘制文字时才需要 macOS 的 Arial、Arial Bold、Arial Black、Impact 和 Times New Roman 字体，也可以用 `W11_FONTS` 指定对应的字体目录。

```sh
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
node W11/source/check.cjs
"$BLENDER" -b --factory-startup W11/W11.blend --python-exit-code 2 --python W11/source/check_blend.py
```

安装 Playwright 和 Chromium 后，可以运行 `node W11/source/check_browser.cjs`。如果使用已有的 Chromium，可通过环境变量 `W11_CHROMIUM` 指定可执行文件。

浏览器断网测试覆盖选车、保存上次选择、查看模式、实际起步、尾翼开合、双轴转向和刹车。Node.js 测试使用游戏内的物理代码，以每秒 120 步连续完成 20 圈、62.68 公里。车辆未碰撞或驶离路面，最高达到八挡、318.9 km/h。此结果仅代表游戏测试。Khronos glTF Validator 报告零错误、零警告，另有 56 条关于切线或纹理坐标未被静态材质使用的信息。

重新生成会替换同名贴图、模型和网页内的 W11 数据。手工修改过的工程请另存。保留现有贴图时可跳过 `paint.py`，只重新生成模型。直接编辑网页时，应将渲染器的修改保存在 `source/w11.js`，车辆物理、声音、镜头和界面代码位于 `index.html`。

```sh
set -eu
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
WORK="$(mktemp -d)"
python3 W11/source/paint.py
for level in 0 1 2
do
  W11_LOD="$level" W11_OUT="$WORK" "$BLENDER" -b --factory-startup --python-exit-code 2 --python W11/source/build.py
done
cp "$WORK/W11.blend" "$WORK/W11.glb" W11/
python3 W11/source/pack.py "$WORK"
node W11/source/check.cjs
"$BLENDER" -b --factory-startup W11/W11.blend --python-exit-code 2 --python W11/source/check_blend.py
"$BLENDER" -b --factory-startup W11/W11.blend --python-exit-code 2 --python W11/source/gallery.py
```

最后一条命令会渲染七张 PNG。可以通过环境变量 `W11_VIEWS=W11,profile,aft,front,steering,tyre,tyre-macro` 选择其中的视角。游戏截图与环绕视频使用浏览器中的三维场景单独录制。
