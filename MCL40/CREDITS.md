# McLaren MCL40 · 1

2026-12-26 制作，2026-12-27 更新 · Codex

[2026 McLaren MCL40](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7) 由 Dave Love SketchFab 制作，遵循 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。采用作者 Original format 中的 `original/Sketchfab/source/f1_2026_mcl40.glb`。原件 SHA-256 为 `f11dbe2b17373763b21a34f5ff58f58f5f4a091bb7af23500d5ff2286b00c3c5`，与 [F1-Replay](https://github.com/k0bekode/F1-Replay/tree/HEAD/assets/cars/2026) 副本相同。

本作继承原模型外形、贴图和品牌标识。Codex 在 Not-F1 项目中按连通域拆分部件，校准涂装，重做复合材料与机械细节，分离方向盘、灯光、车轮和活动翼片。改编模型继续按 CC BY 4.0 提供。分发时请保留作者、原页、许可及改动声明。车队和赞助标志属于各自权利人，展示不代表其认可。

摄影对照采用 Liauzh 拍摄的 [2026 中国站一练](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_McLaren_-_Lando_Norris_-_FP1.jpg) 与 [排位赛](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_McLaren_-_Lando_Norris_-_Qualifying.jpg)，按 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。reference 目录内两张 JPG 为原图。

## 本次改编

以 2026 上海站为外观基准，重新定位 1 号与侧箱图形，沿真实曲面铺设翼面标识。补做驾驶舱、换挡拨片、踏板、转向柱、轮端制动、液压执行器、散热总成与排气歧管。图集素材取自上述授权 GLB，另有按照片绘制的符号和程序制作的表面纹理。隐蔽结构、仪表读数、光源与机械行程含展示性推定。赛车参考资料的出处与使用范围见 [参考说明](reference/README.md)。

模型的署名内容保存在 Blender 文本 Credits 与 GLB 的 MCL40 根节点中。实车对照页用裁切、缩放和可选标点叠加展示照片，原文件保留。其余摄影只用于造型考证，未作为纹理或页面资源分发。

2026-12-27 版继续修整 Halo 与侧箱贴花，细化中央冷却器和侧箱管路，参照[上海站技术摄影](https://www.planetf1.com/features/f1-2026-uncovered-new-generation-cars-design)补做前盘与卡钳的独立导流罩、后盘透气窗和后钳散热针。增加四盘径向通孔、液压管终端和左前制动微距工程。追加摄影和短片使用同一辆改编赛车，采用 Blender 实拍式机位、原创三维场景与机械动画。画面按 CC BY 4.0 署名使用。机械声由程序合成，未取用车队录音或音乐。影片中的空挡自检界面、点火次序和机件节奏用于演示。

侧箱及 Halo 图案以两张上海站照片和[车载资料](reference/controls/README.md)定位，按 [Club Avolta 横排字标](https://www.clubavolta.com/terms-of-use) 与 [McLaren Racing 合作伙伴页的 PUMA 轮廓](https://www.mclaren.com/racing/partners/puma/)重绘轮廓、字腔和弧带。只用于还原实车涂装。商标权归相应权利人。

## 软件

本车采用 Not-F1 仓库既有的 Carbon、Microfibre 和 Slick 系列程序材质，保留于 `textures/`。这些与项目 RB22、W17 中的同源贴图配套使用。项目工具与本地源码沿用仓库的 Apache-2.0 许可，第三方作品依各自的许可使用。

离线查看器使用 [Three.js r180](https://github.com/mrdoob/three.js/tree/r180) 及随附加载器、轨道控制器和区域光照数据。MIT 许可保留在 live.min.js 文件头。区域光查找表源于 Eric Heitz、Jonathan Dupuy、Stephen Hill 和 David Neubelt 的 [LTC 研究](https://github.com/selfshadow/ltc_code/)。软件依赖遵循各自许可。模型和照片的 CC BY 条款分别适用于各自的作品。

制作和本地质检使用 Blender、Cycles、Blender glTF 导入导出器、Python、NumPy、SciPy、Pillow、Embree、FFmpeg、Node.js、esbuild、Playwright 和 Khronos glTF Validator。SF26、W17 与 R26 项目交接资料用于对齐部件命名、坐标、摄影与验收流程。
