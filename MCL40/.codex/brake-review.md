# MCL40 轮端证据核对

2026-12-27 · Codex · 以上海站 1 号车为基准。仅核对公开资料、现有源码和成图，未启动 Blender 或变更模型。

## 已核对的选择

| 项目 | 模型（本次核对前） | 公开证据与处理 |
|---|---|---|
| 盘径、厚度 | 前 Ø334 × 32 mm，后 Ø276 × 32 mm | [FIA 2026 技术规则 Issue 16，2 月 27 日，C11.2–3，C117–118 页](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss_16_-_2026-02-27.pdf#page=117) 给出前 Ø325–345、后 Ø260–280、厚度上限 34 mm。现值落在范围内，保留为展示尺寸。没有找到上海 1 号车采用的实测值。 |
| 制动系统 | 铝色固定钳，每轮三对活塞、一对摩擦片，盘随轮转，卡钳留在轮架 | [McLaren MCL40 规格表](https://www.mclaren.com/racing/formula-1/2026/what-is-the-technical-specification-of-our-2026-formula-1/) 明确为 AP Racing 卡钳、碳碳通风盘及碳碳摩擦片、后轴线控制动。未指定盘片厂商。规则允许每钳一至四对对置活塞和一至两对摩擦片。[Brembo 2026 澳大利亚站资料](https://www.brembo.com/en/motorsport/formula1/2026/facts-2026-australia) 证实赛场有四、六、八活塞方案，并未指明迈凯伦是哪种。 |
| 方位与遮罩 | 前卡钳在轴心下方向车头偏约 35°，后卡钳向车尾偏约 34.5°。现有碳纤维分段环在盘缘之外 | [铃鹿准备照片，2026 年 4 月 3 日发布](https://www.planetf1.com/features/japanese-gp-upgrades-ferrari-mercedes-red-bull-mclaren) 的 [3E45KKA](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/04/01084105/3E45KKA.jpg) 可见前轮下部亮色钳体、盘外周银灰弧形护罩。图注说明盘罩已装、钳罩未装。只支持分件及大致前轮方位，无法量出偏角、后钳位置、内流道截面、热屏材料或上海专用构型。 |
| 通风 | 细节档前 204、后 178 组径向筋，各五层。前后分别形成 1,020、890 个外侧槽口 | C11.3.4 写明冷却孔最小直径 2.5 mm。[Brembo 迈阿密站资料](https://www.brembo.com/en/motorsport/formula1/2026/facts-miami-2026) 描述其前盘方案，无法证明属于本车。当前为矩形槽道，未按圆孔直径逐孔还原。 |

## 可用的修正边界

- 可以增设随轮架固定的银灰弧形盘罩，避开前下方的钳体，检视和拆解时单独移开。保留现有的碳纤维外圈和可查看裸盘的镜头。钳罩和封闭导流路径仍需更多角度才能定形。名称宜用「盘罩」，不能凭反光认定材料。
- 由 [brakes.py](../source/brakes.py) 第 81–125、366–374 行的径向筋截面算得，槽口弦宽以毫米计为 `2r sin(0.674π/N)`。内端前、后约 1.73、1.81，外端约 3.46、3.28。矩形槽与规则中的孔径不能直接等同。若希望留出更宽的内端，可让相邻两槽共用一个入口，保留外端节距。此方案也是造型选择，不构成实车构造证据或合规结论。
- [Piola 于 2026 年 1 月发表的制动专题](https://www.giorgiopioladesign.com/news/2109/dentro-ai-segreti-dei-freni-sulle-formula-1-2026/) 中阿布扎比拆鼓时的迈凯伦是上赛季赛车，不能据此给上海 MCL40 添加盘面槽纹或确定卡钳缸数。[AP Racing 赛季公告](https://apracing.com/news-media/ap-racing-in-f1-2026) 的合作车队数涵盖不同零部件，不能用来判定盘片品牌。

方位依据 [wheels.py](../source/wheels.py) 第 84–85 行的角度映射与 [brakes.py](../source/brakes.py) 中 `caliper()` 的安装角。比对 [左前轮检修成图](../renders/plates/Brake.png) 和本地仅作研究的 `work/cinema/suzuka-wheel.jpg`。数据核对时未发现必须改变前后盘尺寸或活塞数的车型专属证据。

## 2026-12-27 · Codex · 实施结果

上述筋槽截面和改动建议对应最初取证的几何。成品已换成带闭合内壁的十二边通孔，前盘上方增加固定弧形罩、压条与沉头件。每个前盘 860 孔，每个后盘 770 孔，各有五排。复算 3,260 个孔口及内部截面的对边，最小值约 2.668 mm。车架、盘和轮辋在 80 组姿态下的配合见 [装配检测](../checks/wheels-assembly-MCL40.json)，外罩层级见 [GLB 检测](../checks/wheels-glb-MCL40.json)。

孔数和分布是建模参数。照片能支持罩体的弧形轮廓与相对位置，不能证明其精确金属成分、内部导流路径或上海站所用件的尺寸。

### 上海站前后罩与独立微距工程

2026-12-27 · Codex

进一步核对 [PlanetF1 上海站技术摄影](https://www.planetf1.com/features/f1-2026-uncovered-new-generation-cars-design)所链[前轮](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/03/19095403/McLaren-MCL40-front-brake-detail.jpg)与[后轮](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/03/19095409/McLaren-MCL40-rear-brake-detail.jpg)。两张照片都没有标明车号。前轮可见一个上部浅色的编织弧面，下侧另有黑色双通口罩。后轮可见开窗的罩体、浅色窗口材料和突出钳体的散热针。前后构造分别建模，未把前轮盘罩镜像成后轮。资料能支持这些特征的有无与大致位置。材料牌号、窗口数、针脚数、朝向、隐藏的流路和尺寸按模型装配空间决定。

| 检查 | 观察结果 | 证据 |
| --- | --- | --- |
| 左右前罩 | 两侧共 68 条孔内射线穿过，64 条孔周射线均命中罩体。油管与内侧背板不相交 | [三维验证](../checks/cinema/frontcase-lod2.json)与[成车检查](../checks/wheels-assembly-MCL40.json) |
| 后罩与钳桥 | 每侧 8 个透气窗、72 条窗口检测线。每侧 97 个针脚。校正末端 6 处接触偏差后均有落座 | [成车检查](../checks/wheels-assembly-MCL40.json)与[单侧近摄](../renders/plates/RearBrake.png) |
| 微距版 | 在 12 边与 48 边两种截面下，外接圆半径同为 1.381 mm。相应对边距离约为 2.668 和 2.756 mm。孔心相对整车版偏差小于 0.000045 mm，检查了 11,180 条视线、5 个转角和完整闭合性 | [实测孔心](../checks/cinema/rotor-reference.npz)与[微距版回读](../checks/cinema/rotor-detail.json) |

数值给出的是两份文件内部的几何一致程度。对应实车的物理尺寸仍无法据此推导。[同机位对照](../comparison.html#Shield)的最后三组分别提供外壳、后钳和通风孔的更新前后比较。
