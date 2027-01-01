# MCL40 · 影片和摄影页

2026-12-27 · Codex · 影片与摄影

| UTC | 工具与对象 | 结果 |
| --- | --- | --- |
| 04:49 | functions.exec、ALL_TOOLS | 未配置 sequential-thinking、shrimp、code-index、exa 或 TodoWrite。沿用本车文档、PowerShell 只读与此清单，未发起网络检索 |
| 04:49 | Get-Content、Get-ChildItem | 阅读 AUDIT、PROMPT、CREDITS、preview/page.html、preview/surface.css、preview/gallery.js 与 comparison.html。现有 1 号矢量、图集缩放手势与调色可复用 |
| 04:50 | Get-Content、ConvertFrom-Json、Select-String、collaboration.send_message | 读取 checks/cameras.json 与 source/stage.py 的画幅比例，确认父任务提供的 13 个镜头起点和 26 项静帧 |
| 04:51–04:56 | functions.exec、apply_patch | 新增独立 film.html。仅内联 HTML、CSS、JS 和矢量图标，使用原生媒体、全屏、模态框、指针及键盘接口 |
| 04:56–04:58 | Get-Content、functions.exec、apply_patch | 复用 preview/browser.cjs 和 source/comparison_test.cjs 的断网环境，新增 source/film_page.cjs。V8 已静态解析内联脚本和检查脚本。按 CREDITS.md 补全改编内容与推定部分说明 |

## 范围

- 影片以本地 MP4 和海报为直接资源。主动点播，支持声音、全屏、时间轴、章节和原片链接。
- 图集用本地 JPG 预览，选择时加载单幅 PNG。按题材筛选，支持键盘、滚轮、拖动和触屏。
- 作者和原作许可直接展示在页面底部。联网仅为主动打开的资料链接所需。
- 便携包只需 film.html 以及 renders 下的影片、海报、缩略图和 PNG 图集。保留原展厅文件，不生成图片、视频和截图。

## 本地检查安排

- 最终媒体就绪后在本地进行一次全量测试。新增盘罩、摩擦盘通风孔与中央冷却器的照片归入机械组。
- 运行 `node source/film_page.cjs`。依次检查 Chrome 桌面和 Edge 触屏模拟，单独复测可加 `--desktop` 或 `--mobile`。使用现有 preview/node_modules/playwright，无需安装。
- 核对海报、片长、画幅、主片 13 段及跟拍 4 段、声量、全屏、拖动、回放、五类筛选、29 张预览图与 PNG 尺寸、原图切换和触屏缩放。报告保存在 checks/cinema/film_page/desktop.json 与 checks/cinema/film_page/mobile.json。

## 双片入口与图集

2026-12-27 · Codex · 06:03–06:25 UTC

- 页头「主片」「赛道」使用同一原生 HTML5 播放器，切换时停止旧片、更新时长、章节、原片、下载链接和封面，保留当前音量与静音状态。浏览器历史支持返回另一片。竖屏控制条置于视频下方。
- 在 384 × 160 和 448 × 252 技术片上验证切换、17 个时间点与历史返回。Chrome 和 Edge 的复核见 [第一次](../checks/cinema/screening-trial.log) 和 [调整控制条后](../checks/cinema/screening-trial2.log)。本次技术片仅验证控制逻辑。
- 此阶段的 29 幅摄影可按「3D」转入展厅。赛道和三张电影棚拍映射到相近整车角度，另外 24 幅引用同名相机。下方逐幅文字可用信息按钮或 I 键收起。说明区和画幅分开，避免遮盖材料和机械结构。四种本地视口的实图试验见 [说明验证](../checks/cinema/screening-notes.log)。

## 2026-12-27 · Codex · 后轮专题

增补 `RearBrake` 后共 30 幅。制动专题在原有整车拆轮和轴端锁母基础上，可以从前轮双罩、后轮透气窗或盘缘微距分别进入检视界面。30 幅图均保留自己的题名、说明和可跳转机位。制作与复测以 [摄影流程](../source/BUILD.md) 为准。

## 慢放、工程帧号和竖幅

2026-12-27 · Codex · 07:55–08:00 UTC

- 控制栏增加逐帧操作，播放中执行也会暂停。键盘逗号后退，句号前进。S 在 1×、0.5× 和 0.25× 之间切换。工程帧号分别为 F0001–F1152、A0001–A0120 和 B0001–B0120。跟拍片第 5 秒切换为 B0001，换回上一帧显示 A0120。
- 在技术片上用浏览器 `requestVideoFrameCallback` 读取实际解码帧时间，同步检查单帧按钮、快捷键、首尾限位、章节和帧号。例如主片 31 秒为 F0745，上一帧是 F0744。旧触屏控制条的点击区域在最窄视口重合，修正后按 320、360、390、475、570、571、620、844 等宽度回归。
- 竖幅和横幅图注可能占用不同行数。测试改为对每张照片独立测量其可视区域并核对四边。两端各检查全部 30 张，附带 37 次原图切换、场景深链及实际缩放和拖动。以上使用正式图集和两段计时测试片。[试片复核](../checks/cinema/screening-trial-layout-fit.log)只作为控制器和相册记录。
