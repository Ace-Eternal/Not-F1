# 2026 上海站服饰参考与驾驶员眼位

2026-12-26 · Codex

两台相机共用主车 `Driver` 的眼点。广角图保留双镜、Halo、前轮和前臂，长焦图用于核对双手握姿、拇指托、仪表与缝线。画面只包含匿名手套、前臂和膝腿。拍摄姿势为静态直行，原车主文件、层级、控制器和离线预览均继续使用空舱。

## 实拍依据

| 证据 | 可见细节 | 采用方式 |
| --- | --- | --- |
| [2026 年 3 月 15 日上海站入舱照，Formula1-Data](https://formula1-data.com/media/64318) · [原照片](https://formula1-data.com/assets/img/uploads/2026/03/mclaren-double-dns-first-in-21-years-china.jpg) | 木瓜橙袖面、黑色小字、蓝色腕口内衬和黑色收口。右膝前方橙色，左膝有一圈黑色织物。照片中手套尚未戴上。 | 校准膝腿和外袖，内衬收在手套筒下。 |
| [RacingNews365 上海站场边照](https://racingnews365.com/lando-norris-spies-good-opportunity-to-end-mercedes-f1-hot-streak) · [侧面原照片](https://cdn.racingnews365.com/production/2026/Norris/Norris-China.jpg?crop=5185%2C2723%2C0%2C369&height=945&quality=75&v=1773391735&width=1800) | 橙色外袖上为黑色 RICHARD MILLE。黑色手套长腕筒上有小号白字，手背有橙色空心星和白色 ON。裤侧是黑色拼片，左膝侧面的开口露出橙布。 | 区分袖面与腕筒的文字颜色和方向，按入舱图确定左右膝。开口形状根据侧面投影估计，未确认黑色包布的用途。 |
| [GrandPrix247 上海站车库照片](https://s3-newsifier.ams3.digitaloceanspaces.com/grandprix247.com/images/2026-03/norris-china-4-2026-69b67f0856a10.jpg) | 车头上放有黑色手套，能辨认橙色指贴与白色腕印。 | 交叉核对手套底色、食指橙贴和白色短字标。 |
| [F1 官方日本站报道](https://www.formula1.com/en/latest/article/norris-rues-pretty-bad-day-amid-mixed-fortunes-for-mclaren-as-piastri-tops.2JYirHXOx4e71NNan3KTDj) · [铃鹿车载帧](https://d2n9h2wits23hf.cloudfront.net/image/v1/static/6057949432001/f249f3a6-62c1-43d5-964a-875c6e5468b4/8ac0f246-34a5-416f-923e-e46cf5b1ec0a/1316x740/match/image.jpg) | 左手以拇指绕握，上方为橙色星标，腕侧有白色 OPTIMUM NUTRITION。 | 仅补充握姿方向和字样先后。实际弯曲角度由方向盘实体决定。 |
| [GPFans 迈阿密站照片](https://www.gpfans.com/nl/f1-nieuws/1082889/samenvatting-f1-sprint-miami/) · [掌面原照片](https://sportsbase.io/images/gpfans/copy_1200x800/170e845b67048139e40fbcf144879f477e1304f0.png) · [Sky Sport 迈阿密采访](https://sport.sky.it/formula-1/video/2026/05/01/norris-gp-miami-intervista-video-1094447) | 掌侧止滑短纹、内侧浅色标签、手指印花与袖内深色拼布。 | 用于补充上海站照片遮挡的部位。内侧标签只留缝边，未制作认证编号。 |

[车队与 Alpinestars 的合作说明](https://www.mclaren.com/racing/latest-news/2024/mclaren-racing-and-alpinestars-to-suit-up-together-from-2024-season/)和 [Optimum Nutrition 的合作页面](https://www.optimumnutrition.com/en-gb/pages/partnerships-mclaren)用于确认品牌。[Alpinestars 技术手套商品页](https://gb.alpinestars.com/products/tech-1-zx-v4-gloves-black-orange-fluo)只辅助判断针织表面与外包缝边，无法据此确定具体比赛定制型号。[Racing Products 品牌页](https://www.racing-products.com/de/brands/alpinestars/)用于核对橙色星形轮廓。印花以曲线和文字重绘，针织纹按毫米尺度生成。以上照片只供比对，未嵌入贴图或主资产。品牌与摄影权利归各权利人。

## 独立加载

在 `MCL40` 目录启动独立 Blender 进程。保留项目 `source` 和 `textures` 的相对路径。用默认零转向、拨片松开、离合松开的姿势，保持 `WHEEL_ONLY` 和控制器覆盖环境变量为空。

```powershell
$env:CYCLES_BACKEND = 'CPU'
$env:SPP = '64'
& 'D:\professional_software\blender\blender.exe' -b MCL40.blend --disable-autoexec -t 2 --python-exit-code 1 -P source/pov.py -P source/render.py -- POV:3072 POVWheel:3072
```

输出为 `renders/POV.png` 和 `renders/POVWheel.png`。指定 `-P source/pov_check.py` 放在上述两个脚本之间可先执行接触检查。单独使用以下命令只做检查，无渲染和保存操作。

```powershell
& 'D:\professional_software\blender\blender.exe' -b MCL40.blend --disable-autoexec -t 2 --python-exit-code 1 -P source/pov.py -P source/pov_check.py
```

- `source/pov.py` 在当前进程创建两个机位和可选集合。服饰默认为隐藏状态，仅指定眼位开始渲染时启用，结束或取消渲染后再次隐藏。切回原车机位继续使用空舱。
- `source/pov_glove.py` 沿用项目 SF26 的隐式曲面方法，按当前 `Rack` 子对象求值后的三角面分别贴合两只手。食指下方保留换挡拨片压纹台阶，拇指收进盘内侧窗口，掌心给握把及碳纤维回边留出间隙。
- `source/pov_suit.py` 沿用 W17 和 SF26 的连续截面方法。另建卷边、逐针压线和指侧包边，袖口顺着手腕倾角接合。大腿和前臂分别避开原有安全带、座盆和舱壁。
- `textures/POVHand.png`、`POVCuff.png`、`POVForearm.png` 和 `POVWeave.png` 随项目提供。只有改印花或针织纹时才需运行 `& ..\.venv\Scripts\python.exe -B source/pov_textiles.py`。重制需要 NumPy、Pillow、Arial Bold 与 Bahnschrift，可用 `MCL40_FONTS` 指定本机字体目录。
- 两台相机均为 36 毫米传感器。广角焦距 12.94 毫米，画幅比 1.875。方向盘特写焦距 46.50 毫米，画幅比 1.68，光圈 f/19。使用原场景的灯光与仪表。镜头构图服务于细节检查，未标定为实车头盔摄像机的光学模型。

## 局部装配与检查

在 `work/Trim3.blend` 上使用 Blender 5.3.1 和 Cycles。坐标按车体毫米表示，X 向右、Y 向上、Z 向后。原车眼点为 (0, 769, −105)，手轮旋转中心为 (0, 560, −641)。临时服饰有 42 个网格、649,682 个三角面，不计入车体的模型预算。

| 检查对象 | 检查方法与结果 |
| --- | --- |
| 左右手套 | 手部主曲面分别有 57,952 和 57,710 个四边面。欧拉特征数均为 2，非流形边与自交均为 0。 |
| 握把与指端 | 手套顶点到邻近车体表面的最小抽样间隙左侧 0.238 毫米、右侧 0.238 毫米。上拨片压纹面为 0.912 和 0.913 毫米，下摇臂指托为 0.412 和 0.410 毫米。间隙描述这套模型的贴合状态，实车布料受压量未知。 |
| 车体与衣片 | 306 个邻近网格含 23 个安全带相关网格，与全部服饰逐三角面检测，无相交。左右手、腕筒、前臂、膝腿和左膝包布合计 9 个主要衣片，全部 36 对均无相交。 |
| 面料与线迹 | 按邻近衣片的地平角估算布褶遮蔽，按现有棚灯调整橙色面料明度。29 组滚边和线迹抽查 11,472 个外缘点，到同侧衣片表面最远 1.486 毫米，位于较粗的腕口滚边。 |
| 眼点遮挡 | 从眼点向 LCD 取 35 点，另查 15 枚升挡灯、6 枚旗灯、10 个键帽和 3 个下旋钮的中心。这 69 条射线都未被服饰挡住。 |
| 镜头边界 | 两台正式相机共检查 1,836 个截口投影样点，均在画外或受遮挡。 |

[接触检查记录](../../checks/pov-fit.json)包含具体表面和各组线迹的检查值。检查时如果模型版本改变，应以重新执行 `source/pov_check.py` 得到的数值为准。

### 试片

- [驾驶员眼位](../../checks/pov-eye.png)保留前轮和后视镜的视野。
- [方向盘与双手](../../checks/pov-wheel.png)用于核对握姿、按键和仪表可读性。
- [右手织纹及袖印](../../checks/pov-glove.png)使用同一眼点的临时 121 毫米诊断镜头，瞄准 (119, 545, −590) 毫米。该镜头只做缝边检查，主脚本仍只添加两台正式机位。

[切换与复建记录](../../checks/pov-switch.json)保存了 8 次渲染前后状态、四张贴图的重制比对和试片校验值。切回原车 `Driver` 后，CPU 两线程、8 采样、874 × 466 的空舱图与独立基准图在 407,284 像素中有 20 像素相差 1 级。相同设置下两次独立空舱渲染也有 30 像素相差 1 级。早期 3 采样试验为 0 像素差。各次均未见手套残影或可辨识的空舱外观变化。

## 适用范围

服饰只按这两台机位建模。肘部、腿根和小腿在画外或由车体遮挡的位置收止，没有头部、躯干、足部、人物骨架或动画。保留原车空座安全带的位置，衣片避开带面，未模拟系紧后缠绕人体的变形。手轮角度、拨片和离合不应在服饰启用时改变。可选集合的渲染开关随此次 Blender 进程生效，不写入主文件和 GLB。
