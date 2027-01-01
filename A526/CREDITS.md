# A526　/　资料与署名

2026-12-26 · Codex · Pierre Gasly 10 · 非官方三维重建

## 采用的底模

[2026 Williams FW48，Dave Love SketchFab（@Tyler_Dave）](https://sketchfab.com/3d-models/4efa51e6d64a4192a83418f1b715c671) 依原上传页所示 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 使用。项目中原路径为 `../FW48/original/Sketchfab/source/f1 2026.glb`，原件记录见 `../FW48/AUDIT.md`。本地复制为 [source/assets/FW48.glb](source/assets/FW48.glb)。

输入原件 SHA-256 为 `F4B76A2B49AD4C7D46A11AC6F39C2687EEAB5590B0DA717935AF312130CCC446`。与 `../VF26/original/Sketchfab/source/fia_f1_2026_car.glb` 在统一坐标下比较，两者各含 175 个网格，275,868 个三角面。选用文件较小的 FW48 版本，VF26 仅参与测绘。没有使用付费 A526、其他车队回退车型或游戏提取资产。早期查找经过保留在 [AUDIT.md](AUDIT.md)。

**改动**　从原件提取连通区，重新定向、缩放、修整与分组，复用安全带、快拆、轮辋、制动风道、部分底板和机械支承。改制后共 26 项源部件映射，参见 [game/model.json](game/model.json) 的 `parts` 与 [checks/parts.csv](checks/parts.csv)。按照片另建车身与气动面、进气、驾驶舱表面、方向盘、轮盖、活动机构、涂装、标识、材料、灯光、镜头和离线展示。模型根节点保留作者、许可证链接及修改说明。

## 2026 年 1 月 23 日定妆照

照片署名为 BWT Alpine Formula One Team / TWJB Photography。照片随本地对照资料保存，原片和重制输出在页面与双图文件中分别标明。

- [Formula 1 官方图集](https://www.formula1.com/en/latest/article/gallery-see-all-the-angles-of-alpines-2026-f1-car.29Ovl5O6FJcTNQgwE4Fuwx) 对应 `reference/F1-1.jpg` 至 `F1-6.jpg`，包含五张轮播和一张封面。
- [Alpine 官方涂装发布稿](https://media.alpinecars.com/driving-pink-change-bwt-alpine-formula-one-team-unveils-the-a526-livery-as-formula-one-enters-a-new-era/?lang=eng) 对应 `reference/Alpine.jpg`。七个媒体资源的原始地址按上述次序收录于 [reference/sources.txt](reference/sources.txt)。
- [Alpine 同日发布资料](https://media.alpinecars.com/bwt-alpine-formula-one-team-sets-sail-on-historic-2026-campaign-buoyed-by-new-regulations/?lang=eng) 中选用同一发布车的六个补充角度和一张不同分辨率的重复机位。文件名及原始地址见 [reference/supplement.txt](reference/supplement.txt)。`launch6` 与 F1-4 共用 Studio 机位。以 `launch9` 左后侧的 10 为准，`launch10` 右侧的 43 不用于车号。
- [车队合作伙伴页](https://www.alpinef1.com/partners) 提供标志形状参考。原资源索引见 [reference/partners.txt](reference/partners.txt)，缓存遮罩按从 0 开始的编号保存于 `source/assets/marks`。是否出现、配色和位置以发布图为准。其余标志、号数、文字、旋钮和仪表按观察重绘或排版。

## 遮挡处的补充来源

- [PlanetF1 · 赛季初特写](https://www.planetf1.com/features/japanese-gp-upgrades-ferrari-mercedes-red-bull-mclaren) 中的 [方向盘照片](reference/Steering.jpg) 提供按键、拨轮、仪表、螺钉和握把的正面关系。不能确认车手个人映射，未引用该站车身套件。
- 巴林季前测试 [第一轮首日](https://media.alpinecars.com/2026-formula-one-bahrain-pre-season-testing-1-day-1/?lang=eng) 和 [第二轮首日](https://media.alpinecars.com/2026-formula-one-bahrain-pre-season-testing-2-day-1/?lang=eng) 的尾部照片仅用于补足雨灯、排气与机械连接。保留发布照翼型、轮盖、车漆与赞助商。

## 项目复用和软件

- `../R26/source/parts.py` 的二进制网格读取、连通区提取与坐标约定。参考其曲面、层级及展示流程。
- `../SF26/source/` 的网格助手与 `tyre_profile.py`，复用胎肩、胎侧和磨耗孔构造方法。
- `../W17/source/brakes.py` 的制动盘、卡钳和导流细节。参考 W17、RB22 已有的碳纤维、织物、轮胎底纹及摄影棚处理。
- W17、SF26 和 R26 的离线展示与游戏接口约定。Three.js r180 的 MIT 许可随展厅内嵌。构建所用的库和版本记录在 [game/package-lock.json](game/package-lock.json) 及 [game/requirements.txt](game/requirements.txt)。

## 追加影像

2026-12-27 · Codex。补充的 13 个实拍对照沿用上列 1 月 23 日发布资料。厂房、灯管、门板、车身倒影和摄影机运动在 Blender 中独立制作。对照页和 SVG 双图保留原片，CG 摄影棚不使用实拍背景。主片与竖片的器乐配乐和机械拟音由 OpenAI Sound 为本片生成，经剪辑混音后使用。环绕片静音。

底模的许可不涵盖发布照片、商标、字标、车队或车手相关权利。上述素材仍归相应权利人，独立重建不代表 Alpine、Formula 1、车手或合作伙伴授权或背书。
