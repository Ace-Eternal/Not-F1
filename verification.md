2026-12-26 Codex
406 of 406 verified
W17 29 267690 31 5
MAC26 29 259715 33 5
W14 180 350614 73 5
PASS mercedes_w17 29
PASS cadillac_mac26 29
PASS mercedes_w14 180
W17 29 267690
MAC26 29 259715
W14 180 350614

## W17 · 63 号　2026-12-26T12:15:27+08:00 · Codex

[本地验收与限制](W17/checks/README.md) · [执行输出](.codex/W17/testing.md) · [摘要](.codex/W17/delivery.json)

原车保留 244,522 面，glTF 为 0 错误和 0 警告，离线游戏、双车、进站、三档精度和图集通过。独立包 248 项，247 个内容摘要和 CRC 复验通过。解压后重开 Blender、驾驶并验证图集。独立展厅未重新烘焙，未做实车工程公差和实体移动设备验证。


<!-- MAC26-11 final -->
## MAC-26 · 11 号　2026-12-26T12:49:09+08:00 · Codex

[模型和实机报告](MAC26/checks/REPORT.md) · [完整验证输出与故障复现](.codex/MAC26/testing.md) · [摘要与重建比较](.codex/MAC26/delivery.json) · [离线包 SHA-256](Play/MAC26.zip.sha256)

- 原始 GLB、5 张交接图保留。1,152 条归属记录覆盖 259,715 面。原件保留 231,530 面，车漆、贴花与 11 号的 UV 偏差为零。重制 GLB 1,165,206 面，0 个 glTF 错误、0 个警告。
- Blender 关闭自动脚本后重载，32 张内嵌文件图、508 个有效驱动器和 34 个机位。转向 37 档、翼片 21 档、拆轮 11 档，已核对原有翼架接合处的重叠。
- 游戏三档 1,165,206、543,831、334,138 面。选车、制动回收、换挡、混动、主动翼、左右镜面、进站、双车及独立圈速实测通过。30 组可拖动对照和 46 张图集原图全部可用。
- Play/MAC26.zip 共 294 项，793,354,219 字节。CRC 与解压后 293 个内容摘要全部通过，清单另计。解压后的启动、驾驶、车库、图集、工程和 GLB 导回均通过。第二份独立解压副本从原车与高清资源重建，游戏包及 55 张源贴图逐字节一致，GLB 有 14 个切线浮点分量约 0.00010 的细微变化。
- 视觉近似、公共着色器 X3595 提示和未测平台详见本车报告。展厅只更新本车清单并还原车库缺失背景，没有重新烘焙整座展厅。验证均为本地执行。


<!-- W14-44 final -->
## W14 · 44 号精修验收
2026-12-26T13:42:23+08:00 · Codex · W14-44 · 本地验证通过

- [Blender](W14/W14.blend)、[GLB](W14/W14.glb)、[驾驶](Play/W14.html)、[图集](W14/index.html)、[42 秒无声游戏演示](W14/previews/W14.mp4) 和 [离线包](Play/W14.zip) 均已交付。
- 原件 350,614 面、73 张原图通过核验。保留 159 网格、311,666 面，源坐标最大误差约 0.0002593 mm，源 UV 最大误差 0。三档 1,167,312 / 447,637 / 194,961 面。glTF Validator 为 0 错误、0 警告。关闭自动执行后工程重开及 GLB 导回通过。
- 校准 0.785 仅执行一次。76 组轮胎、306 组后翼、74 组手腕、185 组头盔、42 组手指及 44 组拆轮姿态通过指定检查。档位、踏板、换挡灯、倒车镜、ERS、仅后翼 DRS、进站及双车完赛均在本机控制验证。原车/精修 35 组可拖动对照和 32 张实机图均可打开。
- [归档](Play/W14.zip) 共 456 项、1,006,571,095 字节，包含 455 份内容文件及一份清单。CRC 和全部文件校验通过。包内工程、GLB、车库、实驾、双车、摄影棚、影片和图集运行后复核通过。使用相同比赛种子时两份临时测试页的 7 个状态完全一致。第二份带中文与空格的独立解压路径重复装配和扩展回归通过。[校验值](Play/W14.zip.sha256)
- 4K 指渲染尺寸，三张关键原车涂装图仍是 1024²。独立重建的游戏资源逐字节一致，GLB 有 18 个切线浮点分量微差。内部细节按照片近似，游戏参数未以车队 CAD 或遥测验证。已验证展厅单车导入，离线包不含整座展厅。模型遵循 VTX 的 CC BY-NC-SA 4.0 非商业许可。

[模型与游戏报告](W14/checks/REPORT.md) · [完整输出](.codex/W14/testing.md) · [交付复核](W14/checks/delivery.json) · [独立审查](.codex/W14/review-report.md) · [复现](W14/source/BUILD.md) · [署名](W14/CREDITS.md)
2026-12-26T16:47:50 Codex AMR26 | git show build_windows.py、curl 读取 Racecraft 2.1.0 资源片段，Python zlib 提取两档，amr.py 检查通过 348573/188690 面，Blender 高模导入 15 对象 29 图，view_image 核对并纠正两车预览上下方向，更新 AMR26/AUDIT.md、PROMPT.md。未跑游戏。
2026-12-26T16:54:20 Codex | Edge Sketchfab Original format 两车下载，zipfile CRC、PIL 解码、SHA256、Blender 5.3.1 导入均通过。AMR26 271170 面，MCL40 与旧副本一致。查看原件几何图，更新 AUDIT 和 PROMPT。
2026-12-26T17:02:24 Codex play-c1d5869 python restore_assets.py --game --verify 输出 23 of 23 verified。Edge Playwright 入口跳转 #sf26-cockpit，按 W 后读取 LAP 01、FERRARI • SF-26 44、W ACCELERATE，未确认车速。
2026-12-26T17:53:19 Codex | 专用检索和规划工具不可用。Sketchfab API、web、Edge 下载 FW48 VF26 VCARB03 及前翼。Python CRC SHA256、Blender inspect4.py、render4.py 与 view_image 复核三车及两 STL。FW48/VF26 共用几何，VCARB03 导入少61面，A526 无可验证开放整车。报告见各车 AUDIT.md。

### 2026-12-27　Codex　NOT-F1 正赛与尾胎复核
- 使用本项目 .venv、FFmpeg、Blender 5.3.1 本地验证。执行记录、样本和逐帧结果在 .codex/film1080/logs 与 tests 目录，原始影片和模型保留。
- test_film.py Choreography 18 项通过（regression_start2.err，27.458 秒）。覆盖 12 车路径、灯位、轮程、焦段、湿区和 126 帧液面。test_launch_mist、test_shallow_pools 增补回归 2 项通过（3.226 秒）。镜位、十二车轨迹及 48 个轮胎的姿态与发车图像所用数据一致。
- verify_video.py 对 NOT-F1/RB20-Forest-1080p.mp4、NOT-F1-Spray-1080p.mp4、NOT-F1-Race-1080p.mp4 分别解码 240、720、1104 帧。镜头内局部帧 125 起，后轴每帧行驶 41/48 米。第一批打在镜头上的水珠在局部第 131 帧出现。保留参考影片 RB20-Water-1080p.mp4。
- Get-FileHash 与 .codex/film1080/logs/source.csv 的 7 个源文件比对一致。信号塔时间轴使用 103 个读数，沿用项目每 0.1 秒一次的刷新。

### 2026-12-27　Codex　前轮水花与 1080p 成片

- 以 .codex/film1080/ 为工作目录。日志均在该目录的 logs 下。使用 Blender 5.3.1、项目的 .venv、FFmpeg 和 ffprobe 本地检查。单元、冒烟与成片测试均已执行。
- .venv/Scripts/python -X utf8 .codex/film1080/test_film.py 全部 30 项通过，171.293 秒，无跳过。详见 regression_final.err 与 regression_final.txt。覆盖 12 车轨迹、轮胎转动、灯光、仪表、取景、碰撞、积水边界、前轮 175 步和原液面 126 步、两种水滴网格、后轮正常速度、镜头水珠和声音。
- 截图位置由局部 103 帧调整到 130 帧。最慢 19 个间隔延至 57 个间隔，前轮 58 个画面对应不同液面。front_motion.csv 的局部水花像素变化最低 7.189 / 255，逐帧均有运动。对照 RB20-Forest-1080p，慢放前和恢复原速后相同位置的画面，压缩版平均像素差的最大值为 0.794 / 255。未变速部分的原始音轨逐样本一致。
- verify_video.py 全部解码 6 秒、60.5 秒和 115.5 秒播放版，以及 6 秒与 115.5 秒两个 ProRes 422 HQ 版本，帧数分别为 288、2904、5544、288、5544。检查 48 fps 时间戳、BT.709、上下边带、亮度和两声道。正片开场八帧低亮度属于棚拍亮灯。首尾和 53 秒连续跟车、90.21 秒水珠、91.11 秒后胎及展厅结束已抽帧试听。报告见 release_mp4_0 至 5、release_hq_0 至 3 和 tests 下的逐帧 CSV。
- 1080p 正片解码像素与 9 段工作文件一一相同。独立的过水、赛道片段与正片相应区间的视频包全部一致。母版音轨为 48 kHz、24 位 PCM，每声道 5544000 个采样，与浮点混音转 24 位的结果完全一致。46 次正片和母版跳转通过，见 seek_final.json。五个文件的时长、快速起播检查与 SHA-256 见 final_check.json。
- 正片可见画面 1920×804，H.264 与 10 位母版逐帧 SSIM 平均 0.986686，最低 0.977233，过水平均 0.985864。正片播放版响度 −15.2 LUFS，响度范围 12.0 LU，四倍重采样峰值 −1.53 dBTP，见 cinema.ssim、water.ssim、volume_final.txt 与 regression_final.txt。
- 试片初次合成因主动暂停 GPU 作业时第 133 帧尚未生成，被编码前检查拦下。保留已完成帧，续渲后重新验证。近景水滴边缘偏硬的问题经网格细分、局部方向校正和重渲解决。七个源文件与用户原始五秒样片校验未变。

### 2026-12-27　Codex　NOT-F1 黑底片名定稿
- 最终版本保留原片全部内容，115.5 秒从展厅切入黑底白字 NOT-F1。只有这一行，持续 120 帧，整片 118 秒。片名使用拍摄脚本中的粗斜体，实字约占画幅宽度 36%。
- 运行 .codex/film1080/cut.py titled 与 titled hq，再以 verify_video.py 解码。NOT-F1-Final-1080p.mp4、NOT-F1-Final-1080p-ProRes.mov 各 5664 帧，NOT-F1-Ending-1080p.mp4 共 504 帧，均为 1080p 48 fps。抽查展厅末帧、字卡首帧、末帧和片尾声音。
- 本地 test_film.py 中 FilmPrint.test_end_title、test_original_film_preserved、test_gallery_end 三项均通过。两种编码前 5544 帧的视频包与既有版本逐个相同，原段音轨采样最大差值均为 0。字卡居中，六个字符，新增段无声。日志在 .codex/film1080/logs 的 regression_name、qc_title_main、qc_title_hq 和三个新成片的逐帧 CSV。

### 2026-12-27　Codex　NOT-F1 电影调色
- 工作目录为 .codex/film1080，以下日志名对应 logs 下同名的 .txt 和 .err 文件。仅使用本地项目环境与 FFmpeg。上一版成片与两种原片名、原始混音的指纹在 film_sources.json。
- 运行 test_film.py Choreography FilmPrint，32 项通过。复用解码校验函数后，再运行 FilmPrint.test_master_frames 及 CinemaGrade 的 test_curve、test_grain、test_water_exposure、test_contact，5 项通过。见 film_existing_series、film_shared_checks。
- 冒烟采用 water 的第 164 至 179 帧，单次调色同时输出 8 位 H.264 与 10 位 ProRes HQ。保留 16 位 RGB 输入，原有画幅和声音不参与调色。另以 96 帧过水试片验证上下对照。见 tests/rear-film.jpg、film_units、compare_smoke、tests/AB-water.mp4。
- FFmpeg 逐帧对比过水 288 帧与掠过 648 帧。慢放期间调色引入的最大平均亮度变化约 0.10/255。掠过与转向的 143 帧时间匹配全部正确。两排发车灯从 0、2、4、6、8、10 到 0 逐帧复核通过。见 film_water_qc、film_fly_qc、film_grid_cues 和 tests/printed-detail.png。
- 运行 cut.py print 和 release。分镜编码、封装输出见 film_studio、film_grid、film_road、film_mux。verify_video.py 对两种终版各解码 5664 帧和 5664000 个双声道采样。片长 118 秒，原帧率 48 fps、有效画面 1920×804、输出 1920×1080 和 BT.709 不变。片头淡入的低亮度帧数与上一版相同。见 film_verify_mp、film_verify_hq、film_quality、film_print_review.json。
- CinemaGrade.test_film_cues、test_printed_delivery 通过。每个片段都和成片逐帧对齐。两种版本各有 5544 帧经调色，120 帧片名保留原始视频包。两条音轨比较原版压缩包与解码样本 SHA256 均一致。跳转检查包括第 5543、5544、5663 帧，字形为六个，实字范围 (614,466,692,148)。见 film_regress、film_seek.json、film_home_cues。
- 全画幅去黑边后比较 H.264 与 ProRes，平均 SSIM 为 0.983916，最低 0.978056。九组镜头中，调色版与上一版的逐帧运动差分相关系数均大于 0.996。详见 print_full.ssim、film_ssim_final、film_print_review.json。
- 另以 FFmpeg 生成 NOT-F1-Film-Compare.mp4 的五段同步对照，总长 20 秒，960 帧与 960000 个双声道采样。上下同帧亮度相关系数最低 0.988，标签位于画面外，详见 film_compare 和 tests/AB-full.jpg。
- 22:11 整套复跑。以项目 .venv 的 Python 执行 `.codex/film1080/test_film.py`，共 38 项，耗时 231.916 秒，全部通过，无跳过。完整标准输出与测试结论在 .codex/film1080/logs/film_regression_complete.txt 和 .err。
