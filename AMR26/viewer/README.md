# AMR26 离线预览

2026-12-26 · Codex

直接在支持 WebGL 2 与 DecompressionStream 的浏览器打开 [index.html](../index.html)。页面内嵌模型、Three.js 及其 MIT 许可，不需要起本地服务器。打开帮助可查看加载耗时，动态演示运行一秒以上会记录最近的帧率。

## 观察与控制

- 用鼠标拖动环绕，右键拖动平移，滚轮缩放，双击重置当前机位。方向键或 C 切换机位。窄屏时机位栏可左右滑动。按 H 隐藏界面，F 全屏，R 复位。
- L 轮换摄影棚、日照、暗调和外景。车身、轮胎、活动翼与贴花共享交付 GLB 的几何。摄影棚采用条形软光、预滤波环境反射、方向光阴影与按车底投影计算的软遮蔽。针对近景，对裸碳的反射和清漆强度作显示端调整。车号及赞助贴花使用 alpha 覆盖与深度偏移。
- 第一次进入外景时解码内嵌的 2048 × 1024 HDR 环境，天空、景物与镜面共用同一方位。通过太阳最亮像素确定方向光，降低环境中太阳光点的峰值，避免重复直射。全景在地面上投影，车辆静止。它适合检视车漆和后视镜，远处建筑、路面和植被没有独立几何。外景并非上海赛场。
- 拖动下方滑块单独测试方向盘、轮胎、翼片与仪表，按空格联动演示。车轮慢放以观察胎标，车速、挡位、能量、圈数和时间差为模拟数据。方向盘右打时正向读数，向左为负。选轮组机位的左前、右前、左后或右后，按 B 拆下或装回该轮的轮胎、轮辋和轮锁。保留制动盘、转向节与轴芯。切换轮位时只卸下当前所选车轮，离开轮组机位恢复整车显示。拨片机位单独显示完整方向盘组件。车尾、后翼与后侧机位可按 Y 切换雨灯亮度。
- 19 个机位中，车载视角使用上海站校正的位置和朝向。选择前连杆、后连杆，按 G 或拖动主动翼滑块查看行程。车头和车尾各一套 Travel 形变随开度更新，悬挂 Left 和 Right 随转向更新。
- 驾驶舱和广角的眼位均为 glTF 坐标 (0, 0.78, 0.10) 米，指向 (0, 0.69, 1.50)。广角水平视野约 137.8°，用于核对左右后视镜，边缘有透视拉伸。驾驶舱使用较窄构图，大幅转向会适度扩大视野。用户手动改变镜头后停止自动适配，按 R 恢复。
- 左右镜面按各自网格中心与平均法线求观察光线的反射方向，用两台独立相机、两个 720 × 200 渲染目标显示向后的实时画面，按 UV 原点与镜面左右反转校正。凸面视角用广角透视近似。在驾驶舱近处，镜像随视点与机械动作更新，演示期间刷新约 10 Hz，远景复用镜面缓存。没有还原实际镜片曲率。
- LCD_14 使用 1024 × 576 动态画布，视觉布局见 [interior/lcd.py](../interior/lcd.py)。15 枚换挡灯跟随转速，与 [source/rig.py](../source/rig.py) 阈值一致。辅助灯 FLAG_L1 至 FLAG_R3 以色彩和数量表示翼片开度。实际车队辅助灯编码无法核实。

## 本地复建

从 AMR26 目录执行以下命令。使用 Node.js、three 0.180.0、esbuild 0.25.12、playwright 1.59.1 和本地 Chrome。脚本优先解析当前安装，也可只读复用同仓库 Hall/src 的依赖。如浏览器路径不同，设置 CHROMIUM 环境变量。

```powershell
node viewer/bundle.cjs
node viewer/browser.cjs --all
```

[测试记录](checks/offline.log) 每次按页面内模型的 SHA-256 比对外部 AMR26.glb，保留浏览器版本、图形设备、内部画布像素、导航至首帧耗时、演示帧率逐秒样本和运动轴数值，截图写入 checks。所有测试使用断网浏览器上下文，拒绝 HTTP 请求及页面异常。镜面读取像素并比对左右及视点变化后的色数、散列与反射主方向。projection 行按机位索引、方向盘角度、左下与右上归一化设备坐标排列。屏幕边缘为 ±1。高分屏缩放、其他渲染程序和冷启动编译均会影响数据。演示帧率为本地展示页的结果，无法推断游戏实跑性能。

测试中的 shiftThresholds 为模拟车速、挡位、发动机转速和点亮的换挡灯数量。meanFps 取整车联动期间完整的一秒窗口均值。onboard 是广角驾驶舱启用双镜时的独立采样，mirrorPasses 将左右镜面的渲染次数相加。头部的 loadMs 按页面开始导航至首帧提交后的一次浏览器绘制机会计时，包含 HTML 解析、解压、网格与贴图解码、环境及着色器准备。

## 复用与授权

- 项目展厅及验证流程沿用 [R26/source/showroom.js](../../R26/source/showroom.js)、[R26/source/bundle.cjs](../../R26/source/bundle.cjs)、[R26/source/browser.cjs](../../R26/source/browser.cjs) 及 [W17/game/check.cjs](../../W17/game/check.cjs)。
- [Three.js r180](https://github.com/mrdoob/three/tree/r180) 与其 GLTFLoader、OrbitControls、BufferGeometryUtils、HDRLoader 和 GroundedSkybox 使用 [MIT 许可](https://github.com/mrdoob/three/blob/r180/LICENSE)。引擎许可内嵌于 index.html。
- 外景为 [Alexander Scholten / Poly Haven 的 Derelict Airfield 01](https://polyhaven.com/a/derelict_airfield_01)，采用 [CC0](https://polyhaven.com/license)。
- [Dave Love / Tyler_Dave 原模型](https://sketchfab.com/3d-models/a50d1c7bc086455c9412470d93fc3fc7) 使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。几何、材质、机件及动态仪表均有修改。详见[车型署名](../CREDITS.md)。

