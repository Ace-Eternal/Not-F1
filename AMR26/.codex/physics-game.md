# AMR26 · 游戏物理、正赛与维修区

2026-12-26 · Codex · AMR26 游戏接入子任务

## 范围与据点

仅改 Circuit/source 中 dynamics、grandprix、acoustics、pitcrew、pitmap、raceui 六个 JS 文件及本车的 game/physics.cjs、game/checks/physics.log 和本记录。由主任务统一嵌入游戏，不调用安装器。编号 amr26 具有独立圈速键，使用本作 2026 混动、八挡变速箱及主动翼控制。动力与自动驾驶为游戏参数。接入坐标来自 AMR26/checks/glb.json 及 AMR26.glb 中的局部轮胎包围盒。

| 测量 | AMR26 |
| --- | --- |
| 车头、车尾 Z | −2.732266、2.699030 m |
| 车宽、碰撞中心纵向前移 | 1.916374、0.016618 m |
| 前后轮心 X 绝对值 | 0.777、0.7367 m |
| 前后轮心 Z | −1.479064、1.919903 m |
| 前后轮心 Y | 0.35415、0.35420 m |
| 前后胎面宽 | 0.315245、0.401605 m |
| 轴距与前轮基准转角 | 3.398967 m、±17° |

车体保留原点，使用游戏 -Z 向前的轴向。横向轮胎采样、前后轮静态载荷、壁障及五车碰撞盒、维修区轮位与音效共用实测数据。车队配色仅对 amr26 生效。游戏中的重心按模型原点估算，实车质量分布没有独立测量。物理复核覆盖轮组预备位置和换胎计时，实际画面由主任务复核。

## 工具与复核

- 10:51–10:52 UTC · functions.exec 查询工具清单，没有 sequential-thinking、shrimp-task-manager 或 code-index。PowerShell、rg、git status 和 Get-Content 读取 Circuit/source、AMR26/work/current-game.txt、R26 与 SF26 回归方法。Node 读取 GLB 轮胎访问器及 glb.json。
- 10:52–10:54 UTC · apply_patch 修改六个 Circuit 源文件，node --check 全部通过。实测前后轮心和胎面采用不同位置。读取 check_pit.cjs、check_grandprix.cjs，复用 120 Hz 车手和赛道输入。
- 10:54–10:55 UTC · apply_patch 添加测试。首次沿用 Audi 六秒内峰值超过 250 kW 的断言，AMR26 为 227.37 kW。Node 对比同一输入下 SF26 的 213.84 kW 与 Audi 的 311.79 kW。驱动轮载荷不同，AMR26 到达主要助推区较晚。延长到同一直道的 7.5 秒，改查峰值超过 330 且不超出 350 kW，此时仍在铺装路。
- 10:55 UTC · Node 参数扫描。沿用 Audi 示范系数 1.47 时存在碰撞及冲出赛道。1.16 至 1.44 共试 12 档，1.28 和 1.30 在四圈内最大横偏约 4.76 米，1.34 达 6.47 米，1.36 出界。选择 1.28 并将示范控制器轴距设为 3.398967 米。已告知主任务同步 makeDriver。
- 10:56 UTC · Node 源码预检及附加回归。通过 git show 与 Python difflib 确认六模块原始源码匹配游戏。PowerShell 一次误用花括号路径，换用显式六个文件清单后 git diff --check 通过。原有 12 车的底盘和自动驾驶 15 秒逐秒状态逐项一致，忽略新增的 amr26 标志。

从项目根目录执行 `node AMR26/game/physics.cjs --source` 可在安装前检验六个本地模块及示范参数。根页面更新后运行 `node AMR26/game/physics.cjs`，校验嵌入内容与源码一致后直接测试根页面。日志位于 [physics.log](../game/checks/physics.log)。如无安装前快照，跳过旧版逐秒对比，其余测试仍执行。

初轮源码复核通过，12 圈连续示范全程在铺装道路，零碰撞，实测峰值 291.4 km/h。单圈记录使用 `vale-dourado.1997.3134.v2.amr26`。五车键盘车手正赛和观赛均全员完赛。维修区辅助、手动、通过、倒车、恢复、接管、边界碰撞均通过。局限为按项目现有车辆控制器测试，不代表真实遥测、实车圈速或设备图形帧率。
