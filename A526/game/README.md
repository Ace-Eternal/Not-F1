# Alpine A526 · Pierre Gasly 10

2026-12-26 · Codex · Not-F1

本车以 2026 年 1 月 23 日发布涂装为外观基准，保留驾驶舱、灯具、主动翼片与四个轮角的可动结构。展厅和主游戏适配使用同一批网格和材质。工程没有改写项目根目录的游戏页面，也没有注册车队选择项。

## 打开展厅

双击上层的 `Showroom.html`。页面内含 Three.js r180、模型、贴图及机位参数。使用提供 WebGL 2、WebP 和 `DecompressionStream('gzip')` 的浏览器。机位索引按整车、车身与轮组、驾驶舱、发布照全车和发布照特写分组。悬停在机位名上可查看镜头焦距、水平视角或正交幅宽。

| 操作 | 作用 |
| --- | --- |
| 拖动、右键拖动、滚轮 | 环绕、平移、缩放。触屏支持单指环绕和双指手势 |
| 左右方向键、G | 前后选择机位、打开机位总览 |
| 1、2、3 | 左前全景、驾驶位和方向盘。驾驶位拖动改变视线，眼点固定 |
| 双击画面或 R | 恢复当前机位 |
| 空格、L | 环绕展示、切换冷蓝／中性／粉雾灯光 |
| T | 打开机械控制，可调转向、滚动、翼片、拆轮和模拟转速 |
| V | 开始或结束动态遥测演示，可在驾驶位、方向盘、仪表机位之间切换 |
| A、D、Shift | 暂时左转、右转、开翼，松开恢复滑杆的值 |
| Q、E | 模拟降挡、升挡，驱动左、右实体拨片 |
| H、F、S | 隐藏界面、全屏、保存当前无界面 PNG |
| ? | 帮助和署名 |

可在方向盘近景点按旋钮、滚筒，在背面点按换挡和离合拨片，也可通过机械控制面板选择旋钮逐格操作。转速、挡位、车速、换挡灯及 STRAT、HPP 联动。动态遥测按 30 秒循环，依次展示提速、开翼、制动和过弯，使用页面内的模拟数值。未采用车手私有遥测或实车控制软件。

机位名可用查询参数或地址片段指定，例如 `Showroom.html?shot=Studio`、`Showroom.html#Pilot`、`Showroom.html#Panel` 和 `Showroom.html#Paddles`。查询参数优先。发布机位采用 `model.json` 中对应镜头的位置和朝向，按照约 3∶2 画幅取景，广角照片保留原片留白。若需要正面对照，隐藏界面并使用 3∶2 窗口。灯光和地面为实时摄影棚，不能替代上层的 Blender 实拍对照。正侧面和俯视使用正交投影，竖屏会为整车视角重新构图。

拨片和独立盘体近景保留 Rack 子树并移除转向轴。熄屏盘体机位关闭 LCD 和 15 个换挡灯，保留玻璃反光。拆轮制动机位隐藏左前轮和碳纤鼓罩，露出制动盘和卡钳。轮组分解暂时沿轮轴移出四个轮组，切回普通机位后恢复先前位置。

### 嵌入实车对照

在同目录页面嵌入 `Showroom.html?shot=Studio&compare=1`，容器宽高比设为 3∶2。此模式隐藏加载层和全部展厅控件，关闭键盘操作，保留拖动、滚轮缩放和双击复位。单独提供 `shot` 时保留正常界面。

```html
<iframe id="model" title="A526 实时对照" style="width:100%;aspect-ratio:3/2;border:0"
        src="Showroom.html?shot=Studio&amp;compare=1"></iframe>
```

首次就绪和机位切换完成后，父窗口会收到 `{type: 'A526:ready', shot: 'Studio'}`，启动失败时收到 `{type: 'A526:error'}`。首次就绪后，通过 `document.getElementById('model').contentWindow.postMessage({type: 'A526:shot', shot: 'Halo'}, '*')` 可复用当前页面切换机位。对本地文件，浏览器会将不同窗口视为不透明来源，建议以 `event.source` 识别目标 iframe。

## 接入已有 Three.js 宿主

在使用 Three.js r180 的游戏 HTML 中引用 `A526/game/A526.js`。此脚本内嵌车身资产，通过全局对象 `A526` 暴露接口，不再实例化另一份 Three.js。宿主提供 `THREE`、`renderer`、`scene`、`camera` 及物理状态。以下代码放在宿主异步初始化函数内。

```html
<script src="A526/game/A526.js"></script>
```

```js
const library = await A526.load(THREE, {
  renderer,
  scene,
  getCamera: () => camera
})
const car = library.create({ level: 1 })
scene.add(car.root)

// 自车根节点由宿主定位。模型以米为单位，Y 向上，车头朝 -Z。
function updateVehicle(dt, state, seconds, activeCockpit, snap, frameCycle, deferMirrors) {
  car.update(dt, state, seconds)
  car.mirrors(activeCockpit, snap, frameCycle, deferMirrors)
}

// 已有折射或反射通道可临时使用轻量档。
function renderReflections(pass) {
  car.reflectionDetail(true)
  try { pass() } finally { car.reflectionDetail(false) }
}

// 退出场景时统一回收车辆、材质、几何和纹理。
function unloadVehicle() {
  library.dispose()
}
```

- `A526.key` 为 `a526`，`A526.driver` 提供 `first`、`last`、`number`、`code`。脚本只实现车辆显示与机构响应。宿主仍负责动力学、碰撞、轮胎抓地、音频、赛制、计时和车队注册。
- `load(THREE, {renderer, scene, camera, getCamera, progress})` 异步返回可复用资源。镜像需要渲染器、场景以及 `camera` 或 `getCamera`。场景存在多相机切换时使用 `getCamera`。可选 `progress` 接收解包阶段的进度，资源就绪以 Promise 完成为准。
- `library.create({level, remote, gameNames})` 同步装配，`ready` 为真即可加入场景。精度档位为 0、1、2，2 保留原始三角面，0 与 1 使用 Meshoptimizer 减面并共享顶点。自车默认 1，对手默认 0。通过 `car.select(level)` 切换，`car.mode` 返回当前档位。可查询 `library.triangles`、`size`、`batches`、`maps`、`bounds` 和 `source`。
- `car.opponent()` 使用相同资源创建独立对手车。每辆车均有独立转轴、车灯和转速灯，几何与静态贴图共享。远车省略动态后视图与独立 LCD。用 `car.dispose()` 单独移除车辆，或用 `library.dispose()` 一并释放。释放后需重新加载。
- `car.mirrors(active, force, cycle, defer)` 沿用 W17 的调用顺序。进入驾驶位和强制刷新时同时更新双镜，之后按周期交替更新。传入 `false` 恢复实体镜面。建议在自车位置和相机矩阵更新后、主场景渲染前调用。此方法会暂时切换渲染目标并在完成后恢复。远车调用时使用 `car.mirrors?.(...)`。
- `car.displayPower(false)` 切换到熄屏玻璃和熄灭的指示灯。传入 `true` 恢复最新仪表和换挡灯状态。
- 推荐启用 sRGB 输出和 PMREM 预过滤环境。缺少环境反射时，金属和清漆表现会明显减弱。长距摄影适当调大相机近裁面，以保持传印与车漆之间的深度精度。宿主自有阴影和接触阴影由宿主管理。

### 对应 Not-F1 的注册位置

以本项目根目录 `../../index.html` 为准，下表记录宿主需要修改的位置。本目录没有直接改动这些位置。

| 宿主位置 | 接入内容 |
| --- | --- |
| `additions` | 在生成 `carKeys` 和 `factories` 之前加入 `A526.spec`。其中车轴与方向盘纵向坐标遵循该表车头为正的惯例 |
| `importedCar(spec)` | 在通用导入路径前匹配 `spec[0] === A526.key`，返回已就绪资源的 `library.create()`。本车从独立脚本解包，不经 `Garage/data` 的 `__vdCarData` 回调 |
| 首次选车、`changeCar()`、大奖赛准备 | 在首次调用同步工厂前等待 `A526.load` 完成。复用同一个资源对象，避免每辆对手车重复解包 |
| `nextVehicle` | 将新增车型插入已有选车环，按 `carKeys.indexOf(A526.key)` 获取索引 |
| `gpModels`、`gpDrivers` | 车型用 `gpModels[A526.key] = A526.team`。车手列表已有 `GAS`，直接用 `A526.driver.code` |
| `gpVehicle`、单车物理选择、`makePhysics` | 保留独立的 `custom === 'a526'`，并加入共享 2026 动力单元的 `r26` 开关，转向限幅取 `library.chassis.steerLimit`。相应更新 2026 车型菜单分类 |
| `alignCar`、反射通道 | 继续使用宿主既有的根节点定位、`update`、`mirrors` 和 `reflectionDetail` 接口 |

`library.chassis` 由实际网格包围盒和轮心计算，单位为米，转向限幅使用弧度。`frontHalfTrack` 和 `rearHalfTrack` 分别为前后轮距的一半，`halfTrack` 为两者均值。`halfLength`、`halfWidth` 为中立姿态外廓的一半，`offset` 为包围盒中心相对根节点向前偏移量。可作为宿主碰撞包络的起点。这些尺寸只描述几何，缺少经过车队验证的质量分布、轮胎和空气动力学参数。

## 每帧状态

`car.update(dt, s, t)` 的 `dt` 和 `t` 均以秒计，帧步长夹在 0 到 0.25 秒。自车位置和航向由宿主写入 `car.root`，车身局部姿态写入 `car.body`，避免把同一俯仰重复施加两次。

| 字段 | 单位或范围 | 响应 |
| --- | --- | --- |
| `steer` | 弧度，正值右转，最大绝对值 18° | 阿克曼转向、方向盘 |
| `speed`、`yawRate` | 米／秒、弧度／秒 | 四轮滚动与内外轮转速差 |
| `pitch`、`roll`、`heave` | 弧度、弧度、米 | 车身相对轮组的俯仰、横滚和高度 |
| `drs` | 0 至 1 | 联动左右前翼、尾翼、执行杆和主动翼按钮，0 为弯道位，1 为直道位 |
| `gear`、`rpm`、`started` | −1 至 8、转／分、布尔值 | 挡位、拨片脉冲、15 枚独立转速灯与仪表，0 为空挡 |
| `clutch`、`brake` | 0 至 1 | 离合拨片、尾部警示灯亮度 |
| `service` | 0 至 1 | 维修展示，沿轮轴移出最多 0.69 米 |
| `handbrake`、`wheelspin` | 0 至 1 | 演示后轮锁止与轮速变化 |
| `energy`、`boost` | 宿主储能值 0 至 4、千瓦 | 剩余电量与能量部署显示 |
| `lap`、`position`、`lapTime`、`delta` | 圈次、名次、秒、秒 | 计时与圈速差显示 |
| `balance`、`strat`、`hpp`、`pit.lane` | 前制动百分比、1 至 14、1 至 14、布尔值 | 制动平衡、策略旋钮、动力单元旋钮和维修区模式 |
| `selectors` | 对象，按下表中的组名传入 | 其他选择器位置 |

静态查看或同步回放使用 `car.setPose({...})`。此接口直接指定 `steer` 的转向角度、`roll` 的车轮前滚角度、`aero` 的开翼量，以及 `up`、`down`、`clutch`、`brake`、`service` 等 0 至 1 的动作量。这里的 `roll` 是车轮转动的度数，和逐帧状态的车身横滚弧度含义不同。所有未传动作回中立位。

## 轴向与结构

GLB 采用右手系，+X 为车手右侧，+Y 向上，−Z 为前进方向。前轴 Z = −1.70 米，后轴 Z = +1.70 米。前轮中心 X = ±0.789 米，后轮中心 X = ±0.755 米。具体相机、铰轴、旋转方向和角度由同目录 `model.json` 提供。采用 `library.model.cameras.Pilot` 取驾驶位相机，`car.eyeY` 和 `car.eyeZ` 直接供宿主定位。

带 `A526Joint` 的四角悬挂节点以 `A526Anchor` 为固定端，按顶点沿杆长的投影比例跟随 `A526Pin` 球头位移。带 `A526Release` 的软管在固定接头处用平滑曲线卸除变形。`A526BrakeLine` 软管的 UV 第一通道给出随轮端运动的权重，管线另一端固定在车身。进入俯仰、侧倾和高度变化时，四轮中心保持在宿主根坐标系的接地位置，横臂、半轴、防倾杆及压接头同步更新。该处理仅模拟关节外观，整车悬架动力学仍由宿主计算。

| 原始节点 | 用途 |
| --- | --- |
| `A526`、`Chassis` | 车辆根、车身 |
| `KingFL/FR`、`Incline*` | 转向节、车轮倾角 |
| `Spin*`、`Carrier*` | 制动盘旋转轴、可拆轮组 |
| `FrontL/FrontR`、`RearFlap` | 主动翼，沿局部铰轴旋转 |
| `RearRam`、`RamRod` | 尾翼作动缸与活塞。实时计算翼片销与缸体支点的连线，驱动缸筒倾角和活塞伸缩 |
| `WheelIncline`、`Rack` | 方向盘安装倾角及转轴，右转沿局部 −Z |
| `PaddleL/R`、`ClutchL/R` | 局部 Y，左正右负，各 0.145 弧度 |
| `AeroButton` | 局部 −Z，最大 1.6 毫米 |
| `DialSTRAT`、`DialHPP` | 14 格，分别由 `strat` 和 `hpp` 驱动 |
| `DialMultifunction`、`DialEXIT`、`DialHS` | `selectors` 按组名传入 1 至 14 |
| `ThumbENTRY`、`ThumbMID`、`ThumbBSHAPE`、`ThumbTORQUE` | `selectors` 按组名传入 1 至 10，每格 36° |

`car.rig` 永远使用上表中的 GLB 键。沿用主项目维修组约定，`gameNames: true` 时对外名称 `SpinFL` 等指向可拆的 `CarrierFL`，`RotorFL` 等指向制动盘的 `SpinFL`。展厅传入 `gameNames: false` 保留原始名称。若宿主已经手动移动可拆轮组，不要同时应用 `service` 动作。

## 复用摄影机

2026-12-27 · Codex。摄影工程分别导出 [45 个专题机位](../media/source/production/Photos-Track.csv)、[横片](../media/source/production/Launch-Track.csv)、[环绕 1440p](../media/source/production/Orbit-Track.csv)、[环绕 4K](../media/source/production/Orbit4K-Track.csv)、[竖片](../media/source/production/Vertical-Track.csv)。[13 个发布角度](../media/source/production/Studio.csv) 按参考底片单列，使用中文表头。

五个 `-Track.csv` 使用相同的字段。读取时把坐标、偏移、帧号、焦距和控制量解析为数值，保留名称和投影类型字符串。动画第一帧对应 0 秒。横片、竖片和 1440p 版为 24 fps，4K 环绕为 48 fps。跨镜头时按 `key` 硬切。环绕每 24 秒循环一次，按各自数据行数取模，1440p 为 576 行，4K 为 1152 行。示例按车辆原点处、未旋转的车体设定，适用于 Three.js。每行的 `camera` 使用与 `projection` 对应的透视或正交相机。

```js
// 竖片同样锁定 36 mm 水平画幅。Three.js 的透视参数使用垂直视场。
const w = row.width, h = row.height, aspect = w / h
camera.zoom = 1
camera.near = 0.004
camera.far = 175
camera.position.set(row.eye_x, row.eye_y, row.eye_z)
camera.up.set(row.up_x, row.up_y, row.up_z)
camera.lookAt(row.eye_x + row.forward_x, row.eye_y + row.forward_y, row.eye_z + row.forward_z)
if (row.projection === 'ORTHO') {
  camera.right = row.ortho_scale_m / 2
  camera.left = -camera.right
  camera.top = camera.right / aspect
  camera.bottom = -camera.top
} else {
  camera.aspect = aspect
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(row.sensor_w_mm / (2 * row.lens_mm * aspect)))
}
// Blender 移轴按画幅宽度计量，Three.js 的垂直偏移从画面上方起算。
camera.setViewOffset(w, h, row.shift_x * w, -row.shift_y * w, w, h)
camera.updateProjectionMatrix()
car.setPose({
  steer: row.Steer, aero: row.Aero, service: row.Service, brake: row.Brake,
  up: row.Upshift, down: row.Downshift, clutch: row.Clutch
})
```

保持目标窗口与当前镜头的宽高比一致，必要时使用视口留边。车体移动时，位置应用整车的世界矩阵，视线与上向量使用其旋转分量。这里使用 `setPose` 的角度约定。若改用 `update`，转向需转换为弧度。部件显隐、摄影棚布光、薄透镜景深、仪表屏面、片尾字卡和音轨由对应的拍摄与剪辑工程管理。

## 重新制备

运行成品不需要这些工具。以下命令供替换 GLB 或修改源文件后重建使用，从 A526 目录执行，依赖 Node.js 和 Python。所有中间数据写入 `work/viewer/model/`。

```powershell
Set-Location game
npm ci
Set-Location ..
python -m pip install -r game/requirements.txt
python game/prepare.py
node game/pack.cjs
node game/bundle.cjs --release
```

1. `prepare.py` 读取同版 `A526.glb` 和 `game/model.json`，按活动节点、材质、仪表用途合批，在中立姿态从表面双向采样顶点环境遮蔽，每侧 64 次。所有贴图按原尺寸进行无损 WebP 编码。
2. `pack.cjs` 生成三档索引与共享顶点。顶点位置和 UV 按原始 Float32 分字节压缩，法线、原生切线及其手性使用归一化有符号整数。高档沿用原有三角形，简化档去除减面生成的共线三角形。
3. `bundle.cjs` 使用 esbuild 嵌入资产，生成上层的 `Showroom.html` 和本目录的 `A526.js`。无需生成图片或缩略图。

### 版本记录

开发阶段的 `work/proof` 版曾在本机 Chrome 断网环境下通过文件加载、触控与键鼠操作、实时 iframe 机位切换，以及独立游戏脚本的悬挂、软管、驾驶舱和三档几何检查。这些结果只对应当时的开发版。按最新要求，正式打包阶段已暂停测试，没有对最终页面、新机位索引、最终材质和尾翼活塞执行新一轮浏览器验证。

## 署名

- 底模来自 Dave Love SketchFab（Tyler_Dave）的 [2026 Williams FW48](https://sketchfab.com/3d-models/4efa51e6d64a4192a83418f1b715c671)，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。已重建车身轮廓、涂装、机械与驾驶组件并为实时显示合批和压缩。
- 车辆照片基准为 [Formula 1 官方图集](https://www.formula1.com/en/latest/article/gallery-see-all-the-angles-of-alpines-2026-f1-car.29Ovl5O6FJcTNQgwE4Fuwx) 和 [Alpine 发布资料](https://media.alpinecars.com/driving-pink-change-bwt-alpine-formula-one-team-unveils-the-a526-livery-as-formula-one-enters-a-new-era/?lang=eng)。商标和标识归各权利人，项目为独立制作。
- 工作流参考项目内 `../../W17/game/`、`../../SF26/game/` 和 `../../R26/source/showroom.js`。Three.js r180 的 MIT 许可随展示页内嵌。构建阶段使用 Meshoptimizer、esbuild、Embree、NumPy、SciPy 和 Pillow，浏览器测试使用 Playwright。
