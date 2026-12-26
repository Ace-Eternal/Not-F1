# 三车开工清单
2026-12-26 · Codex

已按根目录 README.md 还原三车及主游戏。复查命令为 python3.12 restore_assets.py W17 MAC26 W14 --game --verify。项目 .venv 已安装 RB22/source/requirements.txt。Blender 位于 D:/professional_software/blender/blender.exe。当前 Blender 5.3.1、Node 22，与 RB22/source/BUILD.md 的 5.2.3、24 有差异，完整打包链尚未测试。

|依据及部件表|接入键和资源|重点|
|---|---|---|
|[W17](../W17/HANDOFF.md) · [区域表](W17.csv)|w17 / mercedes_w17_detail|63 号，08/09 双车漆，右后胎额外结构须单查，方向盘 19|
|[MAC26](../MAC26/HANDOFF.md) · [区域表](MAC26.csv)|mac26 / cadillac_mac26_detail|11 号，03/04/07 对应材质 2/3/6，左右独立，136 面制动盘重建，方向盘 19|
|[W14](../W14/HANDOFF.md) · [区域表](W14.csv)|w14 / mercedes_w14_detail|44 号，方向盘 158，封闭轮罩，0.785 只乘一次，轴距约 3.591 m。保留原 1024² 车身和贴花，未核实同源 4K|

区域表由各车 checks/parts.log 和 work/islands 合并，坐标为缩放前毫米，Blender 使用 (x,-z,y)。部件、父级和轴心待按实际曲面拟合。两辆 2026 车保留原网格，高清来源见 work/full.glb 和 checks/maps.json，重建缓存用 --cache-only。按交接记录，前两车署名 Dave Love SketchFab（CC BY 4.0），W14 署名 VTX（CC BY-NC-SA 4.0），记录修改及来源，非商业、相同许可分享。

## 后续顺序
1. 保留 Garage/models 和旧加载路径。从主页面分别进入 #w17-inspect、#mac26-inspect、#w14-inspect，补拍两侧、轮组、驾驶舱、前后翼及尾部。另收集实车拆轮、制动、翼片及车手装备照片，标记推测结构。
2. 依 RB22/source 校准轮轴、握把、镜面和翼片，锁定原壳、UV、号码及贴花。细化轮胎、制动、紧固件、座舱和车手，完成材质与动作绑定。两辆 2026 车用前后主动翼和电力加速，W14 仅后翼 DRS，制动关闭。
3. 依 RB22/game 适配三档精度、车库、赛道与 Hall。核对几何和 UV、glTF、离线重载、每度转向干涉、拆轮、仪表、双车及进站。沿用 source/reference.py 机位，另存新版，交付至少 3840 像素宽主图、特写和对照页。
4. 每车交付同名 blend、glb、index.html、README、CREDITS、重建脚本、检查记录及 Play 下同名 HTML 和 ZIP，解压实测。
