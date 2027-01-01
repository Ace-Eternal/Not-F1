# AMR26 游戏入口与正赛验收

2026-12-26 · Codex · AMR26-14

本地运行命令为 `node AMR26/game/gp.cjs`。脚本使用 Hall/src 现有 Playwright、独立浏览器上下文和本机 Chrome。可用 VD_CHROMIUM 指定其他本地 Chrome。浏览器离线运行，不需要服务器或 CI。

- 打开 Garage/index.html，检查 AMR26 卡片、车号和预览图解码，点击驾驶链接，识别车型和 2026 混动参数。
- 用真实 Play 入口进入驾驶舱，按 J 在正赛菜单选择两台 AMR26，让 Fernando Alonso 驾驶对手车。按 W 起步，检查暖胎剩余距离变化。退出后复查第一人称和原车。
- 在 AMR26/work 下只读复制根入口，设置本地资源基准路径，添加读取状态的函数。由 W11 打开三车观赛，检验阿隆索 AI 赛车存在、可见、前左轮挂载且已加速，切换至 AMR26 跟拍，再退出并比对原车、视角与对手清理。副本只用于该项检查，测试后移除。

## 操作记录（UTC）

- 10:52 用 functions.exec 核查可用工具，未找到 sequential-thinking、shrimp、code-index、exa。改用 PowerShell、rg 和仓库现有测试。读取 R26/game/gp.cjs、SF26/game/race.cjs、W17/game/entry.cjs、Circuit/source/raceui.js、grandprix.js 和 AMR26/work/current-game.txt 的菜单、挂载、观赛与退出逻辑。
- 10:53–10:54 用 apply_patch 编写 AMR26/game/gp.cjs。node --check 返回成功，项目依赖解析返回 chromium。副本检查首次临时断言正则在多层命令中丢失转义，改用字符串查找和 JS 语法解析，确认本地基准路径正确、只读函数插入位置有效，清理临时副本。
- 浏览器验收须在接入完成后由主会话执行，以上静态检查不代表实车驾驶通过。
