# MCL40 · 赛道组图制作记录

2026-12-27 · Codex · 时间均为 UTC

## 边界

增加两张 16∶9 的赛道静帧，使用交付的 MCL40.blend、车体贴图和既有运动驱动。独立场景临时追加到 Blender 内存，不另存主工程，不改 GLB、原件或其他车型。此记录保留新增图片的构图与低采样取景。整车、导出与正式浏览器复测另见 [验证报告](../verification.md)。

- **Apex** 为晴空下的弯心跟拍，路面、红白锯齿路肩、抛光护轨、防护网、阶梯座椅与伞形悬挑看台均为几何。使用作者原车的实际分色和活动结构。
- **Afterglow** 为入夜的维修通道，检修席、卷门、灯带、包厢、道牙和排水槽组成环境，路面使用分区湿膜、噪声微法线和高低粗糙度变化。
- 机位、建筑、地面、行驶速度及光照均为艺术设计。参考 [中国站排位照](../reference/China-Q-Liauzh.jpg) 与 [一练照](../reference/China-FP1-Liauzh.jpg) 的尺度、车身反光与轮胎拖影。未声称是上海国际赛车场精确重建。使用原模型和程序几何，不含驾驶者、人物照片、外部人声、音乐及第三方赛道贴图。授权见 [CREDITS.md](../CREDITS.md)。
- 车辆保持静止于追踪机架，使用 Cycles 原生快门采样。弯心的全景物绕后轴切点所在半径 76 m 的圆心转动，维修通道景物沿行驶反方向移动。车轮转角与曝光内相对位移共用同一速度，半径按 0.354 m 取值。每张图只有一次实际曝光，未用平面运动滤镜叠加。

## 操作

| UTC | 工具与用途 | 结果 |
| --- | --- | --- |
| 04:49 | 工具清单，PowerShell 读 AUDIT、PROMPT、source/shanghai_light.py、render.py、stage.py 和 rig.py；FFmpeg 管道查看既有实拍和排位、一练、正后输出 | 未接入 sequential-thinking、shrimp-task-manager、code-index 和 exa，沿用本车型本地资料与主任务的清单。选择 +Y 行驶、Z 朝上的 Blender 本地坐标 |
| 04:50–04:54 | apply_patch 写入 source/circuit_stills.py，collaboration.send_message 协调机位、内存与正式输出 | 用同一投影约定、控制器、Cycles 输出和受控流程扩展摄制场景，未启动额外 GPU 作业 |
| 04:55–04:57 | Get-CimInstance 检查共享内存，Blender 5.3.1 Cycles CPU 双线程，view_image 查看 work/circuit/look1AApex.png、look1NAfterglow.png | 768 × 432，每张 6 个样本。首版阳光过亮，维修区灯具在湿路上泛白，工位层次不足 |
| 04:57–04:58 | apply_patch 调整晴天的照度、曝光、相机视角，Blender CPU，view_image 查看 work/circuit/look2AApex.png | 864 × 486，6 个样本，渲染 36.61 秒。保留蓝天与挑篷亮暗分界，恢复木瓜橙细节和轮胎接地暗部，采用此机位 |
| 04:58 | apply_patch 在开放工位加入屏幕、工具柜及线缆，调低夜景相机和照度，关闭补光灯的镜面重复反射 | 数字灯带仍为几何，车体按原始光线追踪显示，另以定向红灯照亮雨灯后的水膜 |
| 04:58–05:00 | Blender CPU，view_image 查看 work/circuit/look2NAfterglow.png，PowerShell 阅读 source/rig.py、source/lighting_clusters.py 与 CREDITS.md | 864 × 486，7 个样本，渲染 40.06 秒。路面水膜的镜像、暖色工位与冷色卷门分开，保留车尾警示灯在地面的反射。采用此版 |
| 05:00 | collaboration.send_message 移交两个机位和正式拍摄命令，PowerShell 追加记录 | 两次修订合计四张低清构图稿，已释放 Blender 进程。仅作本轮拍摄准备，正式出片由主任务串行调度 |

## 拍摄参数

| 机位及成片 | 光学与景深 | 跟拍运动 |
| --- | --- | --- |
| [Apex.png](../renders/circuit/Apex.png) | 54.36 mm，f/7.14，对焦约 7.27 m | 170.28 km/h，1/84 秒，轮胎在曝光中转动约 91.14°。前轮向弯心转约 2.45°，内外侧按已有转向驱动分别求角 |
| [Afterglow.png](../renders/circuit/Afterglow.png) | 56.38 mm，f/8.22，对焦约 7.14 m | 75.24 km/h，1/62 秒，轮胎在曝光中转动约 54.56°。雨灯通道开启，轮迹区与两侧采用不同粗糙度 |

晴天采用阴影道牙与车漆高光对照。入夜采用冷色顶灯、橙色工位与水膜中的倒影。两张都保持原车 AERO=0 的弯道设定，未模拟赛事实际开放规则。采用图像传感器跟随车身的理想追拍，省略相机振动、悬挂压缩和胎面变形。湿地是雨后维修区的局部积水，没有正在落下的雨或 CFD 水雾。

## 素材署名

[2026 McLaren MCL40](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7) 由 Dave Love SketchFab 制作，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用和改编。原作修改、Liauzh 对照摄影的来源与图像发布条款均见 [CREDITS.md](../CREDITS.md)。Codex 于 2026-12-27 在这辆改编车周围搭设原创弯道和维修区，并用 Blender 5.3.1 / Cycles 做镜头、跟拍和照明。保留原车及赞助标识，各商标权利归属不变。


## 正式输出示例

从 MCL40 目录执行。每个镜头都以新进程读取同一原生工程，避免残留前一个场景的全局状态。环境变量 CYCLES_BACKEND 请按本机实际后端选取 CPU、OPTIX 或 CUDA。选中 GPU 后仍由 Blender 驱动控制取样，程序本身不写入用户偏好。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$env:CYCLES_BACKEND = 'OPTIX'
$env:DEST = 'renders/circuit'
$env:SPP = '128'
$env:THRESHOLD = '.010'
$env:REUSE = '0'
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
foreach ($name in @('PREFIX','EXPOSURE','TRANSFORM','LOOK','SMALL','WHEEL_ONLY')) {
    [Environment]::SetEnvironmentVariable($name, $null, 'Process')
}
foreach ($shot in @('Apex:4096','Afterglow:4096')) {
    & $blender -b --factory-startup --disable-autoexec MCL40.blend -t 4 --python-exit-code 1 -P source/circuit_stills.py -- $shot
    if ($LASTEXITCODE -ne 0) { throw "Blender 拍摄失败 $shot" }
}
```

相机宽度由冒号后的像素值决定，高度保持 16∶9。使用既有 source/render.py 的 PNG 输出、降噪、采样和后端选项。CYCLES_BACKEND 未设时按 CPU 运行。

低清预览沿用上述命令。将后端改为 CPU，线程参数改为 -t 2，DEST 改为 work/circuit，THRESHOLD 改为 .035。白天镜头用 SPP=6，PREFIX=look2A，Apex:864。入夜镜头用 SPP=7，PREFIX=look2N，Afterglow:864。预览会记录 Blender 5.3.1 的 World.use_nodes 与 Material.use_nodes 弃用提醒，当前工程仍正常渲染。

## 双机位跟拍工程

2026-12-27 · Codex · 06:02–06:18 UTC

[晴天弯道](../MCL40-Apex.blend)和[雨后维修区](../MCL40-Afterglow.blend)各包含 120 帧，3840 × 2160，24 fps。摄影机的第 61 帧切镜。场地的路面、看台、车库及灯光沿车架的相对位置运动。车内无驾驶员，未模拟雨滴和流体。环境、速度、转速和音色按作品设计。

| 成片帧 | 镜头 | 快门 | 画面 |
| --- | --- | --- | --- |
| 0–59 | 弯心跟拍 | 1/84 秒 | 晴天从左前方绕向侧面，太阳和云层随弯道方向变化 |
| 60–119 | 掠过侧箱 | 1/172 秒 | 从前胎近景移到侧箱和后轮 |
| 120–179 | 雨后出站 | 1/62 秒 | 贴近地面，从右前方向侧面移动 |
| 180–239 | 尾灯追视 | 1/62 秒 | 摄影机沿后轮外侧退向排气和雨灯 |

第一段用 76 米弯道半径。后轴中心速度由 43.4 m/s 变到 47.4 m/s，五秒路程为 227 米。每只车轮按实际转轴位置到弯心的距离换算滚动角。第二段直行，速度从 18.0 m/s 增至 20.9 m/s，路程 97.25 米。材质以湿膜分区和灯光反射表现潮湿表面。按同一函数合成了[立体声母带](../renders/film/MCL40-Circuit.wav)，在两份工程中分别从第 0、120 帧开始截取。

### 试制与修正

1. 06:02–06:07　在 work/circuit 制作两份试用工程，补足看台与路肩的移动范围。CPU 先拍 12 张 480 像素宽小样，检查遮挡、速度和切点。
2. 06:07–06:11　缩短侧箱镜头的快门以提高可读性，降低湿地反光，保留轮胎拖影。回读发现默认平滑曲线使起止点快门范围内的轮速偏高约 26%。改为明确的线性插值，核对弯道第一帧后左、右轮速度约 42.980 与 43.820 m/s。
3. 06:11–06:15　重拍 8 个关键画幅，用同一段局部帧序和总编号测试断点续渲。合并到 [circuit_stills.py](../source/circuit_stills.py) 后，用正式母版重新生成并打包两份原生工程和声音。
4. 06:16–06:18　[正式晴天回读](../checks/cinema/circuit-Apex.json)和[正式湿地回读](../checks/cinema/circuit-Afterglow.json)覆盖 240 帧和 480 个快门端点，33 个贴花相对父级的漂移为 0。四角轮速与设定轨迹最大误差分别约 0.00429 与 0.00064 m/s。整车构图共 15 个样本，最小画幅边距分别为 5.8% 与 3.3%。近摄镜头允许局部出框。每帧快门内相机最大位移分别为 29.45 与 38.84 mm，切点无未预计的大幅跳变。

复现和正式编码命令见 [BUILD](../source/BUILD.md)。

## 跟拍成片的雨灯

2026-12-27 · Codex · 07:41–07:55 UTC

[夜景工程](../MCL40-Afterglow.blend)里，中央灯 13 颗、端板各 15 颗。近摄时圆孔和端板的透光面积不同，为摄影分别设置了亮度。Cycles 的 `Signal • source` 自定义通道只输出相机真实可见的二极管。两层高斯散射分别表现近处亮边和范围较宽的弱光晕，按宽 3840 像素调整。全画面白灯和车漆高光不经过这两层处理。

同视角对比[原生雾光](../checks/cinema/lens-whole-diffuse.log)与[灯珠专用通道](../checks/cinema/lens-whole-scatter.log)。试拍地面补光分别设为 [0.73 W](../checks/cinema/lens-road-standard.log)、[0.2 W](../checks/cinema/lens-road-low.log) 和 [关闭](../checks/cinema/lens-road-zero.log)。最后保留完整的实体发光和局部灯罩补光，去掉指向路面的红色辅助光。湿地上仍有反射，并能看清粗糙度变化。各项强度均为场景参数。

重开保存的工程，`Rain` 分别设成 0、0.5、1。关灯时灯罩补光及散射为 0，半亮位的响应为两端均值。[回读](../checks/cinema/circuit-Afterglow.json)包含三组灯的分区和对应亮度。第 107 帧做了[原画幅局部输出](../checks/cinema/lens-packed.log)。原生控制仍可在禁用 Python 自动运行时工作。
