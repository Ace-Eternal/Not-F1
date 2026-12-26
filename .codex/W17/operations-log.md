# W17 工作记录

2026-12-26 · Codex · W17-63 · 本地时间 UTC+8

相同工具的多次调用按阶段归入对应时间段。源码、运行输出和差异分别留存。

| 时间 | 调用与参数 | 结果 |
| --- | --- | --- |
| 11:15–11:19 | 工具发现、exec_command、PowerShell Get-Content、rg、git status、Get-FileHash。读取 W17/HANDOFF.md、RB20、RB22、R26、Garage 和 Circuit。 | sequential-thinking、shrimp-task-manager、code-index、exa 和 TodoWrite 未提供。改用本地结构化清单、源码检索和验证记录。完成基线与优先级说明。 |
| 11:16–11:24 | Python restore_assets.py、npm ci、Chrome/Playwright baseline.cjs Before、web.run 实车外形资料、view_image 参考相机。 | 冻结原文件和八个游戏视角，照片来源在 W17/CREDITS.md。结构化请求、context-scan 和原始 hash 见本目录。 |
| 11:20–11:38 | apply_patch 与 Python 文件编辑，parts.py --cache-only、calibrate.py、materials.py。Blender 后台 build.py、check.py、clearance.py、glb_finish.py、check_geometry.py、node validate.cjs。 | 999 区域标定。定位仪表遮挡、胎体接触、手部间隙与法线问题，修正后重新导出。原面反查通过。 |
| 11:40–11:53 | render.py、studio.py、game/prepare.py work、pack.cjs work、install.py、baseline.cjs After、check.cjs、road.cjs、view_image。 | 29 幅高分辨率 Cycles 图，五组相同布光和八组实机画面。修正安装幂等匹配、转角限制、后视镜水平映射和接触数值序列化。 |
| 11:54–12:00 | apply_patch 编写 Play/W17.html、图集与浏览器测试。Python 核对公共文件时间和 SHA-256 并写入 public.diff。install.py --publish，node entry.cjs 和 gallery.cjs。 | 主入口与临时入口一致，保留其他车型。四档窗口宽度、键盘、拖动和文件链接通过。 |
| 12:00–12:06 | 原生拨片修正、关闭自动脚本重建和复查，动作重新渲染。MEASURE=1 node check.cjs；pack.cjs 与 install.py 更新。 | 查出 18 个批次因空段偏移复用少 8340 面，缓存改为起始位置加长度，简化器保障非空。复查三档、圈速、胎面、拨片、双车及进站通过。 |
| 12:06–12:10 | 本地独立目录重复标定、导出、验证。Node glTF Validator、Chrome 冷启动、Python 文件比对、apply_patch 整理中文使用和重建说明。 | 两次输出仅 12 个切线分量有约 0.0001 舍入差异。JSON、几何、贴图与源 UV 一致。 |
| 12:10–12:14 | Python source/package.py --extract，node game/entry.cjs work/unpacked、game/gallery.cjs work/unpacked/W17、解压版 road.cjs，Blender --disable-autoexec、portable.cjs。 | 248 项 CRC 通过，247 个文件哈希匹配。解压版能从车库进入图集与驾驶，运行时无包外请求。 |
| 12:14–交付 | Python ast.parse、node --check、git diff --check、文件摘要、临时文件归档、审查记录。 | 无语法或空白错误。保留原车和基线。未推送、未调用 CI。 |

2026-12-26T12:18:09+08:00 · Codex · exec_command / Get-FileHash、git diff --check、Python、view_image 核实交付摘要 8 项、各挂接点唯一性和两幅展示图。批量清理工作副本被执行策略拒绝，未删除文件。改用 Move-Item 将单个、已核对摘要的预览页移至 W17/work/published-preview.html。解压和重建目录保留在本机 W17/work 下，均未进入离线包。
