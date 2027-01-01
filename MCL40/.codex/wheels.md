# MCL40 轮组和制动检查

2026-12-26 · Codex · running_gear · UTC

只写 MCL40 的轮组分工路径。主模型、预览和对照图由主会话集成。

## 准备与计划

- 08:55:54 用 functions.exec 查询 sequential-thinking、shrimp、code-index、exa，当前会话没有这些入口，改用本地 PowerShell、Python 3.12、NumPy、Blender 和 web.run。读取 AUDIT、PROMPT、W17 / SF26 轮组、剖面、材料、许可、R26 橡胶生成及交接资料。未发现 SF26/textures，已改用现有 W17 / RB22 程序材质与本车内嵌原图。
- 08:56:10–08:56:14 用 Python / PIL 解码 work/donor.glb 轮胎与轮圈材质。原胎标为红色，源名 tread_medium 不能用于确定胎种。轮毂外罩有谷歌四色渐变，轮螺母分红色和金色。
- 08:56:25–08:57:29 用 web.run 检索 Pirelli 2026、澳大利亚站和轮圈，PowerShell 取 3 张公开实拍至 work/wheels-ref* 供比对。第四张外链返回 HTTP 拒绝，直接弃用。参考 [倍耐力说明](https://press.pirelli.com/pirelli-reveals-2026-f1-tyres-a-fresh-logo-design-and-new-compounds)、[AS 澳洲站近照](https://as.com/motor/formula_1/norris-se-une-a-verstappen-pasamos-de-los-mejores-coches-a-los-peores-f202603-n/)、[维修区照片](https://www.formulapassion.it/f1/f1-analisi-tecnica/australia-ali-nuove-mclaren-mercedes)、[车队练习报告](https://www.mclaren.com/racing/formula-1/2026/australian-grand-prix/practice-report/)。成图主参考以主会话确定的中国站为准。
- 08:57:09–08:58:06 用 Python / NumPy 在 work/*.npz 核对 5–8 和共用材质 1、3 的几何连通域，沿局部轮轴计算胎宽、胎侧、外倾、盘、鼓壳、扣件径向范围。3.002–005 是鼓壳、叶片与风道主体，应保留并随转向。3.055–058 是低细节外盖，由轮组脚本重建。1.029–032 是外盖旁橙色条带，按原 UV 保留。
- 08:58:27 用 web.run 检索 [FIA C10.7.2 轮缘安装尺寸](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss11_-_2025-02-26.pdf#page=108)，作为识别安装宽度、胎面宽度与外缘的辅助资料。此模型按原件拟合，不作规则认证。
- 08:58:31–08:59:37 用 apply_patch 写入 source/wheel_fit.py，复用项目四轮测量流程，再用 ../.venv/Scripts/python.exe -B source/wheel_fit.py 生成 checks/wheels.json。前轮支承高度 355.194 mm，后轮 354.239 mm，轴距 3258.093 mm，前轮向内倾角 4.036°。接地校正只作用于各角位。通过 collaboration.send_message 三次同步轴心、转向关节、照片至主会话。
- 08:59:53–09:00:50 用 PIL / NumPy / view_image 核对 reference/China-Q-Liauzh.jpg、China-FP1-Liauzh.jpg 和原件 UV。排位图红软胎、外部四色环、银色端头、黄绿色锁紧提示环清晰，日间练习黄胎只作轮廓参照。读取 W17/source/materials.py 双线性 UV 烘焙流程。通知主会话由本轮组保留 1.029–032，避免重复挂接。

## 制作、验证和对照

- 09:01–09:08 · functions.exec、apply_patch、NumPy、Pillow、SciPy、view_image。用原 05.000 三角形重心坐标投射 2026 红胎标，法线和粗糙度另烘焙，胎面沿用项目 RB22/textures/Slick*。第一次打印中点字符时终端 GBK 报错，换用 ASCII，在 ../.venv/Scripts/python.exe -B source/wheel_surface.py 复跑成功。参考 W17/source/materials.py、W17/CREDITS.md、RB22/CREDITS.md、项目 LICENSE。轮圈底图、胎标和锁母取自 MCL40 原件，适用 [Dave Love SketchFab 模型作者页](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7) 与 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。车队、供应商的商标归各自权利人。
- 09:02–09:11 · functions.exec、apply_patch，沿用 SF26/source/wheels.py、W17/source/tyre_profile.py 和同项目制动组件的层次与全局接口。拆分原始 08 的轮圈、轮罩、花键锁母、嵌板、配重、卡扣，重建 05–07、08.012–015、03.055–058。用 import_faces 登记保留的三角片，其余保存至 checks/wheels-replacements.json。轮胎高精度 240 周向段，每角 18 个实体磨耗孔，孔深 3.05 mm，胎肩至胎侧共享分析法线。低细节级别保留相同接地剖面。卡钳、摩擦片和导流罩不随轮滚动，盘、浮动扣、轴头随 Spin 转动，Carrier 负责轮圈、锁母和轮胎拆装。
- 09:05–09:17 · web.run 核对 [车队官方技术说明](https://www.mclaren.com/racing/formula-1/2026/what-is-the-technical-specification-of-our-2026-formula-1/)、[2026 制动变化](https://www.brembo.com/en/motorsport/formula1/f1-rules-2026)、[日本站维修状态](https://www.planetf1.com/features/japanese-gp-upgrades-ferrari-mercedes-red-bull-mclaren)。车队公开了 Enkei 镁合金轮圈、AP Racing 卡钳和通风碳碳盘。具体盘径、活塞盖、螺纹、进风孔数、桥板和油管走向按视觉近似处理，不能用于工程或尺寸认证。参考图供观测，未烘焙到模型。
- 09:11–09:16 · functions.exec 运行 Blender 5.3.1，CPU 两线程检查、三线程 Cycles 小图。最初 render.py 访问 parent_recursive 报错，主会话更正。以 Rim、Lock、Brake 三机位复验，Brake 仅隐藏 CarrierFL 的所有子件即可显露导流壳、制动盘、轴端和卡钳。保留第一版 work/wheels-cycles/v1-*.png 与 work/wheels-validation-v1.json。首轮 BVH 发现后刹车片与盘帽浮动爪轻微相交，驱动销端部刚好触及轮毂。
- 09:16–09:23 · web.run、PowerShell、view_image 核对日本站静态 [前轮照片](https://www.as-web.jp/f1/1302505/attachment/kwn03624) 和 [后轮照片](https://www.as-web.jp/f1/1302505/attachment/kwn03627)。图片仅用于检查。初次后轮检索返回其他车型，通过网页图注校正。apply_patch 将轴头止动片改为两枚，端面四个紧固点，轮罩两圈各六颗螺钉；后辐间碳板新增公制织纹，第二层 Source UV 保留原坐标。按上海排位图调整四色环、锁环和胎肩反光，重做银色轴端车削痕。后刹车片径向深度由 56 减至 47 mm，驱动销端退约 0.2 mm。第二轮 12 spp CPU 渲染见 work/wheels-cycles/，图像 1000×662、880×583、960×608。
- 09:23–09:27 · functions.exec、apply_patch、Blender、view_image。子装配脚本 source/wheel_test.py 会加载 shell.py 中的转向节归属，按 8 个滚角、前轮 ±18° 逐度转向、每角 24 个拆装位置检查。命令为设置 MCL_MODULES=wheels,wheel_test 和 MCL40_LOD=0、1 或 2，随后运行 blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P source/build.py。三个级别均通过，静态四角接地误差为零，八个采样角的最大离地间隙分别 0.216、0.0541、0.0136 mm。结果见 checks/wheels-validation*.json。另用 work/wheels-oblique.py 渲染四角正视图和前胎磨耗特写。左侧四色轮罩的旋转初相与上海主图接近，保留独立的前后初相，铃鹿静态黄胎图只用于识别结构。PowerShell 两次输入不支持的花括号通配后，改用 -Include 或逗号列举路径，读取成功。
- 09:27–09:31 · functions.exec、apply_patch。主会话匹配赛道照片后将车身下调 50 mm，轮轴不变，增加维修区姿态 PitLift。读取 work/Assembly1.blend 的真实骨架与驱动后，用 source/wheel_assembly.py 在禁用自动执行的独立 Blender 进程加载 work/Assembly2.blend，对装配后的实际运动和接触进行复核。脚本恢复入口姿态，不写回场景。
- 09:31–09:35 · functions.exec、write_stdin、collaboration.send_message。首轮整车 80 姿态发现内侧轮辋与转向臂、下叉臂后支杆在左转 −15° 起、右转 +13° 起擦碰。后支杆只在两端满舵时触及。原记录在 work/wheels-assembly-original-Assembly2.json。对原 03.026–029 四片用 NumPy 量出内端、外球头和极限位置；由主会话授权一并处理这些前悬挂支杆。
- 09:35–09:40 · apply_patch、新版 source/wheel_links.py、Blender。内端固连 Chassis，目标球铰在 KingFL 或 KingFR 下，STRETCH_TO 按两端位置求随动。源三角片保持原局部位置和法线，受力件由父节点变换。四根杆跳过重复的维修区形态键。先用内存装配副本复测，再由主会话将 rig.py 接入。对接展厅节点 TieFL、TieFR、LowerFL、LowerFR 和 extras.suspension_target、suspension_length，glTF 局部负 Z 指向外端。选择导出四组端点 GLB 检查后，再使用 source/wheel_glb.py 在整车导出文件上复核。
- 09:40–09:42 · Blender、functions.exec、write_stdin。work/Assembly4.blend 直接从磁盘禁用脚本加载，80 姿态没有发现动态件之间、或动态件与邻接件之间的穿插。四轮控制平移最大误差 0.12 µm。测试转角 ±18°、滚动包含 ±36000°、拆装 0–1、保养姿态 0、0.5、1，静态角位接地点波动小于 0.0243 mm。四根杆端点最大误差 0.645 µm。GLB 中立矩阵元素最大偏差 3.42×10⁻⁷，轴端最大误差 0.094 µm，四胎接地误差不超过 6.1 nm。完整姿态数组和按件分类的接合见 checks/wheels-assembly-Assembly4.json。此批数值对应当时保存的第四版，最终文件用下面的命令复测。
- 09:42–09:47 · NumPy、Pillow、SciPy、apply_patch、Blender、view_image。按前后轮近照新增每个胎侧 LF、RF、LR、RR 的位置漆标和暖灰条码膜、锁孔、轮唇切光、荧光环局部压痕和摩擦带。字标位置、右轮标法及磨损图案为视觉近似。14 spp 近摄确认 LF 与 LR 字向正确，胎冠磨耗孔、锻造纹、螺钉和锁环可见。侧壁微距暴露原 512 轮圈图的阶梯边缘，实测两处 UV 色环中心，对九个半径的原色取样，将色环重新投射至 1536 图集。锁母岛和轮罩岛偏心约 15 像素，分别对齐粗糙度和法线。首个复测遇到正在生成的 HaloClub 贴图未就绪，第二次发现公用 metric_weave 新增 triangle_ids 参数，已更新调用。
- 09:48 · 调整接口后，按新版本 source/carbon_uv.py 输出的 work/03-metric.npy 加载原风道。侧壁微距再次渲染，确认彩环弧线连续。通过逐字节比较确认 MCL40 内的 Carbon、Microfibre、Slick 及对应法线和粗糙度图与 RB22/textures 一致。
- 09:48–09:51 · functions.exec、write_stdin、Blender 和 view_image 检查 work/wheels-final 下的轮圈、拆轮、轴端、胎侧、磨耗孔和右前后轮。12 spp 正视图确认 RF、RR 漆标正向，右侧金色锁母、锁环和辐间碳板可见。最终轮组源码重新执行三个细节级别的独立检查，结果均无动态交叠。源自第 2 版装配的 checks/wheels-assembly-Assembly2.json 是应用关节补丁后的内存试件，原始装配失败记录另存 work，整车磁盘复验以第四版或后续正式交付版为准。
- 09:51 · PowerShell 显式查询完整路径、文件大小、链接属性，再按路径仅移除本轮组的 11 个澳洲站、铃鹿站临时外站核对图，未动 reference。Python 的 ast 检查 10 个轮组源文件，Pillow 解码 18 张贴图，位置标图的 alpha 范围为 0–255。轮组替换表 24 行，计 21,232 个原三角片。原件复核 SHA256 为 f11dbe2b17373763b21a34f5ff58f58f5f4a091bb7af23500d5ff2286b00c3c5，与 AUDIT.md 一致。

## 材料依赖与生成顺序

下列命令在 MCL40 目录运行。原件只读，生成物写在本车型内。PowerShell 变量仅在当前进程有效。项目使用 Python、NumPy、SciPy、Pillow，几何、装配和渲染使用 Blender 5.3.1。已解包的交付物可直接跳过原料准备，按需只运行检查。

1. 主流程先执行 source/parts.py，取作者 GLB 中的 00–26 缓存、work/info.json 及 textures/Source*.png。初次构建不带 --cache-only。工作图集、光滑橡胶和碳布纹理保存在 textures。三套项目材质 Carbon、Microfibre、Slick 均含 .png、_N.png 与 _R.png，已随车保留。项目同级 RB22/textures 的 Slick 三图存在时由 wheel_surface.py 直接复用，独立目录则读取已有贴图。
2. source/wheel_fit.py 读取 05、06、07、08 缓存并生成 checks/wheels.json。source/calibrate.py 在此基础上计算 checks/axes.json、车身下沉和主动翼参数。轮组测量中的 0.036 m 为原件对地标定，行驶姿态再单独下调车身 0.050 m。不得对同一副轮组重复施加车身位移。
3. source/wheel_surface.py 取原 05 UV、Source05.png 和 Source08.png，生成 Sidewall、Slick、RotorFace、RotorBillet、WheelDish、WheelCut、WheelPolish、WheelLime 和 TyrePosition。彩色底图按 sRGB 解读，法线与粗糙度用 Non-Color，法线方向用 glTF 的正 V。TyrePosition 的 alpha 仅标示位置漆，透明部分没有填色意义。source/finish_maps.py 生成车身调色、编号及 Halo 等贴图，Blender 另执行 source/carbon_uv.py 生成公制碳布坐标。车身与座舱其余图按主流程处理。
4. 主构建顺序为 materials、structure、shell、wheels、其他构件和 rig。wheels 载入 tyre_profile 与 brakes，按 King → Camber → Spin → Carrier 层次挂接。rig 末尾加载 wheel_links，早于 GLB 导出与 pit_pose。最终车辆导出要求保留四根连杆，不能设置 NO_LINKS。可复测命令如下。

```powershell
$python = '..\.venv\Scripts\python.exe'
$blender = 'D:\professional_software\blender\blender.exe'
& $python -B source/parts.py
& $python -B source/wheel_fit.py
& $python -B source/calibrate.py
& $python -B source/wheel_surface.py
& $python -B source/finish_maps.py
& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P source/carbon_uv.py
```

## 验证与复现

轮组独立检查使用已经准备好的材料和模型缓存，运行时不保存整车。它覆盖内部安装和 24 个拆轮位置，车身使用原片邻域。整车检查则读取已保存、带随动悬挂与车身的实际文件。

```powershell
$env:MCL_MODULES = 'wheels,wheel_test'
foreach ($lod in '0','1','2') {
    $env:MCL40_LOD = $lod
    & $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P source/build.py
}
Remove-Item Env:MCL_MODULES,Env:MCL40_LOD
& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 MCL40.blend -P source/wheel_assembly.py
& $python -B source/wheel_glb.py MCL40.glb
```

可选局部渲染在独立 PowerShell 中执行。前缀 v1、v2、v3 为阶段样本。Brake 只隐藏 CarrierFL 的子件。SidewallFL 为左前胎侧，WearFL 为磨耗孔，Axial 系列为四角正视图。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$env:MCL_MODULES = 'wheels,wheel_test,stage'
$env:MCL40_WHEEL_STILLS = '1'
$env:MCL_REFERENCE = '1'
$env:CYCLES_BACKEND = 'CPU'
$env:SPP = '12'
$env:DEST = 'work/wheels-final'
$env:REUSE = '1'
& $blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P source/build.py -P source/wheel_views.py -P source/render.py -- Rim:1100 Lock:960 SidewallFL:880 WearFL:820 AxialFL:800 AxialFR:800 AxialRL:800 AxialRR:800 Brake:1000
```

## 解释与限制

- 外形来自原模型、上海站实拍和公开静态照片。轮胎无车重形变，轮径和宽度是模型实测，含鼓起的胎侧。胎面和胎冠宽度不能由整轮最大宽度直接推导。盘径按前 334、后 276 mm 制作，厚 32 mm，具体冷却通道、活塞、内部结构和锁止设计没有车队 CAD 支持。
- 运动为可视化模型。两端约束会在极限姿态下调节连杆局部轴向比例，四组采样范围为转向臂 98.37%–101.89%、下叉臂后支杆 99.54%–100.64%。没有求解轮胎载荷、悬挂运动学或实际弹性变形。
- 碰撞测试使用实际三角片。最近间距为胎壳顶点子采样，不能替代全局最小间距。固定安装面的接触在 stationary_mounts 单列，供核对球头与导流罩装配。仅将动态穿插判为检查失败。

## 交付检查

- [x] 基于原件拟合圆心、剖面和外倾。核对来源和可见细节。
- [x] 分离轮圈、刹车和固定导流件。保留原图与正确镀层。
- [x] 实体胎肩、胎面磨耗孔、模线、中心锁母、盘、卡钳、轴头、拆装层次。
- [x] 试渲染核对材质、几何和光照。测量接地、转向与轮转。
- [x] 以实际装配和根属性驱动进行接触复测，反馈至整车。

## 四角制动细节复核

2026-12-26 · Codex · running_gear · UTC

### 实车与同类部件的适用范围

- [迈凯伦 MCL40 官方技术说明](https://www.mclaren.com/racing/formula-1/2026/what-is-the-technical-specification-of-our-2026-formula-1/)确认 AP Racing 卡钳、碳碳通风盘与刹车片。[铃鹿装配照片](https://www.planetf1.com/features/japanese-gp-upgrades-ferrari-mercedes-red-bull-mclaren)可见前卡钳位于低处，外表为浅银色。车队会使用整流罩，拆轮镜头为检查机械结构保留了开放视野。
- [铃鹿 MCL40 前轮细节](https://www.as-web.jp/f1/1302505/attachment/kwn03624)可见银色轴头、中央定位点、四处紧固位置和一对相向止动片。照片中锁帽转角只代表当时的车轮位置。整车仍保留上海排位原定角位。
- [AP Racing F1 样件](https://apracing.com/news-media/british-engineering-in-the-fast-lane-ap-racing-supplies-8-out-of-10-f1-teams-at-silverstone)及[厂方 2026 年资料](https://apracing.com/news-media/ap-racing-in-f1-2026)用于判断活塞开口朝向、背部缸体、承力梁和铣削槽的关系。外侧连续金属梁上没有添加不可确认的品牌字样。
- [碳碳制动盘工艺说明](https://www.brembo.com/en/motorsport/formula1/carbon-fibers)及[同类 F1 实物](https://www.brembo.com/en/motorsport/formula1)只用作表面纤维、孔隙和受摩擦区域的材料参照。外站照片只作目视核对，未拷入模型、程序贴图或对照图。
- 三对活塞、缸径和行程、片间隙、盘帽浮动销与内外桥细节均为可视化近似。没有车队内部测绘，无法确认特定周末的全部隐蔽结构。静止间隙和浅磨耗量用于模型表现，不作为真车维护数据。

### 实施与纠正记录

- 10:49–10:56 · functions.exec、PowerShell、view_image、web.run。复查 PROMPT、Lac2.blend、Lac2Brake.png、原程序与参考资料。顺序思考、shrimp、code-index、exa 在本会话内无工具入口，继续用项目本地测试和网页检索。临时目录限定为 work/gear-detail。以同场景同光位的小图建立基线，仅隐藏正在拆下的 Carrier 子树。
- 10:56–11:06 · apply_patch、Blender 5.3.1、NumPy、Pillow、SciPy。排查轴帽 UV 重复顶点法线跳变，保留外包半径与尖端坐标，改成连续母线并逐点给出解析切平面。中心孔、两个止动片、四颗轴帽螺钉采用实体边缘和凹壁。盘面与刹车片共用接触半径，保留盘外径、厚度、通风孔、轴头和车轮安装位置。首次卡钳试片的弧面过圆，下一版分开缸体背部和外梁。
- 11:06–11:15 · apply_patch、Blender、view_image。对照工作文件 caliper、machined、relief 三组相同机位，调整外梁转折和圆刀退让，给两端放气螺钉设置外六角、锥肩和小孔。三对活塞开口朝向两侧刹车片，内外缸体通过越过盘缘的三座桥相连。轴螺纹首尾逐渐沉回轴颈。背景和整车材料保持不变。
- 11:15–11:20 · BVHTree、NumPy、Blender glTF 2.0。五处轴端六角孔底在三角化时各产生一片零面积面，原因是六角壁沿直边有多个共线点。改用从孔心分面的封底，重测三档细节和 GLB。四角各 60 处固定配合均有接触，静态旋转件对卡钳和轮圈无交叠。四角共 240 处连接包含浮动销、驱动销、止动片、活塞隔热片、缸座、桥、支耳和放气口。
- 11:20–11:23 · source/wheel_assembly.py、PowerShell、Blender。通过 80 姿态整车检查后同步 source/brakes.py、source/wheel_surface.py 和七张程序贴图。轮胎、轮圈、原始车身、正式总装及预览由主会话保持。单独重跑正式源码中的 rotor 和 wheel_face，生成文件与已合并的贴图逐字节一致。WheelDish 和 WheelPolish 的三张原图也与重算结果一致。

### 尺寸和测试口径

| 测项 | 左右前角 | 左右后角 |
| --- | --- | --- |
| 制动盘外径和厚度 | 334 × 32 mm | 276 × 32 mm |
| 单面接触半径范围 | 111–163 mm | 91–134 mm |
| 单面浅磨耗和释放间隙 | 0.10、0.51 mm | 0.10、0.51 mm |
| 轴帽半径和轴向终点 | 28.82、168.66 mm | 28.82、166.38 mm |
| 单角 LOD 2 三角片 | 64,892 | 64,372 |

- 四角只统计直接挂在 Camber、Spin 下的制动、轴头和外部导流组件。LOD 2 求值三角片从 205,984 增至 258,528，网格由 1,072 减至 724。轴帽接缝最大法线夹角从 4.09104° 降至 0.00370° 以内。独立 GLB 共 924 个图元，缺失切线和零面积三角片计数均为零。贴图法线、粗糙度及盘面色图从 GLB 内解码与 PNG 对比，最大通道差为零。
- 轮胎、轮圈、轴头、卡钳与车身相互运动以 source/wheel_assembly.py 的 80 姿态检查为准，涵盖转向 ±18°、轮转 ±36,000°、拆装和 PitLift。四角无动态交叠。枢轴、滚转和拆轮层级中立位置相对 Lac2 无变化。转向臂和下叉臂最大端点误差约 0.65 微米。静止配合关系另列，未计为动态交叠。
- 七张图依次为 WheelCut_N、WheelCut_R、RotorFace、RotorFace_N、RotorFace_R、RotorBillet_N、RotorBillet_R。WheelCut 用于轴端，RotorFace 用于碳盘，RotorBillet 用于铝制卡钳。车队资料未公开金属牌号，表面颜色和粗糙度由可见反射调校。

### 局部复测

以下临时检查程序需要保留 work/Lac2.blend，以原摄影棚为固定基准。测试写在 work/gear-detail 与 checks/wheels-detail*。整车交付版请使用上文的正式装配命令。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$python = '..\.venv\Scripts\python.exe'
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MCL40_LOD = '2'
$env:SPP = '12'
$env:GEAR_MODE = 'stock'
& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 work/Lac2.blend -P work/gear-detail/proof.py -- Brake:880 Cylinder:810 Tip:792 Lock:760 Disc:748 BrakeRL:816
$env:GEAR_MODE = 'final'
& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 work/Lac2.blend -P work/gear-detail/proof.py -P work/gear-detail/evaluate.py -P work/gear-detail/export.py -- Brake:880 Cylinder:810 Tip:792 Lock:760 Disc:748 BrakeRL:816 BrakeFR:780 BrakeRR:780 Flank:792 Shoulder:738
& $python -B work/gear-detail/inspect_glb.py final
& $blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 1 -P work/gear-detail/independent.py -P work/gear-detail/roundtrip.py
& $python -B work/gear-detail/sheets.py final
```

- 核对图为 checks/wheels-detail-front.png、checks/wheels-detail-shaft.png、checks/wheels-detail-disc.png。左列为 Lac2，右列为最终制动源码生成的装配。两列用同机位、相同光照和相同像素窗口，不做局部调色。每张原始试片均为 Cycles CPU 双线程、12 次采样、固定随机种子 14、最大边长 880 像素。
- 11:24–11:25 · PowerShell 单独查询 work/gear-detail/refs 内的文件绝对路径、长度和链接属性，按文件名只清理本次下载的 15 张临时核对图及其目视裁切图，保留资料链接。未改动正式参考图。
- 11:26–11:27 · Blender、NumPy、Pillow。正式源码复渲十个机位并导出独立制动组件。临时试装与正式源码的导出字节完全相同，SHA256 为 d0cad819e5fd0fc93469f7403a505a8bfde748f80a64cd46bcbf2f8f751b49d6。重新导入后四个轴帽都保有自定义法线，最大接缝夹角 0.00392° 以内。父子关系、724 个网格及 258,528 个三角片均保持。七张程序 PNG 合计 3,864,623 字节，比原对应贴图增加 537,972 字节。盘面受摩擦区与内圈的平均粗糙度为 0.434、0.616。
- 同一时间再以 source/build.py 独立生成三档完整轮组，用 source/wheel_test.py 测量每档 8 个滚转角与 24 个拆轮位置，拆轮最初 1 mm、最后 670 mm 在内，四角均无交叠。原件替换记录仍为 24 行、21,232 片。原始车辆 GLB 的 SHA256 与前次审计一致。临时检查脚本只重定向报告路径，保留原有 checks 文件。
- 结果汇总见 checks/wheels-detail.json。局部复核通过。视效与几何保真度仍受隐藏结构无精确尺寸、热防护外壳为展示可见性打开等限制。正式整车构建、浏览器运行和总图由主会话另行验证。
