# W17 本地验证

执行者 Codex，2026-12-26T12:15:27+08:00。输入输出与执行方式见 [重建说明](../../W17/source/BUILD.md) 和 [验证清单](../../W17/checks/README.md)。

- 单元与数据检查通过。28 个 Python 文件可解析，所有 W17 游戏 JS 与验证程序通过 node --check，git diff --check 无异常。999 个部件键唯一，原面计数 267690，保留 244522。
- 冒烟检查通过。glTF Validator 为 0 错误、0 警告、107 条提示。无自动脚本重载 574 条驱动器和 36 张内嵌贴图。解压工程检查 JSON 与原工作区完全相同。
- 功能检查通过。发布后实测 W17 选入、切出、驾驶视野、主动翼与仪表、加速制动、湿路轮胎、进站换胎、两辆同车及独立圈速。每个档位 332 批索引合法。分辨率、触控布局与图集 18 组对照均检查。
- 早期失败与修复。安装插入判断匹配了同名子串，改为完整上下文再重复装配。NumPy float32 写入 JSON 报错，转换到 Python 数值。驾驶档索引数量不符，见 [首轮记录](measure.log) 与 [修复后输出](../../W17/checks/measure.log)。拨片外缘轴向与几何校准见 [原生检查](../../W17/checks/blend.json)。
- 独立压缩包 [汇总](archive.json)、[交付哈希](delivery.json)、[解压版浏览器](unpacked-entry.log)、[解压版驾驶](unpacked-drive.log)、[解压版图集](unpacked-gallery.log)、[解压版 Blender](offline-blender.log)、[车库完整路径](portable.log)。
- 未实测实物车队数据、真实机械载荷、实体移动设备、其他操作系统及独立展厅重新烘焙。原翼支座有 9 对既有接触。Chrome 显示 X3595 图形驱动编译提示，未报告运行错误。

## 完整运行记录


### native.log

```text
00:00.391  blend            | Read blend: "D:\iscas2025\code\Not-F1\W17\W17.blend"
W17_CHECK 2471 36 28 [[-18, 0.33761, -1.56749, 0.27925, 0.7737], [-9, 0.16289, -1.12161, 0.13963, 0.96705], [0, 0.0, 0.0, 0.0, 0.0], [9, -0.15167, 1.12161, 0.13963, 0.96705], [18, -0.29367, 1.56749, 0.27925, 0.7737]]
FL fixed 11 tyre pairs 0
FR fixed 11 tyre pairs 0
RL fixed 15 tyre pairs 0
RR fixed 14 tyre pairs 0
hand L gap defaultdict(<class 'list'>, {})
hand R gap defaultdict(<class 'list'>, {})
FrontFlapL 3
FrontFlapR 6
RearFlap 9
tyre {}
tyre_upright {}
glove_tub {}
cuff_gap {}
helmet {}
wing_contacts {'Front flap L / Front mainplane and stays.001': 21, 'Front flap L.001 / Front mainplane and stays': 21, 'Front flap L.001 / Front mainplane and stays.001': 21, 'Front flap R / Front mainplane and stays.001': 21, 'Front flap R.001 / Front mainplane and stays': 21, 'Front flap R.001 / Front mainplane and stays.001': 21, 'Rear flap.001 / Rear wing and stays.001': 1, 'Rear flap.001 / Rear wing and stays.002': 16, 'Rear flap.002 / Rear wing and stays.002': 16}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

### audit.log

```text
00 10854 position=3.00e-08 UV=0.00e+00 normal=5.74e-04
01 7265 position=3.00e-08 UV=0.00e+00 normal=6.32e-04
02 60127 position=3.00e-08 UV=0.00e+00 normal=7.07e-04
03 12017 position=5.86e-08 UV=0.00e+00 normal=5.38e-04
04 48629 position=3.00e-08 UV=0.00e+00 normal=1.33e-03
05 858 position=2.96e-08 UV=0.00e+00 normal=5.08e-04
06 246 position=2.96e-08 UV=0.00e+00 normal=3.16e-04
07 48 position=2.96e-08 UV=0.00e+00 normal=5.38e-04
08 32207 position=3.00e-08 UV=0.00e+00 normal=7.07e-04
09 6998 position=2.96e-08 UV=0.00e+00 normal=5.38e-04
10 48 position=2.96e-08 UV=0.00e+00 normal=3.16e-04
11 23218 position=1.03e-07 UV=0.00e+00 normal=6.62e-04
15 4452 position=2.96e-08 UV=0.00e+00 normal=3.32e-04
16 12760 position=2.96e-08 UV=0.00e+00 normal=3.74e-04
17 321 position=2.96e-08 UV=0.00e+00 normal=3.16e-04
18 2081 position=2.96e-08 UV=0.00e+00 normal=5.66e-04
19 11532 position=2.96e-08 UV=0.00e+00 normal=4.47e-04
20 2638 position=2.96e-08 UV=0.00e+00 normal=5.10e-04
21 7855 position=2.96e-08 UV=0.00e+00 normal=3.60e-04
22 168 position=2.96e-08 UV=0.00e+00 normal=1.41e-04
23 32 position=2.96e-08 UV=0.00e+00 normal=9.61e-05
25 12 position=2.96e-08 UV=0.00e+00 normal=1.00e-04
26 72 position=2.96e-08 UV=0.00e+00 normal=1.00e-04
27 84 position=2.96e-08 UV=0.00e+00 normal=1.00e-04
W17 988336 triangles 244522 original 999 regions
```

### validate.log

```text
W17 0 errors 0 warnings {
  UNUSED_MESH_TANGENT: [
    65,
    '/meshes/0/primitives/0/attributes/TANGENT',
    'Tangents are not used because the material has no normal texture.'
  ],
  UNUSED_OBJECT: [
    37,
    '/meshes/2/primitives/0/attributes/TEXCOORD_1',
    'This object may be unused.'
  ],
  IMAGE_NPOT_DIMENSIONS: [
    5,
    '/images/23',
    'Image has non-power-of-two dimensions: 1024x600.'
  ]
}
```

### measure.log

```text
{"laps":[78.63,84.03,0],"declared":[238101,423352,988336],"chassis":{"wheelbase":3.400229575,"halfTrack":0.757712693,"front":1.615315923,"halfLength":2.585,"halfWidth":0.849},"tags":["Mirror L","Mirror R","LCD"],"ao":[0.14901960784313725,1],"counts":[238101,423352,988336],"retained":{"mercedes_paint_08":32207,"mercedes_decals_01":7265,"mercedes_paint2_09":6998,"mercedes_number_63_06":246,"sw_decals_20":2638},"decals":["FrontFlapL","FrontFlapR","RearFlap","Chassis"],"eye":true,"batches":332,"grip":{"up":-0.23,"down":0.23,"load":0.009281833793556871},"wetness":{"wet":1,"dry":0.18,"film":0.9438652371658662,"evaporation":0.0111957405587918},"aero_samples":21,"max_degrees":[8.000000000000082,8.000000000000082,15.999999999999961]}
MEASURE OK
```

### inspect.log

```text
warning teration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
grid {"key":"w17","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
studio {"key":"w17","view":0,"studio":true,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
profile {"key":"w17","view":0,"studio":true,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
front {"key":"w17","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
rear {"key":"w17","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
active {"key":"w17","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0.1282734680760311,"wing":0.2792526803190927,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
wheel {"key":"w17","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
helmet {"key":"w17","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"lod":2,"load":false}
cab {"key":"w17","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"lod":2,"load":false}
steer {"key":"w17","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":7.024830980629353,"angle":0.3141592653589793,"spin":-2.691020798228204,"steering":-1.5674870160429002,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"lod":1,"load":false}
switch {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"energy":4,"boost":0,"quality":0,"started":false,"load":false}
OK
```

### road.log

```text
driver {"id":"w17","state":true,"mounted":true,"ready":true,"v":0,"rpm":3862.5473005353933,"stage":1,"cam":0,"active":0,"output":0,"shifting":0,"slip":0,"accelerating":false,"energy":4,"front":0,"rear":0,"wheel":0,"angle":0,"spin":0,"rpmLight":0.018,"display":3,"blur":0,"load":0.0053,"tail":0.9699491774093052,"counts":[238101,423352,988336],"service":false,"inspect":false}
straight {"id":"w17","state":true,"mounted":true,"ready":true,"v":52.12221938991574,"rpm":12531.584952536705,"stage":4,"cam":1,"active":1,"output":257.53808642382836,"shifting":0,"slip":0.03852234080650733,"accelerating":true,"energy":3.547237169079442,"front":0.1282734680760311,"rear":0.2792526803190927,"wheel":0,"angle":0,"spin":-1.4929027395818295,"rpmLight":2.56,"display":127,"blur":0.9423226104391547,"load":0.006062852935527093,"tail":0.9534808369742905,"counts":[238101,423352,988336],"service":false,"inspect":false}
release {"id":"w17","state":true,"mounted":true,"ready":true,"v":53.04691848957514,"rpm":11525.088225314103,"stage":5,"cam":1,"active":1,"output":0,"shifting":0.015333333333333336,"slip":0.026675735647182314,"accelerating":false,"energy":3.5240764816496215,"front":0.1282734680760311,"rear":0.2792526803190927,"wheel":0,"angle":0,"spin":-0.041363311641514855,"rpmLight":2.56,"display":130,"blur":0.959040334274805,"load":0.006093596688762742,"tail":0.6638981608302196,"counts":[238101,423352,988336],"service":false,"inspect":false}
deceleration {"id":"w17","state":true,"mounted":true,"ready":true,"v":24.97045843515016,"rpm":7454.3519679441615,"stage":3,"cam":1,"active":0,"output":0,"shifting":0,"slip":1.2205052751004145e-9,"accelerating":false,"energy":3.7302676893283513,"front":0,"rear":0,"wheel":0,"angle":0,"spin":-2.2455426648792254,"rpmLight":0.018,"display":159,"blur":0.4514435412711234,"load":0.00650951981134387,"tail":4.3,"counts":[238101,423352,988336],"service":false,"inspect":false}
braking {"id":"w17","state":true,"mounted":true,"ready":true,"v":22.363699302516714,"rpm":8119.498186872548,"stage":2,"cam":1,"active":0,"output":0,"shifting":0,"slip":3.068232876396958e-11,"accelerating":false,"energy":3.7408190881698746,"front":0,"rear":0,"wheel":0.1464572713744008,"angle":1.0497032848617385,"spin":-1.4004557136170923,"rpmLight":0.018,"display":166,"blur":0.39814394255299956,"load":0.005444834342354143,"tail":0.0823102391967469,"counts":[238101,423352,988336],"service":false,"inspect":false}
ROAD OK
```

### pit.log

```text
mirror -1 { texture: true, helmet: false }
mirrorL {"key":"w17","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"lod":2,"load":false}
mirror 1 { texture: true, helmet: false }
mirrorR {"key":"w17","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"lod":2,"load":false}
lock -0.3117973251465941 1.5633316347599113
entry {"key":"w17","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"lod":2,"load":false}
spares [
  {
    tag: 'FL',
    side: -1,
    x: 16.431150597395753,
    y: 0.354,
    z: -34.45531592309173
  },
  {
    tag: 'FR',
    side: 1,
    x: 20.528849402604248,
    y: 0.354,
    z: -34.45531592309173
  },
  {
    tag: 'RL',
    side: -1,
    x: 16.473424017151938,
    y: 0.354,
    z: -28.895086348394937
  },
  {
    tag: 'RR',
    side: 1,
    x: 20.486575982848063,
    y: 0.354,
    z: -28.895086348394937
  }
]
removed {"seconds":1.2333333333333314,"lift":0.053,"corners":[["FL",0.9229012079646082,0,true,true,true],["FR",0.9825131079673188,0,true,true,true],["RL",0.8159129064463984,0,true,true,true],["RR",0.8774456684336185,0,true,true,true]]}
service {"key":"w17","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":0,"angle":0,"spin":-5.25926710793005,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"lod":1,"load":false}
release {"key":"w17","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":7.166028405321587,"angle":-0.10668626399095871,"spin":-5.35893973872144,"steering":0.8558886245948659,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"lod":1,"load":false}
PIT OK
```

### race.log

```text
double {"key":"w17","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"lod":1,"load":false}
start {"key":"w17","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"lod":0,"load":false}
independent {
  pair: true,
  rack: true,
  sleeves: true,
  lcd: true,
  tyre: true,
  lamps: true,
  aerodynamic: true
}
duel {"key":"w17","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":5.491771992952774,"angle":0,"spin":-5.012251534793329,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"lod":0,"load":false}
GP OK
```

### entry.log

```text
Studio file:///D:/iscas2025/code/Not-F1/index.html#w17-studio G
FRONT WING
L
TRACK LIGHT
V · MERCEDES • W17 63
SHIFT
AERO
DRAG ORBIT
·
SCROLL ZOOM
·
C
DETAIL
·
P
EXIT
Grid file:///D:/iscas2025/code/Not-F1/index.html#w17-studio G
FRONT WING
L
STUDIO LIGHT
V · MERCEDES • W17 63
SHIFT
AERO
DRAG ORBIT
·
SCROLL ZOOM
·
C
DETAIL
·
P
EXIT
Cockpit file:///D:/iscas2025/code/Not-F1/index.html#w17-studio J
正赛
O
▶ WATCH PRO
B
PIT PRACTICE
N
FOREST
Y
TYRES
V
MERCEDES • W17 63
2026 / V6 HYBRID / 8 SPEED
P
INSPECT
W
ACCELERATE
Box file:///D:/iscas2025/code/Not-F1/index.html#w17-studio 
V
MERCEDES • W17 63
2026 / V6 HYBRID / 8 SPEED
P
INSPECT
W
ACCELERATE
PIT PRACTICE
Hold W to drive · A / D to take over
ENTRY OK
```

### gallery.log

```text
1440 900 pairs 18 slider 28 parts 18, live 8 errors []
390 844 pairs 18 slider 27 parts 18, live 8 errors []
320 640 pairs 18 slider 27 parts 18, live 8 errors []
860 768 pairs 18 slider 28 parts 18, live 8 errors []
```

### package.log

```text
ZIP OK 248 691688120 2db4ec9985aa39cb1599b9aecccacfd8efbf59562592d6ecb6399f90a64e0cab
EXTRACT OK {"time": "2026-12-26T12:11:21.185167+08:00", "author": "Codex", "archive": "W17.zip", "bytes": 691688120, "sha256": "2db4ec9985aa39cb1599b9aecccacfd8efbf59562592d6ecb6399f90a64e0cab", "files": 248, "members_verified": 247, "crc_errors": 0, "unpacked_bytes": 900483091}
```

### offline-blender.log

```text
00:00.438  blend            | Read blend: "D:\iscas2025\code\Not-F1\W17\work\unpacked\W17\W17.blend"
W17_CHECK 2471 36 28 [[-18, 0.33761, -1.56749, 0.27925, 0.7737], [-9, 0.16289, -1.12161, 0.13963, 0.96705], [0, 0.0, 0.0, 0.0, 0.0], [9, -0.15167, 1.12161, 0.13963, 0.96705], [18, -0.29367, 1.56749, 0.27925, 0.7737]]
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

### unpacked-entry.log

```text
Studio file:///D:/iscas2025/code/Not-F1/W17/work/unpacked/index.html#w17-studio G
FRONT WING
L
TRACK LIGHT
V · MERCEDES • W17 63
SHIFT
AERO
DRAG ORBIT
·
SCROLL ZOOM
·
C
DETAIL
·
P
EXIT
Grid file:///D:/iscas2025/code/Not-F1/W17/work/unpacked/index.html#w17-studio G
FRONT WING
L
STUDIO LIGHT
V · MERCEDES • W17 63
SHIFT
AERO
DRAG ORBIT
·
SCROLL ZOOM
·
C
DETAIL
·
P
EXIT
Cockpit file:///D:/iscas2025/code/Not-F1/W17/work/unpacked/index.html#w17-studio J
正赛
O
▶ WATCH PRO
B
PIT PRACTICE
N
FOREST
Y
TYRES
V
MERCEDES • W17 63
2026 / V6 HYBRID / 8 SPEED
P
INSPECT
W
ACCELERATE
Box file:///D:/iscas2025/code/Not-F1/W17/work/unpacked/index.html#w17-studio 
V
MERCEDES • W17 63
2026 / V6 HYBRID / 8 SPEED
P
INSPECT
W
ACCELERATE
PIT PRACTICE
Hold W to drive · A / D to take over
ENTRY OK
```

### unpacked-drive.log

```text
driver {"id":"w17","state":true,"mounted":true,"ready":true,"v":0,"rpm":3862.5473005353933,"stage":1,"cam":0,"active":0,"output":0,"shifting":0,"slip":0,"accelerating":false,"energy":4,"front":0,"rear":0,"wheel":0,"angle":0,"spin":0,"rpmLight":0.018,"display":3,"blur":0,"load":0.0053,"tail":0.9383243401613239,"counts":[238101,423352,988336],"service":false,"inspect":false}
straight {"id":"w17","state":true,"mounted":true,"ready":true,"v":52.30699945647337,"rpm":12575.507917643212,"stage":4,"cam":1,"active":1,"output":259.7981586031257,"shifting":0,"slip":0.03689132451832145,"accelerating":true,"energy":3.542938448757555,"front":0.1282734680760311,"rear":0.2792526803190927,"wheel":0,"angle":0,"spin":-3.8827175656210495,"rpmLight":2.56,"display":125,"blur":0.9456632670096882,"load":0.006066857113854055,"tail":0.7509658175520628,"counts":[238101,423352,988336],"service":false,"inspect":false}
release {"id":"w17","state":true,"mounted":true,"ready":true,"v":53.94282057540885,"rpm":11116.601950046394,"stage":5,"cam":1,"active":1,"output":194.44281557590492,"shifting":0,"slip":0.018253507897333418,"accelerating":false,"energy":3.504428765404237,"front":0.1282734680760311,"rear":0.2792526803190927,"wheel":0,"angle":0,"spin":-1.6468716271119508,"rpmLight":2.56,"display":130,"blur":0.9752374341316855,"load":0.00621366586218177,"tail":0.10840252940049067,"counts":[238101,423352,988336],"service":false,"inspect":false}
deceleration {"id":"w17","state":true,"mounted":true,"ready":true,"v":24.636226837252288,"rpm":7356.842172840969,"stage":3,"cam":1,"active":0,"output":0,"shifting":0,"slip":3.208486291195837e-10,"accelerating":false,"energy":3.72160760558619,"front":0,"rear":0,"wheel":0,"angle":0,"spin":-0.650733523217113,"rpmLight":0.018,"display":159,"blur":0.4454007073846114,"load":0.006497527448710423,"tail":4.3,"counts":[238101,423352,988336],"service":false,"inspect":false}
braking {"id":"w17","state":true,"mounted":true,"ready":true,"v":22.024339612278908,"rpm":7998.469776088157,"stage":2,"cam":1,"active":0,"output":0,"shifting":0,"slip":8.98871095386053e-12,"accelerating":false,"energy":3.732148324591867,"front":0,"rear":0,"wheel":0.14898469248772322,"angle":1.0612731518700216,"spin":-5.8178397809505515,"rpmLight":0.018,"display":165,"blur":0.3919232232183998,"load":0.005453700527619614,"tail":0.9666321654920876,"counts":[238101,423352,988336],"service":false,"inspect":false}
ROAD OK
```

### unpacked-gallery.log

```text
1440 900 pairs 18 slider 28 parts 18, live 8 errors []
390 844 pairs 18 slider 27 parts 18, live 8 errors []
320 640 pairs 18 slider 27 parts 18, live 8 errors []
860 768 pairs 18 slider 28 parts 18, live 8 errors []
```

### portable.log

```text
PASS 8 thumbnails, W17 gallery and driving, loaded [ 'gallery.js', 'mercedes_w17_detail.js' ] errors []
```
