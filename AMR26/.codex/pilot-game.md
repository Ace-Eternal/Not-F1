# AMR26-14 · 游戏驾驶员

2026-12-26 10:58 UTC · Codex · AMR26 游戏接入子任务

## 接口与来源

[游戏驾驶员](../game/pilot.js) 中的 makeAMR26Pilot(body,rack,remote) 复用本项目主页面的 RB20 driverKit，使用驾驶员当前实例的私有材质与可变袖口网格。没有拷贝 GEN22 的头盔、车手、材质、姿态或贴图。车辆 GLB 和 Blender 工程仍为空车。头盔和服装按 [上海排位照片](../reference/shanghai2.jpg) 的色彩关系近似，没有添加车手肖像或标记。头盔外壳与赛车服分别使用实例内的独立色板。

游戏 Rack 在车身下的坐标为 (0, 0.62496, −0.45) m。ORIGINAL GLB 与赛道坐标的 X 和 Z 符号相反，游戏 Rack 绕 Z 的转向角与原模型方向盘相反。拍摄模式隐藏整套驾驶员，第一视角隐藏驾驶员头盔和上身。外部观察时头盔随驾驶操作变化。远处对手使用项目的低模赛车服和头盔，省略手套及袖口。

## 验证

- node --check game/pilot.js 通过。本地 Node 夹具运行主页面的 driverKit、解码、手臂形变和换挡逻辑。沿方向盘 ±2.16 rad 采样 49 档，双臂顶点全部有限。升挡、主动翼的指部形变、头盔和躯干显示、低模对手、与另一套驾驶员实例隔离均通过。
- 双手握把基于 41 个高度、每高度 90 个径向样点测量。采用局部缩放与腕口定位后的静态握把，左右各 2,124 条射线在 20 mm 范围内同时测到两层曲面。样本间隔中位约 4.1 mm，局部最深的径向重叠约 0.31 mm。允许握把与软质手套局部接触。本测试基于两曲面相对于握把内点的径向距离差，不能代表精确最近距离或接触压力。
- 方向盘位于 −2.16、−1.08、0、+1.08、+2.16 rad 以及直行升挡并开翼时，从眼点 (0, 0.78, −0.1) 至 LCD 网格的 25 条射线均未被本游戏的双手和袖口截断。各腕口最近顶点对间距均低于 0.5 mm。该结果适用于固定眼位和游戏驾驶员。其他眼位、头部晃动、任意中间姿态不在此统计内。
- 上述五个转角用驾驶员网格边检测舱体邻近三角形，未检出穿过车身表面的样本。此结果不包含手套与握把的主动接触。手腕、拨片与头盔图样按游戏表现近似，未进行生物力学或遥测标定。

## 本地操作

- 10:52–10:53 UTC。工具目录未开放 sequential-thinking、shrimp-task-manager、code-index 或 exa。用 functions.exec、PowerShell、rg 读取 work/current-game.txt、checks/nodes.csv、RB20/source、W17/game 与原车内饰记录。使用项目 Python 按节点读取 AMR26.glb 与主页面已嵌入的 rb20-data，只抽取驾驶员、操控件及定位信息在 work/pilot* 下复核。
- 10:54–10:56 UTC。apply_patch 写游戏适配和本地探测夹具。Node 复用本地 Three.js。项目 Python 使用 NumPy、SciPy 和 Embree 检查握把与手套截面。初次 9.6 mm 的局部重叠经两次适配降至 0.31 mm。
- 10:57–10:58 UTC。node --check、node work/pilot.cjs 复跑线程外独立的实例测试。输出 PASS: 49 steering poses, cockpit/body/inspection, remote, shift + DRS, isolated Audi materials and sleeve positions。用 Python 读取实际姿态顶点并进行腕口与仪表射线检查。view_image 核对两张上海照片。浏览器实车联调由主流程记录。
