# MCL40 离线预览工作记录

2026-12-26 · Codex · 子任务 showroom

## 验收范围

仅写 MCL40 下的 preview、index.html、checks/web*、work/web* 和本记录。遵循 PROMPT.md，独立双击访问，不依赖服务器。以用户要求、同车型模型和相机实测为准，不复制其他车型的安装脚本。

## 执行计划

- [x] 核对 R26 展厅与 W17 车载反射、转轴、预计算遮蔽数据，确认离线环境。
- [x] 按母版导出保留运动层级、复用双面遮蔽，制作延迟加载的图集和三维资源。
- [x] 接入转向、轮转、主动翼、拨片、仪表和车手眼位镜像。
- [x] 通过本机离线浏览器验证相机、图片、移动布局、载入耗时、帧率和镜像方向，复测当前 Cab3 母版哈希。
- [x] 按用户最新指示，将图集限定为七张，三维机位单独组织。构建与浏览器验收均不输出图片或视频。
- [ ] 收到最终 GLB、机位与七张成图后，重建正式目录，重测双浏览器数值与完整性，交给主任务归档。

## 记录

| 时间 UTC | 工具和输入 | 结果 |
| --- | --- | --- |
| 08:55 | functions.exec 检索工具，Get-Content MCL40/PROMPT.md、R26/source/showroom.*、bundle.cjs、browser.cjs | 未接入 sequential-thinking、shrimp-task-manager、code-index 和 exa。按本地记录、PowerShell 检索与项目验证替代。已复核图集切换、Three.js 加载与相机逻辑。 |
| 08:56 | Get-Content W17/checks/axes.json、W17/game/decoder.js、vehicle.js、W17/README.md、MCL40/AUDIT.md。npm ci --prefix preview | 按 R26 锁定版本在本目录安装 Three r180、esbuild、Playwright 及 Khronos Validator。临时目录创建命令不支持 LiteralPath，改为 Directory.CreateDirectory。 |
| 08:56–08:58 | view_image 方向盘参考和 W17 图。Get-Content W17/game/prepare.py、R26/game/prepare.py、Three Reflector.js、blur 和 depth 着色器。Python 读取 work/14.npz | 原镜面每侧 34 个顶点，实测具曲率。以眼位 [0,.84,-.16] 试算水平约 30.26°、垂直约 5.29°。按完整法线和眼位投影双反射相机，以原镜形状裁切。项目 .venv 已含 NumPy、SciPy、Pillow、Embree。 |
| 08:55–08:58 | collaboration.send_message /root、/root/wheel_controls | 对齐 17 个机位、仪表 1024 × 592、LCD、Rev00–14、Rack、PaddleL/R、Service 及 comparison.html。 |
| 08:59–09:02 | apply_patch preview/occlusion.py，.venv Python --rays 8，Khronos gltf-validator | 原件测试 220,347 个顶点约 3.83 秒。原件和追加 AO 后副本均 0 错误，17 项原有警告，全部二进制前缀逐字节相同。 |
| 09:03–09:17 | apply_patch 页面、画廊、摄影棚、控制器、镜头、反射、仪表、打包和浏览器检查。Get-Content source/stage.py、rig.py、controls_art.py，view_image SWTelemetry.png | 输出独立 IIFE，页面不要求服务器。按 C 组机位和既有转向、LCD 画布复用。先试胶片和 AgX 曲线。 |
| 09:14–09:18 | Copy-Item 当前导出和摄像机到 work/web-draft。Blender --background --threads 2 在副本补渲测试图 | 仅为版式与光照调试。10 张暂用机位与其他 8 张父任务草图在副本独立检查。交付只接受 renders 的定稿。 |
| 09:19–09:22 | node preview/assemble.cjs --draft，Chromium file:// 断网试装，view_image 草稿和仪表 | 首版车 800,957 面。基于场景距离提高近平面精度，修正贴纸深度竞争。 |
| 09:23–09:25 | node preview/browser.cjs --draft --quick。检查 MirrorL/R 画面，改为两次屏幕亮度差分 | 原本基于纯色阈值的检测受 AgX 去饱和影响，改测像素亮度差。局部模型双镜均通过，左镜质心 x 为 646.8 与 739.2，右镜为 699.8 与 792.2。 |
| 09:28–09:30 | node preview/browser.cjs --draft，view_image Model、Driver、Service、Instruments，Get-Content Three NeutralToneMapping 和 GLB 材质表 | 首次全测对 document 派发模拟按键触发 matches 类型错误，改为 body 派发并兼容非元素。Khronos Neutral、暗部补偿及连续透明度贴花改善橙色与小字。满舵盘面和拆装后轮需要单独修正取景。 |
| 09:30–09:33 | node preview/browser.cjs --draft 以及 --mobile，Get-Content motion.js、occlusion.py，view_image 手机图库与车载 | 桌面及手机模拟首轮完整测试均通过。竖屏视野内原地面被近平面裁断，已按棚半径扩大保留范围。采用 SciPy ConvexHull 记录母版实际盘面及轮组外包轮廓。 |
| 09:33–09:36 | apply_patch engine.js、browser.cjs、studio.js、gallery.js、motion.js。Get-Content source/stage.py、Three WebGLRenderer.js | 预设机位按轮组拆装和盘面满舵自动取景，手动轨道控制优先。修正三维地面环境明度、加大采样密度，异步预编译材质。按 wheel_links.py 约定保留 4 杆局部 −Z 换长、外球头追踪。 |
| 09:37–09:38 | node preview/assemble.cjs --draft，node preview/browser.cjs --draft，view_image Model、WheelFront-Left | 旧版车桌面首帧从 6 秒以上降至 3.205 秒，1944 × 961 色缓冲。实鼠轨道和滚轮、转向盘满舵、维修位、踏板和制动罩等流程通过。 |
| 09:38–09:40 | Copy-Item 811,939 面导出、轴心、机位和 Track1 草图到 work/web-draft。apply_patch preview/check.mjs、assemble.cjs、telemetry.js。node preview/check.mjs --draft，node preview/browser.cjs --draft --mobile | 1,601 个运动样点、15 亮灯阈值、18 张图及脚本哈希合格。6 个推杆 11 姿态实测，触屏模拟、双镜成像通过。原件与副本 0 错误、0 警告。 |
| 09:40–09:43 | Copy-Item 815,763 面第四版，Get-Content source/rig.py、Three 灯光库。apply_patch studio.js、engine.js。assemble、check、browser --draft。view_image 正面、前翼、车手眼位与实车方向盘 | 启用两盏矩形区域灯，局部 +Z 最短旋转复现翼片推杆，四根前悬挂杆端点位置符合，11 个姿态最大误差 1.08 × 10⁻⁷ m。桌面断网图集 457 ms，模型 4,302 ms。Hero、Driver、WheelFront 三组约 3.2 s 演示各 121、125、177 FPS。父任务和运行部件代理已获反馈。 |
| 09:43–09:46 | view_image Track1Driver、MirrorL、Gallery，Get-Content Three 灯箱着色器、page.html，Python Pillow 只读统计内嵌纹理。apply_patch motion.js、page.html 和检查程序 | 加入翼片 475 ms 与轮组拆装 780 ms 平滑行程，支持减弱动态效果。确认最大内嵌纹理 4096 × 4096。 |
| 09:46–09:49 | apply_patch softboxes.json、occlusion.py、studio.js、engine.js、assemble.cjs，node preview/assemble.cjs --draft，node preview/browser.cjs --draft | 首次补丁中匹配的灯位行不正确，按原文件修正后完成。基于 Embree 给 138,349 个固定顶点预采样三组面光源可见度，加入 Halo 下缘暖色反弹与地面细颗粒。完整流程成功，前翼透光过亮改善，地面仍需降低颗粒幅度。 |
| 09:50–09:54 | collaboration.send_message wheel_controls，Get-Content controls.py、rig.py，node 只读材质清单，apply_patch 旗灯与转速、设备丢失处理、灯位、前后气动推杆机位。assemble / check / browser --draft | 六枚旗灯与 15 枚换挡灯独立。按 Blender 新灯位减少宽亮斑。23 个机位通过，0–15 级逐级检查真实三维发光材料。Chrome 强制设备丢失和缺少解压能力两条路径均回到可用图集。 |
| 09:55–09:58 | node preview/browser.cjs --draft --mobile，CHROMIUM 指向 Microsoft Edge。Playwright 记录快速触摸拖动后的 click 时序，apply_patch gallery.js，复测 6 种触摸间隔，view_image Instruments、Marshall。apply_patch preview/README.md | Edge 在高速甩动后吞掉首次复位按钮点击。对画布与照片阻止默认惯性滚动，保留 Pointer Events 的拖拽和缩放。复测触摸全部通过。Edge 159 手机模拟 393 × 852 图集 278 ms、3D 4,142 ms。 |
| 09:59–10:02 | Get-Content source/render.py、stage.py，view_image Cab2Pedals、Cab2ColumnDetail，apply_patch 机位、踏板与投影验收。collaboration.send_message 父任务 | 新增踏板、靠背、安全带锁扣与转向柱机位的条件支持。验收器开始遍历实际可见顶点，独立于取景凸包检查裁切。已向父任务反馈踏板视角遮挡。 |
| 10:02–10:04 | Copy-Item Cab3 到 work/web-draft，Get-Content CREDITS.md、source/cockpit.py，apply_patch page.html、gallery.js、engine.js 与检查程序 | 引入 879,276 三角面新版、28 列机位、CC BY 4.0 本地入口和主模型署名。驾驶舱后部、转向柱和两踏板加入近景。 |
| 10:04–10:08 | Get-Content source/lighting_clusters.py，GLB 图元统计，apply_patch occlusion.py、engine.js、browser.cjs。assemble / check / browser --draft，view_image Rear-Rain、Backrest、Pedals | 13+15+15 颗尾灯实际顶点中心逐颗加光晕。踏板凸包加入自动取景，原始顶点投影检查共 30 组，桌面通过。图集 172 ms，模型 6,010 ms，约 86.1 / 83.8 / 172.3 FPS。发现绒面导出白色光泽因子导致亮灰，已反馈。 |
| 10:08–10:11 | apply_patch studio.js、engine.js、browser.cjs、check.mjs、README.md。assemble / check / browser --draft --mobile，view_image Backrest、Driver、Pedals、Pedals-Pressed | 在旧母版仅给白色光泽时恢复 Microfibre .087、Harness twill .192。检查母版和预览模型均 0 错误、0 警告。Edge 首轮高负载见右拨片不动。踏板后的橙色内壁已反馈。 |
| 10:11–10:13 | Get-Content motion.js、gallery.js、browser.cjs、telemetry.js，apply_patch motion.js、browser.cjs、engine.js、telemetry.js。Edge 断网复测 Cab3 | 拨片按同演示的有界帧时间推进并比对实际节点角度。第二轮手动仪表部分数值被拨片动作触发的限频跳过，已限定只对自动演示中的连续数值限频，挡位、灯数、模式、旗灯变化立即绘制。 |
| 10:13–10:15 | assemble / check / browser --draft --mobile 与 browser --draft，view_image Backrest，Node 核验两个 report 的 index_sha256、source_sha256 | 同一 Cab3 预览版本断网复测通过。桌面 Chrome 159 首图 338 ms、三维 5,302 ms，三个机位 94.9 / 88.6 / 176.6 FPS。Edge 159 手机模拟相应 412 ms、4,907 ms，116.1 / 138.6 / 156.4 FPS。两端各自 30 / 28 组特定顶点投影零裁切，两侧拨片均达 .040 rad，镜像验证通过。设备丢失和不支持解包时桌面回退成功。 |

## 阶段结论

2026-12-26 10:15 UTC · Codex。Cab3 预览位于 `work/web-draft/index.html`，独立联调通过。报告见该目录下 `checks/web/{integrity,report}.json` 和 `checks/web-mobile/report.json`。机位样图混用阶段性摄影棚草图，详细的渲染质量对照与正式测速以最终重建为准。Edge 触摸模拟仍使用本机 RTX 4060，数据不能推断手机硬件帧率。父任务指定在定稿生成前暂缓正式装配。

## 第二轮 · Lac2 精简版

2026-12-26 · Codex。父任务要求继续在临时副本中完善新版车漆、座舱、底板灯位、拆轮、手套与机械静帧，特别复测镜中反馈、快速切换和手机手势。最终目录仍等母版成图。

| 时间 UTC | 工具和输入 | 结果 |
| --- | --- | --- |
| 10:51–10:53 | functions.exec 检索工具，Get-Content checks/cameras.json、source/stage.py、render.py、preview 源文件、Embree pxd，Node 只读 Tight.glb 材质 | sequential-thinking、shrimp-task-manager、code-index 仍未接入，沿用本地任务日志与 PowerShell。四种漆层均有独立法线、粗糙度和清漆参数。绒面因子已在母版修正。EmbreeDevice 不接受线程参数，改用 Python 子进程亲和性。 |
| 10:53–10:54 | apply_patch occlusion.py，Copy-Item work/Tight.glb 和 Lac2、Lac1、Trim3、Trim2、fit1POV、fit1POVWheel 机位到 work/web-draft，.venv Python --rays 12，Get-Process | 预计算实际限制处理器 0 和 2，亲和性掩码 5。817,018 个顶点和 333,315 个固定顶点见灯率共用 32.78 秒。未改原件或其他会话文件。 |
| 10:54–10:57 | apply_patch assemble.cjs、check.mjs、gallery.js、motion.js、engine.js、studio.js、surface.css、page.html、browser.cjs。assemble 与 check --draft | 新增车载摄像头、进气口、测压管、引擎盖、正交底板、78% 拆轮及手套静帧。按部位筛选，机位键 1–8 和键盘缩放，浏览图集时后台准备。第一轮 41 张图，模型与预览 0 错误 0 警告。 |
| 10:57–10:59 | browser --draft --quick，view_image Lac1Hero、Lac2Driver、Lac2Underfloor、Lac2WheelFront、SWTelemetry 和实时截图 | 首次底灯着色变量未传入，Three.js 报 needsUpdate 未定义。修正 shade 参数后通过。对比发现 LCD 防眩层过灰、胎后应有灯板反光及拆轮截图重名。 |
| 10:59–11:03 | Get-Content source/stage.py、Three Reflector.js 和 WebGLRenderer.js，Node 只读灯材质，apply_patch studio.js、mirrors.js、telemetry.js、engine.js、browser.cjs、页面和检查程序。browser --draft --quick | 使用三个底灯预设并复用在场矩形灯。方向盘默认 LCD 保留原底图，挪近防眩层亮度和自发光。为后视镜及倒影载入真实灯面，按原车位置、视角和遮挡绘制。首次带地面反射的冷启动 19.24 秒，其中首帧同步编译 13.39 秒，改为绘制前将线性反射程序送入预编译队列。 |
| 11:03–11:06 | Get-CimInstance Win32_OperatingSystem、Win32_Process，nvidia-smi，apply_patch studio.js、engine.js、README.md。浏览器串行离线复测，view_image Model、Driver、Service、Side | 镜中尾灯板需要使用向内的 −Z 面。修正后与 Lac2 车手眼位亮条位置相符。Chrome 首帧总耗时 6.21 秒，实际绘制约 698 ms。发现固定 mip 级在地面高亮边缘产生方格。 |
| 11:06–11:09 | Get-Content studio.js，apply_patch 公用两级高斯滤波、真实后轮移动差分、触控、键盘连按、连续解压，Copy-Item PU1 后缀对应的输出，Edge --draft --mobile | 高斯滤波补丁首次上下文不一致，按实际文件重做。新增原件拆解三幅静帧。镜像测试将同侧后轮移至 78% 行程，测量屏幕变化后就地恢复。模型分段解压至单个预分配缓冲，减少峰值占用。所有浏览器验证结束后由 finally 关闭进程。 |
| 11:09–11:16 | assemble / check / browser --draft 和 --mobile，view_image 手机 320 × 680、844 × 390、图库和缩放 | 44 张影棚图、39 处交互机位、5 幅静帧。双端主体流程均通过。Edge 触控模拟快速截图偶见首图只有背景，且放大后图像字样模糊。首图改为优先取深链接图片，验收等待解码与两次动画帧。放大按目标布局尺寸从母版 PNG 重新采样。 |
| 11:16–11:19 | apply_patch gallery.js、surface.css、page.html、browser.cjs 和 README.md。assemble / check --draft，Edge --draft --mobile 与 Chrome --draft 串行复测，view_image、Node 哈希核验、Get-CimInstance Win32_Process | Edge 首图及放大细节已修复，2.3 倍时图宽从 393 变为 904 像素，双指实测 2.69 倍。2 份报告和 1 份校验记录同源同版，两端控制台错误与警告均为 0。测试页面、浏览器进程和临时配置已释放。 |

### 第二轮验收

2026-12-26 11:19 UTC · Codex。当前临时预览 `work/web-draft/index.html` 读取 `work/Tight.glb` 的独立副本，SHA-256 为 `9c0a9b6c6475c5cd905b1b037e2c1f9b1bca1d12584e20bae79148b79b6b9166`。保留 973,850 三角面，2,364 个绘制网格在相同父级和材质内合为 533 个。原件二进制数据 72,066,924 字节逐字节不变。原件和预览均通过 Khronos 验证，0 错误、0 警告，31 项非二次幂贴图提示。实际性能取自本机 RTX 4060 与其他任务并行渲染期间，三组 FPS 分别为整车、车手眼位和方向盘正面。

| 断网浏览器 | 图集首图 | 首次 3D | 三机位 FPS | 投影裁切 | 左 / 右镜后轮移动变化像素 |
| --- | ---: | ---: | --- | --- | --- |
| Chrome 159 桌面 1440 × 900 | 584 ms | 8,069 ms | 73.0 / 93.9 / 176.3 | 指定 33 组无裁切 | 53,301 / 53,309 |
| Edge 159 模拟 393 × 852 触屏 | 986 ms | 6,873 ms | 98.1 / 166.8 / 176.2 | 指定 31 组无裁切 | 4,103 / 4,148 |

五幅静帧均能跳至对应三维外观并原路切回。16 次连续机位按键合并至一帧，两端分别用时 86 / 69 ms。左、右后视镜均通过双靶方向核验。此阶段的图集和模型系过渡稿，实车对照及交接文档链接由父任务在正式目录装配。其他约束和复现命令见 `preview/README.md`。

## 第三轮 · 仅七幅必需成图

2026-12-26 · Codex。用户要求暂停额外图片和视频，父任务将预览图集限定为 Side、Front、Rear、Top、Driver、WheelFront、WheelBack，默认打开 Side。其余三维机位独立。此前两轮涉及额外图像的设置和计划至此停用。本轮仅使用旧草稿里已有的七个 PNG 和 GLB 副本，不启动 Blender，不生产缩略图、截图、仪表图或视频。仅在临时目录装配。

| UTC | 工具和对象 | 结果与决定 |
| --- | --- | --- |
| 11:30–11:33 | 查询工具清单，Get-Content、Select-String、Node 读取 preview 脚本、source/render.py、source/powertrain.py、checks/cameras.json 和 GLB 节点 | 本轮依然缺少 sequential-thinking、shrimp-task-manager、code-index，沿用本地检查和任务清单。旧测试副本不含新 Powertrain 子树。先做分组检测、测试层级及按需机位。 |
| 11:33–11:35 | apply_patch 更新 assemble.cjs、page.html、surface.css、gallery.js、check.mjs、browser.cjs、studio.js、telemetry.js 和 engine.js。Copy-Item 机位 JSON 到草稿副本，node --check、assemble.cjs --draft、check.mjs --draft | 移除额外静帧和 FFmpeg。七幅图用原 PNG，编号和分组供独立三维菜单使用。46 处三维机位不依赖同名图像。试验节点的两个冷却分支、两种单体壳名称、转向总成、制动罩与车轮共六组显隐验证通过。复用已有遮蔽缓存。 |
| 11:35–11:37 | Get-CimInstance 检查可用内存，串行 Chrome、Edge browser.cjs --draft，Edge 加 --mobile。apply_patch README.md。Node 汇总数字 | 两份断网报告通过。发现三次仪表像素采样产生 Canvas2D 频繁读取提醒。显式保留以绘制为主的加速画布，验收使用三个数值指纹。 |
| 11:36–11:38 | Get-Content 与 Select-String 将灯位和工作台核对到 source/stage.py、source/render.py，apply_patch studio.js、engine.js、telemetry.js、browser.cjs、gallery.js 和 README.md | 三个动力机位预设按工作台抬升 137 毫米，反射和接地随高度更新。补上模态菜单文字、直接机位链接和窄屏按钮溢出检查。最终母版分组齐全后另测 PowerUnit、Cooling、Headers。 |
| 11:37–11:39 | node --check、assemble / check / browser --draft，Edge --mobile。Node 比较报告 SHA-256 和实际资源，Get-ChildItem 检查文件增量，Get-CimInstance 检查测试进程 | 两端报告同版，零错误零警告。新产物只有临时 HTML、JS 和 JSON。浏览器已退出，未生成新图片或视频。 |

### 第三轮验收

2026-12-26 11:38 UTC · Codex。前述 973,850 三角面草稿，双端各读七张图和 46 个机位。浏览器离线，跨模式记忆、直达链接、按组筛选、键盘、触屏、仪表数值和机构校验均通过。相同 RTX 4060 上，整车、车手眼位、方向盘正面分别统计 3.2 秒。手机只模拟触控与视口。

| 端 | 图集首图 | 初次 3D / 再次进入 | 三机位 FPS | 投影裁切 | 左 / 右镜后轮移动变化像素 |
| --- | ---: | ---: | --- | --- | --- |
| Chrome 159 桌面 1440 × 900 | 350 ms | 7545 / 37 ms | 103.4 / 113.5 / 176.9 | 33 组为 0 | 53301 / 53309 |
| Edge 159 触控模拟 393 × 852 | 608 ms | 7338 / 34 ms | 129.2 / 178.6 / 177.0 | 31 组为 0 | 4102 / 4147 |

两端 16 次连续切换分别在 88 / 81 毫秒内合并到一帧。详情见 `work/web-draft/checks/web/integrity.json`、`work/web-draft/checks/web/report.json` 和 `work/web-draft/checks/web-mobile/report.json`。三组动力视图当前只通过节点夹具验证，仍待新版生产模型实测。正式目录未装配。

## 第四轮 · 正式 GLB 联测

2026-12-26 · Codex。父任务提供更新后的 GLB，准许在草稿测试动力机位和性能。未触发额外图像、视频或截图输出。正式首页须等七张最终 PNG 到位。

| UTC | 工具和对象 | 结果与决定 |
| --- | --- | --- |
| 11:39–11:41 | 工具清单、Get-Content、Node 读 GLB 节点与预览代码，Get-CimInstance、nvidia-smi、Copy-Item、Get-FileHash | 三个首选的思考、规划、索引工具仍未接入。局部检查 12 个动力分组、机位、内存余量。只把新版 GLB 和两份 JSON 复制到 work/web-draft。 |
| 11:41–11:43 | apply_patch occlusion.py、softboxes.json、assemble.cjs、studio.js、engine.js、check.mjs 和 browser.cjs。Python -B occlusion.py --source work/web-draft/MCL40.glb --rays 48，node --check | 限两个逻辑处理器，120.28 秒。892917 个顶点采样环境遮蔽，372814 个固定顶点估算灯面可见度。工作台另算 52357 个顶点，撤去左右冷却器时为 41533 个。两组属性共 375560 字节，切换时仅改写已分配顶点缓冲。 |
| 11:43–11:45 | node preview/assemble.cjs --draft --full-ao、node preview/check.mjs --draft、node preview/browser.cjs --draft，Node、Get-CimInstance 复核 | 母版和预览均 0 错误、0 警告，33 项非二次幂图像说明。初测旧 Cooling 有 20 个管道顶点出框。104 个紧固件的加载器冗余容器导致首帧 893 次绘制。Win32 七个浏览器进程私有字节 3206787072，专用显存 924696576 字节。原报告留在临时检查目录 release-before-batch.json。 |
| 11:45–11:47 | 检查 Three.js WebGLTextures.js、GLTFLoader.js，apply_patch studio.js、browser.cjs 和 README.md，复制父任务更新的 38.3 毫米 Cooling 机位。重复装配、校验、Chrome 和 Edge 触屏断网测试，Node 汇总，Get-ChildItem、Get-FileHash、Get-CimInstance 确认 | 对本地矩阵为单位阵的紧固件，按原 Spin 或 Camber 转轴及材质合批。静态贴图所有采样器上传完才释放解码副本。测到关闭 77 张 ImageBitmap，按每像素四字节计 398642464 字节。首帧降至 597 次绘制。私有字节 2827771904，专用显存 956854272 字节。测量含进程基础开销，显存未下降。浏览器测试进程已退出。 |

### 联测结果

正式 GLB 和草稿副本 SHA-256 均为 `d89250f2073d05116d64ee985910431640bcac83216c53cd343f5a7318516101`。预览保留 2288 节点、1071743 个三角面、78 张纹理和 150 种材质。原二进制属性 77943344 字节完全不变。2178 个 glTF 网格含 2378 个图元，实时画面合为 593 个绘制网格，首帧含地面等共 597 次绘制。

| 端 | 初次 3D / 再次进入 | 整车、眼位、方向盘 FPS | 左 / 右镜后轮移动变化像素 | 物理机位 |
| --- | ---: | --- | --- | ---: |
| Chrome 159 桌面 1440 × 900 | 8425 / 38 ms | 88.7 / 98.8 / 176.6 | 53297 / 53304 | 49 |
| Edge 159 触控模拟 393 × 852 | 7626 / 30 ms | 103.9 / 170 / 176.9 | 4100 / 4148 | 49 |

两端断网，仅七张图，控制台错误和警告均为空。动力单元、散热芯、排气歧管目标分别核对 Powertrain 51961、CoolerL 5412、ManifoldL 3802 个顶点，更新后均无裁切。拆解机位中部件可见范围严格限于 Powertrain 及两个 Cell，歧管机位另剔除 CoolerL 与 CoolerR。三组光照与回到整车后的缓冲数据均完全相符。性能取自本机 RTX 4060 与并行任务，触屏模拟使用同一 GPU。底图仍为草稿，数据见 `work/web-draft/checks/web` 和 `work/web-draft/checks/web-mobile`。

## 2026-12-27 · Codex · 正式版复测

影棚保留七张主图，另从导航进入 29 张摄影与影片。新增中央冷却器 UpperCooler 检视。装配使用 48 个半球方向和每灯 24 条采样光线。最新版 GLB、真实 PNG 清单和 50 个机位都按正式文件路径重做。Chrome 与 Edge 触屏模拟在离线上下文完整运行，二者均通过。当前记录优先于此文的草稿测试数据。

[网页完整性](../checks/web/integrity.json) · [桌面](../checks/web/report.json) · [触屏模拟](../checks/web-mobile/report.json) · [九组对照](../checks/comparison.json)

## 四个实时检视机位

2026-12-27 06:10–06:18 UTC · Codex，展厅子任务。本轮仅前端源文件、临时草稿、说明和本记录。由主任务执行正式装配、Chrome 桌面与 Edge 触屏复测，本轮未启动 Blender、浏览器或 GPU。先前 50 个正式机位的记录保留，以下 54 个机位数据来自草稿。

| UTC | 工具和参数 | 结果 |
| --- | --- | --- |
| 06:10–06:12 | 工具清单、Get-Content、Select-String、Node、Python -B，只读 source/stage.py、render.py、finish_maps.py、预览源码和 GLB | 首选 sequential-thinking、shrimp-task-manager、code-index 仍未接入。沿用本地工具。通过 Three.js 真实几何和 Pillow 读取 alpha 范围。Node 最初解析数据 URI 缺少浏览器 ProgressEvent，改为内存中的标准二进制 GLB。Python 控制台输出圆点时遇到本地编码错误，改由 Node 检查材质，正式 Python 检查只输出 JSON 数字。 |
| 06:12–06:14 | apply_patch 更新 assemble.cjs、page.html、surface.css、gallery.js、motion.js、studio.js 和 engine.js | 分离印刷与制动盘机位，按源场景划分制动盘、盘罩和外侧风道的批次。左前盘罩和贯孔特写可慢转制动盘，带罩机位另可原位移开、装回盘罩。常规 Brake 按照源场景另移开内层盘罩。独立机位另设三盏近景灯，减弱装车状态的遮蔽近似。 |
| 06:14–06:16 | Node CPU 模式使用 GLTFLoader，apply_patch 更新 check.mjs、browser.cjs，Copy-Item 草稿副本，node --check、node preview/assemble.cjs --draft --full-ao、node preview/check.mjs --draft | 不依赖网页的 Node 测试只在内存里跳过浏览器专用纹理解码。混合模式、几何及运动轴来自真实预览 GLB。印刷以嵌入 PNG 的非零 alpha 范围逐三角裁剪 UV 后投影。制动器显隐由独立的母版分支数量核对。初测通过，54 个三维机位、7 张图、4 个动力检视、11 个显隐样例。 |
| 06:16–06:18 | Node 控制器无浏览器测试，Get-Content 核对署名与印刷源，apply_patch README、标题和动态阴影。重复 --draft --full-ao、check.mjs --draft 和 Get-FileHash | 慢转开始、暂停、盘罩开合与还原先前转向均通过。两次完整性检查的母版与预览模型均无错误、无警告。最终确认正式首页、预览包、遮蔽缓存和原有正式报告的摘要未发生改变。 |

最新机位清单 SHA-256 为 `5c2260eeb5722412657ef2ee231904613f880b597e142c80f3c3b54c6b4bb28a`。带罩总成有固定件 13020 面、盘罩 13316 面、旋转件 98376 面，旋转件包含 61920 面的贯孔网格。三维轮轴从 0° 到 73° 时盘体参考点位移 0.198671 米，卡钳与盘罩两点均为 0。独立带罩视角的 96981 个可见顶点无裁切。裸盘视角遵从母版构图，放大边缘孔道。

参考画幅 1440 × 712 与 393 × 652 下，右侧 Club Avolta 贴花实际油墨区域与 44 个三角面相交，Halo 跃豹与 4 个相交。裁剪后的 150 和 16 个投影点全部落在画幅内。报告见 [草稿完整性记录](../checks/cinema/index54-draft.json)。浏览器验收另测 `detailLinks`、`prints`、`brake` 和 Shield 投影，真实 WebGL 亮度与触控效果以主任务复测为准。

## 2026-12-27 · Codex · 后制动器和主动翼演示

本轮在工作区内更新展厅源码、操作说明及验证程序。只对 `work/web-draft/` 运行临时打包和 CPU 检查。正式装配与 Chrome、Edge 的 WebGL 测试由主任务统一执行。未运行 Blender、浏览器、GPU 测试或截图。

| UTC | 操作与依据 | 结果 |
| --- | --- | --- |
| 06:42–06:45 | 查询工具清单，使用 Get-Content、Select-String 和 Node 核对已有 Shield、Rotor、Brake、动力拆解和演示流程。sequential-thinking、shrimp-task-manager、code-index 与 Exa 不可用，沿用本地检索及 web.run 阅读 [McLaren 技术问答](https://www.mclaren.com/racing/formula-1/2026/answering-your-questions-about-f1-regulations/) | 前后制动器按各自外倾轴拆件，直接读取 GLB 的窗口与针柱数量。问答给出 0.4 秒切换窗口，单片翼可能在一半以内完成。选 190 毫秒作为同步演示时间，非车队实测。 |
| 06:45–06:49 | apply_patch 更新 preview/ 下的 assemble、gallery、page、surface、studio、engine、motion 及 check、browser 源码。Copy-Item 仅从 work/cinema/shanghai 复制 GLB、轴心和相机到 work/web-draft，执行 node preview/assemble.cjs --draft --full-ao | 将草稿烘焙脚本放入草稿目录独立运行，正式配方与缓存保持原样。两核 48 个半球方向、每灯 24 条射线，95.31 秒。后轮制动器机位用低位仰拍和独立灯位。盘罩和针柱单独保留节点及 extras。 |
| 06:49–06:52 | node --check、node preview/check.mjs --draft、Node 模拟操作台按键与帧时钟，apply_patch 调整 engine、motion 和 README | 首测发现前轮总成竖屏过小。用真实可见顶点自动适应竖屏，保留横屏默认焦距。独立测试发现演示启动时会带入上一手动操作的时间间隔，已从播放时刻重新计时。手动反向、慢放、拖动接管、减少动态效果、转盘暂停和返回原车视角均通过。 |
| 06:52–06:55 | Node 读取草稿实际材质并用 Three.js Raycaster 检查前景遮挡。apply_patch 把 OrbitControls 取景和射线核对纳入 check.mjs，浏览器断言改为比对实际三角面数。复跑 --draft --full-ao 和 check.mjs --draft，Get-FileHash 对照正式文件 | 55 个三维机位、7 张基准图、13 个显隐样例、1,601 个演示样本、382 个逐毫秒翼面样本通过。草稿母版和预览 GLB 均为零错误、零警告。已发布的首页、脚本、构建清单、完整性报告、桌面和移动报告、正式遮蔽缓存摘要未变。 |

这一轮临时母版 SHA-256 为 `88875b5f7a5a682d8c3f3ddf2a2ccb231af5633e950a53077d7c037aa873e623`，包含新后轮，前轮仍是基线版。左后盘罩可见 23,296 面，静止件 28,588 面，旋转件 91,896 面。罩壳有 8 个窗，卡钳有 97 根针柱。每种材料向 48 个代表三角形发射射线，第一层命中散热针 41 次，命中透气布 3 次。该数字用于确认相机能看到材料，不代表画面占比。

盘体转 73° 时，后轮参考点位移为 0.164171 米，卡钳、罩体、针柱位移为 0。前后总成分别在 1440 × 712、393 × 652、920 × 330、320 × 570 四种画幅取样 12 个转角，无越界。前后轮切换、移开和装回盘罩、低角度相机、慢转和两档翼面动作已纳入桌面与触控脚本。后续新前轮入包时应按 [展厅说明](../preview/README.md) 重新构建，并依次执行完整性、桌面和触控检查。

## 2026-12-27 · Codex · 最终前轮与双孔钳罩复核

| UTC | 操作 | 结果 |
| --- | --- | --- |
| 07:00–07:01 | 工具清单、Get-CimInstance、Copy-Item、Get-FileHash、Node、Get-Content、Select-String | 规划和索引 MCP 仍不可用，按既有本地流程执行。可用内存约 6.2 GiB。只读复制 work/cinema/shanghai 下的 GLB、轴心和机位至 work/web-draft。依据 source/brakes.py 的 front_caliper_fairing 和 source/wheel_assembly.py 的 front_mounts 核对坐标。按新影片目录同步页面与测试中的 30 张摄影。 |
| 07:01–07:02 | node preview/assemble.cjs --draft、node preview/check.mjs --draft、Three.js Raycaster 诊断 | 草稿用两个逻辑处理器，12 个方向及每灯 6 条射线，共 27.24 秒。初次完整性检查发现前盘罩参考点丢失。同材质的 feed 与 jacket 合并时使用 feed 名，面数保持完整。apply_patch 保留前盘罩与双孔钳罩的独立测量点。 |
| 07:02–07:03 | apply_patch 修改 studio.js、check.mjs、browser.cjs。node --check 后重建草稿并复跑 check.mjs --draft。Node 测试操作台及最终 GLB 的翼面与连杆 | 2,688 节点，1,493,536 面，2,943 个原始图元，合批为 926 个网格。原始和预览 GLB 均零错误、零警告。前后制动器四种画幅与 12 个转角均不截断。1,601 个运动样本、13 组显隐断言和 382 个翼面动作时点均通过。六个推杆目标方向最大误差 2.11 × 10⁻⁸ 弧度，四根转向连杆端点最大误差 1.06 × 10⁻⁷ 米。 |

这版 GLB 的 SHA-256 为 `4cda70f5e3091da4c6c621d2be9e232a3c9fdf8bd45ec1b673a1c757328e4fea`。前罩左右各 58 个零件、27,232 面。树脂钳罩、编织封边及金属盘罩的材质、法线和粗糙度贴图保留。左前钳罩风口的 34 条径向射线全部贯通，外圈 32 条对照射线全部命中边缘。默认相机透过两个中心分别看到距孔口 98.87 毫米的 Woven 和 45.15 毫米的 CC • core。相关记录见临时完整性报告的 brake.covers、duct、coatings、sight 及 travel73deg。后罩带八个窗口，97 根散热针随卡钳保持静止。转盘 73° 后，两个盘罩、双孔钳罩、卡钳和针柱的位移均为零。

仅运行 CPU 测试。未启动 GPU、浏览器、Blender 或正式装配。正式分发包与浏览器数据由主任务统一更新。

## 2026-12-27 · Codex · 正式装配与断网运行

以上分阶段试装保留作对照。正式验收采用整车回读后的 `c40ad2e899b3463b3b242f156e17c2a4ced5c1a84ffcb14654168ae3d894e91e`。与最后一次试装相比，只有三条轮胎的 5 个切线分量在重复导出后偏移约 0.0001。详见[二进制比较](../checks/cinema/master-geometry-diff.log)。

- 使用 `node preview/assemble.cjs`，48 方向遮蔽、每盏灯 24 条射线。7 张正式 PNG、55 个实时机位。二进制前缀 89,827,812 字节与原版一致，加入附加通道后为 99,548,012 字节。正式页面所用三维数据见[清单](../preview/build.json)。
- `node preview/check.mjs` 回读实际网页的 model.js 并重算位姿、部件、灯和图像。1,601 个运动时间点、382 个主动翼往返采样均通过。所有检修视角按实体零件分组，前钳罩保留真正的双通口。详见[几何、材质与动态检查](../checks/web/integrity.json)。
- 初次运行 `node preview/browser.cjs` 时，后轮灯组编号在专项检查为 4，在通用检查仍被要求为 3。检查 studio.js 中的独立灯组分支，纠正通用检查，保留[失配日志](../checks/cinema/index55-first-rig.log)。重新运行桌面与触屏模拟。正式 `file://` 壳和渲染脚本未因此变更。
- [Chrome 桌面](../checks/web/report.json)与[Edge 触屏模拟](../checks/web-mobile/report.json)逐一切换 55 个实时机位，并从详情链接直达 ClubProof、HaloProof、Shield、Rotor、RearBrake。两个会话均无错误或警告。整车动态测试分别 64.0 和 88.5 fps，车手眼位 83.2 和 151.0 fps。测试时同一显卡承担其他渲染工作。设备与计时方法详见[验证记录](../verification.md)。
- [实拍与精修对照](../checks/comparison.json)共 12 组，每个浏览器各查 48 处局部，另查 17 个视口宽度。前后罩的两版来自同一套摄影机和照明，微距版增加条形光。两端的版式和直接跳转均通过。
