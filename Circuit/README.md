# Vale Dourado · 正赛、林间赛道与 12 号工位

## 纽北 Karussell 计时练习

在自由驾驶发车位或暂停菜单点击「纽北 · Karussell」，也可以按 `U` 使用当前车型进入 452 米练习路段。按 `Esc` 可以从练习路段返回 Vale Dourado。正赛和观赛期间不会切换赛道。

[直接驾驶](../Play/Karussell.html)　[操作和测绘说明](../Nordschleife/Karussell/game/README.md)

## UNO X-01 Unlimited

[直接驾驶](../Play/X01.html)　[离线包](../Play/X01.zip)　[原图与实机对照](../X01/compare.html)　[模型、操作和实测数据](../X01/README.md)

X-01 独立版从林间整车查看开始。按 `W` 起步，按 `C` 切换驾驶舱。按住 `Shift` 在直线上降低风阻，按住 `X` 启用电机助推。主游戏在发车位按 `V` 可以从 W11 切换到 X-01。

## 正赛观赛

[直接进入观赛模式](../Play/Spectate.html)　[阵容设置](previews/Spectate-setup.jpg)　[空中视角](previews/Spectate-air.jpg)

在自由驾驶发车位按 `J`，选择「观赛模式」，设置 2 至 5 名车手的赛车、驾驶水平和进攻倾向，再点击「开始观赛」。所有赛车会自动跑完暖胎圈，逐辆驶入发车格，等待五盏红灯熄灭，完成正赛后显示成绩。

默认由自动导播选择镜头，优先展示近距离争夺、发车和冲线。赛前选择其他发车位作为首个镜头，会持续跟拍该车手。比赛中也可以随时接管镜头。

| 操作 | 功能 |
| --- | --- |
| `1` 至 `5` 或点击排名中的车手 | 按发车位跟随车手，名次改变后数字键保持不变。车手代号前的方括号内显示对应按键。 |
| `C` | 循环切换驾驶舱、跟随、赛道旁、空中俯瞰。手动选车或机位会暂停自动导播。 |
| `O` | 开启或关闭自动导播。 |
| `H` | 隐藏或恢复仪表、车手标签和排名。 |
| `Esc` | 暂停比赛、调整阵容或退出。 |

## 五车正赛

[正赛设置](../Play/Race.html)　[发车实录](previews/Race-start.mp4)　[驾驶舱发车灯](previews/Race-lights.jpg)　[离线游戏包](../Play/ValeDourado.zip)

![五辆赛车在 Vale Dourado 发车区就位](previews/Race-grid.jpg)

打开游戏，在自由驾驶的发车位按 `J` 或点击「正赛」。选择 2 至 5 辆车（含玩家）、比赛圈数和发车位。每一行都能单独选择车手与赛车，点击「我来开」即可把自己的车手和赛车移动到该位置。每位车手只能参加一次，同款赛车可以重复使用。浏览器会保存最近一次开始比赛的阵容。

主游戏的正赛支持 McLaren MP4-21、Mercedes W11、Red Bull RB20、UNO X-01、Ferrari SF-26、Red Bull RB22 和两款 Audi R26。精简离线页面 `ValeDourado-Offline.html` 提供 MP4-21、W11、RB20 和 X-01。车手姓名用于名单和排名，驾驶水平与进攻倾向由玩家设置。模型沿用原涂装、号码和头盔。

| 阶段 | 操作 |
| --- | --- |
| 暖胎圈 | 按 `W` 出发，用 `A` 和 `D` 转向，按 `S` 制动。全程约 3.134 公里。油门会随前车距离受到限制，入弯前仍需自行减速。按 `C` 切换驾驶舱、赛道旁与跟随视角，按 `Q` 或 `E` 观察两侧。 |
| 驶入发车格 | 最后一个弯道出弯后，在直道上寻找青色框。P1、P3、P5 在左侧，P2、P4 在右侧。看屏幕下方的剩余距离和左右偏差，回正车头，轻点油门，再按 `S` 停稳。停车过头可按住 `S` 倒车，或按 `R` 退回进场直道重新驶入。 |
| 等待发车 | 所有赛车停稳后，龙门架和仪表的五盏红灯依次亮起。保持松开油门，红灯全部熄灭后再按 `W`。如果提前按住了油门，需要松开再按。 |
| 正赛 | 左上角显示名次、单圈时间和与玩家的距离。正数代表前车，负数代表后车。W11 和 RB20 在高速直道跟车且满足速度和距离条件时可以按住 `Shift` 开启 DRS。W11 还支持 `X` 操作 DAS。按 `B` 预约进站。 |
| 暂停与结算 | 按 `Esc` 暂停、调整阵容或返回自由驾驶。正赛从熄灯开始计时，起步后第一次经过起点不计作完成一圈。领先车辆完成指定圈数后，其他车辆在下一次冲线时完赛。玩家冲线后，游戏会加速计算剩余车辆的成绩。正赛成绩独立于自由驾驶的个人纪录。 |

对手会根据前车距离、弯道方向、制动距离和两侧空间选择路线。尾流会降低空气阻力，近距离并排行驶时车手会主动留出空间。不同车手的起步反应时间有差异，制动过晚可能锁胎或冲出赛道。游戏中的车手表现、DRS 条件和发车程序采用游戏参数。

### 正赛开发与检查

`grandprix.js` 管理编队、车距、停车与发车条件、对手决策、碰撞和排名。`racecars.js` 使用车库模型绘制对手与发车格，`raceui.js` 管理正赛菜单与仪表。使用下列命令更新并检查游戏。浏览器测试需要 Playwright 和 Chromium。

```sh
python3 Circuit/source/pack.py --js
python3 Circuit/source/pack.py --check
node Circuit/source/check_grandprix.cjs --sweep
node Circuit/source/check_race_browser.cjs
node Circuit/source/check_spectate.cjs
python3 Circuit/source/sync_race_compact.py
python3 Circuit/source/sync_race_compact.py --check
python3 MP421/source/release.py
python3 MP421/source/check_release.py
```

## 林间赛道

[林地环视](../Play/Grove.html)　[林间驾驶](../Play/Forest.html)　[轮胎特写](../Play/Tyres.html)　[16 组同机位对比](woodland.html)　[35 秒实机短片](previews/Forest-and-rubber.mp4)　[素材来源与制作方法](woodland.md)

![RB20 经过树荫下的直道](previews/woodland/after-RB20-chase.jpg)

林地环视提供八个固定机位。拖动鼠标或手指环视，滚动滚轮或双指缩放。按 `C` 切换机位，`R` 恢复初始角度，`H` 隐藏或显示界面。按 `O` 跟随赛车驶过附近路段，按 `Esc` 返回发车位。

林间演示从赛道约 568 米处开始。按 `C` 切换驾驶舱与跟随视角，按 `O` 返回发车位。轮胎特写支持拖动旋转和滚轮缩放，按 `C` 查看胎面和后轮，按 `P` 退出。需要查看其他车辆时可直接打开 [W11](../index.html#w11-tyre)、[F97](../index.html#f97-tyre) 或 [MP4-21](../index.html#mp421-tyre)。演示入口会保留已经保存的选车记录。

## 帧率与画质

点击右上角的帧率按钮或按 `K` 循环切换。浏览器会记住所选模式。仪表上的 FPS 表示最近约 0.72 秒内浏览器绘制的平均帧率。

| 模式 | 行驶时的表现 |
| --- | --- |
| AUTO | 默认模式。按约 160 万像素的上限渲染。帧率持续低于 50 或慢帧较多时自动切换到流畅画质，帧率稳定后恢复。 |
| FAST | 优先流畅，内部画面上限约为 92 万像素，降低远景、阴影与反射的绘制开销。适合高分屏或电脑同时运行其他图形任务的情况。 |
| FINE | 输出上限约为 318 万像素，行驶时以 60 FPS 为目标。支持的设备会启用多重采样与屏幕空间接触阴影。 |

FINE 会错开车身反射、后视镜和路面倒影的刷新时间。连续出现慢帧时，游戏会调整远处植被的细节和反射更新频率，必要时把三维场景的绘制上限调整到约 242 万或 173 万像素。画布与仪表保持原尺寸，负载下降后逐步恢复。实际帧率受设备、屏幕刷新率和其他图形任务影响。

轮胎、整车查看和林地环视会自动恢复高画质。退出时恢复驾驶设置。车辆运动继续使用每秒 120 次的固定计算步长。

### FINE 多车实测

从项目根目录运行。需要 Node.js、Playwright 和支持 WebGL 2 的 Chromium。同一台电脑上依次运行，避免测试页面争用显卡。

```sh
python3 Circuit/source/pack.py --js
python3 Circuit/source/pack.py --check
node Circuit/source/check_fine_controls.cjs
VD_MIN_FPS=60 VD_SOUND=1 VD_LOG=/tmp/vale-five.json node Circuit/source/check_fine_gp.cjs
VD_MIN_FPS=60 VD_COPIES=2 VD_DENSE=1 VD_LOG=/tmp/vale-ten.json node Circuit/source/check_fine_gp.cjs
VD_MIN_FPS=60 VD_COPIES=4 VD_DENSE=1 VD_SEAT=20 VD_VIEW=1 VD_LOG=/tmp/vale-twenty.json node Circuit/source/check_fine_gp.cjs
```

- 脚本默认让 SF-26、RB22、RB20、R26 和 W11 跑完暖胎圈、等灯和一圈正赛。随机种子默认为 42。保留仪表、自动导播、浏览器刷新和比赛物理。默认关闭声音，可通过 `VD_SOUND=1` 开启。
- `VD_MIN_FPS=60` 检查每一帧结束时最近达到一秒的连续完整帧间隔。任意一个窗口低于 60 FPS，脚本就会以失败状态退出。统计包含开场、停车、切换镜头和冲线，赛前加载耗时单独记录在 `prepareMs`。单帧耗时另见 `p95ms`、`p99ms`、`maxMs` 和 `over24ms`。
- `low1s` 取完整帧间隔的最低帧率，保留超过一秒的部分。`minPaints` 同时统计每次刷新前恰好 1000 毫秒内的最少帧数，包含起点，排除终点。两个指标均以整数微秒累计时间。即使每秒达到 60 帧，也可能有个别帧超过 16.67 毫秒。
- `VD_FIELD` 接受逗号分隔的车型代号。`VD_COPIES` 重复整组阵容，最多测试 20 辆独立计算的赛车。`VD_DENSE=1` 将赛道旁圆柱体的径向分段数从 7 和 20 分别增加到 14 和 40，球体的分段数从 9 × 6 增加到 18 × 10。额外赛车和几何细分只存在于临时测试页面，正常比赛仍为 2 至 5 辆。
- `VD_SEAT` 从 1 开始。`VD_VIEW` 的 0、1、2、4 分别对应跟随、驾驶舱、赛道旁和空中视角。指定座位的车手冲线 1.5 秒后，镜头可能继续跟随尚未完赛的车辆。每帧的 `seat` 和 `model` 记录实际跟随对象。`VD_STAGE=lights` 会在采样前加速计算暖胎圈。`VD_SECONDS` 可以限定测试时长。`VD_GAME` 可选择旧页面复测。
- `VD_LOG` 保存设备、阵容、帧间隔、赛道位置、视角、实际绘制尺寸、绘制调用和三角形数量。输出画布与实际绘制尺寸相同的帧占比记录在 `fullPercent`。脚本在检查帧率门槛前写入记录，未达标的结果也能复查。

### 赛车与赛道的绘制

- 袖子变形仍使用原来的转向、关节权重和法线计算。仅将动态法线展开为三个浮点数，避免每帧上传三分量整数法线时产生额外开销。压缩资源保持原样。
- 赛前准备赛车材质、顶点数据和投影，等待显卡完成后开始比赛。近距离使用完整对手模型。远车和倒影按投影尺寸选择几何细节，同款赛车共用静态几何数据，轮组与关节独立运动。简化索引由内嵌的 [meshoptimizer 1.3.0](source/vendor/meshoptimizer/LICENSE.md) 生成。浏览器禁止 WebAssembly 时使用原有模型。
- 树木和赛车用于投影的模型仅在绘制阴影时启用。同一辆对手赛车的投影可以合并绘制，车轮、悬架、头盔和尾翼仍按各自的位置和角度运动。远处赛车的小型金属零件也可以合并绘制。
- 进入赛道时提前准备林地阴影和头盔水滴。单人驾驶在车辆静止时准备轮胎印、换挡灯和后视镜中可见的街道材质，避免行驶中首次编译这些程序。
- 湖岸和街道按位置分区。每个镜头根据物件在画面上的宽度选择需要绘制的零件。主镜头保留近处看台的人物细节，后视镜和倒影使用简化的人物模型。
- 各个看台共用相同姿势和外形的观众模型，保留独立的服饰、肤色和动作。赛道建筑和移动船只的零件直接使用所属物体的世界矩阵。湖面倒影和主镜头共用同一帧的场景变换。
- 同步已安装的单文件游戏页面时，使用 `python3 Circuit/source/sync_race_compact.py --renderers`，再运行 `python3 Circuit/source/sync_race_compact.py --renderers --check`。该命令保留各入口的默认车型、物理参数和原有资源。

## 引擎声

[W11 座舱试听](../Audio/Previews/W11.mp3)　[RB20 座舱试听](../Audio/Previews/RB20.mp3)　[MP4-21 座舱试听](../Audio/Previews/MP421.mp3)

MP4-21、W11 和 RB20 各有一套由 Sound 生成的模拟引擎采样，均已内嵌到离线页面。X-01 使用游戏已有的 V10 声音。按住 `W` 起步，松开油门后按住 `S` 制动，可以听到连续降挡补油。按 `M` 切换声音，按 `C` 切换视角。发车前按 `V` 可以换车。

游戏按四冲程发动机每两转完成一次点火循环来计算声音。转速为 12,000 rpm 时，W11 和 RB20 的 V6 每秒点火 600 次，MP4-21 的 V8 每秒点火 800 次。音高跟随曲轴转速，油门控制加速与收油采样的比例。赛道旁视角还会根据赛车接近或远离镜头的速度调整音高。

[采样处理脚本](../Audio/prepare_engines.py)校正原始音频的转速波动，按点火周期处理循环接缝。只修改声音逻辑时，可以直接运行下文的 `pack.py --js`。重新制作采样需要 Python 3.12、NumPy 和 SciPy，导出试听需要 Playwright、Chromium 和 FFmpeg。

```sh
python3 Audio/prepare_engines.py
python3 Circuit/source/pack.py
node Circuit/source/check_engines.cjs Audio/Previews
```

试听使用游戏的物理和音频代码，输入依次为怠速 1 秒、加速 6 秒、收油 0.7 秒、制动 2.3 秒。脚本导出 WAV 文件，MP3 文件由 FFmpeg 转码。

## 进站练习

[红牛 RB20 进站练习](../Play/Pit.html)　[正常发车](../index.html)　[赛道画面对比](track.html#compare)　[进站实录](previews/RB20-pit.mp4)　[离线游戏包](../Play/RB20.zip)

![红牛 RB20 驶入维修区](previews/Box12-approach.jpg)

## 从赛道驶入车库

在支持 WebGL 2 的电脑浏览器中打开游戏。练习从最后一个弯道之后开始。按住 `W`，车辆会沿黄线驶进维修区，转向右侧车库，在 12 号工位停稳。松开油门可减速，按 `A` 或 `D` 可以接管转向。

| 位置 | 手动驾驶 | 进站辅助 |
| --- | --- | --- |
| 发车位 | 按 `V` 选择车辆，再按 `W` 起步 | 起步前按 `B` 或点击 PIT PRACTICE。再次按 `B` 返回发车位 |
| 最后一个弯道 | 出弯后靠右，沿 PIT IN 下方的黄线驶入 | 跑圈时按 `B` 预约，驶离最后一个弯道后松开转向键。距离不足时，BOX NEXT LAP 提示下一圈再进站 |
| 维修通道 | 通过限速线后沿黄线向右转入车库。想直接通过维修区，可以沿白色虚线左侧直行 | 按住 `W`，辅助驾驶控制转向和制动。按 `B` 取消预约或关闭辅助 |
| 12 号工位 | 观察左下角小地图，回正车头，在黄色框内按 `S` 停稳。需要后退时继续按住 `S` | 车辆停稳后开始换胎。左下角停车框和车库上方灯牌同时变红 |
| 维修区出口 | 绿灯亮起后按 `W`，向左转出车库，在 PIT OUT 之后沿合流标线返回赛道 | 保持油门，离开合流区后恢复手动驾驶 |

按 `C` 切换视角，按 `H` 显示或隐藏仪表。按 `Esc` 暂停时，换胎倒计时也会暂停。按 `R` 将车辆移回最近一次能够安全起步的位置，计时继续。

游戏开放了 12 号工位，其他车库仍保留门和墙体碰撞。七辆车都可以进站。通道限速 60 km/h，车库内限速 30 km/h，换胎用时 3.4 秒。这些数值用于游戏体验。换胎包括举升、拆装车轮、气动扳手声音和灯号变化。轮胎上的磨痕用于表现橡胶表面。游戏没有轮胎磨损、油量或损伤结算。

[维修墙视角](previews/Box12-side.jpg)　[驾驶舱视角](previews/Box12-driver.jpg)　[换胎画面](previews/Box12-service.jpg)　[绿灯放行](previews/Box12-exit.jpg)

## 赛道与场景

[Blender 工程](ValeDourado.blend) 内嵌贴图，场景使用米为单位。赛道长约 3.134 公里，保留原有路线和起伏。发车位放置 W11。维修区包含静态待命的技师与备用轮。换胎动作、机械音效和实时仪表由浏览器游戏驱动。

| 相机 | 画面 |
| --- | --- |
| A · H | [山谷全景](previews/ValeDourado.png) · [赛道俯视图](previews/Track-plan.png) |
| B · C | [驾驶舱](previews/W11-driver.png) · [发车位](previews/W11-grid.png) |
| D · I | [维修通道](previews/Pit-lane.png) · [车队驻地](previews/Paddock.png) |
| E · F · G | [山村](previews/Vila-da-Serra.png) · [湖面与大桥](previews/Lago.png) · [岩壁弯道](previews/Pedra-Branca.png) |
| J · K | [12 号工位](previews/Box-12.png) · [进站入口](previews/Pit-entry.png) |
| L · M · N | [林间左弯](previews/Bosque.png) · [树冠下的光斑](previews/Canopy.png) · [树根与蕨叶](previews/Forest-floor.png) |
| O · P | [林下蕨丛](previews/Fern-bank.png) · [覆苔树桩](previews/Mossy-stump.png) |

[红牛 RB20 驾驶舱完整一圈](../RB20/previews/RB20-onboard.mp4)　[W11 驾驶舱完整一圈](previews/W11-onboard.mp4)

## 修改与检查

在项目根目录执行命令。游戏入口已包含代码和资源。编辑 `Circuit/source` 下的 JavaScript 文件后，使用 `pack.py` 更新 `index.html`。使用 `MP421/source/release.py` 可以把同一份赛道和全部车型同步到三个车型的独立入口及四份离线游戏包。

```sh
python3 Circuit/source/pack.py --js
python3 Circuit/source/pack.py --check
node Circuit/source/check_pit.cjs --sweep
node Circuit/source/check_woodland.cjs
node Circuit/source/check_details.cjs
node Circuit/source/check_performance.cjs
node Circuit/source/check_fine_controls.cjs
VD_CAR=rb20 VD_VIEW=0,1,2 VD_LOG=/tmp/vale-fine.json node Circuit/source/check_fine.cjs
python3 MP421/source/release.py
python3 MP421/source/check_release.py
node Circuit/source/check_pit_browser.cjs --release
```

- `pitroute.js` 保存车库位置、标线、进站条件、限速和辅助驾驶逻辑。沿起终点直道前进为正方向，右侧为正横向距离。
- `dynamics.js` 负责固定时间步长车辆运动、车库门柱和分隔墙碰撞、计时与位置恢复。
- `workshop.js` 和 `pitlane.js` 构建车库、标线、设备和灯牌。`pitcrew.js` 根据当前车辆的轮毂位置驱动技师和车轮。
- `pitmap.js` 绘制维修通道小地图，`camera.js` 控制视角，`acoustics.js` 生成音效。
- `sunlight.js`、`lighting.js`、`road.js`、`surfaces.js`、`trees.js` 和 `optics.js` 处理远近阴影、区域光照、湿路面反射、地面、植被与镜头。
- 运行浏览器检查需要 Node.js、Playwright 和支持 WebGL 2 的 Chromium。可以通过环境变量 `VD_CHROMIUM` 指定浏览器。导出场景还需要 `sharp`。录制视频需要 FFmpeg。
- `check_fine.cjs` 在 FINE 下按实际时间行驶，默认使用 1512 × 945 的窗口和两倍像素密度。视角编号 0、1、2 分别对应跟随、驾驶舱和赛道旁。结果包含整圈平均帧率、最慢一秒的帧率和结束位置、每 100 米的均值、慢帧数量和原分辨率占比。设置 `VD_MIN_FPS=60` 可检查从发车开始的每个滚动一秒窗口，设置 `VD_PIT=1` 可测进站练习。

以下命令使用临时目录生成可编辑的赛道工程和新的进站录像。Blender 路径可按本机安装位置修改。

```sh
set -eu
BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
WORK="$(mktemp -d)"
node Circuit/source/export.cjs "$WORK"
VD_BLEND="$WORK/ValeDourado.blend" "$BLENDER" -b --factory-startup W11/W11.blend --python-exit-code 7 -P Circuit/source/build_scene.py -- "$WORK"
"$BLENDER" -b --factory-startup "$WORK/ValeDourado.blend" --python-exit-code 7 -P Circuit/source/check_scene.py
VD_OUTPUT="$WORK/previews" VD_VIEWS=JKLMNOP "$BLENDER" -b --factory-startup "$WORK/ValeDourado.blend" --python-exit-code 7 -P Circuit/source/gallery.py
VD_PIT=1 node Circuit/source/onboard.cjs "$WORK/RB20-pit.mp4"
```
