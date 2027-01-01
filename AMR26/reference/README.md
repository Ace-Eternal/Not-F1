# AMR26 实车基准与摄影标定

2026-12-26 · Codex · 2026 年中国大奖赛，上海国际赛车场

## 摄影署名

三张照片均为 Liauzh 拍摄，由作者经 Wikimedia Commons 按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布。原图以较短的文件名保留，带 -preview 的版本仅缩小分辨率并重新编码。对照页若使用照片，需附摄影者、许可链接、原始页面和缩放、裁切或标注说明。

| 文件 | 场景及识别点 | 原始页面 |
|---|---|---|
| shanghai0.jpg | 3 月 13 日，正面车库。鼻锥可见 14，前轮卸下，装有测流耙，进气口有蓝色封盖 | [AMR26](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_Aston_Martin_-_AMR26.jpg) |
| shanghai1.jpg | 3 月 13 日 FP1，黄边胎，阴影，侧箱和发动机盖分界清楚。尾部绿色流场显示漆不计入常设涂装 | [Fernando Alonso · FP1](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_Aston_Martin_-_Fernando_Alonso_-_FP1.jpg) |
| shanghai2.jpg | 3 月 14 日排位，红边胎，阳光。重点核对 14、鼻锥、前翼、单体壳侧黄绿线及高光 | [Fernando Alonso · Qualifying](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_Aston_Martin_-_Fernando_Alonso_-_Qualifying.jpg) |

[车队本站图库](https://www.astonmartinf1.com/en-GB/races/2026-chinese-gp) 另有可供观察的 [后视跟拍](https://assets.astonmartinf1.com/public/cms/51PIPPqI17DnyHzcoI21Uu/ccccc24ffa8c347c561f33b6802d6835/DSC07257_25x12.jpg?fit=thumb&h=600&w=1440) 和 [反侧前悬](https://assets.astonmartinf1.com/public/cms/5lHAgsDvmltR4H3JCNEOks/2da1a9e0528efb9c518ca9587078abb8/2266236652_25X12.jpg?fit=thumb&h=600&w=1440)。后视图看不清号码，可能是队友。使用同车型的双支柱、尾翼背侧 Valvoline、端板竖灯、中部环灯及扩散器外缘作定性参照。运动模糊、阴影与车体遮挡不足以判断通道内部形状。车队图保留链接，未随资产分发。

## 匹配视角

camera.json 保存估算的透视摄像机，使用原坐标 x、−y、−z+0.046 米。前轴 Y 约 −1.479，后轴 Y 约 1.920。若重新居中轴距，需同步平移相机。将 matrix_world 赋给 Blender 相机，将 lens、sensor_width 赋给相机数据，使用水平传感器、方形像素和给定 resolution。焦段和距离共同拟合，无法反推原摄影器材。roll_local_z_degrees 已含在矩阵里。

| 标识 | 标定画幅 | 手选点 | 投影偏差中位数 | 最大偏差 |
|---|---|---:|---:|---:|
| shanghai0 | 950 × 534 | 11 | 3.12 px | 7.46 px |
| shanghai1 | 950 × 534 | 12 | 6.97 px | 13.71 px |
| shanghai2 | 950 × 534 | 12 | 9.42 px | 13.36 px |
| team3 | 1440 × 600 | 9 | 2.97 px | 10.59 px |

前三张的建议渲染尺寸是标定画幅的两倍。team3 对应官网后视跟拍。手选点位于轮毂、胎冠、后翼、镜壳、鼻锥及机位架等位置，坐标保存在 landmark_model_m 和 landmark_observed_px。拟合采用 SciPy 非线性最小二乘，优先匹配近侧轮毂。FP1 和排位图的前后轮毂偏差分别为 0.68、1.37 和 2.91、1.97 像素。以上是拟合点残差，不能当作改型误差或精密尺寸。已验证四组旋转矩阵正交、所有点均在相机前方、重投影与 JSON 记录逐轴相差小于 0.06 像素，六张 JPEG 可解码。

## 修形观察

- 正面鼻端下颏接在中层翼型，最靠后的前翼片独立放平。高位前悬挂安装点靠近鼻锥上缘，上叉臂后支明显下斜。
- 侧箱入口薄、略朝上，前半下方的单体壳侧面和荧光线仍可见。引擎盖在进气塔之后下落，侧方散热出口与收腰的侧箱之间有明显凹谷，侧箱大字随外壁下坡。
- 黄绿线在鼻端侧面及单体壳中段醒目，黑色下缘不应整条发光。日照下上部呈青绿宽高光，背光侧仍深绿，侧箱下切接近黑色。
- 后上叉臂高位、近水平，尾排两侧有上伸支点。机械结构交叉参考 [Motorsport Technology 的 AMR26 分析](https://motorsport.tech/formula-1/whats-up-at-aston-martin-we-evaluate-the-new-honda-driven-amr26)，文内巴林照片仅用于理解结构。

## 车手来源复查

[Racecraft v2.1.0 的构建文档](https://github.com/jR4dh3y/formula-game/blob/v2.1.0/tools/track/README.md) 指明另需 car_driver.blend 和 car_lod1_driver.blend。[许可证说明](https://github.com/jR4dh3y/formula-game/blob/v2.1.0/LICENSING.md) 保留第三方资产各自条款。[上游署名](https://github.com/jR4dh3y/formula-game/blob/v2.1.0/README.md#credits) 与本地 ../Racecraft/ATTRIBUTION.json 指向 Dave Love 的赛车，未找到明确覆盖附加 GEN22 驾驶员和头盔的单独作者、来源及再分发条款。建议仅作本地对位，发布模型排除两者。
