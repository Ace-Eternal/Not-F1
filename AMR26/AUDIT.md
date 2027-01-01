# AMR26 模型检查 · 2026-12-26 Codex
下载自 https://github.com/jR4dh3y/formula-game/releases/tag/v2.1.0 的 Windows 包，仅按公开格式读取资产。Racecraft/ATTRIBUTION.json 指向 Dave Love (Tyler_Dave) 的 https://sketchfab.com/3d-models/a50d1c7bc086455c9412470d93fc3fc7 ，原车 CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ 。改版调整前后悬长度及轴距、拆分部件并加入 GEN22 车手和头盔。新增资产授权需另核，以下为第三方改版检查。
Racecraft/car.glb 348573 三角面，方向盘 25753 面。car_lod1.glb 188690 面，方向盘 13581 面。两档各 29 张内嵌图均成功解码，位置、索引、法线及 UV 属性检查通过。高模 Blender 5.3.1 导入成功，15 个对象。详见同目录 txt 和 car.json。
wheel.png、cockpit.png、body.png 为隐藏车手和头盔的诊断分色几何图，不代表实际贴图。方向盘、握把、按键、旋钮、屏幕、Halo、舱壁可见，有安全带、指示灯和镜面材质。背面拨片行程、实车布局、屏幕实时功能、手部遮挡及材质观感未验证。未接入游戏。

## 作者原件 · 2026-12-26 Codex
original/Sketchfab/source/f1_2026_amr26.glb，来自上述 Tyler_Dave 页面 Original format。SHA256 见同包 SHA256SUMS。Blender 5.3.1 导入 1 对象，271170 三角面，26 材质，28 张内嵌图和 25 张外部图解码通过。source-wheel.png、source-cockpit.png 为几何分色图，可见方向盘、按键、旋钮、屏幕、Halo 与舱壁，灯带有对应几何。未验证拨片背面、动态显示与车手适配。不得混用改版节点坐标。
