# MCL40 1 号｜织带、锁扣与踏板近景

2026-12-27 · Codex · 补拍前的局部核验

## 资料边界

- 原件来自 [Dave Love SketchFab 的 MCL40](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7)。读取本车 `work/10.npz`、`work/11.npz`，所有原件高度都采用 `station` 函数输入的毫米坐标。没有改动原件、转向盘、踏板角度或踏板轴线。
- [McLaren 与 Sparco 的合作说明](https://www.mclaren.com/racing/partners/sparco/biometric-gloves-lighter-formula-1-harnesses/) 以及 [Sparco 2024 产品目录第 92 页](https://www.sparco-official.com/media/wysiwyg/SPARCO_Official_Catalogo2024_ENG.pdf#page=92) 提供黑色织带、全释放扣及金属调节件的同类实物参照。这些资料早于上海站。没有可靠近照证明特定锁扣、针距、叠环或踏板内部形状，以上细节均为视觉装配推定。没有加入未经证实的型号、尺寸标识或认证印记。

## 修改与复核

| 范围 | 发现 | 修正与复核 |
| --- | --- | --- |
| 锁扣 | 原来平放的释放凸台底面 Y=216.7 mm，而原锁身中心表面约 214.06 mm。原侧向销与锁舌相距约 20 mm | 拟合 11.001 上盖所在面，近似 Y=214.04+0.335(Z+460) mm。按其法线设置车削环、密封座、释放翼、四个法兰固定点和中心凹头。底圈 72 个方位的竖向插入量为 0.50–0.81 mm，第二圈露出 0.38–0.69 mm。锁舌 11.012/013 由三角面投影得到安装高度 198.405 和 198.410 mm |
| 织带 | 原织纹在低采样和缩图下接近无纹理，靠近锁扣的回折段缺少连接细节 | 保留原网格和原始 UV。通过经纬线交替起伏、经向窄肋和粗糙度纹理增强织物。按 10.002–005、008–009 六个曲面生成 36 条缝线。用 NumPy 独立复算 2,202 段，中心线上的全部射线均命中对应原件 |
| 踏板 | 踏臂末端穿出板面约 0.295 mm。旧帽中心比板面偏离 1.1 mm | 在原转轴上将踏臂顶端移至板后，正交投影显示杆头最高点在表面以内 6.53 mm。八个安装头向板内嵌入 0.55 mm，六方孔底高于表面约 0.355 mm。复用轮端的紧固件构网和车内防滑材料，增加齿形压条、止推垫片与轴端内六角 |

## 本机操作记录

- 05:14–05:16 UTC，PowerShell 只读检查 `AUDIT.md`、`PROMPT.md`、`source/cockpit.py`、`source/belt_maps.py`、构网与原件材料脚本。FFmpeg 读取诊断色图、近景和程序贴图。sequential-thinking、shrimp、code-index、exa 工具未接入，以本地检索和 web.run 核对公开史料。
- 05:16–05:19 UTC，Python -B、NumPy 读取原始部件，测量交点、边界、宽度、安装面。apply_patch 更新两份源码。沿用 `source/belt_maps.py` 生成 Belt、Belt_N、Belt_R 及既有 BeltTag。FFmpeg 确认基色和法线图。源文件通过 compile() 离线语法检查。
- 05:19–05:20 UTC，NumPy 独立三角面求交和局部正交投影得到表中数值。原装配顺序下 `wheels.py` 先于 `cockpit.py` 载入，踏板和锁扣复用其中导入的 `brake_button`。整车 Blender 与 GLB 验证由主流程统一执行，详见车辆根目录的 `verification.md`。
- 05:20–05:21 UTC，web.run 补检公开踏板画面。[银石 2022 的车载拍摄说明](https://www.motorsport.com/f1/news/norris-pedal-cam-better-view/10338496/) 不能确定本车 2026 规格。view_image 检查主流程 `work/cinema/survey-seat/` 下的 10 采样预览，原来的踏板银点已消失，锁扣周围回折线分明。针对调节桥偏亮的宽反射，apply_patch 收暗外层金属、提高粗糙度并复用本车加工纹法线。原件锁身与舌片共 2,130 个三角形通过新 UV 坐标有限性和面积核验。织物边缘光权重与 GLB 同为 0.192。
