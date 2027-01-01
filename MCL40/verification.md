# MCL40 · 验证记录

2026-12-27 · Codex · MCL40-LN1

[交接说明](HANDOFF.md)　[详细命令与日志索引](.codex/testing.md)　[审查记录](.codex/review-report.md)

## 版本范围

本次恢复检查后，重新制作了侧箱与 Halo 的标识、精修上方冷却器及前后制动总成，修正踏板、带扣以及原件中叠在进气道与 Halo 前支柱上的简化面。下列整车数据来自新装配的文件。12 月 26 日的工作图、测试数据和生产日志只用来追溯差异。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [MCL40.blend](MCL40.blend) | 65,655,796 | `312690054af69d94bd5c7072cd80ca889bc244d8f0b9f7ab7a633828e7b84965` |
| [MCL40.glb](MCL40.glb) | 91,961,920 | `c40ad2e899b3463b3b242f156e17c2a4ced5c1a84ffcb14654168ae3d894e91e` |
| [MCL40-Film.blend](MCL40-Film.blend) | 79,577,048 | `598b012a892ef0268e75fdc673609a903eaa1abeb0af15ed44443b6030bb873d` |
| [MCL40-Apex.blend](MCL40-Apex.blend) | 77,874,073 | `2b3d095e67c2a4ff69061d9b6bfe0288ae2217da628b86774f86077bfaca611f` |
| [MCL40-Afterglow.blend](MCL40-Afterglow.blend) | 70,222,163 | `8b7811e738eb70aee32296e78748dad6b2f68814ce44b80529e2761eebd0fa85` |
| [MCL40-Brake.blend](MCL40-Brake.blend) | 21,307,440 | `af71047cf65d30a2673b87b3c56e4b00702fded33f7924d72f34901d94f49a6e` |
| [MCL40-Instruments.blend](MCL40-Instruments.blend) | 8,328,022 | `5622e0812148fe845ac816cf49aac8db7ebe8c99f805198d6fb437fabea62362` |

[输出统计](checks/export.json) · [装配输出](checks/cinema/master-build.log) · [GLB 输出](checks/cinema/master-glb.log) · [网页装配清单](preview/build.json) · [原生回读](checks/cinema/master-roundtrip.log)

## 字标与曲面

| 部位 | 首次修正前缺失 | 12 月 26 日版本缺失 | 最新图样的实色像素 | 最新缺失 | 加 8 像素后未覆盖 | 特写视线被挡 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [右侧 Club Avolta](comparison.html#Club) | 1,409 | 0 | 50,779 | 0 | 0 | 0 |
| [Halo 跃豹](comparison.html#Cat) | 217 | 12 | 13,045 | 0 | 0 | 0 |

每一版按自身纹理的 Alpha ≥ 128 计数。最终版重画了图样，三版的实色像素基数不同。分别读取新工程及 GLB 的内嵌纹理和实际三角形 UV，14 层图样共 1,325,526 个有效像素，均落在承印面上。在原生文件中把两处油墨的每个像素中心用重心坐标映回三维，再从对应特写相机向这些点投射射线。所有第一交点均在目标部件，最小画幅边距分别为 12.501% 与 28.337%。左侧箱与中央 Halo 字标也通过了 8 像素扩边检测。

[首次状态](checks/cinema/ink-before.json) · [12 月 26 日版本](checks/cinema/ink-dec26.json) · [原生](checks/cinema/ink-blend.json) · [GLB](checks/cinema/ink-glb.json) · [侧箱特写](checks/cinema/ClubProof.png) · [Halo 特写](checks/cinema/HaloProof.png)

### 影片里能看到多少

下表使用从 0 起算的成片帧号。点击工程帧可直接在[播放页](film.html)暂停定位。从 1 起算的 F 表示棚拍，A 表示白天弯道，B 表示雨后维修区。

| 拍摄对象 | 逐帧读数 | 画面解释 |
| --- | --- | --- |
| [鼻锥 1 号 · F0180](film.html#F0180) | 第 96–179 帧共 84 帧。第 135–179 帧的 151,975 个油墨像素中心全部入画 | 镜头从低处扫入。全号入画的 45 帧中，空速管和天线等实体在 3,300–3,541 个点前方。末帧上下余量为 412 和 327 像素 |
| [右侧字标 · B0101](film.html#B0101) | 第 120–239 帧共 120 帧，均在画幅内。前 101 帧没有同层折返。第 221 帧起远端逐渐转向背面，第 226 帧起有车身实体在部分点前方 | 各帧朝向相机的字标点被其他实体挡住的数量均为 0。最后一帧有 11,750 个点在车身转角后面。字标在整车画面中仅约 37 × 39 像素，查笔画请用[字标特写](checks/cinema/ClubProof.png) |
| [Halo 跃豹 · B0097](film.html#B0097) | 同一段的第 120–205 帧被弧梁等实体遮住，第 206–214 帧逐渐露出，第 215–239 帧无其他实体遮挡 | 第 215–220 帧两处图样均没有不透明遮挡。第 216–220 帧连同一层透明载体也不在视线前方。跃豹投影很小，轮廓见[近摄](checks/cinema/HaloProof.png) |

方法包括画幅投影和三角面遮挡两项。先使用实际相机逐帧投影，再从镜头中心对实色像素中心投射 20,424,780 条线段。用相机坐标和双精度三角形求交，分别记录被其他实体挡住、同一印刷层弯到前方、背向相机和贴图透明度。镜头中心的几何检查没有模拟光圈、快门模糊或视频压缩。不同统计可能重叠。实车曲面与实际建模曲面不保证完全相同。

[1 号投影](checks/cinema/delivery-camera-number.json) · [跟拍投影](checks/cinema/delivery-camera-track.json) · [鼻锥逐帧遮挡](checks/cinema/delivery-camera-number-wrap.json) · [侧箱与 Halo 逐帧遮挡](checks/cinema/delivery-camera-track-wrap.json)

**排查记录**　跟拍第 239 帧的单精度首面检查把一处侧箱采样点归给了单壳体。沿同一条视线独立求交，在画面左上角起算的 (2751.36，947.11) 位置先后命中两片完全不透明的字标面，单壳体交点比目标远约 2.244 米。该点没有漏印。首面只能辨别物体名称，无法区分同一字标的近弧和远弧。上表已逐三角面复核。[单点复算](checks/cinema/delivery-camera-edge.json) · [计算输出](checks/cinema/delivery-camera-edge.log)

[俯视反光对照](comparison.html#Skin)所用的两次渲染采用同一台相机、棚灯和采样上限。00 号原始网格尾段有 920 个简化面，旧规则已去掉其中 213 个。按同向最近面、边界、面积和原始顶点段再剔除 707 个。进气道上方左右各用 41 × 251 条竖直射线检查。4 毫米内额外同向面命中数从 10,260 和 10,255 降到 0 和 0。检查区间为横向绝对值 445–527 毫米、纵向 −325 至 461 毫米。保留实际风道的反向内壁。

[几何依据](checks/skin-layers.json) · [修正前](checks/cinema/outer-bvh-prior.log) · [最终检测](checks/cinema/skin-depth.json)

## 模型与动作

| 已执行项目 | 得到的结果 | 记录 |
| --- | --- | --- |
| 原件检查 | 原始文件 37,085,912 字节。1 个网格，27 个材质，28 张内嵌图。SHA-256 与作者格式副本相同 | [初始审计](AUDIT.md) · [Blender 导入](checks/import-source.json) |
| 三角面归属 | 276,870 面全部记账，235,736 面保留原件身份。替换面既包括几何重制，也包括重复层和不适用于空舱的带组 | [归属](checks/ownership.json) · [替换记录](checks/shell-replacements.json) |
| 材质 | 03 的 92,103 面中 92,098 面采用展开结果，5 个微小退化面用投影补偿。01 的 28,245 面全部展开 | [碳布](checks/carbon.json) · [漆膜](checks/lacquer.json) |
| 贴花 | 试调 136 个连通片，其中 125 个收紧了悬浮距离。两块 ARROW 与一层 Dell 在 21 个位置逐角对齐，170,458 个有效油墨像素完整覆盖。后翼层最远随动 74.67 mm | [表面](checks/film.json) · [印刷](checks/wing-ink.json) |
| 机构行程 | 三个翼组各取 101 个位置。前杆最小套合 24.790 mm，后杆 7.822 mm。前后翼标记刚体残差均小于 0.5 μm | [机构](checks/mechanisms.json) |
| 局部交面 | 前翼 49、后翼 49、踏板 49、轴套 49、转向与拨片 98 组采样。指定活动件与周围固定件没有相交 | [动态 BVH](checks/clearance.json) |
| 四轮整车配合 | 80 组转向、滚动、拆装、抬升组合。四角均未报告交面，采样点的胎面最低点距地偏差小于 0.025 mm。另做了三档独立轮组验证 | [整车](checks/wheels-assembly-MCL40.json) · [GLB 连杆](checks/wheels-glb-MCL40.json) · [轮端细节](checks/wheels-detail.json) |
| 驾驶舱 | 转向柱与盘面同步。四块拨片各取 9 个位置，上部行程约 4.024 mm，下部约 12.621 mm。保留件源 UV 逐角误差为 0 | [控制节点](checks/controls.json) · [逐岛归属](checks/controls-ownership.csv) |
| 仪表与灯 | 9,299、9,300、11,140、12,099、12,100 rpm 分别亮 0、1、10、14、15 颗换挡灯。后部灯芯 13 + 15 + 15 | [灯组](checks/controls-lights.json) · [方向盘](checks/controls.json) |
| 机舱 | 六根歧管截面中心相对输入的最大偏移约 0.00017 mm。未发现六根歧管互穿或自交。过渡管和卷边分别 59、35 圈，连接边界共点 | [动力部件](checks/powertrain.json) · [管路](checks/engine-check.json) |
| 相机 | 七组姿态共 87 项取景通过。三台实拍相机共回投 57 点，数学模型与实际相机最大差 0.031 标准画幅像素以内 | [取景](checks/framing.json) · [回投](checks/projection.json) |
| GLB | Khronos Validator 0 错误、0 警告。33 项提示均为非二次幂图像。重新导入后无缺件、多余节点、层级及材质变化。原生 73 条驱动有效，两边各有 78 张内嵌图 | [校验](checks/validator.json) · [重导](checks/roundtrip.json) |
| 几何复导 | 实际清空 Blender 场景并导入 GLB。原生与加载后几何双向最近顶点最大距离 0.599 μm。按同一运动逻辑复现五组姿态，变换最大分量差 3.58 × 10⁻⁷ 以内 | [导入日志](checks/cinema/master-roundtrip.log) · [方法](source/roundtrip.py) |

以上单位以建模坐标和数值精度为准。亚毫米结果只反映文件之间或模型内部的吻合程度。未做风洞、空气动力学计算、材料强度、液压或人体工学认证。交面检查限于列明的对象、区间与有限采样，允许装配件的设计配合。

[正式导出](checks/export.json)保留 2,688 个节点、2,577 个网格、164 个材质、78 张图像和 1,493,536 个三角面。与通过装配检查的试装文件对比，glTF 中的 JSON、坐标、UV、索引、图像和材质相同。只有三条轮胎的 [5 个切线分量](checks/cinema/master-geometry-diff.log)在重复导出时相差约 0.0001。页面与验证使用表中的正式文件。

### 机械检查的范围

- [制动盘与轮端](checks/wheels-assembly-MCL40.json)逐孔检查 3,260 条贯通孔的三个截面。前盘各 860 孔，后盘各 770 孔。十二边形孔的最窄对边约 2.668 mm。前盘罩固定在外倾组，摩擦盘在旋转组。可移开的外罩在网页端另外核对。
- [前轮](comparison.html#Shield)两层导流罩每侧 58 个网格，共 27,232 个三角面。左右卡钳罩各两个孔，68 条穿孔检测线、64 条外缘实体检测线符合预期。两个罩体和油管末端均与内侧风道分离。对比[低](checks/cinema/frontcase-lod0.json)、[中](checks/cinema/frontcase-lod1.json)、[高](checks/cinema/frontcase-lod2.json)三档试装结果。正式文件的内缘与导流罩交面检查写入轮端报告。
- [后轮](comparison.html#RearBrake)每侧有 8 个窗口和 97 根散热针。窗口每侧 72 条视线命中内衬。6 个靠近钳桥末端的针脚经修正后全部坐实。管座向外移 16 mm 后，管线与风道无意外交面。见[针脚](checks/cinema/rear-check02.log)、[管座](checks/cinema/rear-housing-2.log)和[整车](checks/wheels-assembly-MCL40.json)。
- [左前盘微距工程](MCL40-Brake.blend)在同一机位和孔位上把每孔从 12 边增加到 48 边。每孔 10 个截面，内切圆直径最小约 2.756 mm。两版圆孔的建模半径同为 1.381 mm，分边数差异改变了内切圆直径。孔心相对[整车基准](checks/cinema/rotor-reference.npz)偏差小于 0.000045 mm，11,180 条贯通射线均无阻挡。网格重合顶点合并后 534,920 个顶点、536,640 面。独立回读，核对 −117°、0°、34°、177° 和 360°，验证卡钳罩不随轴滚转。见[逐项数据](checks/cinema/rotor-detail.json)、[日志](checks/cinema/rotor-detail.log)、[同机位前后图](comparison.html#Rotor)。
- [冷却器](checks/engine-check.json)共核对 149 个网格与外壳的相交情况。九片导流片合并位置后有 930 条闭合边，36 个端头的最大定位误差约 0.000063 mm，采样芯体间隙不小于 0.8706 mm。三条管路未报告意外互穿。垫片、压条、端座等有意配合区域单列。
- [座舱](.codex/seatwork.md)为六个织带段补了 36 条缝线。锁扣按安装平面回正，踏臂末端收到踏板背后，八个安装头带沉孔。装配检验提供实物复核边界，未确定的尺寸见[资料表](reference/README.md)。

## 断网浏览

本机 RTX 4060，分别在关闭网络的 Chrome 和 Edge 中打开正式 `file://` 页面，使用正式七张图和同一份 GLB。测试没有采用草稿或快速模式。触屏为 Windows 上的移动视口模拟。帧率随同机渲染负载而变。

下表取 2026-12-27 11:22 至 11:24 UTC 的完整复测。按钮提示更新为三部影片和 30 张摄影后，重新打包并比对生成文件。两次的 `model.js` 与 `live.min.js` 逐字节相同，`index.html` 只改变影片入口的提示。上一次首开 3D 分别为 6.253 秒与 6.962 秒。[两轮摘要、延迟与帧率](checks/cinema/delivery-index-comparison.json)

| 会话 | 首图 | 首次进入 3D | 再次进入 | 整车 FPS | 车手眼位 FPS | 方向盘 FPS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Chrome 159，1440 × 900](checks/web/report.json) | 577 ms | 6.093 s | 54 ms | 73.6 | 90.4 | 176.3 |
| [Edge 159，393 × 852 触屏](checks/web-mobile/report.json) | 510 ms | 6.003 s | 32 ms | 101.4 | 170.5 | 176.4 |

- [网页内容核对](checks/web/integrity.json)读取正式 model.js，母版二进制、节点、UV、纹理、材质、轴心、7 张图和 55 台相机匹配。运动脚本检查 1,601 个时间点。55 个机位逐一切换，包含 4 个机舱检修视角。两端无浏览器错误或警告。共 1,493,536 个三角面，运行时合并为 926 个网格。
- 两侧后视镜用一对冷暖测试靶核对左右方向，再根据后轮移出时的像素变化验证。桌面左、右各 53,281 与 53,302 个像素发生改变，触屏模拟分别为 4,100 与 4,147 个。仪表测试涵盖换挡灯阈值、旗灯、电量、正负功率和手动换挡。
- 在网页直接检查 [前罩](index.html#3d/Shield)、[后轮](index.html#3d/RearBrake)和[盘缘](index.html#3d/Rotor)。旋转盘体 73° 后固定零件仍在原位。前罩两孔中心在近摄方向分别看到前方约 99 mm 与 45 mm 处的内部表面，孔周反例全部命中罩体。拆下后重新装回并检查整车显隐。车身字标也可从 [ClubProof](index.html#3d/ClubProof) 和 [HaloProof](index.html#3d/HaloProof) 直达。
- 主动翼展示时长设为 190 ms 和 1,900 ms。整毫秒往返采样 382 次。实际浏览器捕获首尾绘制帧，桌面为 214 和 1,915 ms，移动模拟为 214 和 1,918 ms。两种模式均按规定方向单调变化。切换为系统减少动画模式时可直接到位。以上均为演示参数。
- [对照页测试](checks/comparison.json)覆盖上海站排位、一练、车尾、眼位、方向盘正背面、侧箱高光、两组字标、前罩、后轮和微距。测试 12 组 × 2 个浏览器 × 4 档构图，操作含拖动、触摸和键盘。实拍组另核对各 22 组读点。页面在 320 至 2560 像素的 17 档视口宽度检查通过。

[展厅生成](checks/cinema/delivery-index-assemble.log) · [内容与动作](checks/cinema/delivery-index-check.log) · [桌面](checks/cinema/delivery-index-desktop.log) · [触屏](checks/cinema/delivery-index-mobile.log) · [对照结果](checks/cinema/index55-sliders.log)

## 专题摄影与动画工程

30 张原图合计 278,851,933 字节。逐幅校验原图、派生预览、海报、标准机位和图样特写，74 个文件均可完整解码且摘要各不相同。长边为 3,200 至 4,608 像素的专题摄影涵盖影棚、赛道、车身、驾驶舱与机械结构。[图像尺寸、对比度与校验值](checks/cinema/prints.json) · [检修全景](renders/plates/Service.png) · [夜间出站](renders/circuit/Afterglow.png)

[回读报告](checks/cinema/animation.json)检查工程的 1,152 个摄影帧。逐个确认 13 段轨迹、快门切点、焦距与合焦距离。18 项构图检查的最小边距为 4.172%。对 26 个动作位置检查前后翼、拆轮、部件显隐、换挡灯、拨片和尾灯。Blender 打包的 WAV 与单独的母带 SHA-256 一致。

[弯道](checks/cinema/circuit-Apex.json)和[雨后维修区](checks/cinema/circuit-Afterglow.json)分别回读 120 帧，合计检查 480 个快门端点及 33 个贴花相对位置。轮胎滚动速度与脚本给定速度的最大偏差约 0.00429 m/s，贴花相对位移为零。15 次整车构图的最小余量为 3.30%。两份工程嵌入同一份十秒声轨，按镜头使用各自的五秒区间。

[夜景工程的雨灯](.codex/circuit.md)通过 13 + 15 + 15 颗灯珠分组、三档联动和灯罩补光检查。关闭时光晕和局部补光降为零，半亮时与两端的均值相符。已移除照向路面的红色辅助光。针对原生工程回读的局部重拍见[输出记录](checks/cinema/lens-packed.log)。

棚拍的临时网格合并在保存工程之后进行。[验证记录](checks/cinema/film-grouping.json)检查了 15 个姿态的可见顶点、面和角点。合批涉及 1,029,728 个三角面、2,032,406 个角点，顶点位置和 UV 最大位移为零，法线最大分量误差 1.79 × 10⁻⁷。[画面比较](checks/cinema/denoise-comparison.json)的连续三帧在原尺寸下合批前后 SSIM 依次为 0.999997、0.999996 和 0.999997。动画工程仍保留分件。

**棚拍采样对比**　在成片零起始第 1082、648、462 帧，分别对侧箱、方向盘和歧管进行原尺寸局部测试。固定镜头和灯光，Cycles 仅用 CPU 3 线程测试各采样档。以 224 次采样、0.006 自适应阈值为同场参考，比较降噪后 8 位 RGB 各通道的平均绝对误差。该对比用于选画质，不用于推算显卡吞吐量。数值和试验工程摘要见[试验结果](checks/cinema/denoise-sampling.json)和[渲染日志](checks/cinema/denoise-sampling.log)。

| 取景 | 48 次上限，阈值 0.014 | 80 次上限，阈值 0.0115 | 降幅 |
| --- | ---: | ---: | ---: |
| 镜壳灯与侧箱字标 | 1.8059 | 1.5565 | 13.81% |
| 方向盘拇指滚轮与按键 | 1.0591 | 0.8092 | 23.60% |
| 排气歧管与焊接热色 | 0.7350 | 0.5489 | 25.32% |

主片采用 80 次上限和 0.0115 自适应阈值。更新工程后，1,152 帧回读报告中只有文件摘要、采样上限和阈值变化。两段跟拍各用 64 次上限和 0.0135 阈值。

### 方向盘动画

在 [MCL40-Instruments.blend](MCL40-Instruments.blend) 中保留转向柱和盘体，共 266 个网格。LCD 使用原有圆角面，按 22 个显示区分割，采用 UV Warp 驱动，不在玻璃外层叠字。15 颗换挡灯分为三组。演示表包含 3 次升挡、4 次降挡和功率过零。屏幕上显示的排位圈速与来源见[方向盘记录](reference/controls/README.md)。车速、电量和功率均为展示数值。

[原生回读](checks/cinema/display-native.json)在关闭自动脚本的 Blender 后台执行。从求值后的面板顶点读出 192 帧的 UV 偏移并反解各字段。逐帧校验换挡灯门限、镜头、动作和供电状态，另测 7 组手动输入，涵盖空挡、零功率、正负功率满量程、最高挡及阈值附近。显示区域距画幅边界至少 4.0764%，两个全盘端景的最小边距 3.6022%。嵌入的 8 秒声音与独立 WAV 文件完全一致。

[独立模型压缩包的回读](checks/cinema/delivery-model-readback-master.log)在无外置贴图的目录执行，校验 78 张整车贴图、整车物体驱动及默认机位。微距版另见 [10 张纹理与盘轴驱动](checks/cinema/delivery-model-readback-rotor.log)。 仪表工程的 [16 张图和整段声音](checks/cinema/delivery-model-readback-instruments.log)也在独立解压目录读出。

## 从原件独立重建

将制作包中原件、制作源码、保留的贴图、署名和许可共 170 项复制进新的 MCL40 目录。起始的 `work` 和 `checks` 没有文件。按 [BUILD 第 1、3 节](source/BUILD.md) 执行分片、标定、贴花与表面拟合、两个 UV 展开、原生装配和 GLB 导出，用 2 线程完成首轮，再以 5 线程重做装配和导出。没有读入现成车身、轮系、机舱缓存或已导出的网格。

两次导出的 GLB 与正式交付版均有完全相同的 JSON、几何位置、面索引、法线、UV、材质和 78 张内嵌贴图。8,115 个二进制数据块中，第一次有 3 个胎面切线块共 6 个浮点分量发生变化，第二次有 2 个块共 2 个分量发生变化。最大切线方向差为 0.00530° 以内，手性不变。重建件的文件摘要不同。单独将首次重建的 Blender 场景与正式交付 GLB 配对回读，未发现节点、父级、拓扑或材质变化，最大表面距离约 0.599 μm。

[输入与差异逐项记录](checks/cinema/delivery-rebuild.json) · [导入标定](checks/cinema/delivery-rebuild-import.log) · [曲面展开](checks/cinema/delivery-rebuild-surfaces.log) · [首次装配](checks/cinema/delivery-rebuild-assembly.log) · [交叉回读](checks/cinema/delivery-rebuild-compare.log) · [五线程复核](checks/cinema/delivery-rebuild-five.log)

### 从九张底材重新制作贴图

再从原始 GLB、授权说明、制作源码和 9 张基础纹理共 82 项启动。初始目录没有任何已装配车辆、缓存或派生贴图。9 张底材分别是碳纤维、短绒和光头胎的颜色、法向及粗糙度。重做 89 张图片后，全部 98 张纹理的 SHA-256 均与交付版一致。3 条 WAV、仪表字形图集、分区表和 192 帧时间表也分别与交付版逐字节匹配。

第一次从底材生成时，通电自检画面未写出，默认功率条有 120 个像素和交付屏幕不同。恢复默认边界并同时输出自检图。第二次重建的差异只剩原生整车中的署名文字，独立方向盘的补充说明改放在它自己的工程和参考页。第三次全流程重做后，GLB 的 JSON、几何和内嵌图一致。仅左前胎和右后胎 3 个切线分量有末位浮点差异，最大偏角 0.005207° 以内，未发生切线手性翻转。

[原始输入、每张图和逐项差异](checks/cinema/delivery-origin.json) · [原件导入](checks/cinema/delivery-origin3-geometry.log) · [材质生成](checks/cinema/delivery-origin3-material.log) · [独立装配](checks/cinema/delivery-origin3-fit.log) · [声音](checks/cinema/delivery-origin3-sound.log) · [仪表](checks/cinema/delivery-origin3-dash.log) · [正反向盘体](checks/cinema/delivery-origin3-controls.log)

## 修正过程

| 问题 | 采取的改动 | 处理状态 |
| --- | --- | --- |
| 初次整车采样出现前翼 12、后翼 19 组相交 | 重新分开固定和活动部分，重定位连接片和翼端轴套，按销轴建立双向约束 | [初次](checks/fit1.json) → [修后](checks/clearance.json) |
| 前后壳体重复简化层引起闪烁 | 保留原角点 UV，以重心、朝向、包络判定完全重合层 | [重合记录](checks/overlap.json) |
| 两根中间歧管局部折返 | 改用实测截面轴、弦长和保形曲线 | [初次](checks/engine1.json) → [修后](checks/engine-check.json) |
| 最初的散热器特写裁掉回水管 | 重算 5,412 个装配顶点的投影，焦距从 54 调到 38.3 mm 并移动目标 | [机位](checks/cameras.json) · [取景](checks/framing.json) |
| 两处字标末端在首轮出现裁边 | 右侧 U 增加 0.052，Halo 修正 V 偏移，按物理比例重画图样 | 14 层覆盖、双端回读与近摄复核通过 |
| 俯视可见进气道灰斑 | 区分贴图平铺与原件简模，复核面法向后移除简模 | [前后对照](comparison.html#Skin) |
| 后钳桥末端 6 个针脚未落座 | 改为沿实际钳桥截面插值，逐针复查两侧 | [针脚复查](checks/cinema/rear-check02.log) |
| 管线连接座与内侧风道相交 | 量出风道端面后把连接座及管线沿轴向移出 16 mm | [复查](checks/cinema/rear-housing-2.log) |
| 展厅通用检查对后轮使用前轮灯光编号 | 按 studio.js 和专项检查，分别匹配前轮 3、后轮 4 | [首次运行](checks/cinema/index55-first-rig.log) · [两端通过](checks/web-mobile/report.json) |
