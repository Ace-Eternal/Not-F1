# MCL40 · 上海站外形与涂装依据

2026-12-26 初版，2026-12-27 复核 · Codex · 1 号 Lando Norris

[对照页](../comparison.html)　[方向盘、座舱与照片出处](controls/README.md)　[模型与照片署名](../CREDITS.md)

## 取景与版本

以 2026 中国大奖赛上海站为外观基准。排位赛照片决定轮胎侧壁和默认方向，一练提供较高的俯视角。两幅原图均由 Liauzh 拍摄，采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。保留未裁切原图。对照页在浏览器中同步放大，叠加标点可关闭。

| 场景 | 本地原图与来源 | 使用范围 |
| --- | --- | --- |
| 3 月 14 日排位赛 | [4220 × 2374](China-Q-Liauzh.jpg) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_McLaren_-_Lando_Norris_-_Qualifying.jpg) | 1 号车，左前视角。鼻部、前悬、进气口唇边、侧箱标识和后翼 |
| 3 月 13 日一练 | [3409 × 1918](China-FP1-Liauzh.jpg) · [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:2026_Chinese_GP_-_McLaren_-_Lando_Norris_-_FP1.jpg) | 1 号车，较高左侧视角。车身分色、Halo、端板内侧和后翼上表面。仅一练对照改用黄胎标 |
| 上海站后视 | [车队赛后报道](https://www.mclaren.com/racing/formula-1/2026/chinese-grand-prix/race-report/) · Peter Fox / Getty Images | 3 月 13 日车库外的后视照片，可读后翼、后轮、后悬、尾灯和排气口。未确认车手身份，仅取结构和机位，页面展示同机位原件与精修车 |
| 上海站正视与斜前 | [F1 周六车队报道](https://www.formula1.com/en/latest/article/what-the-teams-said-sprint-day-and-qualifying-in-china-2026.5lj6M3G7xZ5MgrPpRLtHbZ) · [McLaren 周六报道](https://www.mclaren.com/racing/formula-1/2026/chinese-grand-prix/sprint-gp-qualifying-report/) | 检查上进气口、前翼双圆、木瓜橙前鼻与细长 1 号的边界。队友照片仅用于共用零件 |
| 发布版俯视 | [车队发布页](https://www.mclaren.com/racing/formula-1/2026/mcl40-launch/) | 核对车号的斜肩与竖笔、深青 Allwyn 区和黑色分界。分站广告以中国站照片为准 |

## 从照片到可复核的几何

1. [测量轮组](../source/wheel_fit.py) 并固定坐标系。轮胎接地点、轮心和侧壁的可见轮廓用来建立尺度。镜面、前翼外端、鼻尖、测压杆、T 形摄像架和后翼提供其余约束。
2. [拟合机位](../source/match_photo.py) 联合求解偏航、俯仰、横滚、镜头距离、像面比例、画面偏移及簧上部件的垂向变化。模糊边缘与遮挡点赋予较大不确定度。轮胎保留地面位置，悬臂外端随原来的轮轴连接。
3. 方向、色温和光照按照片分别布置。没有把摄影平面投到车上。胎面拖影、车手头盔、现场广告墙及准确的环境反射未纳入复原。摄影棚保留中性灯光，赛道对照使用近似日光和单独的显示变换。
4. 用 [Blender 相机](../source/projection.py) 在实际输出尺寸回投，按下表所列宽度换算。对位点按实拍坐标、模型坐标的顺序写入 [projection.json](../checks/projection.json)，可与 [优化器输出](../checks/photo-registration.json) 对读。

| 视角 | 标记数 | 比较宽度 | 适配前 RMS | 适配后 RMS | 采用的车身高度变化 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 排位 | 22 | 1100 px | 10.05 px | 5.06 px | −50 mm |
| 一练 | 22 | 1100 px | 8.96 px | 5.97 px | −50 mm |
| 后视 | 13 | 815 px | 4.28 px | 4.28 px | 0 mm |

RMS 为每点二维残差长度的均方根。适配前后共用拟合后的相机，适配前保留原车展示高度。两张行驶照片各自给出约 −49.5 和 −52.4 mm 的最优变化量，取共同的 −50 mm。后视估值约 −4 mm，保持展示高度。这里的变化量相对源文件。读点同时用于拟合，不能据此判断制造尺寸、实车离地间隙或放大到原图后的像素误差。

## 逐项处理

| 部位 | 观察与处理 | 仍有限制的内容 |
| --- | --- | --- |
| 1 号及鼻锥 | 单独绘制斜肩、等宽竖笔的黑色号码，鼻锥轴线贴近竖笔内缘。缩小号码到漆面的间距，按原凹槽分出三个检修盖。保留 Gemini、车队标记和黑色鼻尖 | 正视图下测压杆遮住部分数字。俯视图更适合辨认字形 |
| 涂装 | 由原件四个色区分出木瓜橙、炭黑、深青和深蓝。橙色基底取 sRGB `#FF7703`，表面增加微小法线和粗糙度起伏。车身几何边界、反射和高光各自独立 | 色值是按照片和摄影棚观感选取的工作色，未获得车队标准漆样。部分上海站小字及标识为近似描绘 |
| 侧箱 | 承印面沿用原车壳三角面。用双圆左右端、上下缘及中心共七点做 [双视角联合拟合](../checks/sidepod-registration.json)。一练误差从 29.02 降到 1.34 px，排位从 24.81 降到 3.11 px | 误差指七个标识点，不能推广到整个侧箱。右侧依对称关系定位 |
| 前悬与翼面 | 区分固定端板、主翼、活动襟翼和连接片。前翼内侧补 ARROW，Mastercard 随襟翼。原件白色光学标记独立保留，可参照 [F1 翼面形变观察方法](https://www.motorsport.com/f1/news/whats-really-behind-f1s-belgian-gp-flexi-wing-checks/10636027/) | 连接片和铰轴的局部间隙以获得连续动作和不穿插为目标 |
| 后翼与扩散器 | 一练上视可见 Dell Technologies 横排跨中线。ETIHAD 跟随翼片，端板和主翼固定。保留底板喉部、扩散器出口、纵向导片和后部碰撞结构 | 后视为逆光，底部通道内部以原件为主。底部细节可在展厅选择底板仰视 |
| 驾驶舱 | 测量镜面边界与法线，补镜封、座椅垫、头枕压边、肩带、搭扣、膝垫、脚舱隔板和踏板回位机构。Halo 内弧更新上海站字标，按 2026 影像调整方向盘 | 采用无人空舱。背面接口、锁扣和踏板的隐蔽尺寸为装配近似。小字、换挡阈值和实时布局见 [方向盘说明](controls/README.md) |

## 本次印刷复核

一练中，左侧箱橙色小区里的图标有中竖和四条弧带。以 [Club Avolta 资料](https://www.clubavolta.com/terms-of-use)核对弧度、字距和字腔，重新绘制横排字标。用[上海车载照片](controls/README.md)区分 Halo 左侧 workday、中央 Club Avolta 和右侧 PUMA，再对照[车队公布的跃豹标识](https://www.mclaren.com/racing/partners/puma/)重画抬头、前爪、后足及尾梢曲线。右侧箱沿左侧位置对应，未取得该分站同清晰度的另一侧平视实拍。

在最终 GLB 上，对同一三角形的三维边向量与 UV 边向量作局部换算。侧箱两轴的中位数约 0.248、0.344 毫米/像素，Halo 内弧中部约 0.089、0.089，右侧约 0.084、0.082。按各表面的比例独立制版，保留 U 方向 0.052 的右侧补偿。侧弧图样同时在 V 方向补偿 12 个纹理像素。8 像素外扩只用于覆盖检查。图样本体没有白边。

[Club Avolta 近摄](../checks/cinema/ClubProof.png) · [PUMA 近摄](../checks/cinema/HaloProof.png) · [原生文件检测](../checks/cinema/ink-blend.json) · [GLB 检测](../checks/cinema/ink-glb.json)

## 机械资料与使用边界

- [F1 关于 2026 系统名称的说明](https://corp.formula1.com/f1-2026-regulations-terminology-update/) 与 [McLaren 后翼转轴分析](https://www.motorsport.com/f1/news/McLarens-ingenious-pivoting-rear-wing/10841641/) 用于理解直道和弯道姿态。由原件前翼两站前缘和后翼两端轴座定轴。前翼 9.5°、后翼 27° 是可见行程的展示设定。未将后续分站升级直接当成上海站规格。
- [迈凯伦 2026 技术规格](https://www.mclaren.com/racing/formula-1/2026/what-is-the-technical-specification-of-our-2026-formula-1/) 用于核对动力形式与部件类别。裸露机舱按授权几何重新分组，管径和走向按授权模型的可量截面拟合。冷却器外形与层次参考拆罩照片，焊纹按原贴图的暗带定位，焊道凸起、管壁厚度和隐蔽接管按近摄需要补形。该结构用于视觉拆解，不可作为车队工程图。
- [铃鹿技术摄影](https://www.planetf1.com/features/japanese-gp-upgrades-ferrari-mercedes-red-bull-mclaren) 和 [AP Racing 样件](https://apracing.com/news-media/ap-racing-in-f1-2026) 用于识别轮端结构。卡钳、盘帽、活塞、接头与油路部分依据同类物件推定。为展示制动结构，允许在展厅单独移开车轮和关闭外罩。
- 碳布、短绒和胎面分别复用本项目 `Carbon`、`Microfibre`、`Slick` 程序贴图，随本车存放。来源和许可见 [CREDITS.md](../CREDITS.md)。除两张署名授权的上海 JPG 外，外部摄影只提供资料链接，不随展厅分发。

### 上海维修区的补充证据

**制动**　Matthew Somerfield 于 3 月 21 日发表的[中国站技术摄影](https://www.planetf1.com/features/f1-2026-uncovered-new-generation-cars-design)标明是 MCL40，但没有标明车号。以本站照片核对组件，再用其他分站辨认材质。没有将照片用作贴图。

| 参考视角 | 可以确认 | 模型如何表现 | 无法据此确定 |
| --- | --- | --- | --- |
| [前轮](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/03/19095403/McLaren-MCL40-front-brake-detail.jpg) | 供盘体与钳体的导流罩分开。上部可见浅色斜向织纹，下方的黑色罩有两个通口和紧固座 | [左前检修对照](../comparison.html#Shield)采用双层回折边和两个有内壁的开口。夹持件与油管支座固定在轮架侧 | 罩宽、壁厚、材料、内部隔热层和实际风量 |
| [后轮](https://d3cm515ijfiu6w.cloudfront.net/wp-content/uploads/2026/03/19095409/McLaren-MCL40-rear-brake-detail.jpg) | 盘罩窗口覆盖浅色透气材料，卡钳表面有凸出针柱。可见转向节一侧的支承 | [左后检修对照](../comparison.html#RearBrake)按现有缸体和钳桥表面布置 97 根针，圆角框架开 8 个窗，内衬为独立网格 | 针的总数、截面、开窗数量、内衬网眼和实际热交换效率 |

**前翼**　[澳大利亚站维修区侧视](https://www.planetf1.com/features/f1-2026-uncovered-australian-grand-prix-revealed-key-design-innovations)与 [Craig Scarborough 的技术分析](https://motorsport.tech/formula-1/assessing-f1-teams-chances-in-2026-pt-1-mclaren-and-red-bull)都将前胎温度传感器定位在端板小翼的后缘。[FIA 上海站申报表第 2 页](https://www.fia.com/system/files/decision-document/2026_chinese_grand_prix_-_car_presentation_submissions.pdf#page=2)记载迈凯伦没有为本站申报升级。保留了与上海实拍相符的小翼轮廓，无法确定的元件不另造凸出探头。展厅可看鼻锥侧面的推杆和翼片。

**时序**　[迈凯伦对 Jake Johnson 的答复](https://www.mclaren.com/racing/formula-1/2026/answering-your-questions-about-f1-regulations/)说明两组翼片通常一同动作，转换窗口为 0.4 秒，动作本身可能少于 0.2 秒。网页选择 190 毫秒全行程，另有 1.9 秒慢放。主片中两段展翼分别用 1.18 秒和 1.20 秒，目的是看清机构。车队没有给出上海 1 号车的具体计时和转角。

**侧箱和座舱**　[车队问答的第二幅图](https://www.mclaren.com/racing/formula-1/2026/f1-questions-youve-been-afraid-to-ask-in-2026/)注明为上海冲刺排位赛诺里斯返库。该[车库俯视](https://images.ctfassets.net/gy95mqeyjg28/6vqHx7AlO1Wd4TE5AokqWY/605d1e075ddb0177370250c2ac7d32de/GettyImages-2266254970.jpg?fm=webp&q=75&w=2000)可见鼻锥数字、Halo 上沿、头枕和机盖图案，方向盘正面及脚舱受遮挡。它不用于确定键帽次序或踏板几何。

### 其他分站与部件资料

- [AS-web 的 Carpentiers 对照图](https://www.as-web.jp/f1/1308009/attachment/09-f1-2026-sous-capot_mclaren-copy-carpentiers)上半部为 MCL40，下半部为 MCL39。可区分上部换热器和侧箱散热芯，图注将中央散热器与变速箱、MGU-K 冷却联系起来。[Giorgio Piola 的技术分析](https://www.giorgiopioladesign.com/news/2522/mclaren-mcl40-swb/)显示本年侧箱芯体较上年更宽、更短且倾角较陡。按照片拆出上方换热器、导风罩折边、左端金色隔热层和银色卷口。被色带挡住的内圈只保留浅阶梯，未赋予接口功能。歧管仍按本车原始截面重建。[测量](../checks/engine-check.json) · [较详细的来源记录](../.codex/cooling.md)
- 铃鹿照片显示银色弧面盘罩和风道。模型中前盘罩固定在 Camber 组，轴和摩擦盘归 Spin 组。[FIA 2026 技术规则第 16 版 C11.3](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss_16_-_2026-02-27.pdf#page=118)用于检查尺寸量级。前后外径分别为 334、276 毫米，盘厚 32 毫米。每个通孔有独立内壁，从内圈通向外圈。十二边孔最小对边宽约 2.668 毫米。孔数、孔距、排数、销钉和卡钳内部来自造型设计，无法据该照片确认上海站盘芯开孔。[轮端三截面检测](../checks/wheels-assembly-MCL40.json)
- 空舱状态保留肩带、腰带和搭扣。通过局部尺寸测量补充折缝、压环、六角沉头和回位构件。公开的[诺里斯踏板影像说明](https://www.motorsport.com/f1/news/norris-pedal-cam-better-view/10338496/)对应 2022 年。这里只参考踏板分工，无法据此确定 2026 年孔距、斜率或踏板行程。[座舱装配记录](../.codex/seatwork.md)

内部连接、泵和软管流向、隔热层材质牌号、座椅和扣具的专用人体尺寸仍缺少实车测绘。检视镜头隐藏部分总成，不代表实际维修顺序。

### 机舱近摄的依据 · 2026-12-30 · Codex

- [McLaren 公布的技术规格](https://www.mclaren.com/racing/formula-1/2026/what-is-the-technical-specification-of-our-2026-formula-1/)把动力单元列为 Mercedes-AMG F1 M17 E PERFORMANCE，并列出进气、发动机油、变速箱油、液压油、水和能量回收系统的冷却需求。规格未提供各条软管的走向。
- [Carpentiers 的 2026 年技术报道](https://f1i.autojournal.fr/magazine/magazine-features/decryptage-magazine-features/images-exclusives-les-secrets-techniques-des-f1-2026-reveles/)包含[两代迈凯伦拆罩对照](https://f1i.autojournal.fr/wp-content/uploads/sites/17/2026/03/f1-2026-sous-capot_mclaren-copy.jpg)。[日文图注](https://www.as-web.jp/f1/1308009/attachment/09-f1-2026-sous-capot_mclaren-copy-carpentiers)将上方中央换热器与变速箱和 MGU-K 的冷却联系起来。该图未单独标明拍摄站次或车手。文章中的[另一张动力单元实拍](https://f1i.autojournal.fr/wp-content/uploads/sites/17/2026/03/f1-2026-sous-capot_mercedes-copy.jpg)来自 Mercedes 赛车。作者对气水中冷器位置的推断没有用于定位本车的换热器。
- [同一机位逐层看](../film.html#workshop/L/Cooling/1/compare)可区分外壳和散热芯。[缸体上方的管件](../film.html#workshop/L/Engine/2/4x/compare)在移去冷却与进气总成后露出。每侧八条上部管件的测量基准为授权模型。两侧合计 156 个截面，原始及修形后的坐标保存在机舱工程的文本块 02。近摄修形的 29 个实体仅在动力单元展示帧启用。六根排气歧管使用另一组 54 个截面，分别见[机舱近摄检查](../checks/cinema/workshop-engine.json)及[整车歧管检查](../checks/engine-check.json)。
- [歧管焊纹定位](../checks/cinema/workshop-headers.json)单独读取原车 GLB 的第 12 号材质分组及其 2048 × 2048 的 `generic_main2_d` 贴图。按 0 起算的第 768 至 839 列检查，第 1637、1737、1892 行分别是局部暗带的亮度最低点。成品 GLB 中六根歧管各有三处对应的几何焊纹。亮度变化只说明授权贴图的刻画，无法证明实车材料牌号、焊接方法或实际焊道数目。
