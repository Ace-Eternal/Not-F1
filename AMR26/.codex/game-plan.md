# AMR26-14 加入 Vale Dourado
2026-12-26 10:51 UTC · Codex

用户要求在上次模型交付的基础上加入游戏，并已授权并行协作。仅接入主游戏、选车、相关共享源码与本车入口。保留其他会话、原件、Racecraft、展厅和其他车型，不制作额外影片。

- [x] 读取 README、Garage、Play、Circuit、W17、SF26、R26 与 RB22 接入。游戏根页面预更新 SHA256 ff03f0b8e6740653c017bcbbf627e758b484c5956919e1571394621d6a4d68d8。既有内联脚本与 Circuit 的动力学、驾驶镜头、维修、声音和正赛源码一致。rendering 段有偏差，只追加此车分支。
- [x] 明确接口。键 amr26，车型按需加载，复用 getGLB、VDGLTF、meshoptimizer、RB20 通用驾驶服和已有 2026 动力。GLB 绕 Y 旋转 180°，轴距 3.399 m，原点无平移，游戏正 Z 向后。基于 GLB 的 wheel_role 区分轮组与主轴。首要风险是误装通用轴距、碰撞中心、袖口穿模、镜像和轮毂随胎拆下。
- [x] 生成三档同顶点模型、接入驾驶和模型查看、动态仪表与后视镜。并行处理动力学、驾驶员和 GP 验收。
- [x] 对当前页做可重复的局部插入，确认无关大段及并发修改不受影响。用本机断网 Chrome 试驾、切车、换胎、测试正赛与观赛入口。
- [x] 汇总记录。仅本机执行，禁止推送。sequential-thinking、shrimp-task-manager、code-index 和 TodoWrite 未接入，使用本地清单、rg、PowerShell、Python 与 Node。
