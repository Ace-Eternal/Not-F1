# MCL40 车尾与镜侧信号灯

2026-12-26 · Codex · 1 号 McLaren，中国大奖赛排位规格

[中央灯近摄](controls-lights-center.png) · [中央灯最低亮度](controls-lights-center-low.png) · [尾翼端板](controls-lights-side.png) · [镜侧灯](controls-lights-mirror.png) · [检测结果](controls-lights.json) · [建模脚本](../source/lighting_clusters.py)

## 实车依据

[迈凯伦车队发布的上海正后方照片](https://images.ctfassets.net/gy95mqeyjg28/3wLhddPJPbdHsWancjgoHh/e02a419a369eb2d9a3ecb492091ab6ab/Image_2026_F1_China_race_report_hero_2__2_.jpg) 的原始 EXIF 标注 Peter Fox / Getty Images、2026 年 3 月 13 日上海冲刺排位。图片虽用于[正赛报道](https://www.mclaren.com/racing/formula-1/2026/chinese-grand-prix/race-report/)，拍摄时间以照片为准。它能确认木瓜橙长方形安装面、暗色椭圆内岛和多颗光学单元。逆光下无法逐颗辨认工作状态和摄像头外形。

[巴林测试后视照片，Getty Images / GrandPrix247](https://www.grandprix247.com/formula-1-news/mclarens-mcl40-racing-in-melbourne-is-basically-same-car-tested-in-bahrain) 及其[原文配图](https://s3-newsifier.ams3.digitaloceanspaces.com/grandprix247.com/images/2026-02/norris-mclaren-mcl40-bahrain-2026-69a173a33869f.jpg) 可辨中央 13 个红色亮点，最上方有一颗，最下方是两颗。用 1200 × 801 像素图中横坐标 610–664、纵坐标 490–549 的绿色通道大于 175 的连通域复点，得到同样结果。这种位置关系对应[原始 Source09 展开图](../textures/Source09.png)的中间一圈。内外圈各另有 13 颗镜头，模型按暗态处理。端板上的 15 格按展开图定位，照片只用于核对灯带位置与间距。跨站照片无法证明上海站逐时刻点亮方案。

[车队上海周五实拍](https://images.ctfassets.net/gy95mqeyjg28/7pC19Jk5HN0bhZMfrsZDZD/bf710407e100c49971dd12caa0cf0785/Image_2026_F1_China_Friday_report_6.jpg) 显示另一台车的镜壳外侧小窗。两排四列光芯来自同车型的原始贴图。侧镜警示灯在模型中保持暗态。[F1 官方说明](https://www.formula1.com/en/latest/article/explained-what-do-the-new-lights-on-f1-cars-mean.2W9KyVqIpHgZAvKqJXxAEM) 列出了中央灯、端板灯和侧向警示灯的不同触发场景，也确认后向摄像头。摄像头的小矩形壳与黄色镜灯另参考 [auto motor und sport 的技术报道](https://www.auto-motor-und-sport.de/formel-1/ruecklicht-signale-led-blinker-kamera/)。镜片弧度、罩厚、螺头内六角和镜头直径没有车队尺寸依据，属于外观重建。烟色透镜采用有涂层的反射曲面，省去多层透明件在实时预览中的排序问题。

## 原件与控制

| 原件 | 保留部件 | 新增几何及工作方式 |
|---|---|---|
| 09.000 | RainCentre 下的中央层与原 UV | 熏黑椭圆托环、三颗沉头压紧件、后向摄像头外壳和玻璃。39 个光学杯中，中央一圈 13 颗接入 Red diode。 |
| 09.001、09.002 | RainL、RainR 下的端板原层与侧面底图 | 每侧 15 个圆角光导与发光芯，中心距约 9.5 毫米。每侧 5 颗紧固件按外法线安装。 |
| 09.003、09.004 | Chassis 下的两张镜侧底片 | 每侧两条贴合原件曲率的烟色灯槽，各四枚无自发光的黄芯。镜面、镜壳和调镜轴均由整车装配处理。 |

共保留 376 个原始三角面，增加 43 个网格和 19,818 个三角面。三处尾灯共 43 个红色发光芯，按每列合并为一个网格。每颗光芯有独立的连通片和 Blender 顶点组，便于单独选择和编辑。驱动使用整车已有的 Rain 通道统一调光，GLB 保存每列的父链、材质和数量属性。未模拟实车信号时序、旗号或蓝色新秀模式。

## 本地验证

使用 Blender 5.3.1、Cycles CPU、三线程与八采样。局部检查机位额外加一块弱光软箱，便于观察镜片表面的高光。全车渲染沿用整车摄影棚。初版端板包角露出原贴图边缘的金色窄条，第二版将托架向前包覆 2.75 毫米，并修圆镜侧灯槽的端部。四张检查图均为复拍结果。

- 断言原件归属唯一、父节点和集合不变、无退化三角面、光芯数量与顶点组逐一对应。
- Rain 分别为 0、0.46、1 时，实测 Red diode 发光强度为 0.115、2.576、5.465。最低档仍有弱发光。镜侧黄芯的发光强度保持为 0。
- 单独导出 637,384 字节的灯具 GLB，清空独立进程中的临时场景后再导入。5 个原件、43 个附加网格、19,818 个新增三角面和 3 个红色灯列的父链、材质、数量属性均通过核对。整车导出结果另由整车检查覆盖。

在 MCL40 内部的本地工作副本中可执行下列命令，工作脚本将共享模块的统计输出重定向至独立检查目录。

~~~powershell
$env:MCL_MODULES='../work/controls/lights_local'
$env:MCL_REFERENCE='1'
$env:NO_LINKS='1'
$env:LIGHT_SHOTS='center,center-low,side,mirror'
$env:LIGHT_SPP='8'
$env:LIGHT_GLTF='1'
& 'D:\professional_software\blender\blender.exe' -b --factory-startup --disable-autoexec --threads 3 --python-exit-code 1 -P source/build.py
~~~

外部照片只用于核对，无摄影素材进入模型纹理或公开包。可在本地工作目录中查阅 work/controls/lights-v2.log 与 work/controls/lights-roundtrip.log。
