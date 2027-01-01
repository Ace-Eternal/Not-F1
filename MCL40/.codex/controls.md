# MCL40 方向盘分工记录

日期 2026-12-26，执行者 Codex。时刻均为 UTC。主任务流程、验收与交接汇总见上级任务日志。

|时刻|工具及参数|结果|
|---|---|---|
|08:55:16|ALL_TOOLS 查询 sequential-thinking、shrimp、code-index、exa、TodoWrite|均无匹配，改用本地结构化任务记录、PowerShell、Blender 与 web.run|
|08:55:16|exec_command Get-Content AUDIT.md、PROMPT.md，view_image wheel.png、cockpit.png|核实作者 GLB 修订路径，原车具备按键和滚轮|
|08:55:20|collaboration.send_message /root|通知父任务新版 PROMPT.md 路径|
|08:55:27–48|web.run “MCL40 steering wheel Norris 2026” 检索与文章内摄影链接|返回为字符串，修正第一次输出解析错误。定位 Autosport、FormulaPassion、Alamy|
|08:55:58|exec_command Get-Content W17/source/instruments.py、Pillow 贴图尺寸、网络 F1Technical|读取旧版仪表布局，论坛为 403，转用摄影实证|
|08:56:11|exec_command Invoke-WebRequest，view_image work/controls/photo1...3.jpg|核实三张工作参考，技术示意、车载截图和匈牙利站赛用方向盘，来源写入 reference/controls/README.md|
|08:56:22–31|collaboration.send_message /root/showroom、/root|同步 LCD、方向盘数据和 MGU-K 条证据|
|08:56:35|view_image 原始方向盘、贴纸、LCD 三张图|原始 2025 年标记需要按 2026 照片校正|
|08:56:50–08:57:08|web.run “MCL40 clutch paddles”、PlanetF1，exec_command Invoke-WebRequest 及 Get-Content work/islands，view_image work/controls/photo4.jpg|巴林站 Norris 1 号背面实拍，含上下桨、离合、快拆及标记，确认有量测依据|
|08:57:16|collaboration.send_message /root|回报轴心和快拆接口|
|08:57:27–53|exec_command 读 parts.py、work/info.json、W17/SF26 shell、R26 仪表程序，Python NumPy 与 SciPy 分析 18–26 岛屿和 UV 连通|读取 20.002 离合、20.006/007 上拨片、20.008 贯通拨片、20.004/026 快拆、23 贴花、19 和 21 灯组的证据|
|08:58–09:03|web.run 查 MCL40 Bahrain testing steering wheel、MCL39 Canada、Amalgam，exec_command 读源岛、查内存及 Invoke-WebRequest，view_image photo5–10，apply_patch 比对脚本，Blender CPU 正反面和侧视检查|确认真实巴林测试方向盘背面与 2025 赛用快拆，Amalgam 仅作去年复刻件。第一轮原盘核验缺 15.001，后按共享材质原岛号修正并重渲。原始灯组、按键、拨片的坐标记录在工件中。|
|09:03–09:09|web.run McLaren 2025/26 规格、F1 中国站排位、Norris 仪表，exec_command 读 build.py、structure.py、materials.py，NumPy 分区与 UV 检查，apply_patch source/controls_art.py、source/controls.py，collaboration.send_message /root、/root/showroom|确定上海 Q3 示例屏，保留实体按键，独立控制件接入 Rack。一次空岛统计报错改为先判是否有顶点。由原始工作图集分离可用文字与贴图，原文件只读。|
|09:09–09:14|exec_command 启动 Blender 5.3.1 独立构建及 CPU 三视角，write_stdin 收集日志，view_image trial1 与 photo3、5、7|第一轮通过，保留 25,525 原面。对照后发现 1 NORRIS 次序反向及叠印，后拨钮出现两个手柄，橡胶肩部有三角斑。|
|09:14–09:16|exec_command 读本地材质与构网约定、内存余量，Python 统计 UV 岛、Source15/23 区域和前后投射深度，view_image Source15，collaboration.send_message /root|确定姓名和 1 字符原图范围、Speedmark 旋向、接头端面，明确握把采用原 UV 分区。|
|09:16–09:17|apply_patch 重投姓名和标志，初步修正拉杆、线缆、包胶，exec_command 及 write_stdin 执行 trial2，view_image 三张试照|第二轮背贴和拨钮正确，保留 25,253 面。握把靠下仍有细小三角斑，进一步检查同位置的多套网格。|
|09:17–09:19|exec_command Python 射线、三角形 ID、UV 分区和包围盒，collaboration.send_message /root|20.001 的 1489 / 14717 号面在同一点的深度差约 0.003 mm。识别 20、22、23 中的粗网格层，并向整车负责人回报 12、17 的额外层。|
|09:19–09:21|apply_patch 限定原网格高精度区、按高层重新分组，修正拨片和止滑垫、紧固件及 LED 独立材质，exec_command 生成贴图，collaboration.send_message /root、/root/showroom|20.002 上的离合左右各 196 面。统一 9300 rpm 起亮，每增加 200 rpm 点亮下一灯，旗灯从下向上编号。|
|09:21:21–09:22:55|exec_command Blender 运行 trial3，functions.wait 和 write_stdin 回收，Python 抽查轮廓、apply_patch 调整末端、view_image 正背侧图|首次背垫投射在 20.008 的 x=-101.453 mm、y=613.403 mm 超出圆角。实测轮廓后加大圆角退让并重新跑完三视角，已无粗网格斑点和重叠。|
|09:22–09:24|apply_patch 新增 source/controls_check.py；exec_command 执行 controls 后追加 rig，启动 MCL_REFERENCE=1 的 stage1；write_stdin 回收 CPU，view_image WheelFront 与 WheelBack|原面清点、LCD UV、灯名顺序和运动检查通过。驱动在 0、9299、9300、11140、12099、12100、15000 rpm 均符合阈值。两侧转向和升降挡、离合行程通过。|
|09:24–09:27|exec_command NumPy 拟合旋钮基环、紧固件轴向、下握把原 UV，apply_patch controls_art.py 和 controls.py，生成贴图，构建复测、stage2 CPU 标准机位各 8 样，view_image 标准正反图，collaboration.send_message /root|后侧压胶、前侧方格碳布和白点丝印已接合，三个选择器转轴按原始基环 32 点求心。最后一轮新增 12 件紧固件，独立装配 266 个网格。|
|09:27–09:29|web.run 上海车载图片检索，apply_patch 将最终正交对照迁入 source/controls_compare.py，exec_command Blender 原盘复查，write_stdin 取结果|加入 15.001 原件并按 checks/axes.json 定位，原盘 29,414 面，独立读取原 GLB。保存 checks/controls-before-face.png 和 rear.png。|
|09:28–09:32|web.run 上海 FP1、SQ1、赛前车库、Sparco harness、阿塞拜疆车队俯拍，exec_command Invoke-WebRequest 临时参考，view_image hw1、hw5、hw8，collaboration.send_message /root|找到上海车载 ClubAvolta、头枕 Gemini 标志、Dropbox、FxPro、深色包胶与其他站 Senna、Sparco 线索。区分头颈保护装置与固定肩带。|
|09:31–09:33|exec_command Blender 独立精修盘对照，write_stdin 和 functions.wait 收集结果，view_image 四张 1200 × 804 对照|完成正反同光同机位对照，CPU 8 采样。并行临时内存下降，仅让已运行的末次渲染收尾。|
|09:33–09:35|web.run McLaren 上海周六报道、赛事成绩、BAT 与 Avolta 业务报道，exec_command Python 读车队官方网页图片链接及公开尺寸预览，view_image 20 个预览及两张原图，collaboration.send_message /root|确认官方 81 号俯拍 freshworks、Allwyn、FxPro，与上海 1 号车载交叉核对。巴林与上海的车顶视角分别在同一位置出现 VELO.COM 与 ClubAvolta。|
|09:35–09:37|exec_command 检查内存与 LIFT，apply_patch controls_check.py 补逐角点 UV 和轴心验证，Blender 5.3.1 新基准 controls,rig 复测，web.run 核对历史规格和两张实拍说明，collaboration.send_message /root|LIFT 变更为 -0.014 m，Rack 在 (0,0.560,-0.641) m，逐角点源 UV 最大误差 0。四件每件 9 个样本均通过。|
|09:37–09:39|apply_patch reference/controls/README.md，exec_command 读取文件状态、checks/controls.json 和导出文件|链接原照片来源、差异、证据边界、原面追溯和复测方法。源控制代码及对照均在 MCL40 范围。|
|09:39–09:40|exec_command Python mmap 只读核查当前 MCL40.glb 和控制组件，collaboration.send_message /root|首次含圆点的控制台输出遇 GBK 编码错误，转 UTF-8。仪表发光和基色的 glTF texture 索引不同，改按实际图像与采样器核查，均为 source 21、sampler 0。其余层级、尺寸、切线、轴心及图像内嵌均通过。|

## 执行计划与验收

- [x] 在同一模型尺度上确认坐标轴、零件边界、参考照片与差异。
- [x] 按原材质与连通域保留方向盘实体，按实拍修正标识、屏幕、换挡灯和背面。
- [x] 为独立预览提供统一仪表布局、灯名、转轴和局部坐标。
- [x] CPU 小样正反面观察及反复修正，再在整车导出链路交叉核验。
- [x] 输出全部 18–26 原件归属记录、资料差异说明和测试结果。

区域编号使用 work/islands，米制车体坐标为右、上、后。原档保持只读。参考照片仅用于本地比对，未作为贴图。

## 独立测试与审查

2026-12-26 · Codex。审查范围限 MCL40 方向盘，整车装配、导出、文件授权和最终画面由上级工作流复核。

- 逐面核算覆盖 15.001、18–26 共 29,414 个三角面，保留 21,623，重复简化层 3,842，其他替换及清理 3,949。工艺 UV 和原始 UV 区分保存。原面属性唯一性和源 UV 的精确一致性均通过。
- 独立运行指令和可复现结果见 [资料与复测](../reference/controls/README.md)、[归属表](../checks/controls-ownership.csv) 及 [局部检查](../checks/controls.json)。Blender 构建日记保留于 work/controls/test2.log、stage2.log、before.log、after.log。
- 09:37 UTC 的整车 GLB 读取到 Rack 下直接子控制节点 48，网格 266，材质 51，内嵌图片 16，导出三角面 70,551，非零切线 22,987 个。对照 Blender 未求值的 67,991 面，差值来自几何修改器求值。背贴及滚轮仍用原素材。输出 GLB 的图像坐标方向、LCD 的 1024 × 592 尺寸、正反转轴和 0.04 / 0.14 rad 行程一致。
- 暂未取得 2026 上海 1 号排位赛的方向盘正面微距、真正遥测、快拆内部尺寸及肩带完整直拍。文档按证据来源说明展示性参数，未把跨站推定写成实测。功能验证不含人体接触和整车座舱隔板。
- 局部自评技术 96、实证匹配 93、综合 95，建议通过。扣分在跨站正面资料和内部构造无法完全核验。验证仅本地，无 CI 或外包。

## 追加任务 · 09 灯具

2026-12-26 · Codex。任务范围为 09.000–004 的灯具实体，保留全部底片和关联层。计划依次确认上海站原貌、交叉核对发光阵列、在原 UV 位置建模、检查实际渲染并复测 GLB。阶段验收均完成。

| UTC | 工具及输入 | 观察与验证 |
|---|---|---|
| 09:39–09:45 | PowerShell Get-Content、view_image、NumPy 读取 source/shell.py、source/structure.py、source/rig.py、Source09.png、work/09.npz 和 SH0.jpg。web.run 检索 2026 McLaren、RIS、camera、mirror safety lights | 确认五组原始对象均保留，三组尾灯按父链共享驱动，镜侧警示灯独立。实拍仅作研究，证据链接见 checks/controls-lights.md。 |
| 09:45–09:47 | web.run、Invoke-WebRequest、view_image、Python -B 与 scipy.ndimage | 巴林后视图中央 13 个亮点与 Source09 中圈位置一致，原件共三圈 39 颗。测得端板每侧 15 格，镜侧两排四列。镜片、紧固件厚度无法由照片测量，按外观和装配余量建模。 |
| 09:47–09:50 | apply_patch source/lighting_clusters.py、work/controls/lights_local.py。NumPy 核查投影与采样边界。Blender 5.3.1 局部装配和 3 档 Rain 测试 | 灯具归属检查通过，首次验证对黄色灯芯默认白色自发光输入的断言失败。Blender 强度为 0。将输入显式设为黑且强度设为 0，重跑通过。工作目录中隔离主构建的统计表。 |
| 09:50–09:51 | Invoke-WebRequest HEAD、Get-FileHash、Pillow EXIF，Blender Cycles CPU 四采样试片与 view_image | SH0 与官网源文件的长度、校验和吻合。确认是上海冲刺排位，不能仅凭文稿页分类为正赛。端板灯条外缘有旧金色贴图漏出，镜侧灯槽端部过尖。 |
| 09:52–09:53 | apply_patch、NumPy、Blender CPU 三线程八采样，view_image 四张局部实拍对照 | 底座前伸覆盖漏色。沿曲面重采样圆角灯槽。低位和常态亮度、端板包角与镜侧双排通过。原有 376 三角面均保留，补充 43 网格、19,818 三角面。 |
| 09:54–09:56 | apply_patch、Blender GLB 选择导出和全新场景导入，web.run、Invoke-WebRequest 复查引用 | 637,384 字节灯具子装配往返通过，5 个原件及 3 个红灯列保持父链。GrandPrix247 正文在 web.run 不可直接打开，公开 HTTP 页面返回 200，标题和实际图片路径一致。最终资料见 checks/controls-lights.md、checks/controls-lights.json，日志见 work/controls/lights-test.log、lights-v1.log、lights-v2.log 与 lights-roundtrip.log。 |

技术自评 96、实证匹配 92、综合 94，建议通过。局限包括上海单车微距不足、烟色罩以反射层近似、没有逐信号触发时序。GLB 往返范围为灯具子装配，整车由主任务验收。
