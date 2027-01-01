# AMR26 车手区复核

2026-12-26 · Codex · Blender 5.3.1

## 车载依据

- [上海站阿隆索车载，ElDesmarque，3 月 15 日](https://www.eldesmarque.com/motor/formula-1/20260315/fernando-alonso-amr26-checo-perez_18_018620507.html) 对应 ref1.jpg。方向盘上沿 Honda 标记在上表面，左右拇指外侧有滚轮。Halo 内缘和车头肩部为哑黑，前方碳板有 CoreWeave 字样。车载摄影机位于头盔上后方，不能直接当作双眼位置。
- [铃鹿站阿隆索车载，ElDesmarque，3 月 27 日](https://www.eldesmarque.com/motor/formula-1/20260327/fernando-alonso-tremendas-vibraciones-amr26_18_018739888.html) 对应 ref0.jpg。复核从两边外角往内、再向下的按钮色序，以及后方露出的线缆。左边紫、白、绿、黄、蓝、白，右边黄、红、粉、白、蓝、白。左上两颗的现场高光和指示灯可能影响辨色。
- [本田官方巴林季前测试图集](https://global.honda/en/F1/features/track-side-report/Pre-season_Testing1/) 的[侧面照片](https://global.honda/en/F1/features/track-side-report/Pre-season_Testing1/img/5.jpg) 对应 ref9.jpg。可见上沿 Honda、碳纤维壳体、驾驶员眼睛与轮顶高差。以上图片仅供本地比对，版权归各权利人，未嵌入模型和贴图。

## 车手眼位与车载镜头

Racecraft 的 cockpit_eye 转换到原件座舱局部，glTF 的 Z 方向减约 0.2204 m，再取 (0, 0.78, 0.10) 米。对应 Blender 的 (0, −0.10, 0.78) 米。Eye 用 13.5 mm，满舵时用 11.2 mm 保留握把下缘，EyeWide 用 7.6 mm 显示双镜。宽角画面边缘存在透视拉伸，不代表实际人眼焦距。

用 [射线采样](../source/tcam.py) 在第一版 1088 × 612 车载机位取得 15 个表面点，与上海车载 ref1.jpg 的 1350 × 759 像素标记对应。固定机位后用 [SciPy 拟合](../source/fit_tcam.py) 焦距、俯仰、偏航和滚转。35 mm 系统的水平传感器宽度按 36 mm。原机位的中位偏差为 79.62 px。

| 摄影机 | Blender 坐标，米 | 焦距 | 中位偏差 | 最大偏差 |
|---|---|---:|---:|---:|
| Onboard | (0.078, 0.315, 1.170) | 22.57 mm | 12.04 px | 53.49 px |
| Lens | (0.10919, 0.329, 1.1602) | 22.82 mm | 19.45 px | 67.71 px |

Onboard 用于展厅和车载渲染，Lens 靠近原模型 03.168 的镜头位置。偏差来自手选点、广角畸变、画幅裁切和原车形体差异，无法据此确认真实相机参数。见 [矩阵与坐标](../reference/onboard.json) 和 [拟合记录](../checks/tcam.log)。

## 修改记录

使用 [Dave Love / Tyler_Dave 的 AMR26](https://sketchfab.com/3d-models/a50d1c7bc086455c9412470d93fc3fc7)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。原作者的 18、19、23 等材质混入了同一位置的简化面，沿 Y 方向对同一位置射线采样，可以命中相同深度、相同朝向的两层三角形。分别保留原序前 10990、10425、641 面。对屏幕保留前 24 面。校正后翻印的黑面消失，五枚旋钮文字恢复。18 的原 UV 只有一个取值，改按毫米尺度三轴投影，叠加织物法线；握把与拨片分用短绒和树脂浸渍编织材质。

| 部位 | 核对结果 |
| --- | --- |
| 方向盘 | 直径约 290 mm。上沿 Honda 印在原件弧面，俯视能看见，正平视仅见薄边。原作者 12 枚实体按钮、4 组滚轮、5 枚面板旋钮与贴纸跟随转动，重调按钮颜色并加密封圈。 |
| 背面 | 原有两道横向碳纤维拨片和两片下部指托、三槽快拆盘。补充沉头紧固件、柱套与接点示意。接点数、拨片行程、精确功能缺少实车背面依据，未设置独立拨片动画。 |
| 动态显示 | 将 generic_lcd 改为 LCD_14。原叠加 KERS 方块、平面灯贴被实体灯组取代。LED_01 至 LED_15 按车手视角从左至右布置，间距 6.19 mm。两侧另有 FLAG_L1 至 FLAG_R3。屏幕数据、报警逻辑和设定都是演示值，未复刻车队遥测。 |
| 镜面 | 保留 5 号原网格法线及几何，左右独立 mirror_L / mirror_R，车手左为 X 正。按可见轮廓重算 UV，glTF 左上为 (0,0)，右下为 (1,1)。镜面光学根据预览端实现。 |
| 座舱 | 原有 Halo、座椅壳、肩带与锁扣。识别两套佩戴状态和简化重叠层，将分界交给整车脚本。补充侧向护垫、内侧线束、箍圈和转向柱线缆，其剖面参照原件内壁，路线为近似。 |

## 本地复测

在本目录使用项目虚拟环境执行 `python check.py`。2026-12-26 已读取整车导出件并通过灯序与间距、方向盘父子关系、贴花跟随、左右镜面及显示屏 UV、旧屏和 KERS 不再导出的检查。重新生成贴图可执行 `python finishes.py` 和 `python lcd.py`。显示贴图使用 Windows 的 Consolas 粗体栅格化，未打包字体。

`blender -t 3 -b --factory-startup -P probe.py -- test` 会将原件复制到当前目录后仅渲染方向盘。传入 `base test cab` 使用整车中间工程查看驾驶舱，以确认显示、方向盘和新内衬的关系。front.png、rear.png、cab.png 为 3 样本 CPU 诊断图，最终机位以整车交付为准。

## 诊断与操作摘要

日期为 2026-12-26，时间采用 UTC。独立测试未修改原件或整车工程。

| 时间 | 工具与输入 | 核对结果 |
| --- | --- | --- |
| 09:00–09:02 | PowerShell、项目 Python、web 图像检索与 view_image，输入原始 GLB、AMR26 车载照片 | 找到三组实车资料，原件快拆轴中心高度 624.96 mm，原件方向盘碳板 UV 退化。 |
| 09:03–09:06 | Blender Cycles、NumPy，按索引段和射线深度检查 | 首次探针沿用 glTF 本地轴导致空帧，改用 Blender 导入后的 X 轴正向 90° 变换。修复后的 original_front.png 可见面板黑斑，original_rear.png 展示原金色拨片。 |
| 09:06–09:10 | apply_patch、Blender，运行 enhance() 与 probe.py | 恢复旋钮，补齐屏幕、灯帽、拨片固定件与接触针。diagnostic-double-belts.png 是修正前双层安全带证据。原 15 取空座位 [2322,4728)，佩戴状态 [0,2598)。原 16 取空座位 [952,12722)，佩戴状态 [0,952)。 |
| 09:11–09:14 | Blender、check.py，读取整车中间工程与 GLB | 中间工程已装配内饰时，重复装配无法再次找到原镜面，已令探针识别新屏幕后跳过重复装配。并行日志曾占用，待前一进程关闭后复测通过。正反面最终诊断用时 43.90 秒，俯拍能看到顶部原版 Honda 字样。 |

应用脚本应从原件开始运行一次。仪表前视诊断为 1250×770，焦距 58 mm，位置 (0.01, 0.10, 0.862)，目标 (0, −0.407, 0.644)。导出后静态测试结果如下。

```text
PASS LED_01..15 • 6.19 mm
PASS mirror_L • UV [0,1] • 32
PASS mirror_R • UV [0,1] • 32
PASS LCD_14 • UV [0,1] • 25
PASS old LCD/KERS absent, legends attached
```
