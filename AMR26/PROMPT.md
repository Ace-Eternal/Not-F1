# AMR26 · Alonso 14 号精修任务
2026-12-26 · Codex

以 AMR26/original/Sketchfab/source/f1_2026_amr26.glb 的副本为几何基准，查看 source-wheel.png、source-cockpit.png 与 source-check.txt。原件是单网格，按材质和连通域拆分。AMR26/Racecraft/car.glb 仅供拆分参考，先统一坐标系再比较轴距和部件位置，不直接套用其坐标。先读 AUDIT.md、Racecraft/ATTRIBUTION.json 和 car.json，保留 Racecraft 目录不改。car_lod1.glb 只作远景参考。检查 body.png、wheel.png、cockpit.png 后渲染带贴图版本。沿用 steering_wheel、wheel_*、upright_*、front_flap、drs_flap 并验证轴心及方向。将改版 cockpit_eye 转换到原件坐标后按实车校准眼位，分别检查有无车手时的遮挡和满舵手部，核实 GEN22 车手及头盔授权后再考虑发布。检查 force_india 系列材质对应的实际贴图，核对 generic_lcd 与灯带，分离动态材质。重点复核改版轴距、前后悬长度及翼面位置。依据实车核对前悬挂安装点、侧箱下切、引擎盖收束、14 号和荧光线走向，在日照及阴影下检查金属绿反射。方向盘按阿隆索车载资料校准。
只在本车型目录写入，original 保持原样，禁止改根页面、Garage、Play 或其他赛车。阅读项目规范、SF26、W17、R26 交接资料，复用既有制作与导出流程。使用 D:/professional_software/blender/blender.exe，先在副本导入，检查单位、轴向、UV、透明层及法线。选同一场次实车照片保存来源，匹配视角对比鼻锥、翼面、侧箱、悬挂和扩散器，优先修正轮廓与车号，再调碳纤维、橡胶和车漆。
驾驶舱逐项检查 Halo、内衬、座椅、安全带、镜面、拨片、握把、旋钮、按键、屏幕与换挡灯，区分实体、贴图、缺失和未证实项。补齐第一人称可见缺件。按项目约定建立转向轴、轮轴、前轮转向、前后活动翼、屏幕及灯组独立节点，保留贴花跟随。验证左右满舵、轮转、翼片两端位置和镜头裁切。提供独立离线预览，验证仪表变化和镜像，记录加载耗时与帧率。
实际交付车型同名 blend、glb、index.html、renders 下的前侧后顶视图、车手眼位与方向盘正反面、实车对照、CREDITS.md、HANDOFF.md。重新导入导出件复测，记录节点、轴心、性能、授权与未解决问题。不得改共享文件或推送。


