# Red Bull RB14 · 2018

[双车图集与三维展示](index.html)　[同角度实车对照](compare.html)　[RB22 制作细节对照](study.html)　[驾驶舱细节](crew/index.html)　[车库](../Garage/index.html)　[步行展厅](../Hall/index.html)

| 赛车 | 发车 | 座舱 | 摄影棚 | 离线单文件 | Blender | GLB |
|---|---|---|---|---|---|---|
| Daniel Ricciardo · Disruptobull · 3 | [赛道](../index.html#rb14d) | [驾驶](../index.html#rb14d-cockpit) | [环绕](../index.html#rb14d-studio) | [RB14D.html](../Play/RB14D.html) | [工程](RB14D.blend) | [模型](RB14D.glb) |
| Max Verstappen · 33 | [赛道](../index.html#rb14) | [驾驶](../index.html#rb14-cockpit) | [环绕](../index.html#rb14-studio) | [RB14.html](../Play/RB14.html) | [工程](RB14.blend) | [模型](RB14.glb) |

[驾驶 3 号双车正赛](../index.html#rb14d-race)　[驾驶 33 号双车正赛](../index.html#rb14-race)　[双车观赛](../index.html#rb14d-spectate)　[迷彩图案区域检查](livery/index.html)

在仓库根目录运行 `python3 restore_assets.py --game Hall Play/RB14.html Play/RB14D.html`，即可使用车库、展厅和两份独立驾驶页面。独立 HTML 已内嵌车辆与赛道数据。整合 ZIP 的制作流程见[发行说明](game/README.md#离线发行与核验)。

## 操作

- W 加速，S 制动，A 和 D 转向，C 切换视角，O 示范驾驶，B 进入维修区，Esc 暂停。
- P 进入或退出模型查看，L 切换摄影棚和赛道灯光。摄影棚可以用鼠标拖动和滚轮查看零件。在主游戏中按 J 设置正赛和观战，将 `rb14` 与 `rb14d` 分配给不同车手即可同场出发。
- 直道加速达到 120 km/h 以上且满足游戏规定时按住 Shift 打开 DRS，制动或松开按键收回上层后翼。正赛受比赛控制逻辑约束。前翼始终固定。X 控制混动助推。
- 独立图集的三维展示可以切换车身、座舱、前翼、轮组与车尾，点击 DRS 观察翼片及液压连杆。拆卸左前轮后可观察制动盘、卡钳与轴头。双击画面复位。
- [33 号展台](../Hall/index.html#rb14) 和 [3 号展台](../Hall/index.html#rb14d) 位于中央展区。展厅按静态展车陈列，座舱内保留方向盘和仪表。按 M 打开目录，G 显示地图，P 查看摄影图。

## 实车依据与取舍

3 号使用 2018 年 2 月 19 日首次亮相的深蓝迷彩和 Ricciardo 装备，依照发布棚拍使用白色标识 P ZERO 光头胎。银石赛道的实际雨天照片上是蓝色标识的全雨胎。33 号使用赛季常规头盔和黄色标识光头胎，车身参照奥地利站等赛季照片，保留车手姓名和荷兰旗。奥地利站的特殊头盔没有用于这辆赛季版。

- [原始文件记录](checks/original.txt) 包含 149,629 个三角面、30 个材质和各分区包围范围。按材质和位置连接关系得到 894 个网格岛，保留分离的 UV 和顶点法线。两个版本使用同一套源车体、装配脚本、悬挂和物理参数。
- 迷彩版使用上表面安装的镜架和单侧气箱横向附件，常规版使用赛季侧向支架与双侧附件。车身按两侧实拍分别绘制，保留 [8192 × 4096 矢量图稿](livery/artwork/Disruptobull.svg)、[主车漆](livery/Disruptobull.png) 与 [透明标识图层](livery/Disruptobull_Film.png)。详见 [涂装说明](livery/README.md)。
- [驾驶舱](crew/README.md) 保留作者模型的方向盘外形，重做显示屏、灯、旋钮、滚轮和拨片。Blender 仪表特写机位在轴距中点前 286 mm、地面以上 779 mm。游戏车载机位在中点前 238 mm、地面以上 790 mm，正赛再向后移动 28 mm。驾驶员头盔使用外壳与不透明镜片。游戏显示实时仪表，GLB 和 Blender 使用静态仪表底图。
- 车身长度约 5.387 m，模型最宽处含胎肩约 2.001 m，前后轮距分别为 1.695 和 1.595 m。模型轴距从约 3.555 m 调整为 3.550 m。车重 733 kg，静态前轴负载约 46%，8 挡，内燃机峰值约 551 kW，电机助推上限 120 kW。轴荷、扭矩曲线、空气阻力、下压力、轮胎与制动参数用于游戏标定。详见 [物理检查记录](checks/game/physics.json)。
- [DRS 截面测量](checks/drs.json) 的每行依次为旋转弧度和最小间隙毫米数。测量截面位于车辆中线右侧 224 mm，26 个采样点从 11.648 mm 开至 64.335 mm。运动行程及杆件尺寸为建模值。
- 实车对照页依据轮心、车体轮廓和标识位置估计摄影机参数。棚拍和赛道照片的光照、运动模糊、转向与载荷不同，车型并非逐站升级包。覆盖不足的机盖上表面、后侧内缘、隐藏的导流片、侧箱深处、座椅下方和内部机械细节保留了推断。三维资产没有实车 CAD、风洞或遥测精度。

## 建模包和重建验证

[RB14-Workshop.zip](RB14-Workshop.zip) 包含两份打包工程、两个 GLB、原始下载文件、可编辑涂装和离线装配所需的共享几何及纹理工具。只需使用成品工程时无需安装 Python 依赖。解压后的 README.md 提供独立重建方法。该包不包含考据照片，也不包含游戏。

在单独目录解压并重建后，两车的三角面索引、顶点坐标、法线和全部图像内容与交付 GLB 相同。浮点计算产生的最大 UV 差异约为 0.00000006，最大切线分量差异约为 0.0001。详见 [重建差异](checks/rebuild.json)。两套工程各自重新运行了 37 组转向和 41 组拨片行程检查，检查范围见 [驾驶舱说明](crew/README.md)。

[游戏实测与帧时记录](game/report.html)　[33 号 GLB 校验](checks/RB14-validation.json)　[3 号 GLB 校验](checks/RB14D-validation.json)　[轮廓投影检查](livery/registration.json)

## 工程控制

在 Blender 5.2.3 中打开任一工程，选择 `RB14` 根空物体，在物体属性中编辑自定义属性。场景单位为米。渲染机位保存在相机集合。GLB 使用 Y 向上、车头朝向负 Z，Blender 使用 Z 向上、车头朝向正 Y。

| 属性 | 范围或用途 |
|---|---|
| Steer | −18° 至 +18°，两前轮按不同角度转向，方向盘、手、袖口和头盔随动 |
| Roll | 车轮滚转角，制动盘随轴转动，卡钳保持在立柱上 |
| Aero | 0 至 1，DRS 后翼与驾驶员右手动作 |
| Service | 0 至 1，移开四个轮组查看制动器 |
| Throttle、Brake | 油门、制动和踏板 |
| Upshift、Downshift、Clutch | 对应拨片与手指动作 |
| RPM | 转速与换挡灯检查 |

## 重建

从 `RB14/` 运行。项目需保留相邻的 RB22、W11、Hall、Circuit、Garage 目录及其资源。重建会写回同名工程，手动编辑过的文件应另存。

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r source/requirements.txt
npm ci --prefix game
npm ci --prefix ../Hall/src
source/rebuild.sh
```

- `source/rebuild.sh` 验证来源、分离几何、生成两套光头胎和贴花、重建 Blender 和 GLB、校验驱动器及切线。默认使用已保存的 SVG、头盔和手套图稿。在命令前设置 `PHOTOS=1` 还会输出摄影原图、缩略图和实车对照。
- `CAR=RB14D source/assemble.sh` 只重新装配迷彩版。单独渲染可用 `CAR=RB14D SPP=48 source/render.sh Hero:3840 Driver:2560`。切换为 `CAR=RB14` 处理常规版。
- `game/prepare.py` 按运动组件烘焙遮蔽，`game/pack.cjs` 生成三档索引与共用数据。游戏安装、离线打包及浏览器验收见 [游戏说明](game/README.md)。更新解码器后运行 `node source/studio-build.cjs` 同步三维展示页。
- `source/hall.sh` 生成展厅资源与打包工程，`source/museum-photos.sh` 渲染展示照片并生成展厅 ZIP。车库和展厅入口位于项目相应目录。已有入口可以直接使用。

## 本地文件校验

项目根目录中的 `project-assets.json` 记录已发布的远端资源。此次制作独立记录本地文件，未向远端发布。可从项目根目录执行 `shasum -a 256 -c RB14/SHA256SUMS` 复核交付资产。照片来源与工作缓存单独保存。
