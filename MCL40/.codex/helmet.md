# 上海站外景用静物头盔专项

2026-12-26 · Codex，以下时间 UTC。此附加任务只给外景静帧提供道具。项目级请求、交付与测试由整车任务汇总。

## 任务与核查

- [x] 已读取 reference/China-FP1-Liauzh.jpg、reference/China-Q-Liauzh.jpg 和现有外景加载流程。
- [ ] 高优先级，核对同场实拍的帽壳图案、进风口、扣件和镜片反光，排除重复年份和未核实改款。
- [ ] 高优先级，用 work/Lac2.blend 实测两台 Photo 相机、头枕和防滚架。测算尺寸，确定可见范围与潜在碰撞。
- [ ] 依据项目既有 POV 临时图层、转向盘局部 UV 和上海摄影布光流程独立建网。生成本地曲线印花、深色反光片、铰链、通气口与暗色颈口，无头脸、躯干或动画。
- [ ] Cycles CPU 两线程试片。逐面检查，比较两个机位与实拍的投影范围和视觉效果，迭代调整。写入 checks/helmet* 与 reference/controls/HELMET.md。

## 操作摘要

| 时间 | 工具和范围 | 结果 |
| --- | --- | --- |
|11:18–11:20|ALL_TOOLS、PowerShell、view_image、web.run。查看上述两张实拍、source/shanghai_light.py、source/render.py、已完成 POV 临时叠加脚本。|sequential-thinking、shrimp、code-index、exa、TodoWrite 未列出，按本地清单、PowerShell、Blender 和 web.run 复核。两张实拍共同见荧光黄亮底、深色回环曲线、高位深色眉带和白色 Monster 文字。排位镜片在直射光下呈紫灰色。|
|11:20–11:25|web.run、临时公开图核验、Blender -b work/Lac2.blend -t 2、NumPy 和 Pillow 只读像素分析。apply_patch work/helmet/survey.py、source/helmet_shape.py。|实测头枕和气道周围 87 个网格及 3 台外景相机。Q 原图 4220×2374，冠顶约 y=765，FP1 原图 3409×1918，冠顶 y=720。初版截面理论投影为 766.0 和 721.1。上海站入舱及车库照有深色 Jack Daniel’s 眉带、白底 Mastercard、黑底 Dropbox，区别于早季车头图和零售样品。Bell 车手名单与 HP77 Evo IV 侧锁说明支持外形设计。|
|11:25–11:29|apply_patch、Blender CPU -t 2。source/helmet.py、helmet_shape.py、helmet_mesh.py、helmet_check.py。|未贴花白模检查。首轮 JSON 因 float32 不能序列化而停止，修正为 float 后复测。work/helmet/fit2.json 记录 126 个网格、207,136 三角面。与 86 个邻近车体网格无交面。Q 与 FP1 帽顶投影为 (2139.99, 766.03) 和 (1754.34, 721.09)。|
|11:29:11–11:29:34|收到用户暂停额外渲染要求。PowerShell Get-CimInstance、Stop-Process、Get-Process、Test-Path。|完整命令逐项核对 work/Lac2.blend、work/helmet/sketch.py 和 HatQ:796，仅终止本任务 PID 18808，确认已退出，未写出 blankHatQ.png。未干预其他进程或主车文件。|

## 暂停状态

2026-12-26 11:57 UTC · Codex。暂存的四个 helmet 源文件移至 `work/helmet/paused/`。下文记录暂停时所在的位置。未将这个独立研究分支交付为正式部件。

2026-12-26 11:29 UTC · Codex。按用户要求暂停全部头盔附加工作。当前仅保留独立源码和白模测量记录。尚未制作 HelmetShell、HelmetBand、HelmetFinish 纹理，未完成外景渲染和视觉复核，source/helmet.py 入口不可作为成品加载。未加入主模型、GLB 或正式渲染流程。

实拍依据为 reference/China-FP1-Liauzh.jpg、reference/China-Q-Liauzh.jpg、[上海站入舱](https://formula1-data.com/media/64318)、[上海站侧面](https://racingnews365.com/lando-norris-spies-good-opportunity-to-end-mercedes-f1-hot-streak)、[季初 F1 冠顶图](https://x.com/F1/status/2020847651424505919) 及 [Bell 车手名单与侧锁说明](https://www.us.bellracing.com/focus-on/bell-racing-maintains-its-leadership-in-formula-1-helmets-for-2026/)。临时参考只供研究，不嵌入资产，work/helmet/ 不打包。
