# Aston Martin AMR26 · 14 号 · 来源和使用范围

2026-12-26 · Codex · 非官方三维重制

## 赛车

**2026 Aston Martin AMR26**，Dave Love（Sketchfab 用户 Tyler_Dave）。[作品原页](https://sketchfab.com/3d-models/a50d1c7bc086455c9412470d93fc3fc7) · [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/)。原始几何和车队、轮胎、方向盘、内饰纹理取自本地 [Original format](original/Sketchfab/source/f1_2026_amr26.glb)，摘要见 [原始清单](original/Sketchfab/SHA256SUMS)。分发改编模型及渲染时请保留作者、原作链接、许可和修改说明。

Codex 在作者网格的副本上重新整理连通区域、运动轴与材质。修改内容包括侧箱下切和入口、发动机盖、鼻锥、灯组、前后翼和连杆、轮轴外倾与制动细节、漆面和荧光色膜、织纹与法线、座舱内衬、快拆、方向盘按钮及显示。新建贴图、演示驱动和查看器。保留 Alonso 14 号及原车大部分赞助布局。品牌、车队、商标和人物相关权利归各自权利人。本复刻未获车队背书。

## 机械结构参考

[Racecraft / formula-game v2.1.0](https://github.com/jR4dh3y/formula-game/releases/tag/v2.1.0) · [本地署名](Racecraft/ATTRIBUTION.json) · [参数](Racecraft/car.json) · [上游许可说明](https://github.com/jR4dh3y/formula-game/blob/v2.1.0/LICENSING.md)。参考部件分组、前后翼和轮组约定、眼位与姿态参数。没有把 Racecraft 车壳、LOD、GEN22 驾驶员或头盔合并进 AMR26.blend、AMR26.glb 或 index.html。

GEN22 的独立作者及再分发许可未确认。Racecraft 目录与本地遮挡检查图仅作工作参考，不应随成品重新打包。姿态数据只用于测试。技术结构参考 [Motorsport Technology 的 AMR26 分析](https://motorsport.tech/formula-1/whats-up-at-aston-martin-we-evaluate-the-new-honda-driven-amr26)。

## 照片和环境

- 2026 年中国大奖赛照片均由 **Liauzh** 拍摄并通过 Wikimedia Commons 按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布。[车库正面](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_Aston_Martin_-_AMR26.jpg) · [Alonso 一练](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_Aston_Martin_-_Fernando_Alonso_-_FP1.jpg) · [Alonso 排位](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_Aston_Martin_-_Fernando_Alonso_-_Qualifying.jpg)。compare.html 及 renders/Comparison.png 将照片按画幅缩放并与渲染并排或局部揭示。照片未作为车身纹理。
- [车队上海站图集](https://www.astonmartinf1.com/en-GB/races/2026-chinese-gp)用于后方结构核对。team3.png 仅含自渲染模型，参考照片中的车号未确认。[各机位对应关系](reference/README.md)。
- [上海站车载](https://www.eldesmarque.com/motor/formula-1/20260315/fernando-alonso-amr26-checo-perez_18_018620507.html)、[铃鹿车载](https://www.eldesmarque.com/motor/formula-1/20260327/fernando-alonso-tremendas-vibraciones-amr26_18_018739888.html)、[Honda 巴林试车图集](https://global.honda/en/F1/features/track-side-report/Pre-season_Testing1/)仅供校核。版权归原权利人，本地 interior/ref*.jpg 不在可分发成果内。细节见 [驾驶舱记录](interior/README.md)。
- [Derelict Airfield 01](https://polyhaven.com/a/derelict_airfield_01)，Alexander Scholten / Poly Haven，[CC0](https://polyhaven.com/license)。[2K HDR 数据](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/derelict_airfield_01_2k.hdr)用于环境反射，已打包进 Blender 工程和离线展厅。检视用的维修区为本地程序化场景，未复建上海赛道。

## 项目复用

2026-12-26 · Codex。游戏中的 [AMR26](game/README.md) 使用本次改编模型，沿用 Vale Dourado 的 2026 混动设定、V6 声音、驾驶员骨架和服装网格。重新适配了握把、袖口、座椅位置及头盔配色。驾驶员为项目通用虚拟形象，未使用 GEN22 网格。GLB 和 Blender 仍保留空车。游戏专用数据包为 `Garage/data/aston_martin_amr26_14.js`，由 [meshoptimizer](https://github.com/zeux/meshoptimizer) 生成分级索引，使用 [sharp](https://sharp.pixelplumbing.com/) 进行纹理格式转换。完整署名见 [车库](../Garage/CREDITS.md)。

复用本仓库 [SF26 制作约定](../SF26/source/BUILD.md)、[W17 棚拍](../W17/source/studio.py)、[切线修复](../W17/source/glb_finish.py)、[验证方法](../W17/source/validate.cjs)、[R26 驱动](../R26/source/rig.py)、[R26 展厅](../R26/source/showroom.js) 与 [对照页](../R26/compare.html)，适配车型坐标及离线资源。仓库代码参见 [随附 Apache-2.0](source/LICENSE)。[Three.js r180](https://github.com/mrdoob/three/tree/r180) 使用 [MIT 许可](https://github.com/mrdoob/three/blob/r180/LICENSE)，全文随 index.html 内嵌。验证使用 Blender 5.3.1、Khronos glTF Validator、Chrome 和 Playwright。
