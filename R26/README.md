# Audi R26 · 2026

[驾驶柏林发布版](../Play/R26.html)　[驾驶 27 号车](../Play/R26-27.html)　[驾驶说明](game/README.md)　[离线驾驶包](../Play/R26.zip)

[离线三维展厅](Showroom.html)　[照片滑动对照](compare.html)　[柏林发布版 Blender](R26.blend)　[27 号车 Blender](R26-27.blend)

![Audi R26 柏林发布版](previews/Premiere.png)

| 版本 | 可编辑工程 | 独立 GLB | 车身长度 | 嵌入图像 | GLB 三角面 |
| --- | --- | --- | ---: | ---: | ---: |
| 柏林发布版 | [R26.blend](R26.blend) | [R26.glb](R26.glb) | 5.383 米 | 39 | 1,007,079 |
| Nico Hülkenberg 27 号 | [R26-27.blend](R26-27.blend) | [R26-27.glb](R26-27.glb) | 5.415 米 | 31 | 658,355 |

两款模型都采用 3.40 米轴距和 1.90 米车宽。长度和高度根据模型静止时的外包尺寸计算。两车的车身、进气口、翼片和标识不同。27 号车沿用了共享模型所表现的赛季外观，没有指定单场大奖赛。

## 查看细节

双击 `Showroom.html` 可以断网使用。页面内嵌两个 GLB 和 32 张渲染图。初始界面显示 Blender Cycles 渲染。点击图片可以放大，再次点击恢复原比例。滚轮可以连续缩放，放大后可以拖动画面。点击「查看 3D」进入实时查看，需要支持 WebGL 2 和 DecompressionStream 的桌面浏览器。首次读取高精度模型可能需要数秒。

| 操作 | 功能 |
| --- | --- |
| 1、2 | 切换柏林发布版和 27 号车 |
| 左右方向键 | 切换 16 个机位 |
| V | 切换静态渲染和实时三维模型 |
| 鼠标左键、右键、滚轮 | 三维模式下旋转、平移、缩放 |
| T | 三维模式下调节前轮、车轮和主动翼片 |
| R、H、F | 恢复机位、隐藏或显示界面、切换全屏 |

[发布版低机位](previews/Stage.png) · [俯视](previews/Plan.png) · [侧面](previews/Profile.png) · [正面](previews/Front.png) · [前翼](previews/Blade.png) · [鼻锥](previews/Nose.png) · [侧箱入口](previews/Inlet.png) · [Halo](previews/Halo.png) · [发动机盖](previews/Intake.png) · [轮组](previews/Wheel.png) · [驾驶舱](previews/Cockpit.png) · [方向盘](previews/HUD.png) · [车尾](previews/Rear.png) · [排气及扩散器](previews/Diffuser.png)

![27 号车](previews/27/Berlin.png)

[27 号车低机位](previews/27/Stage.png) · [正侧面](previews/27/Profile.png) · [俯视](previews/27/Plan.png) · [前翼](previews/27/Blade.png) · [侧箱](previews/27/Inlet.png) · [车手视角](previews/27/Pilot.png) · [方向盘](previews/27/HUD.png) · [尾翼](previews/27/Wing.png)

## 编辑 Blender 工程

工程使用 Blender 5.2.3 LTS 制作，外部图像全部打包。直接打开任一工程即可编辑，渲染不需要额外插件。物体坐标使用米，Blender 中车头指向 +Y，向上为 +Z，地面高度为 0。GLB 的车头指向 −Z，向上为 +Y。

在大纲视图的 `00  •  Moving assemblies` 集合选择 `R26`，打开物体属性中的「自定义属性」。这些属性可以插入关键帧。

| 属性 | 用途 |
| --- | --- |
| Steer | 前轮转向角，向右为正。范围 ±18°。方向盘和转向节同步转动 |
| Roll | 前进时的车轮累计转角。左右轮圈、轮胎和锁母随轮轴转动 |
| Aero | 0 至 1 之间调节前后翼片的展示姿态 |
| Rain | 车尾安全灯发光强度 |
| Display | 方向盘静态示例仪表的背光强度 |

工程包含 30 个相机，默认使用 Premiere。选中集合 91 中的相机，按 Ctrl 和小键盘 0 可以切换，按 F12 渲染。相机自定义属性 `Aspect ratio` 给出各机位设计宽高比。附带渲染脚本会自动采用对应比例。集合 90 至 92 包含摄影棚灯光、相机和地面。GLB 仅包含赛车和转轴层级，灯光、地面和 Blender 驱动器保存在工程里。浏览器中的控制由展厅代码实现。

## 参考与改编

[Dave Love SketchFab 的 2026 Audi R26](https://sketchfab.com/3d-models/2026-audi-r26-32bf228264b047669b100b0f1b8769ac) 采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原作者、模型链接、许可、原文件来源和 SHA-256 见 [CREDITS.md](source/assets/CREDITS.md)。两个工程的文本数据和 GLB 的根节点也保留了署名。继续分享改编作品时请保留作者署名、原作链接、许可链接和改动说明。商标用于辨认赛车及相关品牌。

- 柏林发布版参照 [F1 发布会图集](https://www.formula1.com/en/latest/article/gallery-all-the-angles-of-audis-2026-f1-car.4i5FnqGOoH5jo67PRpyEud) 重建鼻锥、单体壳外形、三层前翼、进气道、侧箱、发动机盖、进气口和顶部相机。按照片重绘钛银、橙红和黑色分区及主要标识。采用共享模型的轮圈、悬架、底板、Halo、驾驶舱组件、尾翼和传动结构，按展示车车身调整衔接。
- 27 号车采用原始 GLB 的全精度几何和高分辨率贴图。保留比赛版特有的侧箱、前翼、车号和赞助标识。原文件按材质合并的网格已经按几何连接和运动关系拆分。
- 两款车均重做胎壁、胎面、轮胎磨耗孔、中央锁母、部分制动结构、尾灯、排气口、仪表和材质。部分网格工具和表面纹理沿用项目的 RB20、W11 制作资源。前后轮、方向盘和主动翼片配置了可编辑转轴。展厅使用 Three.js，许可随页面内嵌。
- [奥迪官方摄影棚图集](https://www.audi.com/en/images/album/audi-r26-studio-images-3142) 补充了底板、车尾、轮组和驾驶舱的观察角度。[奥迪技术资料第 14 页](https://uploads.audi.com/system/production/uploaded_files/40509/file/fc85bc1cc580e8e717b721aebafd330485f6b352/261101_BasicInfo_Audi_F1_EN.pdf#page=14) 提供 2026 年车身尺寸依据。[倍耐力 2026 年轮胎发布资料](https://press.pirelli.com/pirelli-reveals-2026-f1-tyres-a-fresh-logo-design-and-new-compounds) 用于核对轮圈规格和轮胎标记。

发布会照片仅有有限角度。两套模型均为外观复原，未使用奥迪工程图。侧箱曲率、前翼外缘、底板内部、紧固件和涂装细节存在估算。进气道和排气结构以可见部分为主。仪表数值、翼片行程和转向关系仅供展示。游戏版采用独立的运行时控制和实时仪表，详见[驾驶说明](game/README.md)。

## 验证和重建

[工程检查结果](checks/check.log)　[轮胎间隙检查](checks/clearance.log)　[glTF Validator 结果](checks/gltf.log)　[重建说明](source/BUILD.md)

使用禁用自动脚本的 Blender 进程分别打开两份工程，检查内嵌图像、轮心位置、轮胎接地、成组控制和整车机位画幅。对 13 个转向位置分别检查前轮胎面、胎壁与固定车身网格之间的交叠。该检查不涵盖完整机械运动、装配公差或车辆动力学。两个 GLB 均通过 Khronos glTF Validator 检查，错误和警告均为 0。检查器另有未使用属性和图像尺寸的信息提示。

[GLB 重新导入 Blender](checks/glb-import.log)　[独立重建比对](checks/rebuild.log)　[展厅断网检查](checks/showroom.log)　[官方照片对照检查](checks/compare.log)
