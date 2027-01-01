# MCL40 1 号车方向盘与车手视角核验

2026-12-26 · Codex · 上海国际赛车场，2026 年中国大奖赛排位赛

**方向盘保留了原来的壳体、握把、实体键帽、六只拇指滚轮和三只旋钮。** 2026 年公开影像支持修正按钮丝印、能量显示、背部姓名顺序、快拆和表面材质。没有足够证据支持更换整套方向盘轮廓。上海 1 号车的车载画面可确认 Halo 和座舱上沿，不能据此读出全部微小键名。下文区分单车、同队不同分站、上年赛用件和复刻件。

## 同光同机位的 Blender 实测

| 原模型 | 精修后 |
|---|---|
| [原盘正面](../../renders/comparison/controls-before-face.png) | [1 号盘正面](../../renders/comparison/controls-after-face.png) |
| [原盘背面](../../renders/comparison/controls-before-rear.png) | [1 号盘背面](../../renders/comparison/controls-after-rear.png) |

以上四张为本地 Cycles CPU 正交渲染，2048 × 1372，40 采样，开启降噪。[正面](../../comparison.html#Face) 与 [背面](../../comparison.html#Back) 均可拖动比较。原件直接导入 [原始 GLB](../../original/Sketchfab/source/f1_2026_mcl40.glb)，仅隔离材质 18–26 和共享姓名贴花 15.001。两次拍摄的灯光、相对于方向盘的机位、曝光、颜色管理和缩放比例一致。七张主图使用另一组机位与灯光。早期独立试片为 1200 × 804，8 采样，留在 checks 中。

## 2025 至 2026 的差异

| 项目 | 原件与 2025 对照 | 2026 证据与模型处理 |
|---|---|---|
| 硬件轮廓 | 原材质名沿用 MCL39。2025 年的 [Amalgam 正版 1∶1 复刻](https://www.amalgamcollection.com/products/mclaren-mcl39-steering-wheel-2025) 以车队 CAD 制成，显示相同的开底握把、三旋钮和两排按钮。它只用于辅助辨认。 | [匈牙利站实拍，Hoch Zwei / dpa，Alamy 3F4GJ08](https://www.alamy.com/budapest-ungarn-24th-july-2026-budapest-f1-gp-hungary-2026-on-july-24-2026-photo-by-hoch-zwei-mclaren-f1-team-mcl40-steering-wheel-credit-dpaalamy-live-news-image742869800.html) 同时拍到两只 2026 车队方向盘。轮廓延续，肩键仍为 +10、+1。保留原网格并补上 PLS 外侧挡圈。 |
| 车手左列 | 下载件自上而下为 X、OT、N、空心圈。2025 复刻件为 OT、X、PC、N，两者本身就有差别。 | 匈牙利实拍可见黄色 B、红色点键、黑色 X、绿色 N。右列为白色 PLS、紫色 CANCEL、橙色点键、蓝色 C。模型按照片重排丝印及颜色，点键不补写未证实的字母。 |
| 拇指滚轮与拨钮 | 原右上滚轮为绿色、内侧蓝色。2025 复刻与 2026 车队照片两者都呈现右上蓝、右内绿。 | 重新着色右侧两只滚轮，保持其机械外形和编号膜的分离。上部原有 RAD、LM 大字换成照片可见的浅色圆点。旋钮指向代表摆拍时的位置，无法确认上海单圈的实车设置。 |
| 仪表 | 原件主要是深色屏幕、分段电量和车轴图形。车队 [2025 技术表](https://www.mclaren.com/racing/formula-1/2025/mcl39-technical-specification/) 将显示器列为 McLaren Applied，[2026 技术表](https://www.mclaren.com/racing/formula-1/2026/what-is-the-technical-specification-of-our-2026-formula-1/) 列为 Motion Applied。厂名变化本身不足以证明显示器尺寸有变。 | [巴林 1 号车载截图](https://storage.googleapis.com/fp-media/1/2026/02/norris-volante-990x659.jpg) 可见挡位上方的横条和右侧竖条。[Motorsport 技术说明](https://www.motorsport.com/f1/news/how-mclaren-has-tweaked-its-steering-wheel-to-maximise-f1s-2026-hybrid/10798120/) 与 [充放电示意图](https://cdn.motorsport.com/images/mgl/01Qd49Z0/s1000/mclaren-steering-wheel-compari.jpg) 解释横条由中间向左代表回收，向右代表释放，停用时消失。竖条独立指示剩余电量。模型按这个逻辑重绘屏幕。 |
| 拨片和快拆 | 下载件的背面有简化的金色环与封闭芯体。[2025 加拿大站 Norris 实拍，Eric Alonso / DPPI，Alamy 3BJBHXW](https://www.alamy.com/norris-lando-gbr-mclaren-f1-team-mcl39-portrait-mclaren-f1-team-mcl39-mechanical-detail-steering-wheel-during-the-formula-1-pirelli-grand-prix-du-canada-2025-10th-round-of-the-2025-fia-formula-one-world-championship-from-june-14-to-16-2025-on-the-circuit-gilles-villeneuve-in-montral-canada-photo-eric-alonso-dppi-image682523713.html) 已能看到银色连接段，因此此处修正的是模型偏差。 | 以 [巴林第一轮背部实拍](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/02/15173642/McLaren-MCL40-steering-wheel.jpg) 和 [第二轮正背视照片](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/02/25091916/3DRX5JE.jpeg) 校正快拆黑色开孔环、红色指示线、银色中空花键、胶垫、双侧线束、接头、螺钉和肩部背键。原拨片的主要轮廓均保留。 |
| 车手标记 | 原件背贴顺序是 1 NORRIS，且 N 被局部截断，Speedmark 有重影。 | 巴林两轮照片可辨 NORRIS 1，后接 Speedmark 与 Mastercard。使用原有字形和 1 号贴图，分区投射到弧形碳纤维壳。上方 priceless 与 Mastercard 原件保留。[蒙扎安装状态近照](https://pbs.twimg.com/media/HRnHgjvX0AAJ1j9?format=jpg&name=large) 可交叉核实。 |

巴林资料原文为 PlanetF1 的 [首轮技术摄影](https://www.planetf1.com/features/f1-2026-bahrain-testing-analysis-red-bull-ferrari-mercedes-technical) 和 [次轮技术摄影](https://www.planetf1.com/features/f1-pre-season-testing-technical-analysis-mercedes-ferrari-red-bull)。[FormulaPassion 的车载分析](https://www.formulapassion.it/f1/f1-news/mclaren-un-volante-speciale-per-fornire-piu-informazioni-e-norris-e-piastri-sullmgu-k) 用于核对示意图和真实车载的区别。[蒙扎近照出处](https://www.f1technical.net/forum/viewtopic.php?p=1355343) 取自图片索引，论坛正文返回 403，未采用论坛讨论中的功能推测。

## 上海站车手视野

以下方位均以车手朝行驶方向就坐为准。车载画面由车顶机位拍摄，视点高于车手眼位。可用来比对标识与可见零件，不能直接据此设定眼位高度。

| 依据 | 观察与适用范围 |
|---|---|
| [上海 FP1，Norris 与 Hamilton 接近时的车载](https://pbs.twimg.com/media/HDQtz2WXoAE3uxe.jpg) 及 [GPblog 当日记录](https://www.gpblog.com/en/breaking-news/chaotic-fp1-brings-out-two-early-vscs-as-hamilton-and-norris-collide-in-china) | 头盔荧光黄且顶面可辨 1。Halo 朝车手的前内弧中央是白色 ClubAvolta，顶面左 DP WORLD、右 Gemini。左右侧弧可见 Airwallex、ECOLAB，前段小标分别是 workday 与 Puma。前支柱下方座舱边缘左右各有 Dropbox，镜旁水平件各有 FxPro。头盔和手套遮住了大部分盘面。 |
| [上海冲刺排位 SQ1，AntenaPLAY 的赛事画面](https://ivm.antenaplay.ro/thumbs/antena3/2026/03/13/wm0qq4Z5CZQ_2O.jpg) | 同队另一只头盔的车载画面印证同款 Halo 内侧与头枕外肩 Allwyn。方向盘顶面可辨 Mastercard 双圆与两侧白字。左上黄键可见，全盘微小文字无法直接读出。 |
| [同视角巴林对照](https://storage.googleapis.com/fp-media/1/2026/02/norris-volante-990x659.jpg) 和 [BAT 与 Avolta 赛季合作报道](https://moodiedavittreport.com/a-winning-formula-bat-and-avolta-take-pole-position-with-new-mclaren-mastercard-f1-team/) | 巴林的 VELO.COM 正好位于上海 ClubAvolta 的位置。报告提及部分广告位在九场比赛共享。[分站商业回顾](https://www.24nico.com/gb/journal/why-is-velo-on-the-mclaren) 也记载中国站没有 VELO，主要依据车身侧面，只作旁证。上海版本应采用 ClubAvolta。 |
| [中国站 Norris 进入座舱，Formula1-Data](https://formula1-data.com/media/64318) 与 [F1 出场前转播画面](https://pbs.twimg.com/media/HDbpgkvasAA0cvQ.jpg) | Halo 外侧正中有 Mastercard 双圆。车手右侧外沿可见 Iron Mountain 与 okta，座舱侧上方可见英国旗、NORRIS 和红圈 E。头枕为深灰哑光，前段有 Gemini 四角星。入座时搭在车手肩膀的是头颈保护装置，这张图没有拍清扣好后的安全带。 |
| [迈凯伦中国站周六俯拍，81 号](https://images.ctfassets.net/gy95mqeyjg28/5uuaa7jnjzKo8EwfwUff1V/144f38dd1f550ee8047a5025bbb19e43/Image_2026_Formula_1_China_Saturday_report_3.jpg) 与 [车队周六报道](https://www.mclaren.com/racing/formula-1/2026/chinese-grand-prix/sprint-gp-qualifying-report/) | 同站队友的俯视图确认车体座舱外侧两条碳纤维肩面均有白色 freshworks。深青 Allwyn 区域位于前方，FxPro 在镜托。不能用这张图直接确认 Norris 的个性化控制键。 |
| [迈凯伦 2026 阿塞拜疆站简报](https://www.mclaren.com/racing/formula-1/2026/azerbaijan-grand-prix/the-briefing/) 及 [Norris 座舱俯视原图](https://images.ctfassets.net/gy95mqeyjg28/2aifhC8yJeOxIh7EiAvX2M/69cc61f8b036e937144ddd0d0d2a73ae/Image_-_Formula_1_-_2026_-_Azerbaijan_GP_-_The_Briefing_-_Hero.png) | 后枕呈深炭灰短绒质感，中央有黑底白色 Senna 标记，两侧前缘有 Gemini 星。可见深色织带、金属调节件和局部蓝色窄带。该站 Halo 标识及其顺序与上海不同，不能整套移植。 |
| [蒙扎 1 号车近照](https://pbs.twimg.com/media/HRnHgjvX0AAJ1j9?format=jpg&name=large)、[车队 Sparco 资料](https://www.mclaren.com/racing/partners/sparco/biometric-gloves-lighter-formula-1-harnesses/) 和 [2025 赛季装备报道](https://www.rmcmotori.com/f1/sparco-celebra-insieme-ai-team-di-f1-mclaren-ed-oracle-red-bull-racing-un-finale-di-stagione-ricco-di-successi/) | 蒙扎近照在画面右侧可见黑色织物与白色 sparco 字样。这与供应商记录相符。未找到上海排位赛 1 号车空舱内完整肩带特写。黑色织带和白色小字可作保守还原，具体型号、搭扣内部结构、标签位置、锁止配色均无法确认。 |

## 仪表展示和机械边界

- [F1 官网排位成绩](https://www.formula1.com/pt-BR/results/2026/races/1280/china/qualifying) 列出 1 号 Norris 的 Q3 时间为 1:32.608，排第六。屏幕保留此数作为参考成绩。5 挡、209 km/h、11140 rpm、+238 kW、69% 电量、轮温、油温和水温为示例值，未取得真实遥测。COR 和 PUSH 为演示界面标签。画面未显示正赛圈数。
- 实际照片能证明存在换挡与离合拨片，无法据此解出内部开关分配。模型把上部两片独立实体分别用于降挡、升挡，保留中间贯通的 Rocker，下面左右两翼演示离合。拨片行程、花键齿数、快拆腔内细节和线束路径按照片与原件比例估计。
- 单独读出外壳材质名不能确定年份。2026 正面细节参考匈牙利实物，背部以巴林明确带有 NORRIS 1 标识的照片为主。未找到能完整读出上海 1 号方向盘正面的直拍，赛季中和两名车手之间可能有不同键帽、色码或旋钮角度。
- 参考照片归各权利人所有，此处仅给出链接。生成材质使用原 GLB 已有的文字和标识，以及程序绘制的贴图。未从实车照片、游戏或第三方复刻模型提取贴图或网格。

## 追溯与复测

[逐岛归属](../../checks/controls-ownership.csv) 覆盖 29,414 张原三角面。保留 21,623 面，清理重合的粗网格 3,842 面，另有 3,949 面由发光体、贴花、仪表和连接件等替换或消除重复。保留件有原顶点、法线、面号和岛编号记录。工艺 UV 有改动的对象另留一层 Source UV。

| 原材质和连通域 | 处理 |
|---|---|
| 15.001，23.019／027 | 透过原始字形和图集分区重投背贴。共享的车身姓名不绑定方向盘。 |
| 18，24–26 | 保留一层圆角 LCD 正面与背衬，去除重合副本和遮住屏幕的旧分段条。新屏幕 UV 覆盖 0 至 1，分辨率 1024 × 592。 |
| 19，21 | 以每只原灯几何中心定位，重做独立灯座与透镜。Rev00–14 从左向右，两侧 MarshalL0–2 和 MarshalR0–2 从下向上。 |
| 20.000／001，22.000，23 | 按原 UV 岛分出橡胶、开关外壳和下段握把，保留原高精度盘壳。将两列各四只面键、两只肩键、三只选择器、两只拨钮和六只滚轮分开。 |
| 20.002／006／007／008 | 先消除粗网格，再按共享边分离每侧 196 面的离合翼，保留左、右上拨片及中间贯通件。20.004 的简化连接件重建，20.026 轴座保留。 |
| 20，22，23 的附加网格 | 三角形数组以 0 起算，分别从第 14520、5290、2359 项开始为同位置的简化层。20 与 23 还伴随 V 坐标分区突变。对照正反渲染证实这些层会造成印刷重叠及胶面三角斑。 |

[验证记录](../../checks/controls.json) 由 [Blender 检查脚本](../../source/controls_check.py) 生成。在 2026-12-26 的独立检查中，Rack 下有 48 个独立控制节点、266 个网格。保留件逐角点源 UV 最大差为 0。四个运动件各抽样九个姿态，向车手的最大行程分别为 4.024 mm 和 12.621 mm。与盘壳、握把、背键、横杆、线束及快拆外表面未发现相交。检查不含整车隔板、人体手指或内部铰链的配合公差。方向盘和转向柱在正负 18° 转向输入时保持同步。以 9300 rpm 起亮、每 200 rpm 加一灯的演示规则，11140 rpm 点亮十灯，12100 rpm 点亮全部十五灯。

以下命令从 MCL40 目录执行。需有主工程生成的 work/*.npz、checks/axes.json 和材质贴图。每次检查新开独立的 Blender 后台进程。

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
& ..\.venv\Scripts\python.exe -B source/controls_art.py
$env:MCL_MODULES = 'controls,rig'
& $blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P source/build.py -P source/controls_check.py
$env:CONTROL_TEST = 'donor'
& $blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P source/controls_compare.py
$env:CONTROL_TEST = 'module'
& $blender -b --factory-startup --disable-autoexec -t 3 --python-exit-code 1 -P source/build.py -P source/controls_compare.py
Remove-Item Env:CONTROL_TEST, Env:MCL_MODULES
```

## 原生动态仪表 · 2026-12-27 · Codex

[方向盘工程](../../MCL40-Instruments.blend)保留了原来的盘壳、转向轴、两对拨片和圆角屏面。屏幕仍按 1024 × 592 的设计坐标划分，用 2 倍图形采样将数字、图符与刻度收在一张图集里，分出 22 个可调区域。它与整车文件中用于静态摄影的仪表、展厅中实时绘制的仪表共用显示逻辑。原生工程不需要 Python 自动执行。

| 画面 | 在这一帧可以核对 | 取值范围 |
| --- | --- | --- |
| [D0057](../../film.html#D0057) | 升到 6 挡前，仍为 5 挡，15 灯全亮，右向功率条，+214 kW，63% | 演示速度 229 km/h，12,337 rpm |
| [D0120](../../film.html#D0120) | 7 挡滑行，横条消失，右侧竖表保留，0 kW，47% | 演示速度 278 km/h，11,507 rpm |
| [D0143](../../film.html#D0143) | 6 挡制动，左向功率条，−330 kW，51% | 演示速度 226 km/h，10,627 rpm |

画面的功率方向与竖向电量参考上面的 2026 年技术摄影与车载影像。横条长度、颜色，左侧分段值，PUSH、REGEN、LIFT、READY 字样，传动比、能量换算、升降挡时刻、油水温和轮温均为画面设计参数。电量每变 1 个百分点对应 40 kJ 的示例换算量，仅用来保证演示曲线与回收方向相符。没有把这些数值当作上海站实车读数，也没有由这些资料推断实际控制软件的策略。

[重新打开并读取的逐帧结果](../../checks/cinema/display-native.json)覆盖 192 个时间点和 7 组手动状态。显示数值通过实际求值后的 UV 坐标逐列解码。独立检查三色换挡灯、盘体及转向柱和拨片的行程。[来源贴图与动作曲线](../../source/controls_art.py) · [面板、镜头和回读](../../source/controls_compare.py) · [机械声](../../source/foley.py)
