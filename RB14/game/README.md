# 2018 Red Bull RB14 · Vale Dourado

[实机截图与帧率曲线](report.html)　[独立图集](../index.html)　[实车对照](../compare.html)　[车库](../../Garage/index.html)　[步行展厅](../../Hall/index.html)　[赛车来源与许可](../sources.html)

| 车手 | 发车位 | 第一人称 | 双车正赛 | 双车观赛 | 进站练习 | Karussell | 独立文件 |
|---|---|---|---|---|---|---|---|
| Daniel Ricciardo · 3 | [迷彩版](../../index.html#rb14d) | [驾驶舱](../../index.html#rb14d-cockpit) | [驾驶](../../index.html#rb14d-race) | [观赛](../../index.html#rb14d-spectate) | [换胎](../../index.html#rb14d-pit) | [回转弯](../../Play/Karussell.html#rb14d) | [RB14D.html](../../Play/RB14D.html) |
| Max Verstappen · 33 | [赛季版](../../index.html#rb14) | [驾驶舱](../../index.html#rb14-cockpit) | [驾驶](../../index.html#rb14-race) | [观赛](../../index.html#rb14-spectate) | [换胎](../../index.html#rb14-pit) | [回转弯](../../Play/Karussell.html#rb14) | [RB14.html](../../Play/RB14.html) |

使用近期支持 WebGL 2 和 DecompressionStream 的桌面浏览器打开文件。两个独立 HTML 均包含 Vale Dourado 和全部 14 辆赛车。默认进入所选赛车的摄影棚，按 P 返回发车位。也可在文件名后面添加 `#cockpit`、`#race`、`#spectate` 或 `#grid`。

[完整离线包](../../Play/RB14.zip) 内含主赛道、14 辆赛车、展厅、车库、Karussell 练习路段与署名。请完整解压后打开 `Garage/index.html`。包内 `Play/RB14D.html`、`Play/RB14.html`、`Play/RB14-Race.html`、`Play/RB14-TV.html` 引用同目录结构中的共用资源。单独复制文件时使用上表内嵌数据的独立 HTML。分发时保留署名，W14 和 E20 的许可限制非商业用途，并要求改编内容以相同方式共享。详见 [CREDITS.md](../CREDITS.md)。

## 驾驶操作

| 按键 | 功能 |
|---|---|
| W、S、A、D | 加速、制动、向左和向右转向，支持方向键。自动升降挡 |
| Shift | 直线行驶达到 120 km/h，保持足够油门并按住按键，后翼 DRS 开启。松开按键、收油、转向或制动后关闭 |
| X | 请求电机助推，受速度、油门、剩余电量和本圈可用能量限制 |
| C、Q、E | 切换机位，驾驶舱内向左或向右观察 |
| Z | 按住查看仪表，同时按 Q 或 E 查看对应手部 |
| J、V、U | 发车位设置比赛、切换车辆、进入 Karussell。后者需要完整游戏目录 |
| B、O、R | 请求进站、查看或退出自动驾驶、重新开始 |
| P、L、G | 查看赛车、切换摄影棚灯光、查看后翼。查看时按住 Shift 检查 DRS |
| 数字键、O | 观战时切换目标车辆、启用或关闭自动导播 |
| Esc、H、K | 暂停或返回、切换界面、切换画质 |

双车入口使用 3 号与 33 号各一辆、默认一圈。车手与涂装分别预设为 Ricciardo 与 Verstappen。可以继续在比赛面板调整车手、车位、圈数和参赛车辆。常规比赛支持最多五辆车，包括同一车型的多辆实例。两版各自保存单圈纪录，驾驶性能相同。

## 物理参数与实车依据

[车队资料](https://www.redbullracing.com/int-en/cars/rb14)列出 1.6 L V6 涡轮混合动力、15,000 rpm 和约 900 hp。[2018 年 FIA 技术规则](https://www.fia.com/sites/default/files/1-2018_technical_regulations_2017-12-19_0.pdf)第 4 条规定最低质量及前后轴荷，第 5 条和附录中的能量流图给出动力单元限制。轴距参考 [Motorsport 的实车尺寸分析](https://www.motorsport.com/f1/news/revealed-how-wheelbase-rake-of-f1s-top-teams-compare/3174238/)，前后轮胎规格参考 [Ultimatecarpage 的 RB14 资料](https://www.ultimatecarpage.com/spec/7044/Red-Bull-Racing-RB14-Tag-Heuer.html)。

| 项目 | 游戏标定 |
|---|---|
| 质量与静态轴荷 | 含驾驶员 733 kg，前后轴约 46% 与 54%。质心位于轴距中点后方 142 mm |
| 轴距与轮距 | 轴距 3,550 mm，前轮距 1,695 mm，后轮距 1,595 mm。原点位于两轴中间的地面 |
| 碰撞范围 | 根据模型约 5.387 m × 2.001 m 的外包尺寸构造圆角碰撞体，中心向前偏移 255.346 mm。车轮按前后各自的轮距采样路面 |
| 轮组 | 13 英寸轮毂，前 305/670、后 405/670。两车均用光头胎，3 号白色标识，33 号黄色标识 |
| 动力与换挡 | 内燃机扭矩曲线的峰值功率约 551 kW。八个前进挡，终传比 4.15，全油门目标升挡转速约 12,550 rpm |
| 能量管理 | 自动电机助推最高 84 kW，X 请求最高 120 kW。每圈由电池部署上限 4 MJ，制动动能回收上限 2 MJ。仪表净功率另计模拟的热能回收。正赛静止发车后到达 100 km/h 才解除电机助推限制 |
| DRS 与尾流 | 后翼完全开启时，模型中的阻力项减少 16.2%，下压力项减少 13.2%。正赛沿用游戏的前车间距与道路曲率判断，尾流越强，阻力和下压力越低 |

质量分布、扭矩曲线、齿比、风阻、下压力、尾流强度、制动力和橡胶抓地均为游戏标定值。项目没有使用车队遥测或风洞数据，燃油消耗和逐场调校差异未单独模拟。正赛 DRS 区域由游戏实时判断，物理层按 120 Hz 计算。

[两车物理记录](../checks/game/physics.json)包含各次升挡速度、助推与回收、单圈、尾流和五组比赛。两车在单人发车位全油门、按住 Shift 和 X 时，0 至 100 km/h 用时 2.800 秒，0 至 200 km/h 用时 5.642 秒，随后制动至停车约 71.58 米。自动驾驶计时圈为 63.003 秒，最高 269.51 km/h，使用一至七挡。单独的高速测试在约 292.79 km/h 验证七挡升八挡。这组数据只描述游戏表现。

## 机械动画与视野

- `vehicle.js` 将四个转向立柱、各轮旋转轴和可拆卸轮组分层。前轮使用阿克曼转向关系，左右轮转速随横摆调整。卡钳保留在立柱上，制动盘随轴转动。进站时仅移走轮胎和轮毂。查看[换胎记录](../checks/game/pit.json)。
- 27 根可动连杆的两个端点来自 [links.json](../source/links.json)。内端随车身，外端随立柱或后翼，图形系统沿杆轴调整长度以保持连接。悬挂使用游戏的俯仰、侧倾、升沉和路面模型，未独立求解所有杆件受力。
- 后翼铰链位于 `(0, 0.9598, 2.239)` 米，仅上翼片绕 X 轴转动 0.625 弧度。中线右侧 224 mm 处的[截面最小间隙](../checks/drs.json)由 11.648 mm 增至 64.335 mm。前翼固定。按[当年方向盘资料](https://f1i.com/magazine/magazine-technical/322525-tech-f1i-mexico-a-look-at-the-work-place-of-max-verstappen.html/2)，DRS 使用方向盘背面的拨片。换挡时右手食指优先操作换挡拨片。
- `flex.js` 处理轮胎接地压缩、侧壁形变、旋转模糊、路面水膜与手指动作，`display.js` 按车辆分别绘制 LCD。屏幕实时显示车手、车速、挡位、转速、圈数、圈时、DRS、制动分配和电量。换挡灯由 15 个独立发光网格显示。
- 默认车载眼点为 `(0, 0.790, -0.238)` 米。相对 Blender 仪表特写机位向后移动 48 mm、上移 11 mm，正赛再向后移动 28 mm，便于同时看到后视镜、方向盘和赛道。保留 Halo 遮挡。视角随车速、纵横向加速度与颠簸轻微变化。详见[驾驶舱说明](../crew/README.md)。

## 实时资产与性能

| 资产 | 3 号迷彩版 | 33 号赛季版 |
|---|---:|---:|
| 近景三角面 | 761,290 | 761,223 |
| 中景三角面 | 308,590 | 309,637 |
| 远景三角面 | 110,907 | 110,647 |
| 材质数量 | 56 | 59 |
| 车身和运动组件合并前的批次 | 311 | 315 |
| 合并后的网格批次 | 160 | 163 |
| 单车纹理估算，含多级纹理 | 336.9 MiB | 341.7 MiB |

摄影棚与 FINE 驾驶舱使用最高精度，正常追车使用中等精度，超过 16 米的赛道机位、后视镜和对手使用低精度。导播切换所跟随的车辆时，当前目标使用玩家精度。正式比赛中的网格批次还会受视锥裁剪、阴影、后视镜与多次渲染影响。

[资源核验](../checks/game/data.json)对照两份 GLB，逐级验证顶点、三角形索引、连杆端点、材质和轮胎标识。两车共用 154 组顶点坐标和 20 张贴图。三个脚本合计约 29.90 MiB。迷彩侧面主贴图在游戏中保留 6144 × 3072 像素，赛季版车漆与标识保留最高 4096 像素。车漆、贴花和胎壁标识使用无损 WebP。两车合计 43 张独立纹理，按 RGBA8 与全套多级纹理估算约 596.7 MiB。该估算不含实时仪表、渲染目标、赛道、其他车型或浏览器内部缓存。

[单文件离线测试](../checks/game/single-browser.json)逐一将 HTML 移到空目录，关闭网络后验证摄影棚、实际驾驶、DRS、许可页面以及两车正赛和观赛。各单文件约 481.16 MiB，包含其他车型和赛道资源。文件较大，读取、解压和首次着色器编译需要时间。浏览器进程树每约 430 ms 采样一次常驻内存，各进程可能重复计算共享页，采样不能代表完整 GPU 占用或瞬时峰值。

[比赛与观赛检查](../checks/game/race.json)使用受控的画面调度，在截图之间连续推进 120 Hz 比赛逻辑。两次测试均由 3 号、33 号、RB22、SF-26 和 W11 五辆赛车完赛。赛车驾驶、灯光、拨片、转向、后视镜与 DRS 的实时键盘记录分别见 [3 号](../checks/game/rb14d-drive.json) 和 [33 号](../checks/game/rb14-drive.json)。

[帧率曲线](report.html#timing)单独使用实际浏览器绘制节奏。每帧按项目原有算法统计覆盖最近一秒的完整帧间隔，时间窗包含卡顿和超过一秒的边界部分。任何低于 60 FPS 的窗口都会计入表中。曲线每 0.3 秒保留局部最低和最高值，完整记录保留所有帧时间、机位、渲染尺寸、绘制次数和浏览器调度延迟。

## 从项目根目录重建

依赖 Python 3.12、Node.js、npm、Playwright Chromium 和项目完整资源。使用 [RB14 说明](../README.md) 中的 Python 环境。已有可用 GLB 时可直接从实时资源转换开始。

```sh
npm ci --prefix RB14/game
export NODE_PATH="$PWD/RB14/game/node_modules"
RB14/.venv/bin/python RB14/game/prepare.py
node RB14/game/pack.cjs
RB14/.venv/bin/python RB14/game/install.py --publish
RB14/.venv/bin/python RB14/game/install.py --check
RB14/.venv/bin/python Circuit/source/pack.py --check
RB14/.venv/bin/python RB14/game/karussell.py --publish
RB14/.venv/bin/python RB14/game/audit.py
node RB14/source/studio-build.cjs
```

`prepare.py` 读取已烘焙变换的 GLB，按关节与材质划分，顶点法线两侧各采样 64 条遮蔽射线。`pack.cjs` 使用 meshoptimizer 生成三档索引，打包位置、法线、纹理坐标和遮蔽，按内容摘要将完全一致的数据保存到 `Garage/data/rb14_shared.js`。两个专属文件分别为 `rb14_03.js` 和 `rb14_33.js`。

`install.py` 默认生成临时预览 `.rb14-preview.html`，加 `--publish` 后更新根目录游戏与三份资产。游戏代码由 `Circuit/source/game_script.py` 组装。复用 RB22 的摄影棚灯光与手臂求解方法，车辆、后翼、转向、轮组与驾驶舱参数使用 RB14 数据。`karussell.py` 先在临时目录中读取并验证现有练习路段，检查文件修改时间和摘要后仅更新车辆目录、接地点及生成文件。两个脚本都检查并发改动。

```sh
node RB14/game/physics.cjs
node Circuit/source/check_grandprix.cjs --sweep
node Circuit/source/check_pit.cjs
node Circuit/source/check_fine_controls.cjs
node Circuit/source/check_spectate.cjs
node Circuit/source/check_race_browser.cjs
VD_REPORT="$PWD/RB14/checks/game/gallery.json" node RB14/game/gallery.cjs
node RB14/game/drive.cjs
node RB14/game/pit.cjs
node RB14/game/race.cjs
node RB14/game/section.cjs
RB14/.venv/bin/python RB14/game/performance.py race rb14d rb14
```

浏览器检查使用 Playwright 自带的 Chromium，也可在运行前将 `VD_CHROMIUM` 指向现有浏览器可执行文件。性能检查使用 `Circuit/source/check_fine_gp.cjs` 与 `solo.cjs`，每次只运行一个场景。五车观赛从发车位、暖胎圈、熄灯开始，一直记录到全部车辆完成正赛。单车由 O 键启动游戏自带示范驾驶。默认窗口为 1512 × 945 CSS 像素，设备像素比为 2。要保留其他窗口尺寸的独立记录，可传入 `--width 1280 --height 720 --dpr 1 --suffix=-720`。

## 离线发行与核验

生成完整离线包前需准备好展厅全部图片、车库预览和 Karussell 游戏数据。独立 HTML 与 ZIP 具有不同的目录结构和装载方式。ZIP 会将两条赛道完全相同的资源合并，仅存储一次。原始参考摄影、模型源文件和建模工具留在工程目录。

```sh
RB14/.venv/bin/python RB14/game/standalone.py
node RB14/game/offline.cjs
RB14/.venv/bin/python RB14/game/release.py
RB14/.venv/bin/python RB14/game/release.py --check
export VD_ROOT="$PWD/RB14/work/game/unpacked"
export VD_SHOTS="$PWD/RB14/work/game/zip-shots"
RB14/.venv/bin/python -m zipfile -e Play/RB14.zip "$VD_ROOT"
VD_ARCHIVE=1 node RB14/game/offline.cjs
VD_REPORT="$PWD/RB14/checks/game/archive-section.json" node RB14/game/section.cjs
node RB14/game/distribution.cjs
unset VD_ROOT VD_SHOTS
RB14/.venv/bin/python RB14/game/report.py --complete
node RB14/game/distribution.cjs --report
RB14/.venv/bin/python RB14/game/report.py --complete --check
```

ZIP 内的 `SHA256SUMS` 包含每个分发文件的摘要。外层校验文件为 [RB14.zip.sha256](../../Play/RB14.zip.sha256)。独立 HTML 摘要见 [standalone.json](../checks/game/standalone.json)。所有发布脚本只写入本地项目。
