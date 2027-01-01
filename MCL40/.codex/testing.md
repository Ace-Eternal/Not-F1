# MCL40-LN1 · 本机测试索引

2026-12-27 · Codex · Windows / PowerShell · Blender 5.3.1

## 正式版

复测对象是 `MCL40.blend`、同一装配导出的 `MCL40.glb`、七张正式图与 55 个机位的 `index.html`、十二组图的 `comparison.html`、制动盘微距工程、三份动画工程和 30 幅专题摄影。命令、环境参数和重建次序见 [BUILD.md](../source/BUILD.md)。所有测试在本机执行，未接入 CI。逐项结果与测量边界见 [verification.md](../verification.md)。

| 项目 | 输入与断言 | 原始输出 |
| --- | --- | --- |
| 确认原件 | SHA-256、部件与贴图，原网络镜像和作者原件一致 | [审计](../AUDIT.md) · [原件导入](../checks/import-source.json) |
| 简化面与表面 | 分离连续的末段顶点，核对 5 个区域的面积与同向最近距离，在实际装配上取样 20,582 条竖直视线 | [分组](../checks/cinema/shell-overlap.log) · [拟合](../checks/cinema/outer-fit.log) · [字标](../checks/cinema/outer-sponsor.log) · [前](../checks/cinema/outer-bvh-prior.log) · [后](../checks/cinema/outer-bvh-clean.log) |
| 构建 | source/build.py 与 glb_finish.py，闭合逐三角面归属账、法线及切线，打包署名 | [Blender](../checks/cinema/master-build.log) · [GLB](../checks/cinema/master-glb.log) · [Khronos](../checks/cinema/master-validator.log) |
| 贴花 | 独立 Python 读取 GLB，再在 Blender 内读取实际 UV 和嵌入图。Alpha ≥ 128。验证两台相机的第一可见表面及四块印刷的扩边 | [GLB](../checks/cinema/master-ink.log) · [原生](../checks/cinema/master-verify_livery.log) · [大翼](../checks/cinema/master-print_check.log) · [近摄](../checks/cinema/detail-proof.log) |
| 装配 | 管路、导流片、冷却器、制动盘、轮架、轮胎贴地与连杆，全车 80 组姿态 | [动力](../checks/cinema/master-engine_check.log) · [轮端](../checks/cinema/master-wheel_assembly.log) · [GLB 轮组](../checks/cinema/master-wheel-glb.log) |
| 控制 | 方向盘、转向柱、拨片、开关、灯珠、液压杆和随动图样。BVH 检查前后翼、踏板、轴套与驾驶舱 | [控制](../checks/cinema/master-controls_check.log) · [机构](../checks/cinema/master-mechanisms.log) · [行程](../checks/cinema/master-sweep.log) |
| 摄影和复导 | 宽高、最近剪裁、包围框、57 个回投点。重新导入实际 GLB，与原生文件用五个姿态核对 | [构图](../checks/cinema/master-framing.log) · [回投](../checks/cinema/master-projection.log) · [重导](../checks/cinema/master-roundtrip.log) |
| 正式离线版 | 48 个采样方向与每灯 24 条光线，逐一对照 GLB 原始二进制、材质、镜头和页面图像摘要 | [装配与遮蔽](../checks/cinema/index55-build.log) · [内容核对](../checks/cinema/index55-parity.log) |
| 浏览器 | Chrome 与 Edge 触屏模拟，关网打开 file URL，测试画廊和 3D 模式切换、快捷键、镜像、仪表、55 个机位、变幅和回退，滑动页检查 12 组四档构图 | [桌面](../checks/cinema/index55-desktop.log) · [触屏](../checks/cinema/index55-touch.log) · [滑动](../checks/cinema/index55-sliders.log) |
| 动画工程 | 1,152 帧原生关键帧、13 段切点、18 项投影、26 个离散动作、逐帧距离和切点快门、音轨逐字节一致 | [保存](../checks/cinema/save-studio.log) · [重开](../checks/cinema/circuit-native-Film.log) · [数值](../checks/cinema/animation.json) |
| 机械局部 | 前轮通口正反例、后轮散热针和窗衬、油管末端、两版孔心误差和 11,180 条微距视线 | [前罩](../checks/cinema/frontcase-lod2.json) · [后钳](../checks/cinema/rear-check02.log) · [制动盘](../checks/cinema/rotor-detail.json) · [基准截面](../checks/cinema/rotor-reference.npz) |
| 赛道工程 | 2 × 120 帧，检查车轮的瞬时滚动与快门两端、车体贴花、镜头连续性、音轨截取 | [弯心](../checks/cinema/circuit-native-Apex.log) · [维修区](../checks/cinema/circuit-native-Afterglow.log) |
| 静帧 | 完整解码 30 幅原图和缩略图、两张海报、7 张基准照片、3 张匹配图和两张贴花特写。核对像素、画幅、哈希与明暗差 | [图像清单](../checks/cinema/prints.json) · [摄影输出](../checks/cinema/delivery-prints.log) |

### 可独立导入的模型包

使用 Python 标准库 zipfile 对整车、GLB、左前盘、坐标与验证摘要打包。逐项读取压缩内容和校验摘要，再在无 textures 目录下从解压后的文件运行两个全新的 Blender 后台进程。读取全部活动文件纹理尺寸，检查本体驱动有效性、无外部链接库以及活动摄影机。整车 [78 张贴图](../checks/cinema/delivery-model-readback-master.log) 和微距版 [10 张贴图](../checks/cinema/delivery-model-readback-rotor.log) 均可直接读取。单独图集也用 zipfile 解码全部压缩数据并与实际原图逐文件比较 SHA-256。

### 问题复现与恢复

- 旧素材上运行 verify_livery，第一次发现 1,409 与 217 个未覆盖像素。12 月 26 日的 GLB 修正了右侧箱，Halo 仍缺 12 个。修正 V 偏移后全部覆盖。观察近摄又发现弧带与跃姿偏差，按品牌和实车图重制，成品再次完整验证。
- 以 Top 相机输出，进气道有灰斑。俯视射线碰到同向表面。传统的 UV 分层无法覆盖跨多个纹理区的材质，改用独立顶点段和几何距离核对。重新装配后的俯视射线双重命中为 0。
- 试制镜头中鼻锥的 1 号收笔靠近下缘，调整机位并加独立的曝光、焦距和快门关键帧。整车沿运动区间抽样复测。
- 后钳桥边缘第一次试装发现 6 个针脚与钳桥无接触。改为沿实测桥面的分段插值布置针脚，并复查两侧。首版液压接头与内侧背板相交，按实际轴向移出 16 mm 后复测。
- 新前罩与同材质的导管合批，网页检查找不到盘罩定位点。分开处理罩体和导管，复测孔心射线、外缘反例及旋转前后的位置。
- [展厅浏览器首次运行](../checks/cinema/index55-first-rig.log)的轮端专项使用独立的后轮灯组 4，而通用检查把所有检修灯组均设为 3。对照 studio.js 及轮端专项，通用检查也改为明确核对前轮 3、后轮 4。
- 编码试片最初缺少 BT.709 原色与传递属性。FFmpeg 变换后显式写入四项色彩信息，再用 ffprobe 回读。早期网页试片只检验控制器，两份正式影片的报告随各自的编码结果单独生成。
- 棚拍第 85 帧实测，CPU OIDN 的高质量三通道预滤用时约 38 秒，OptiX 约 1.2 秒。着色与后处理均保持原始画幅。在同机多渲染任务下，跨帧留存 GPU 数据时下一帧首个采样用时约 47 秒。已保存[CPU 试拍](../checks/cinema/film-samples-oidn.log)和[跨帧缓存试拍](../checks/cinema/film-samples-reuse.log)。两项试拍在取得对照后主动结束，只取通过检查的图像。正式设置见摄影流程。
- Blender 5.3.1 对将来的 6.0 API 弃用给出提示。本机为 NVIDIA 显卡，载入时找不到 AMD HIP 库，实际 Cycles 使用 OptiX，完成日志标明 GPU。

## 2026-12-26 的阶段记录

下列条目只用于解释最初构建和问题恢复。后续同名的数值文件以新版为准，网页 `preview-session` 属于历史草稿。

### 原件、部件与异常恢复

| 操作 | 本次留存输出 |
| --- | --- |
| 独立 Python 3.12 执行 `source/parts.py`，Blender 执行 `source/inspect_source.py` | [材质连通与面数](../checks/parts.log) · [原件导入](../checks/import-source.json) |
| `wheel_fit.py`、`calibrate.py`、`match_photo.py`、`sponsor_fit.py` | [四角](../checks/wheels.json) · [轴心](../checks/axes.json) · [相机](../checks/photo-registration.json) · [侧箱](../checks/sidepod-registration.json) |
| `carbon_uv.py` 分别设置 SURFACE_INDEX 为 3、1，`fit_surfaces.py` 在副本运行 | [碳布](../checks/carbon.json) · [漆面](../checks/lacquer.json) · [紧固件](../checks/fasteners.json) · [图层](../checks/film.json) |
| `controls_check.py` 读取 Rack 子树、源三角与源 UV，检查拨片、转向柱和换挡灯阈值 | [输出](../checks/controls.log) · [报告](../checks/controls.json) · [逐岛表](../checks/controls-ownership.csv) |
| `wheel_test.py` 分别构建三档轮组，`wheel_assembly.py` 检查整车中 80 个组合姿态，独立 Python 执行 `wheel_glb.py MCL40.glb` | [低](../checks/wheels-validation-lod0.json) · [中](../checks/wheels-validation-lod1.json) · [高](../checks/wheels-validation.json) · [整车](../checks/wheel_assembly.log) · [独立件](../checks/wheel_glb.log) |
| `engine_check.py` 按原件截面验证歧管、外罩与表面接缝 | [首版折返](../checks/engine1.json) · [最终记录](../checks/engine-check.log) |
| `mechanisms.py` 和 `print_check.py` 逐级动作、薄膜与承印面 | [机构](../checks/mechanisms.log) · [贴膜](../checks/wing-ink.log) |
| `clearance.py` 设置 TESTS 为 front,rear,controls,pedals,socket，SAMPLES 为 48，区间两端都取样 | [早期相交](../checks/fit1.json) · [修正后输出](../checks/clearance.log) · [行程表](../checks/clearance.json) |
| `framing.py` 把部件求值顶点投影至相机，`projection.py` 用三组照片坐标回投 | [取景](../checks/framing.log) · [回投](../checks/projection.log) · [57 点数据](../checks/projection.json) |

### 整车和页面

所有 Blender 验证均开新后台进程，读取当时的工程，参数包括 `-b --factory-startup --disable-autoexec MCL40.blend -t 3 --python-exit-code 1 -P source/脚本名.py`。输出记录如下。

- 完整导出与复导用 [build.log](../checks/build.log)、[glb-finish.log](../checks/glb-finish.log)、[validate.log](../checks/validate.log)、[roundtrip.log](../checks/roundtrip.log) 和 [roundtrip.json](../checks/roundtrip.json)。Node 使用本车 preview 下的 Khronos glTF Validator。重新建立空场景后导入 GLB，按名称、父节点、材质与网格双向对照。
- 预览采用 `node preview/assemble.cjs --draft --full-ao`、`node preview/check.mjs --draft` 和 `node preview/browser.cjs --draft`。触屏模拟采用同一脚本的 `--mobile` 选项，浏览器切换到 Edge。保留 [完整性](../checks/preview-session/web/integrity.json)、[Chrome](../checks/preview-session/web/report.json)、[Edge](../checks/preview-session/web-mobile/report.json)。
- 独立对照用 `node source/comparison_test.cjs --wheel`。仅执行方向盘两项，每项四个构图，在两个浏览器用断网模式运行。[日志](../checks/comparison-wheel.log) · [输出](../checks/comparison-wheel.json)。
- 恢复过程包括清除叠层、改正实际镜头俯角、重定位干涉件、纠正低采样弯管、重新调整 Cooling 镜头，详见 [操作日志](operations-log.md)。方向盘和制动专项见 [controls.md](controls.md)、[wheels.md](wheels.md)。
- 已知 Blender 5.3 对 `World.use_nodes`、`Material.use_nodes` 输出 6.0 弃用提示。网页的导入和运行采用标准 glTF 材质。没有声称在 Blender 6.0 上运行过。

### 前版生产记录

[装配](../checks/build-delivery.log) · [GLB](../checks/glb-finish-delivery.log) · [展厅顶点光照](../checks/web-shade.log) · [展厅生成](../checks/assemble.log)。这些为正式内容的生成步骤。未再次调用验证器、回导、图像采样、浏览器或截屏。此前已排定的正式视图和上海机位对照按任务范围完成，不增加额外试片。
