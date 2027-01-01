# MCL40 · 左前制动剖视

2026-12-28 · Codex

[查看零件](../../brake.html#Open)　[原生剖视工程](../../MCL40-Section.blend)　[装配状态工程](../../MCL40-Brake.blend)　[逐帧位移表](MCL40-Section.csv)

打开查看页，点图中的编号或部件名称。按 **Z** 放大，按 **← →** 切换，按 **Esc** 返回全景。全景下按 **H** 隐藏标注。局部放大时可以复制地址栏里的链接，直接定位到选中的零件。

| 画面 | 原图 | 建议查看 |
| --- | --- | --- |
| 两套独立罩件 | [装配](Closed.png) | [钳罩与双窗口](../../brake.html#Closed-02) |
| 五组移动件 | [展开](Open.png) | [盘缘通道](../../brake.html#Open-06) |
| 从车外看卡钳 | [摩擦片](PadFace.png) | [放气口](../../brake.html#PadFace-03) |
| 从车内看卡钳 | [管路](PadFeed.png) | [接头](../../brake.html#PadFeed-01) |

四幅图均为独立渲染的 3840 × 2160 PNG。相机分别为 `Exploded • FL` 第 1 帧、第 181 帧，以及 `Pads • outboard` 和 `Pads • return` 第 181 帧。编号与名称叠加在页面上，原图保留完整表面。

## 展开时看哪里

银灰盘罩的回边包住制动盘外缘。在未剖切的微距模型中，沿轮轴向外平移约 5.63 毫米或向内平移约 4.50 毫米，回边就会碰到盘面。数值来自[盘罩与盘面的几何检测](../../checks/cinema/section-axial.json)，仅代表模型。因此沿原来的弧向网格边切开，在两侧补面并用橙色标记。先沿径向移开半罩，再沿轴向分离。黑色钳罩选在两个通风窗之间剖切，开口内壁留在对应的半片上。隔套跟随各自罩片，管座、油管和摩擦片随卡钳移动。

[上海站维修区技术摄影](https://www.planetf1.com/features/f1-2026-uncovered-new-generation-cars-design)支持前制动盘和卡钳各有一套罩件，照片没有标注车号。装配位置、内部通道数量、管路、剖切与运动顺序依据模型净空制作。未核实实车拆卸顺序、液压通路和工程公差。橙色只表示观察切口。

## 时间轴

按空格播放 Blender 动画。时间轴以第 1 帧起算，每秒 30 帧，共 360 帧。按下列时间定位，或直接输入帧号。

| 帧 | 秒 | 阶段 | 观察要点 |
| ---: | ---: | --- | --- |
| 001 | 0.000 | 轮轴转动 | 盘与轴头同步旋转。卡钳和两套导流罩始终跟随轮架，不随轮轴转动。 |
| 037 | 1.200 | 剖开盘罩 | 沿原有网格边剖开弧形盘罩。两片先沿半径离开盘缘，再向车内、车外两侧分开。 |
| 100 | 3.300 | 移开钳罩 | 切面穿过两通风窗之间的实心区域。两片沿轴向展开后同时下移，露出钳体。 |
| 140 | 4.633 | 移出卡钳 | 管路和接头随钳体移开。摩擦片沿制动盘两侧退出，双侧罩壳留在展开位置。 |
| 158 | 5.233 | 展开全景 | 五组零件都已移开。转速降低，镜头经过盘缘。切到「拆分」可以逐件查看。 |
| 204 | 6.767 | 依次合拢 | 卡钳先回到原位。黑色罩件合拢后，盘罩再从两侧返回。 |
| 325 | 10.800 | 恢复装配 | 盘罩、钳罩与卡钳已复位。轴头完成一周转动，下一帧周期从同一机位开始。 |

逐帧位移表中 `Roll_deg` 为轮轴转角，余下五列是相对装配位置的直线距离，单位毫米。第 181 帧两片盘罩分别距原位 354.683 和 368.680 毫米。钳罩内外两片分别为 329.012 和 290.706 毫米。带管钳体移出 140 毫米。轴头在一个周期内转过一圈。

## 复核

- [回读记录](../../checks/cinema/section-native.json)覆盖 360 帧。78 件随轮轴转动，117 件不随轮轴旋转，其中 114 件沿五组路径展开。每帧比较转动件与其余几何，28,080 次检测未发现相交。画面边缘最小留量为 6.075%。再读取下一周期首帧，比较相机、轴头与五组变换矩阵。
- [静止轮轴的路径记录](../../checks/cinema/section/path-wide.json)来自[分组和切口](../../checks/cinema/section/cut_groups.json)与[隔套接合位置](../../checks/cinema/section/seats.json)。分组 A、B 表示盘罩两片，J、K 表示钳罩内外两片，C 为带管卡钳。正反向共 4,192 个位置，单组步长最多 0.5 毫米。50,624 次组间比较没有新增接触。复位时原有 2,354 对相交三角面索引全部恢复。这是离散比对，未作连续碰撞或热负荷仿真。
- [标记落点](../../checks/cinema/delivery-section-rays.json)来自 22 个编号位置。每个位置在 864 × 486 的归一化构图上投出中心和八条邻域射线，全部命中同一件。[静帧记录](../../checks/cinema/section-stills.json)包含原图摘要和各机位构图。

## 从现有工程复现

使用 Blender 5.3.1。下列命令从本目录上两级的工程根目录运行。第一段从装配工程生成剖视副本，第二段重新打开文件并输出 CSV。若只希望查看或渲染，可直接打开现有剖视文件。重新生成会改写同名文件，建议在副本上操作。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$env:CYCLES_BACKEND = 'CPU'
$env:DEST = 'renders/brake'
$env:SECTION_BLEND = 'MCL40-Section.blend'
& $blender -b --factory-startup --disable-autoexec MCL40-Brake.blend -t 2 --python-exit-code 1 -P source/render.py --
if ($LASTEXITCODE -ne 0) { throw 'MCL40-Section' }
Remove-Item Env:SECTION_BLEND

$scene = @('-b','--factory-startup','--disable-autoexec','MCL40-Section.blend','-t','4','--python-exit-code','1')
& $blender @scene -P source/film_check.py
if ($LASTEXITCODE -ne 0) { throw 'film_check' }
$env:SECTION_WIDTH = '3840'
$env:SPP = '144'
$env:THRESHOLD = '.0065'
& $blender @scene -P source/render.py -- Closed Open PadFace PadFeed
if ($LASTEXITCODE -ne 0) { throw 'stills' }
```

## 来源和署名

原作 [2026 McLaren MCL40 · Dave Love SketchFab](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7) 采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。Codex 在原模型基础上细分左前轮端、补制通风孔和罩壳、调整材质，建立观察剖面、五组运动、摄影与灯光。模型改编按相同许可提供。代码许可见 [PROJECT-LICENSE.txt](../../PROJECT-LICENSE.txt)。
