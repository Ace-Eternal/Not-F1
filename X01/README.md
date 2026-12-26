# UNO X-01 Unlimited · 01

[直接驾驶](../Play/X01.html)　[离线压缩包](../Play/X01.zip)　[概念图与游戏画面对照](compare.html)　[Blender 工程](UNO-X01.blend)　[GLB 模型](UNO-X01.glb)

![X-01 在林间机位的实机画面](previews/Forest.jpg)

打开独立版会进入林间整车查看。按 `W` 回到发车位起步。主游戏在发车位按 `V` 循环换车，顺序为 W11、X-01、RB20、MP4-21、Veloce、Serra、F97。主游戏和独立版分别记住上一次主动选择的赛车。

## 驾驶和查看

| 操作 | 效果 |
|---|---|
| `W`、`S`、`A`、`D` | 加速、制动或倒车、向左转向、向右转向 |
| 按住 `Shift` | Velocity 模式。在路面上直线加速并超过 100 km/h 后降低尾翼阻力，转向或制动时自动收回 |
| 按住 `X` | Overdrive 模式。前轴电机按剩余电量、温度和抓地力输出，满足直线条件时同时降低阻力 |
| 松开辅助按键 | Circuit 模式。恢复弯道下压力，电机提供部分助力。制动时回收能量 |
| `C` | 行驶时切换追车、驾驶舱和赛道摄像机。查看整车时切换细节机位 |
| 按住 `Z` | 在驾驶舱里查看方向盘仪表。可以配合 `Q`、`E` 查看左右手 |
| `P`、`L`、`H` | 发车前进入整车查看，在发车区与林间切换，隐藏或恢复界面 |
| `Y`、`B`、`O`、`J` | 轮组特写、进站练习、观摩自动驾驶、正赛与观赛设置 |

[正面](previews/Front.jpg)　[侧面](previews/Side.jpg)　[车尾](previews/Rear.jpg)　[俯视](previews/Plan.jpg)　[驾驶舱](previews/Cockpit.jpg)　[仪表](previews/Instruments.jpg)　[风扇](previews/Fans.jpg)　[车轮](previews/Wheel.jpg)

## 车身和动力

根据[前侧概念图](concept.png)的车轮、座舱、灯组、鼻锥和尾翼位置拟合观察机位。整车尺寸约为长 4.714 米、宽 2.071 米、高 1.108 米。车长接近现有 MP4-21，车宽接近 RB20。双风扇尾部、方向盘、后视屏及原图未显示的内部结构按整车风格设计。

车身采用连续截面、独立翼面和轮罩。机盖与轮罩分别使用金属漆、碳纤维编织纹、树脂表层和金线。游戏用局部环境反射表现玻璃和漆面，使用离线计算的顶点遮蔽表现风道和轮拱。林间查看的主机位使用模拟跟拍曝光。发车区可以检查静止模型。

游戏设定为 780 kg、3.04 米轴距、八个前进挡。3.0 L 双涡轮 V10 驱动后轴，336 kW 电机驱动前轴，标称总功率约 1,800 hp。可用电量为 6 MJ。电池发热会限制助推，冷却后恢复。车内声音沿用游戏已有的 V10 声音。上述数值均为虚构赛车在游戏中的参数。

## 验证

使用 120 Hz 固定步长。平直路面测试关闭原赛道的坐标投影、护栏和计时，保留动力、制动、换挡、空气阻力与轮胎受力计算。全功率测试从静止起步。

| 测量项目 | 结果 |
|---|---:|
| 0 至 100 km/h | 1.225 秒 |
| 0 至 200 km/h | 2.450 秒 |
| 0 至 300 km/h | 3.975 秒 |
| 0 至 400 km/h | 7.400 秒 |
| 平直路面峰值 | 453.36 km/h |
| Vale Dourado 自动驾驶连续 24 圈峰值 | 391.96 km/h |
| 自动驾驶第 24 圈 | 56.379 秒 |

实际驾驶成绩随路线与操作变化。自动驾驶和正赛均不写入自由驾驶的个人纪录。

## 模型和构建

[工作室渲染](previews/Studio.png)使用 Blender Cycles。场景的 Studio 集合包含七个相机、灯光和背景，可通过隐藏整个集合单独编辑赛车。GLB 为游戏模型的静止姿态，保留层级、网格、材质和纹理。动态反射、后视屏、能量和动作由游戏代码驱动。

在项目根目录执行下列命令。离线游玩只需浏览器支持 WebGL 2，构建工具只在重新制作时使用。

- `python3 Circuit/source/pack.py --js` 将 [x01.js](source/x01.js)、[occlusion.json](source/occlusion.json) 及赛道源码同步到主游戏。
- `node X01/source/check.cjs` 验证动力、温度、翼片、自动驾驶和进站。浏览器检查使用 Playwright 和 Chromium，运行 `node X01/source/check_browser.cjs`。增加 `--compact` 可以检查精简版。
- 更改网格后，先同步主游戏，在临时目录运行 `node X01/source/bake.cjs 临时目录` 和 `python3 X01/source/bake.py 临时目录 192`。计算需要 NumPy 和 embreex。将生成的 occlusion.json 复制回 X01/source 并重新同步。
- `python3 X01/source/release.py` 生成 X-01 独立版及 ZIP。添加 `--all` 可更新所有完整版离线入口。精简版通过 `python3 X01/source/compact.py` 更新。
- `node X01/source/export.cjs` 从实机网格导出 GLB，需要 Playwright、esbuild 和 Three.js 0.180.0。使用 `blender -b --factory-startup -P X01/source/workshop.py -- --render` 生成 Blender 工程和工作室渲染图。
