# MAC-26 · 11 号本地验证

2026-12-26 · Codex · MAC26-11

[交付结果与边界](../../MAC26/checks/REPORT.md) · [几何和游戏资源摘要](delivery.json) · [重建步骤](../../MAC26/source/BUILD.md)

所有测试在本机执行。使用独立的 Chrome 离线上下文，测试存档随会话清理。下文收录脚本的标准输出和错误输出。Blender 导入和导出原文很长，按可展开记录收录。

## 复现

1. 在项目根目录按重建指南配置环境。使用 PowerShell 7 运行 `./MAC26/source/rebuild.ps1 -Game -Publish -Test`。
2. 渲染使用 `-Images` 对应的参数。全套实机以 Chrome 离线模式跑完。首次主游戏快照保存的赛道对照不重新覆盖。
3. `./MAC26/source/rebuild.ps1 -Existing -Package`。校验 CRC 和所有 SHA-256，打开解压版入口、图集，跑加速与制动。
4. Blender 关闭自动脚本重载解压版，切换转向、拆轮和翼片，再清空临时场景导入归档 GLB。额外检查脚本在 `MAC26/work/unpacked-test.py`。
5. 完全独立解压第二份目录，使用 `npm ci --offline --prefix MAC26/game --no-audit --no-fund`，清除外部 NODE_PATH 后执行 `./MAC26/source/rebuild.ps1 -Textures -Game -Publish` 和 `./MAC26/source/rebuild.ps1 -Existing -Test`。
6. 比对重建结果和输入。两个 GLB 的 JSON、全部图片、顶点位置、法线、UV 和索引一致。6 个切线缓冲共 14 个浮点分量出现约 0.00010 以内的差异。55 张 PNG 源贴图与游戏 JS 包逐字节相同。

## 诊断和修复

| 现象 | 处理与复测 |
| --- | --- |
| 模板轮心不能直接用于本车，前胎转向曾接触固定区域 | 拟合本车轮圈，前轮转轴按转向节局部坐标调整，横向内移 176 毫米、向后 42 毫米。37 档复测无胎面相交 |
| 原车中立时翼片在支座处有接触，运动时又出现两片新相交 | 回查 08.050、051、053、054 的边界和面邻域。修正上连接片归属。21 个采样点未再增加接触区域 |
| 部分肩带埋入躯干 | 改为随服装表面延伸的双层织带。拆解图和到胸前距离同时复查 |
| 单元测试初版按 0.354 米断言全部轮心 | 改为对照 Blender 的接地与轮心记录，包含前轴的 2.859 毫米外倾补偿 |
| 远景简化导致 24 个小批次无索引 | 灯珠固定索引。被整批剔除的部件取消 Prune 后重试。所有批次有效，双车测试远景灯珠 15,300 个索引 |
| 圈速检查读取了内部局部变量 L | 移除跨作用域调试字段，改用真实存档键检查。按每秒 120 步完成一圈，新车读取成功 |
| 换胎截图沿用旧模板宽度 | 使用 1920 × 1080 重新实际进站拍摄。全套 46 帧解码通过 |
| 车库缺 Hall/Gallery.jpg | 项目原资产清单精确还原并验证这一张图片，车库和本车图集复测通过 |
| PowerShell 7.7 对空环境变量的处理变化 | 临时移除设置而非写入空字符串，结束恢复原状态。完整独立重建已覆盖该分支 |
| Chrome 的 X3595 警告 | 查看程序来源为公共 Circuit/source/proximity.js 的 readZ，在项目原有深度采样中出现。未动公共着色算法。无页面错误或无效 WebGL 操作 |
| 辅助检索曾使用不支持的 Select-String -First | 改为 Select-Object -First，PowerShell 语法和运行环境复查通过 |

## 通过记录

### check

文件 `MAC26/checks/check.log`

```text
00:00.453  blend            | Read blend: "D:\iscas2025\code\Not-F1\MAC26\MAC26.blend"
STEER {'degrees': -18, 'rack': -1.5674870160429002, 'L': [0.3374092564713686, [190, 0.016165317967534065]], 'R': [0.293819661494834, [0, 0.016174154356122017]]}
STEER {'degrees': -9, 'rack': -1.1216117905218976, 'L': [0.1628433121697532, [98, 0.016157075762748718]], 'R': [0.15170697584647533, [0, 0.01615988090634346]]}
STEER {'degrees': 0, 'rack': 0.0, 'L': [-0.0, [0, 0.016167975962162018]], 'R': [-0.0, [0, 0.016168681904673576]]}
STEER {'degrees': 9, 'rack': 1.1216117905218976, 'L': [-0.15170697584647533, [0, 0.016159940510988235]], 'R': [-0.1628433121697532, [84, 0.016156651079654694]]}
STEER {'degrees': 18, 'rack': 1.5674870160429002, 'L': [-0.293819661494834, [19, 0.01617441326379776]], 'R': [-0.3374092564713686, [201, 0.01616380363702774]]}
AERO [0.0, 0.3562418818473816, 0.3562418818473816, 0.9835948944091797] [1.0, 0.33892756700515747, 0.33892756700515747, 0.9355136752128601]
MAC26_CHECK 3200 32 34 508 37 21
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

### clearance

文件 `MAC26/checks/clearance.log`

```text
00:00.453  blend            | Read blend: "D:\iscas2025\code\Not-F1\MAC26\MAC26.blend"
FL [7, 22, 14] []
FR [7, 22, 14] []
RL [7, 40, 10] []
RR [7, 40, 10] []
Checking D:\iscas2025\code\Not-F1\MAC26\checks\clearance.json
tyres {}
cover {}
helmet {}
wing_contacts {'Movable blade L / Floor • intake • nose • fixed planes': [[0, 14], [20, 3]], 'Movable blade L / Fixed cascade L.004': [[0, 36], [20, 69]], 'Movable blade L.001 / Fixed cascade L.004': [[0, 32], [20, 11]], 'Movable blade R / Floor • intake • nose • fixed planes': [[0, 23], [20, 3]], 'Movable blade R / Fixed cascade R.004': [[0, 39], [20, 69]], 'Movable blade R.001 / Fixed cascade R.004': [[0, 32], [20, 11]], 'Rear upper aerofoils / Rear endplate and lower wing': [[0, 34], [7, 4]], 'Rear upper aerofoils / Rear endplate and lower wing.002': [[0, 4], [20, 2]], 'Rear upper aerofoils.001 / Rear endplate and lower wing.002': [[0, 13], [20, 2]]}
Joint regions:  {'FrontFlapL / 01.000': [14, 14, 3], 'FrontFlapL / 08.005': [36, 61, 42], 'FrontFlapL / 08.035': [8, 29, 28], 'FrontFlapL / 08.016': [24, 24, 10], 'FrontFlapR / 01.000': [23, 23, 3], 'FrontFlapR / 08.006': [39, 61, 42], 'FrontFlapR / 08.017': [24, 24, 10], 'FrontFlapR / 08.036': [8, 29, 28], 'RearFlap / 01.120': [34, 34, 0], 'RearFlap / 08.001': [4, 7, 2], 'RearFlap / 08.000': [3, 7, 2], 'RearFlap / 08.034': [10, 10, 0]}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

### geometry

文件 `MAC26/checks/geometry.log`

```text
0 506 506 position 2.15e-08 UV 0.0 normals 0.0264
1 94869 94869 position 6.33e-08 UV None normals 0.4808
2 567 567 position 3.81e-08 UV None normals 0.0222
3 29667 29667 position 3.81e-08 UV 0.0 normals 0.217
4 2623 2623 position 3.81e-08 UV 0.0 normals 0.0248
5 46 46 position 2.15e-08 UV 0.0 normals 0.016
6 9246 9246 position 3.81e-08 UV None normals 0.0298
7 88 88 position 2.15e-08 UV 0.0 normals 0.0264
8 15012 15012 position 3.81e-08 UV 0.0 normals 0.0352
9 956 956 position 2.15e-08 UV 0.0 normals 0.0228
10 46 46 position 2.15e-08 UV 0.0 normals 0.0218
11 9601 9601 position 3.81e-08 UV 0.0 normals 0.0351
12 22900 22900 position 1.742e-07 UV 0.0 normals 0.0343
16 4787 4787 position 2.15e-08 UV 0.0 normals 0.0246
17 72 72 position 2.15e-08 UV 0.0 normals 0.0202
18 10349 10349 position 2.15e-08 UV None normals 0.0369
19 15592 15592 position 2.15e-08 UV 0.0 normals 0.0355
20 96 96 position 2.15e-08 UV None normals 0.0
21 124 124 position 2.15e-08 UV 0.0 normals 0.0193
23 1388 1388 position 2.15e-08 UV 0.0 normals 0.0225
27 12760 12760 position 2.15e-08 UV 0.0 normals 0.0265
28 235 235 position 3.81e-08 UV 0.0 normals 0.0205
PASS 1165206 231530 3197
```

### validate

文件 `MAC26/checks/validate.log`

```text
MAC26 0 errors 0 warnings {
  UNUSED_MESH_TANGENT: [
    69,
    '/meshes/6/primitives/0/attributes/TANGENT',
    'Tangents are not used because the material has no normal texture.'
  ],
  UNUSED_OBJECT: [
    13,
    '/meshes/7/primitives/0/attributes/TEXCOORD_0',
    'This object may be unused.'
  ],
  IMAGE_NPOT_DIMENSIONS: [
    6,
    '/images/13',
    'Image has non-power-of-two dimensions: 1024x384.'
  ]
}
```

### unit

文件 `MAC26/checks/unit.log`

```text
UNIT {"vertices":1013518,"triangles":[334138,543831,1165206],"draws":352,"images":32,"ao":[38,255],"locked":[["Chassis","gm_cadillac_decals_03",""],["Chassis","Red diode",""],["Chassis","Glass","Mirror L"],["Chassis","Glass","Mirror R"],["Chassis","gm_cadillac_number_11_06",""],["RearFlap","gm_cadillac_decals_03",""],["AeroButton","gm_cadillac_sw_decals_22",""],["LCD","Telemetry","LCD"],["Rack","gm_cadillac_sw_decals_22",""]],"dimensions":{"gm_cadillac_paint_02":[4096,4096],"Woven":[512,512],"gm_cadillac_decals_03":[4096,4096],"gm_cadillac_detail_07":[2048,2048],"gp21_cinture_26":[1024,1024],"generics2_10":[1024,1024],"gm_cadillac_number_11_06":[512,512],"Microfibre":[512,512],"Cheek":[1024,384],"Roundel":[1024,1024],"Band":[2048,304],"Nomex1":[2048,2048],"Carbon":[512,512],"gm_cadillac_steeringwheel_18":[1024,1024],"gm_cadillac_sw_decals_22":[2048,2048],"Glove1":[2048,2048],"Telemetry":[1024,528],"gm_cadillac_wheel_hub_11":[2048,2048],"Slick":[4096,768],"Sidewall":[4096,4096]},"maxPosition":0.000041544437408447266,"maxUV":0.0003414154052734375,"filmUV":0.000007808208465576172}
UNIT OK
```

### smoke

文件 `MAC26/checks/smoke.log`

```text
warning THREE.WebGLProgram: Program Info Log: (67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with va
grid {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
studio {"key":"mac26","view":0,"studio":true,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
profile {"key":"mac26","view":0,"studio":true,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
front {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
active {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0.12314967873020559,"wing":0.18326,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
rearOpen {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0.12314967873020559,"wing":0.18326,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
rearClosed {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
wheel {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
helmet {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
cab {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"level":2,"helmet":false,"wheel":0,"car11":true,"hybrid":true,"load":false}
steer {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":7.804334476413395,"angle":0.3141592653589793,"spin":-2.3321485708715333,"steering":-1.567486552035581,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":1,"helmet":false,"wheel":-0.2938194284190899,"car11":true,"hybrid":true,"load":false}
switch {"key":"w14","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"car11":false,"hybrid":false,"load":false}
OK
```

### road

文件 `MAC26/checks/road.log`

```text
driver {"id":"mac26","state":true,"rb":true,"ready":true,"v":0,"rpm":3862.5473005353933,"stage":1,"cam":0,"active":0,"output":0,"shifting":0,"slip":0,"accelerating":false,"energy":4,"front":0,"rear":0,"wheel":0,"angle":0,"spin":0,"counts":[334138,543831,1165206],"auto":true,"level":2,"brake":0,"rec":0,"lcd":3,"rain":0.10766182266312735,"service":false,"inspect":false}
straight {"id":"mac26","state":true,"rb":true,"ready":true,"v":52.006185729346896,"rpm":12508.046971020556,"stage":4,"cam":1,"active":1,"output":258.6217221583025,"shifting":0,"slip":0.04485618940579548,"accelerating":true,"energy":3.5513644644708537,"front":0.12314967873020559,"rear":0.18326,"wheel":0,"angle":0,"spin":-2.7259444883945716,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0,"rec":0,"lcd":119,"rain":0.9699364544002099,"service":false,"inspect":false}
release {"id":"mac26","state":true,"rb":true,"ready":true,"v":54.31108635914193,"rpm":11173.285483418696,"stage":5,"cam":1,"active":1,"output":194.9550045905683,"shifting":0,"slip":0.024532193121604845,"accelerating":false,"energy":3.496307359496364,"front":0.12314967873020559,"rear":0.18326,"wheel":0,"angle":0,"spin":-2.6552806613159765,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0,"rec":0,"lcd":124,"rain":0.0735964481567819,"service":false,"inspect":false}
stop {"id":"mac26","state":true,"rb":true,"ready":true,"v":24.750955023587757,"rpm":7375.3994949356465,"stage":3,"cam":1,"active":0,"output":0,"shifting":0,"slip":3.4089872200273606e-10,"accelerating":false,"energy":3.7244389051781184,"front":0,"rear":0,"wheel":0,"angle":0,"spin":-4.406739129252207,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.9999999999999729,"rec":82.76591925760222,"lcd":154,"rain":4.3,"service":false,"inspect":false}
braking {"id":"mac26","state":true,"rb":true,"ready":true,"v":23.285093240437156,"rpm":8403.174202086082,"stage":2,"cam":1,"active":0,"output":0,"shifting":0.004333333333333338,"slip":1.1538243086100124e-10,"accelerating":false,"energy":3.731105701611001,"front":0,"rear":0,"wheel":0.08922128157475138,"angle":0.7301093443922321,"spin":-3.7362128483340062,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.2592402606458857,"rec":54.38507195864713,"lcd":157,"rain":4.3,"service":false,"inspect":false}
ROAD OK
```

### lap

文件 `MAC26/checks/lap.log`

```text
LAP {"prior":0,"hybrid":true,"wheelbase":3.400071,"ticks":8056,"max":{"speed":76.52831612709781,"impact":0,"rpm":12827.992724274623,"boost":349.9999621949822,"harvest":350,"steer":0.12356135024661331},"min":{"energy":0},"lap":64.90546693014896,"best":64.90546693014896,"newCar":64.90546693014896,"rb22":0,"records":["vale-dourado.1997.3134.v2.mac26"],"reset":[0,0,0,0,0],"lock":[-0.3141591146409659,1],"release":[0,0]}
LAP OK
```

### pit

文件 `MAC26/checks/pit.log`

```text
pitPractice {"service":0,"stops":0,"lane":false,"assisted":false,"exit":99,"wheels":[[0,0,0.18096457899994817,false,0],[0,0,0.18096457899994817,false,0],[0,0,0,false,0],[0,0,0,false,0]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
LANE 28.7880346852999 [
  [ 0, 0, 0.18096457899994817, false, 0 ],
  [ 0, 0, 0.18096457899994817, false, 0 ],
  [ 0, 0, 0, false, 0 ],
  [ 0, 0, 0, false, 0 ]
]
SERVICE {"service":1.1166666666666651,"stops":0,"lane":true,"assisted":true,"exit":117.04166666668102,"wheels":[[0.736099771843608,0,0.18096457899994817,true,17],[0.8062636498015929,0,0.18096457899994817,true,17],[0.5962863379390035,0,0,true,17],[0.6729900783236381,0,0,true,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":0,"angle":0,"spin":-5.457419758531367,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
pitReturn {"service":3.4,"stops":1,"lane":true,"assisted":true,"exit":120.16666666668351,"wheels":[[0,0,0.18096457899994817,true,17],[0,0,0.18096457899994817,true,17],[0,0,0,true,17],[0,0,0,true,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":6.612552922611114,"angle":-0.06990731927320365,"spin":-5.8541679417806645,"steering":0.6027748705430181,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0.07103396110387264,"car11":true,"hybrid":true,"load":false}
pitExit {"service":0,"stops":1,"lane":false,"assisted":false,"exit":0.5833333333333337,"wheels":[[0,0,0.18096457899994817,false,17],[0,0,0.18096457899994817,false,17],[0,0,0,false,17],[0,0,0,false,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":2,"speed":26.95098992331857,"angle":0,"spin":-3.7607897459109987,"steering":0,"flap":0,"wing":0,"energy":3.9968409442286372,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
PIT OK
```

### race

文件 `MAC26/checks/race.log`

```text
double {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":1,"helmet":false,"wheel":0,"car11":true,"hybrid":true,"load":false}
INDEPENDENT {"remoteLED":15300,"count":2,"separate":[true,true,true,true,true,true,true,true],"before":[0,0.2612393560478326,-0.17630787193775177,0],"after":[0,0.2612393560478326,-0.17630787193775177,0],"peer":[-1.2164116670453502,4.3,-2.058712048488351,0],"visible":true}
start {"key":"mac26","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":0,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
formation {"key":"mac26","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":6.995447783693663,"angle":0,"spin":-1.3725188831922224,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":0,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
GP OK
```

### entry

文件 `MAC26/checks/entry.log`

```text
Studio 302133 G FRONT WING L TRACK LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Grid 1048349 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Front 925716 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Wing 874766 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Cockpit 737983 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
Dash 609149 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
MirrorL 730973 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
MirrorR 705829 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
Box 701587 REST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE PIT PRACTICE Hold W to drive · A / D to take over
ENTRY OK
```

### detail

文件 `MAC26/checks/detail.log`

```text
FrontLeft [ 'mac26', true, true, 2 ]
FrontRight [ 'mac26', true, true, 2 ]
Left [ 'mac26', true, true, 2 ]
Right [ 'mac26', true, true, 2 ]
Wheel [ 'mac26', true, true, 2 ]
Cockpit [ 'mac26', true, true, 2 ]
Wing [ 'mac26', true, true, 2 ]
RearWing [ 'mac26', true, true, 2 ]
Tail [ 'mac26', true, true, 2 ]
Top [ 'mac26', true, true, 2 ]
PASS detailed MAC-26 / offline
```

### original

文件 `MAC26/checks/original.log`

```text
FrontLeft [ 'mac26', true, true, 2 ]
FrontRight [ 'mac26', true, true, 2 ]
Left [ 'mac26', true, true, 2 ]
Right [ 'mac26', true, true, 2 ]
Wheel [ 'mac26', true, true, 2 ]
Cockpit [ 'mac26', true, true, 2 ]
Wing [ 'mac26', true, true, 2 ]
RearWing [ 'mac26', true, true, 2 ]
Tail [ 'mac26', true, true, 2 ]
Top [ 'mac26', true, true, 2 ]
PASS original GLB / offline
```

### gallery

文件 `MAC26/checks/gallery.log`

```text
GALLERY 1536 30 comparisons 46 full image decodes
GALLERY 390 4 comparisons 0 full image decodes
GALLERY 320 4 comparisons 0 full image decodes
GALLERY OK
```

### pack

文件 `MAC26/checks/pack.log`

```text
cadillac_mac26_detail [ 334138, 543831, 1165206 ] 25661746 bytes 352 draws
```

### bake

文件 `MAC26/checks/bake.log`

```text
cadillac_mac26_detail 1013518 vertices, baking
cadillac_mac26_detail 352 batches
```

### package

文件 `MAC26/checks/package.log`

```text
ZIP OK 294 793354219 15c582c863f79ae6c5a2fa6f09dc71020d1eb4caefaa43770df31ffc25ddbf25
```

### unpack

文件 `MAC26/checks/unpack.log`

```text
UNPACK OK 293 hashes D:\iscas2025\code\Not-F1\MAC26\work\unpacked
```

### zentry

文件 `MAC26/checks/zentry.log`

```text
Studio 302133 G FRONT WING L TRACK LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Grid 1048440 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Front 925750 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Wing 874726 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Cockpit 736975 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
Dash 609329 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
MirrorL 730934 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
MirrorR 706376 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
Box 701679 REST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE PIT PRACTICE Hold W to drive · A / D to take over
ENTRY OK
```

### zgallery

文件 `MAC26/checks/zgallery.log`

```text
GALLERY 1536 30 comparisons 46 full image decodes
GALLERY 390 4 comparisons 0 full image decodes
GALLERY 320 4 comparisons 0 full image decodes
GALLERY OK
```

### zunit

文件 `MAC26/checks/zunit.log`

```text
UNIT {"vertices":1013518,"triangles":[334138,543831,1165206],"draws":352,"images":32,"ao":[38,255],"locked":[["Chassis","gm_cadillac_decals_03",""],["Chassis","Red diode",""],["Chassis","Glass","Mirror L"],["Chassis","Glass","Mirror R"],["Chassis","gm_cadillac_number_11_06",""],["RearFlap","gm_cadillac_decals_03",""],["AeroButton","gm_cadillac_sw_decals_22",""],["LCD","Telemetry","LCD"],["Rack","gm_cadillac_sw_decals_22",""]],"dimensions":{"gm_cadillac_paint_02":[4096,4096],"Woven":[512,512],"gm_cadillac_decals_03":[4096,4096],"gm_cadillac_detail_07":[2048,2048],"gp21_cinture_26":[1024,1024],"generics2_10":[1024,1024],"gm_cadillac_number_11_06":[512,512],"Microfibre":[512,512],"Cheek":[1024,384],"Roundel":[1024,1024],"Band":[2048,304],"Nomex1":[2048,2048],"Carbon":[512,512],"gm_cadillac_steeringwheel_18":[1024,1024],"gm_cadillac_sw_decals_22":[2048,2048],"Glove1":[2048,2048],"Telemetry":[1024,528],"gm_cadillac_wheel_hub_11":[2048,2048],"Slick":[4096,768],"Sidewall":[4096,4096]}}
UNIT OK
```

### zroad

文件 `MAC26/checks/zroad.log`

```text
driver {"id":"mac26","state":true,"rb":true,"ready":true,"v":0,"rpm":3860.078628654562,"stage":1,"cam":0,"active":0,"output":0,"shifting":0,"slip":0,"accelerating":false,"energy":4,"front":0,"rear":0,"wheel":0,"angle":0,"spin":0,"counts":[334138,543831,1165206],"auto":true,"level":2,"brake":0,"rec":0,"lcd":3,"rain":0.10209233100128634,"service":false,"inspect":false}
straight {"id":"mac26","state":true,"rb":true,"ready":true,"v":52.10087692387992,"rpm":12528.857256720736,"stage":4,"cam":1,"active":1,"output":263.3462172971483,"shifting":0,"slip":0.04308614404905306,"accelerating":true,"energy":3.54918731967095,"front":0.12314967873020559,"rear":0.18326,"wheel":0,"angle":0,"spin":-3.8662918453914656,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0,"rec":0,"lcd":114,"rain":0.9440923870198827,"service":false,"inspect":false}
release {"id":"mac26","state":true,"rb":true,"ready":true,"v":53.458304056367645,"rpm":11104.071638318897,"stage":5,"cam":1,"active":1,"output":198.38696559183586,"shifting":0,"slip":0.012742899882160215,"accelerating":false,"energy":3.518608232105685,"front":0.12314967873020559,"rear":0.18326,"wheel":0,"angle":0,"spin":-2.7900423732842285,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0,"rec":0,"lcd":118,"rain":0.4388948223395517,"service":false,"inspect":false}
stop {"id":"mac26","state":true,"rb":true,"ready":true,"v":24.768620190959357,"rpm":7394.771304378877,"stage":3,"cam":1,"active":0,"output":0,"shifting":0,"slip":3.0854179310927924e-10,"accelerating":false,"energy":3.7394636113972672,"front":0,"rear":0,"wheel":0,"angle":0,"spin":-5.071638773211425,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.9999999999999295,"rec":87.75355684215639,"lcd":148,"rain":4.3,"service":false,"inspect":false}
braking {"id":"mac26","state":true,"rb":true,"ready":true,"v":23.25530770755893,"rpm":8404.24288543827,"stage":2,"cam":1,"active":0,"output":0,"shifting":0.004333333333333338,"slip":1.0443072916792874e-10,"accelerating":false,"energy":3.7464104181324576,"front":0,"rear":0,"wheel":0.08921167859734735,"angle":0.7300455365366967,"spin":-4.380236889344384,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.3499377491111415,"rec":72.62301393176989,"lcd":150,"rain":4.3,"service":false,"inspect":false}
ROAD OK
```

### static

文件 `.codex/MAC26/static.log`

```text
python syntax 28
all handoff links OK MAC26
collection MAC-26 · 11 MAC26/MAC26.glb
game markers and no test injections .
all handoff links OK MAC26\work\unpacked\MAC26
collection MAC-26 · 11 MAC26/MAC26.glb
game markers and no test injections MAC26\work\unpacked
parts 1152 rows and pivots OK
Node syntax 16 files OK
PowerShell AST OK
```

### reproduction

文件 `.codex/MAC26/reproduction.log`

```text
ARCHIVE 293 hashes, embedded and on-disk manifest verified
REPRO {'game/groups.json': 'identical bytes', 'checks/blend.json': 'identical bytes', 'checks/geometry.json': 'identical bytes', 'checks/parts.csv': 'identical bytes', 'checks/calibration.json': 'identical bytes', 'checks/axles.json': 'identical bytes', 'checks/seats.json': 'identical bytes', 'checks/asset.json': 'identical bytes', 'checks/lod.json': 'identical bytes', 'checks/clearance.json': 'equivalent JSON', 'checks/maps.json': 'equivalent JSON', 'work/cadillac_mac26_detail.js': 'identical bytes'} textures 55 tangent differences 6 14
ARTIFACTS {"Garage/models/cadillac_mac26.glb": {"bytes": 19634708, "sha256": "cdfd23ddf1d2c0466a776ba4a90729cce5c67f46048418d8ad5a44385d909263"}, "MAC26/work/full.glb": {"bytes": 41598564, "sha256": "53ac923f13fc53571b7086c7941da335ce85703751fda14ed75605abb3c923b9"}, "MAC26/MAC26.blend": {"bytes": 75688951, "sha256": "d4c1c0c2111ca67c30606c6afd1ac5379c49afd763ec392d1c29c42f7c9cac11"}, "MAC26/MAC26.glb": {"bytes": 95873496, "sha256": "b6dddfd949553a4b87a26639cb9f549f8552281dc54405a76bdf4b81844be214"}, "Garage/data/cadillac_mac26_detail.js": {"bytes": 34215812, "sha256": "8bf36e474252f79bdff2ac44488167a7ba365c81ca004bf973eefa50f4c612b0"}, "Play/MAC26.html": {"bytes": 621, "sha256": "c29f734fd702e1b68ca899619c7e389d48fe28d90ec43eb05b7968b442779424"}, "MAC26/index.html": {"bytes": 20412, "sha256": "fe39dddde74b4a570e8dc94c5b30966ca92f815c4372f5d2b3683a2097e3e322"}, "Play/MAC26.zip": {"bytes": 793354219, "sha256": "15c582c863f79ae6c5a2fa6f09dc71020d1eb4caefaa43770df31ffc25ddbf25"}}
```

### images

文件 `.codex/MAC26/images.log`

```text
棚拍 34 min width 2200 max width 4096
实机 14 min width 1920 max width 1920
棚拍对照 24 min width 2304 max width 2304
赛道原图 10 min width 1920 max width 1920
新赛道 10 min width 1920 max width 1920
matched sizes OK
```

### 着色器警告定位

文件 `MAC26/work/shader.log`

```text
GL_WARNING ORIGIN ["#define SHADER_NAME ",false,["   uniform sampler2D zBuffer;","   uniform float nearClip;","   float readZ(vec2 uv){","      float k=nearClip/4600.;","      return nearClip/max(k,1.-texture2D(zBuffer,sceneUV(uv)).r*(1.-k));","   }","   vec3 positionAt(vec2 uv){"],["      for(int i=0;i<3;i++){","      for(int a=0;a<4;a++){"]]
warning THREE.WebGLProgram: Program Info Log: (67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with va
grid {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
INSPECT OK
```

## 构建、渲染和再次导入


<details><summary>parts 完整输出</summary>

### parts

文件 `MAC26/checks/parts.log`

```text
00 0 rear_light_2.009 506 5 -0.656 0.312 -0.529 0.656 0.935 2.537
tex (512, 512) RGB
01 1 gm_cadillac_carbon1 94869 174 -0.889 0.061 -2.9 0.889 1.032 2.546
tex (128, 128) P
02 1 gm_cadillac_carbon1 567 12 -0.023 0.797 1.973 0.021 1.009 2.189
03 2 gm_cadillac_paint 29667 46 -0.899 0.14 -2.897 0.899 1.165 2.529
tex (1024, 1024) RGB
04 3 gm_cadillac_decals 2623 38 -0.89 0.199 -2.878 0.89 1.035 2.448
tex (1024, 1024) RGBA
05 4 gm_cadillac_mirror_left 46 1 -0.671 0.719 -0.529 -0.479 0.771 -0.456
tex (128, 64) RGB
06 5 gm_cadillac_carbon2 9246 13 -0.898 0.14 -2.639 0.898 1.027 1.738
tex (512, 512) P
07 6 gm_cadillac_number_11 88 2 -0.152 0.655 -1.5 0.152 0.815 0.206
tex (512, 512) P
08 7 gm_cadillac_detail 15012 284 -0.7 0.077 -2.646 0.7 1.122 2.534
tex (1024, 1024) RGB
09 8 glass.002 956 3 -0.657 0.683 -0.64 0.657 0.754 -0.492
tex (128, 64) P
10 9 gm_cadillac_mirror_right 46 1 0.479 0.719 -0.529 0.671 0.771 -0.456
tex (128, 64) RGB
11 10 generics2.001 9601 228 -0.671 0.055 -1.667 0.671 1.051 1.446
tex (1024, 1024) RGB
12 11 gm_cadillac_wheel_hub 31656 88 -0.952 0.067 -1.852 0.952 0.581 2.044
tex (1024, 1024) RGB
13 12 discs.010 136 8 -0.811 0.183 -1.739 0.811 0.461 1.928
tex (64, 64) P
14 13 tread_medium.009 13720 4 -0.946 -0.04 -1.957 0.945 0.679 2.15
tex (1024, 1024) RGB
15 14 sidewall.009 5320 8 -0.952 0.006 -1.913 0.952 0.641 2.105
tex (1024, 1024) RGB
16 15 chrome.007 4787 18 -0.146 0.154 -0.493 0.146 0.643 0.161
tex (8, 8) RGB
17 16 black_s.001 72 1 -0.063 0.627 0.133 0.063 0.639 0.163
tex (64, 64) P
18 17 gm_cadillac_carbon4 10349 2 -0.139 0.569 -0.595 0.139 0.71 -0.51
tex (128, 128) P
19 18 gm_cadillac_steeringwheel 15592 90 -0.144 0.538 -0.637 0.144 0.705 -0.504
tex (1024, 1024) RGB
20 19 vehicle_revs_type2 96 1 -0.047 0.692 -0.515 0.047 0.699 -0.515
tex (128, 128) P
21 20 indicator_lights 124 6 -0.056 0.672 -0.515 0.055 0.689 -0.515
tex (64, 64) P
22 21 generic_lcd 72 1 -0.048 0.634 -0.516 0.048 0.689 -0.516
tex (1024, 1024) P
23 22 gm_cadillac_sw_decals 1388 71 -0.135 0.571 -0.549 0.135 0.705 -0.507
tex (1024, 1024) RGBA
24 23 kers_green.006 66 7 -0.031 0.635 -0.515 0.039 0.639 -0.515
tex (64, 64) P
25 24 kers_yellow 55 3 -0.046 0.646 -0.515 -0.043 0.679 -0.515
tex (64, 64) P
26 25 CLEARLED.005 60 15 -0.045 0.692 -0.515 0.045 0.697 -0.515
tex (32, 32) RGBA
27 26 gp21_cinture.006 12760 17 -0.159 0.152 -0.552 0.159 0.633 0.165
tex (1024, 1024) RGB
28 27 driver_color.001 235 3 -0.127 1.096 0.271 0.127 1.139 0.44
tex (64, 64) P
```

</details>

<details><summary>build 完整输出</summary>

### build

文件 `MAC26/checks/build.log`

```text
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Preserved source triangles by primitive: {0: 506, 1: 94869, 2: 567, 3: 29667, 4: 2623, 5: 46, 6: 9246, 7: 88, 8: 15012, 9: 956, 10: 46, 11: 9601, 12: 22900, 16: 4787, 17: 72, 18: 10349, 19: 15592, 20: 96, 21: 124, 23: 1388, 27: 12760, 28: 235}
Building wheels.py
Building brakes.py
Building fittings.py
Panel • ray-cast fasteners 116
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
D:\iscas2025\code\Not-F1\MAC26\source\stage.py:13: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Slate • ambient');s.world.use_nodes=True
D:\iscas2025\code\Not-F1\MAC26\source\stage.py:44: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  flag=b.data.materials.new('Negative fill');flag.use_nodes=True
MAC26 geometry 1107654 3255
Info: Packed 32 file(s)
Info: Saved as "MAC26.blend"
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>export 完整输出</summary>

### export

文件 `MAC26/checks/export.log`

```text
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Preserved source triangles by primitive: {0: 506, 1: 94869, 2: 567, 3: 29667, 4: 2623, 5: 46, 6: 9246, 7: 88, 8: 15012, 9: 956, 10: 46, 11: 9601, 12: 22900, 16: 4787, 17: 72, 18: 10349, 19: 15592, 20: 96, 21: 124, 23: 1388, 27: 12760, 28: 235}
Building wheels.py
Building brakes.py
Building fittings.py
Panel • ray-cast fasteners 116
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
MAC26 geometry 1107654 3255
INFO Draco is available, use library at D:\professional_software\blender\blender.shared\bf_intern_draco_bridge.dll
INFO MeshOptimizer is available, use library at D:\professional_software\blender\blender.shared\bf_intern_meshopt_bridge.dll
12:17:17 | INFO: Starting glTF 2.0 export
12:17:17 | INFO: Extracting primitive: Aero pivot • cap
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Aero pivot • cap.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Aero pivot • recess
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Aero pivot • recess.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Aero pivot • seat
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Aero pivot • seat.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Asymmetric lacquer
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Belt fitting
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Belt fitting.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Composite
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Composite.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Data • gland
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Data • gland.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Data • gland.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Endplate film
12:17:17 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.004
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.005
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.006
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.007
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.008
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.009
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.010
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.011
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.012
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.013
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.014
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.015
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.016
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.017
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.018
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.019
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.020
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.021
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.022
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.023
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.024
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.025
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.026
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.027
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.028
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.029
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.030
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.031
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.032
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.033
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.034
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.035
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.036
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.037
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.038
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.039
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.040
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • emitter.041
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.004
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.005
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.006
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.007
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.008
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.009
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.010
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.011
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.012
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.013
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.014
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.015
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.016
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.017
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.018
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.019
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.020
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.021
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.022
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.023
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.024
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.025
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.026
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.027
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.028
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.029
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.030
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.031
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.032
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.033
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.034
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.035
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.036
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.037
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.038
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.039
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.040
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • lens.041
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.004
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.005
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.006
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.007
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.008
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.009
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.010
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.011
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.012
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.013
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.014
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.015
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.016
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.017
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.018
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.019
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.020
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.021
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.022
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.023
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.024
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.025
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.026
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.027
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.028
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.029
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.030
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.031
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.032
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.033
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.034
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.035
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.036
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.037
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.038
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.039
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.040
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • reflector cup.041
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • waterproof bezel
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • waterproof bezel.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: ERS • waterproof bezel.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust primary
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • Annealed
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • bore
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • Inner wall
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • Lip
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • Pipe
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • Tint
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Exhaust • Weld land
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed actuator fairing
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed actuator fairing.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade L
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade L.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade L.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade L.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade L.004
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade R
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade R.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade R.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade R.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Fixed cascade R.004
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Floor • intake • nose • fixed planes
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.004
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.005
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.006
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.007
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.008
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.009
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.010
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.011
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.012
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.013
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.014
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.015
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.016
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.017
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.018
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.019
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.020
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.021
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.022
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • cap.023
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.001
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.002
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.003
12:17:17 | INFO: Primitives created: 1
12:17:17 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.018
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.019
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.020
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.021
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.022
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • recess.023
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.018
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.019
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.020
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.021
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.022
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • clevis • seat.023
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • journal.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • shaft
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • shaft.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • shaft.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • shaft.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • shaft.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • shaft.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • sleeve
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • sleeve.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • sleeve.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • sleeve.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • sleeve.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • sleeve.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • stop
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • stop.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • stop.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • stop.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • stop.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Front slot • adjuster • stop.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Movable blade L
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Movable blade L.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Movable blade L.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • cap.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • cap.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • recess.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • recess.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • seat.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Blade • fastener • seat.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Movable blade R
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Movable blade R.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Movable blade R.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Hardware
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Harness webbing
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Interior and inserts
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror cover L
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror cover R
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror L
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror R
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror repeater L
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror repeater R
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • EPDM seal L
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • EPDM seal R
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • retainer • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Mirror • shell insert • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Monocoque • sidepods • nose
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Panel locator
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Panel locator.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • cap.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • recess.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • cap • seat.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • sensor lead
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • sensor lead.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • sensor lead.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Pickup • sensor lead.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • cap.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • recess.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Plane • insert • seat.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.018
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.019
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.020
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.021
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.022
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.023
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.024
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.025
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.026
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.027
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.028
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.029
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.030
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.031
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.032
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.033
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.034
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.035
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.036
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.037
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.038
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.039
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.040
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.041
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.042
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.043
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.044
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.045
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.046
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.047
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.048
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.049
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.050
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.051
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.052
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.053
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.054
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.055
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.056
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.057
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.058
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.059
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.060
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.061
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.062
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.063
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.064
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.065
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.066
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.067
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.068
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.069
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.070
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.071
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.072
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.073
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.074
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.075
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.076
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.077
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.078
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.079
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.080
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.081
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.082
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.083
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.084
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.085
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.086
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.087
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.088
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.089
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.090
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.091
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.092
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.093
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.094
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.095
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.096
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.097
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.098
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.099
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.100
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.101
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.102
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.103
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.104
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.105
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.106
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.107
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.108
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.109
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.110
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.111
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.112
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.113
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.114
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • cap.115
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.018
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.019
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.020
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.021
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.022
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.023
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.024
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.025
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.026
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.027
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.028
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.029
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.030
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.031
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.032
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.033
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.034
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.035
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.036
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.037
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.038
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.039
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.040
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.041
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.042
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.043
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.044
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.045
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.046
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.047
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.048
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.049
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.050
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.051
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.052
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.053
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.054
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.055
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.056
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.057
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.058
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.059
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.060
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.061
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.062
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.063
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.064
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.065
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.066
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.067
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.068
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.069
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.070
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.071
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.072
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.073
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.074
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.075
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.076
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.077
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.078
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.079
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.080
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.081
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.082
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.083
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.084
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.085
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.086
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.087
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.088
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.089
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.090
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.091
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.092
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.093
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.094
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.095
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.096
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.097
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.098
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.099
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.100
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.101
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.102
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.103
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.104
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.105
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.106
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.107
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.108
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.109
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.110
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.111
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.112
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.113
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.114
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • recess.115
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.016
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.017
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.018
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.019
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.020
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.021
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.022
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.023
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.024
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.025
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.026
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.027
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.028
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.029
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.030
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.031
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.032
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.033
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.034
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.035
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.036
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.037
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.038
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.039
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.040
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.041
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.042
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.043
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.044
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.045
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.046
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.047
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.048
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.049
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.050
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.051
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.052
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.053
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.054
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.055
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.056
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.057
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.058
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.059
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.060
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.061
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.062
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.063
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.064
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.065
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.066
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.067
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.068
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.069
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.070
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.071
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.072
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.073
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.074
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.075
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.076
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.077
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.078
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.079
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.080
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.081
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.082
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.083
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.084
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.085
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.086
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.087
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.088
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.089
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.090
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.091
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.092
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.093
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.094
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.095
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.096
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.097
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.098
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.099
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.100
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.101
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.102
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.103
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.104
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.105
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.106
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.107
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.108
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.109
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.110
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.111
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.112
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.113
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.114
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quarter turn • seat.115
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.006
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.007
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.008
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.009
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.010
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.011
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.012
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.013
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.014
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Quick release • spline.015
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Race number 11
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rain housing • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear endplate and lower wing
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear endplate and lower wing.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear endplate and lower wing.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear hinge • ferrule
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear hinge • ferrule.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Aft sponsor film
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear upper aerofoils
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear upper aerofoils.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Rear upper aerofoils.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • cap
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • cap.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • cap.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • cap.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • cap.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • cap.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • recess
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • recess.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • recess.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • recess.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • recess.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • recess.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • seat
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • seat.001
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • seat.002
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • seat.003
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • seat.004
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Tail • insert • seat.005
12:17:18 | INFO: Primitives created: 1
12:17:18 | INFO: Extracting primitive: Cockpit • padded cheek
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • padded cheek.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch cap.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • switch.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • welt
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Cockpit • welt.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Footwell • heel stop
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Footwell • heel stop.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • upper anchor
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • upper anchor.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.008
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.009
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.010
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.011
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.012
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.013
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.014
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.015
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.016
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.017
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.018
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.019
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.020
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.021
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.022
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.023
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.024
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.025
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.026
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.027
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.028
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.029
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.030
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.031
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.032
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.033
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.034
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.035
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.036
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.037
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.038
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.039
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.040
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.041
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.042
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.043
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.044
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.045
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.046
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.047
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.048
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.049
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.050
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.051
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.052
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.053
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.054
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.055
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.056
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.057
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.058
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.059
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.060
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.061
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.062
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Headrest • stitch.063
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • clevis
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • clevis.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • clevis.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • clevis.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • pivot pin
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • pivot pin.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.008
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.009
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • lever
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • tread
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.010
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.011
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.012
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.013
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.014
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.015
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.016
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.017
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.018
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • grip.019
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • lever.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pedal • tread.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Boot • grip sole
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Boot • padded cuff
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Boot • toe box
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Boot • grip sole.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Boot • padded cuff.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Boot • toe box.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Chin • slot.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • clasp • cap
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • clasp • cap.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • clasp • recess
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • clasp • recess.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • clasp • seat
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • clasp • seat.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet chin vent
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet chin vent.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet chin vent.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet chin vent.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet chin vent.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet chin vent.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet crown
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • 11 cheek
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • 11 cheek.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • cheek flash.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • crown piping
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • crown piping.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • crown piping.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • inlet
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • inlet.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • inlet.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • inlet.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • inlet.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • inlet.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • number 11
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • rear spoiler mount
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • rear spoiler mount.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • restraint tether
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • restraint tether.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • shell
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • shell.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • shell.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • shell.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • shell.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • shell.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • spoiler
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • swept livery
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • swept livery.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • swept livery.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • swept livery.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • swept livery.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Helmet • swept livery.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pivot screw
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Pivot screw.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Top • centre
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor pivot
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor pivot.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor rubber
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • brow
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • cap
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • cap.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • edge
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • edge.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • iridium
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • post cap
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • post cap.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • recess
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • recess.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • seat
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • seat.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • tear-off post
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Visor • tear-off post.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Driver • flared gauntlet and wrist print
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Driver • Nomex suit and elbow
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • overlock seam
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • overlock seam.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Driver • flared gauntlet and wrist print.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Driver • Nomex suit and elbow.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • overlock seam.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • overlock seam.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Glove • rolled binding.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.006
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.007
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.008
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.009
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.010
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.011
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.012
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • kneecap pleats.013
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • quilted knee and shin
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • quilted knee and shin.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • trouser braid
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • trouser braid.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • trouser braid.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • trouser braid.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • trouser braid.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Suit • trouser braid.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • collar
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: HANS • collar.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • adjustment tail
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • adjustment tail.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • back stitch
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • back stitch.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • back stitch.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • back stitch.003
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • back stitch.004
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • back stitch.005
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • lock stitch
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • lock stitch.001
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • lock stitch.002
12:17:19 | INFO: Primitives created: 1
12:17:19 | INFO: Extracting primitive: Harness • lock stitch.003
12:17:19 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • pull tab
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • pull tab.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.004
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.005
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.006
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • selvage.007
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • shoulder web
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • shoulder web.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.004
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.005
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.006
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Harness • top stitch.007
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Neck seal
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • bridge
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • bridge.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • bridge.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • bridge.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.004
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.005
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.006
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.007
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.008
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.009
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.010
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.011
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.012
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.013
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.014
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.015
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.016
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • knurl.017
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • pin
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • pin.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • pin.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • pin.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • rail
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • rail.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • rail.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • rail.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • roller
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Shoulder adjuster • roller.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Suit • torso
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Multifunction controls.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Switch legends.001
12:17:20 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • cap
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • cap.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • cap.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • recess
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • recess.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • recess.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • seat
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • seat.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • boss • seat.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • dial
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • dial.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • dial.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • index
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • index.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • index.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.004
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.005
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.006
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.007
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.008
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.009
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.010
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.011
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.012
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.013
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.014
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.015
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.016
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.017
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.018
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.019
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.020
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.021
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.022
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.023
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.024
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.025
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.026
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.027
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.028
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.029
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.030
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.031
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.032
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.033
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.034
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.035
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.036
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.037
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.038
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.039
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.040
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.041
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.042
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.043
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.044
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.045
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.046
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Encoder • knurl.047
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Flag light
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Flag light.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Flag light.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Flag light.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Flag light.004
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Flag light.005
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Racing glove L
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Racing glove R
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Grip L
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Grip R
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Indicator bed
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Indicator bed.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Dashboard • LCD
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • cap
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • cap.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • cap.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • cap.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • recess
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • recess.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • recess.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • recess.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • seat
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • seat.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • seat.002
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: LCD • fixing • seat.003
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Lower clutch L
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Lower clutch R
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Multifunction controls
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • journal • cap
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • journal • cap.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • journal • recess
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • journal • recess.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • journal • seat
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • journal • seat.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • pin
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • pin.001
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • shoulder
12:17:20 | INFO: Primitives created: 1
12:17:20 | INFO: Extracting primitive: Paddle • shoulder.001
12:17:20 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Gear • carbon blade
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Gear • carbon blade.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Paddle • grip ridge.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Quick release • collar
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Quick release • collar.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Quick release • collar.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Shift LED • baffle.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Switch legends
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wheel carbon plate
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • cap.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • cap.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • cap.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • cap.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • recess.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • recess.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • recess.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • recess.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • recess.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • seat.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • seat.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Seat • seat.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sensor • heat shrink
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sensor • heat shrink.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sensor • heat shrink.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sensor • heat shrink.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sensor • heat shrink.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sensor • heat shrink.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Sponsor film
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • cap.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • recess.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • inboard • seat.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Suspension • joint seat.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: T camera
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: T-camera • optical cell
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: T-camera • optical cell.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: T-camera • optical cell.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Tail optic
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.015
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.016
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.017
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.018
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.019
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.020
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.021
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.022
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.023
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.024
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.025
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.026
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.027
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.028
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.029
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.030
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.031
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.032
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.033
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.034
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.035
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.036
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.037
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.038
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.039
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.040
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.041
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.042
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.043
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.044
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.045
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.046
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.047
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.048
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.049
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.050
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.051
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.052
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.053
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.054
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.055
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.056
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.057
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.058
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.059
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.060
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.061
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.062
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.063
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.064
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.065
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.066
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.067
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.068
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.069
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.070
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.071
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.072
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.073
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.074
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.075
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.076
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.077
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.078
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.079
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.080
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.081
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.082
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.083
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.084
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.085
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.086
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.087
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.088
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.089
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.090
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.091
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.092
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.093
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.094
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.095
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.096
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.097
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.098
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.099
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.100
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.101
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.102
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.103
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.104
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.105
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.106
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.107
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.108
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.109
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.110
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.111
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.112
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.113
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.114
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.115
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.116
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.117
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.118
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.119
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.120
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.121
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.122
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.123
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.124
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.125
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.126
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.127
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.128
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.129
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.130
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.131
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.132
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.133
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.134
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.135
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.136
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.137
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.138
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.139
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.140
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.141
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.142
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.143
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.144
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.145
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.146
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.147
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.148
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.149
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.150
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.151
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.152
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.153
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.154
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.155
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.156
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.157
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.158
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.159
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.160
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.161
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.162
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.163
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.164
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.165
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.166
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.167
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.168
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.169
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.170
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.171
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.172
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.173
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.174
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.175
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.176
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.177
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.178
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.179
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.180
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.181
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.182
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.183
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.184
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • ripple.185
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • weld bead
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: TIG • weld bead.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.015
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.016
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.017
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.018
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.019
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.020
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.021
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.022
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • emitter.023
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.015
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.016
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.017
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.018
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.019
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.020
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.021
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.022
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • gasket.023
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.015
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.016
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.017
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.018
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.019
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.020
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.021
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.022
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Vertical lamp • optic.023
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wheel • braided bus
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wheel • braided bus.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wheel • braided bus.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Windscreen
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone FL.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone FL.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone FR
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone FR.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone FR.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RL.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RL.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RL.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RR
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RR.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RR.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Wishbone RR.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bearing • seal FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bearing • spindle
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Brake temperature • loom
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Brake • carbon backing FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • cap.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • cap.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • cap.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • cap.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • recess.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • recess.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • recess.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • recess.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • recess.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • seat.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • seat.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed port • seat.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bleed.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • brake line
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bridge
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bridge.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • bridge.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • cooling fin.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • ferrule
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • ferrule.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • machined bridge FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • shoulder
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • shoulder.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • tie
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Caliper • tie.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • cap.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • recess.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct rivet • seat.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Duct • radial guide.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Friction pad
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Friction pad.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • bore.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • cap.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • recess.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • recess.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Piston • seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Axle • continuous thread FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Axle • dark bore FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Axle • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Axle • through bore FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Bell • vane.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Anodised locking face FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Diamond cut • edge FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Drive seat FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Hub witness FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Inboard rim seat FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Inner barrel • rib FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Inner barrel • rib FL.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • cap
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • cap.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • cap.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • recess
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • recess.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • recess.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • seat
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • seat.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Key • seat.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • drive tooth.015
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.001
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.002
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.003
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.004
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.005
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.006
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.007
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.008
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.009
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.010
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.011
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.012
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.013
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.014
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Nut • relief.015
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: Open spokes FL
12:17:21 | INFO: Primitives created: 1
12:17:21 | INFO: Extracting primitive: P Zero • tread FL
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Pearl ring FL
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Pearl • fine edge FL
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • cap
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • cap.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • cap.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • cap.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • cap.004
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • recess
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • recess.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • recess.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • recess.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • recess.004
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • seat
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • seat.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • seat.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • seat.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Rim • quarter turn • seat.004
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Safety key
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Safety key.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Safety key.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Sealing bead FL
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • cap
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • cap.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • cap.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • cap.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • cap.004
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • recess
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • recess.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • recess.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • recess.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • recess.004
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • seat
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • seat.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • seat.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • seat.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Spoke • insert • seat.004
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Titanium spline socket FL
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: TPMS • rubber gland
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Tyre • mould rib FL
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Tyre • mould rib FL.001
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Tyre • mould rib FL.002
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Tyre • mould rib FL.003
12:17:22 | INFO: Primitives created: 1
12:17:22 | INFO: Extracting primitive: Tyre • sidewall inner FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • sidewall outer FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • hex cap
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • threaded stem
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FL.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FL.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FL.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • helical thread FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Latch • pin
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Latch • pin.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Latch • pin.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Matrix • 1008 drilled ports FL
12:17:23 | INFO: Primitives created: 2
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • seat.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • bell FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • friction ring FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • friction ring FL.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept edge FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept edge FL.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept edge FL.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept edge FL.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept edge FL.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • swept groove FL.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor • ventilation vanes FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Secondary safety spring
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Secondary safety spring.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Secondary safety spring.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Splined tube FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spring • retainer
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spring • retainer.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spring • retainer.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Thermocouple • crimp
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Thermocouple • crimp.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Carbon duct and drum FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Turning vane FL
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • cap
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • cap.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • cap.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • cap.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • recess
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • recess.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • recess.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • recess.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • seat
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • seat.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • seat.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Upright • joint • seat.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bearing • seal FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bearing • spindle.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Brake temperature • loom.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Brake • carbon backing FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • cap.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • cap.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • cap.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • cap.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • cap.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • cap.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • recess.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • recess.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • recess.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • recess.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • recess.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • recess.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • seat.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • seat.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • seat.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • seat.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • seat.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed port • seat.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bleed.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • brake line.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bridge.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bridge.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • bridge.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cap.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cap.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.018
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.019
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.020
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.021
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.022
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • cooling fin.023
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • ferrule.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • ferrule.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • machined bridge FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • shoulder.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • shoulder.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • tie.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Caliper • tie.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.020
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.021
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.022
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.023
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • cap.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.020
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.021
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.022
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.023
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • recess.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.020
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.021
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.022
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.023
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct rivet • seat.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.020
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.021
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.022
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.023
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Duct • radial guide.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Friction pad.004
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Friction pad.005
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • bore.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • cap.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • cap.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • cap.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • recess.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • recess.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • recess.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • seat.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • seat.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Piston • seat.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Axle • continuous thread FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Axle • dark bore FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Axle • recess.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Axle • through bore FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Bell • vane.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Anodised locking face FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Diamond cut • edge FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive seat FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub witness FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Inboard rim seat FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Inner barrel • rib FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Inner barrel • rib FR.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • cap.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • cap.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • cap.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • recess.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • recess.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • recess.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • seat.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • seat.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Key • seat.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.036
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.037
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.038
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.039
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.040
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.041
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.042
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.043
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.044
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.045
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.046
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • drive tooth.047
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.036
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.037
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.038
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.039
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.040
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.041
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.042
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.043
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.044
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.045
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.046
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Nut • relief.047
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Open spokes FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: P Zero • tread FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Pearl ring FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Pearl • fine edge FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • cap.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • cap.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • cap.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • cap.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • cap.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • recess.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • recess.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • recess.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • recess.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • recess.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • seat.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • seat.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • seat.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • seat.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rim • quarter turn • seat.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Safety key.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Safety key.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Safety key.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Sealing bead FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • cap.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • cap.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • cap.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • cap.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • cap.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • recess.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • recess.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • recess.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • recess.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • recess.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • seat.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • seat.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • seat.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • seat.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Spoke • insert • seat.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Titanium spline socket FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: TPMS • rubber gland.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • mould rib FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • mould rib FR.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • mould rib FR.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • mould rib FR.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • sidewall inner FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Tyre • sidewall outer FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.009
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.010
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • grip.011
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • hex cap.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Valve • threaded stem.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • foot.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • pin.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.012
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.013
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.014
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.015
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.016
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Drive stud • socket.017
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive bush.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • drive tab.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • heat shield.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FR.001
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FR.002
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • step FR.003
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hat • torx.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • helical thread FR
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.036
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.037
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.038
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.039
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.040
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.041
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.042
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.043
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.044
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.045
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.046
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Hub • serration.047
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Latch • pin.006
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Latch • pin.007
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Latch • pin.008
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Matrix • 1008 drilled ports FR
12:17:23 | INFO: Primitives created: 2
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.031
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.032
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.033
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.034
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • cap.035
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.024
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.025
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.026
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.027
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.028
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.029
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.030
12:17:23 | INFO: Primitives created: 1
12:17:23 | INFO: Extracting primitive: Rotor bobbin • recess.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.032
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.033
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.034
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.035
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.024
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.025
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.026
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.027
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.028
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.029
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.032
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.033
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.034
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.035
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • bell FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • friction ring FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • friction ring FR.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge FR.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge FR.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge FR.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge FR.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove FR.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • ventilation vanes FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Secondary safety spring.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Secondary safety spring.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Secondary safety spring.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Splined tube FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spring • retainer.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spring • retainer.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spring • retainer.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Thermocouple • crimp.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Thermocouple • crimp.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Carbon duct and drum FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Turning vane FR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bearing • seal RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bearing • spindle.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Brake temperature • loom.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Brake • carbon backing RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • brake line.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bridge.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bridge.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bridge.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cap.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cap.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • ferrule.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • ferrule.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • machined bridge RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • shoulder.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • shoulder.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • tie.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • tie.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Friction pad.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Friction pad.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • cap.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • cap.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • cap.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • recess.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • recess.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • recess.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • seat.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • seat.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • seat.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • continuous thread RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • dark bore RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • recess.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • through bore RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Anodised locking face RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Diamond cut • edge RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive seat RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub witness RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Inboard rim seat RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Inner barrel • rib RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Inner barrel • rib RL.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • cap.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • cap.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • cap.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • recess.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • recess.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • recess.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • seat.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • seat.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • seat.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.024
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.025
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.026
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.027
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.028
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.029
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.024
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.025
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.026
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.027
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.028
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.029
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Open spokes RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: P Zero • tread RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Pearl ring RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Pearl • fine edge RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Safety key.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Safety key.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Safety key.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Sealing bead RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Titanium spline socket RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: TPMS • rubber gland.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RL.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RL.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RL.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • sidewall inner RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • sidewall outer RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • hex cap.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • threaded stem.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.008
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • heat shield.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • step RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • step RL.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • step RL.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • step RL.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • torx.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • helical thread RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.024
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.025
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.026
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.027
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.028
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.029
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub • serration.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Latch • pin.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Latch • pin.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Latch • pin.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Matrix • 864 drilled ports RL
12:17:24 | INFO: Primitives created: 2
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • cap.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • recess.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor bobbin • seat.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • bell RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • friction ring RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • friction ring RL.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge RL.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge RL.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge RL.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept edge RL.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • swept groove RL.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rotor • ventilation vanes RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Secondary safety spring.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Secondary safety spring.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Secondary safety spring.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Splined tube RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spring • retainer.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spring • retainer.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spring • retainer.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Thermocouple • crimp.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Thermocouple • crimp.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Carbon duct and drum RL
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • cap.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • recess.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.004
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.005
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Upright • joint • seat.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bearing • seal RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bearing • spindle.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Brake temperature • loom.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Brake • carbon backing RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • cap.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • recess.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed port • seat.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bleed.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • brake line.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bridge.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bridge.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • bridge.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cap.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cap.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.024
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.025
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.026
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.027
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.028
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.029
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • cooling fin.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • ferrule.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • ferrule.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • machined bridge RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • shoulder.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • shoulder.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • tie.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Caliper • tie.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.032
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.033
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.034
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.035
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • cap.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.032
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.033
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.034
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.035
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • recess.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.032
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.033
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.034
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.035
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct rivet • seat.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.030
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.031
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.032
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.033
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.034
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.035
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Duct • radial guide.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Friction pad.006
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Friction pad.007
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.040
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.041
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.042
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.043
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.044
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.045
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.046
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • bore.047
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • cap.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • cap.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • cap.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • recess.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • recess.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • recess.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • seat.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • seat.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Piston • seat.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • continuous thread RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • dark bore RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • recess.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Axle • through bore RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.040
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.041
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.042
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.043
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.044
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.045
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.046
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Bell • vane.047
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Anodised locking face RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Diamond cut • edge RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive seat RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hub witness RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Inboard rim seat RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Inner barrel • rib RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Inner barrel • rib RR.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • cap.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • cap.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • cap.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • recess.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • recess.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • recess.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • seat.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • seat.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Key • seat.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.048
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.049
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.050
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.051
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.052
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.053
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.054
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.055
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.056
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.057
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.058
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.059
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.060
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.061
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.062
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • drive tooth.063
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.048
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.049
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.050
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.051
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.052
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.053
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.054
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.055
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.056
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.057
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.058
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.059
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.060
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.061
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.062
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Nut • relief.063
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Open spokes RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: P Zero • tread RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Pearl ring RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Pearl • fine edge RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • cap.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • recess.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Rim • quarter turn • seat.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Safety key.009
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Safety key.010
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Safety key.011
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Sealing bead RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • cap.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • recess.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.016
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.017
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Spoke • insert • seat.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Titanium spline socket RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: TPMS • rubber gland.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RR.001
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RR.002
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • mould rib RR.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • sidewall inner RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Tyre • sidewall outer RR
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.012
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.013
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.014
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • grip.015
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • hex cap.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Valve • threaded stem.003
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • foot.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • pin.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.018
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.019
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.020
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.021
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.022
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Drive stud • socket.023
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.040
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.041
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.042
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.043
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.044
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.045
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.046
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive bush.047
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.036
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.037
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.038
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.039
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.040
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.041
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.042
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.043
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.044
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.045
12:17:24 | INFO: Primitives created: 1
12:17:24 | INFO: Extracting primitive: Hat • drive tab.046
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • drive tab.047
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.036
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.037
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.038
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.039
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.040
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.041
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.042
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.043
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.044
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.045
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.046
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • heat shield.047
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • step RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • step RR.001
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • step RR.002
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • step RR.003
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.036
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.037
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.038
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.039
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.040
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.041
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.042
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.043
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.044
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.045
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.046
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hat • torx.047
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • helical thread RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.048
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.049
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.050
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.051
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.052
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.053
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.054
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.055
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.056
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.057
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.058
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.059
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.060
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.061
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.062
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Hub • serration.063
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Latch • pin.009
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Latch • pin.010
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Latch • pin.011
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Matrix • 864 drilled ports RR
12:17:25 | INFO: Primitives created: 2
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.036
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.037
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.038
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.039
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.040
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.041
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.042
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.043
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.044
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.045
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.046
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • cap.047
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.036
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.037
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.038
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.039
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.040
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.041
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.042
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.043
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.044
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.045
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.046
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • recess.047
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.036
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.037
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.038
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.039
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.040
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.041
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.042
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.043
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.044
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.045
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.046
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor bobbin • seat.047
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • bell RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • friction ring RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • friction ring RR.001
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept edge RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept edge RR.001
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept edge RR.002
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept edge RR.003
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept edge RR.004
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.001
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.002
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.003
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.004
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.005
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.006
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • swept groove RR.007
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Rotor • ventilation vanes RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Secondary safety spring.009
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Secondary safety spring.010
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Secondary safety spring.011
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Splined tube RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Spring • retainer.009
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Spring • retainer.010
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Spring • retainer.011
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Thermocouple • crimp.006
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Thermocouple • crimp.007
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Carbon duct and drum RR
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • cap.011
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • cap.012
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • cap.013
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • recess.011
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • recess.012
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • recess.013
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • seat.011
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • seat.012
12:17:25 | INFO: Primitives created: 1
12:17:25 | INFO: Extracting primitive: Upright • joint • seat.013
12:17:25 | INFO: Primitives created: 1
12:17:29 | INFO: Finished glTF 2.0 export in 12.795910596847534 s

Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>before 完整输出</summary>

### before

文件 `MAC26/checks/before.log`

```text
11:22:22 | INFO: Data are loaded, start creating Blender stuff
11:22:22 | INFO: Blender create Mesh node Object_0
11:22:22 | INFO: Blender create Mesh node Object_1
11:22:22 | INFO: Blender create Mesh node Object_2
11:22:22 | INFO: Blender create Mesh node Object_3
11:22:22 | INFO: Blender create Mesh node Object_4
11:22:22 | INFO: Blender create Mesh node Object_5
11:22:22 | INFO: Blender create Mesh node Object_6
11:22:22 | INFO: Blender create Mesh node Object_7
11:22:22 | INFO: Blender create Mesh node Object_8
11:22:22 | INFO: Blender create Mesh node Object_9
11:22:22 | INFO: Blender create Mesh node Object_10
11:22:22 | INFO: Blender create Mesh node Object_11
11:22:22 | INFO: Blender create Mesh node Object_12
11:22:22 | INFO: Blender create Mesh node Object_13
11:22:22 | INFO: Blender create Mesh node Object_14
11:22:22 | INFO: Blender create Mesh node Object_15
11:22:22 | INFO: Blender create Mesh node Object_16
11:22:22 | INFO: Blender create Mesh node Object_17
11:22:22 | INFO: Blender create Mesh node Object_18
11:22:22 | INFO: Blender create Mesh node Object_19
11:22:22 | INFO: Blender create Mesh node Object_20
11:22:22 | INFO: Blender create Mesh node Object_21
11:22:22 | INFO: Blender create Mesh node Object_22
11:22:22 | INFO: Blender create Mesh node Object_23
11:22:22 | INFO: Blender create Mesh node Object_24
11:22:22 | INFO: Blender create Mesh node Object_25
11:22:22 | INFO: Blender create Mesh node Object_26
11:22:22 | INFO: Blender create Mesh node Object_27
11:22:22 | INFO: Blender create Mesh node Object_28
11:22:22 | INFO: glTF import finished in 0.50s
00:02.406  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX NVIDIA GeForce RTX 4060
studio.py:11: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
studio.py:13: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
00:14.187  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeHero.jpg'
00:24.562  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeRight.jpg'
00:35.500  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeWheel.jpg'
00:46.875  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeCockpit.jpg'
00:57.891  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeTail.jpg'
01:08.047  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeLeftSide.jpg'
01:18.203  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeRightSide.jpg'
01:28.594  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeTop.jpg'
01:39.578  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeNose.jpg'
01:50.312  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeRearWing.jpg'
02:01.812  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeFlank.jpg'
02:12.969  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\BeforeHub.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>after 完整输出</summary>

### after

文件 `MAC26/checks/after.log`

```text
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Preserved source triangles by primitive: {0: 506, 1: 94869, 2: 567, 3: 29667, 4: 2623, 5: 46, 6: 9246, 7: 88, 8: 15012, 9: 956, 10: 46, 11: 9601, 12: 22900, 16: 4787, 17: 72, 18: 10349, 19: 15592, 20: 96, 21: 124, 23: 1388, 27: 12760, 28: 235}
Building wheels.py
Building brakes.py
Building fittings.py
Panel • ray-cast fasteners 116
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
00:09.125  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
MAC26 geometry 1107654 3255
Cycles OPTIX NVIDIA GeForce RTX 4060
D:\iscas2025\code\Not-F1\MAC26\source\studio.py:11: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
D:\iscas2025\code\Not-F1\MAC26\source\studio.py:13: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
00:37.906  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterHero.jpg'
01:13.531  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterRight.jpg'
01:42.188  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterWheel.jpg'
02:11.500  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterCockpit.jpg'
02:45.641  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterTail.jpg'
03:14.531  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterLeftSide.jpg'
03:36.594  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterRightSide.jpg'
03:54.719  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterTop.jpg'
04:36.125  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterNose.jpg'
05:06.219  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterRearWing.jpg'
05:25.406  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterFlank.jpg'
06:02.891  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\AfterHub.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>beauty 完整输出</summary>

### beauty

文件 `MAC26/checks/beauty.log`

```text
00:00.515  blend            | Read blend: "D:\iscas2025\code\Not-F1\MAC26\MAC26.blend"
00:04.000  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX NVIDIA GeForce RTX 4060
01:07.422  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Hero.png'
02:24.656  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Right.png'
02:51.078  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Port.png'
03:35.015  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Starboard.png'
04:00.047  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Ground.png'
04:20.437  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Front.png'
05:03.765  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Rear.png'
05:31.422  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Rain.png'
05:58.281  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Inlet.png'
06:28.750  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Carbon.png'
06:55.390  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Rim.png'
07:33.422  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\WheelNut.png'
08:03.828  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Service.png'
08:37.734  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Disc.png'
09:25.656  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Driver.png'
09:52.547  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Lid.png'
10:28.609  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Halo.png'
10:55.000  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Exhaust.png'
11:17.890  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Release.png'
11:51.015  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\HeadOn.png'
12:19.844  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\TopDeck.png'
12:57.906  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Tail.png'
13:29.640  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Suspension.png'
14:09.219  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Spine.png'
14:39.297  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\FrontLock.png'
15:04.062  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Paddle.png'
15:23.562  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Belt.png'
16:00.781  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Linkage.png'
16:41.656  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\Brake.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>active 完整输出</summary>

### active

文件 `MAC26/checks/active.log`

```text
00:00.469  blend            | Read blend: "D:\iscas2025\code\Not-F1\MAC26\MAC26.blend"
00:05.500  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX NVIDIA GeForce RTX 4060
00:41.922  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\ActiveRelease.png'
01:18.219  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\ActiveLinkage.png'
02:03.312  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\ActiveRear.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>turn 完整输出</summary>

### turn

文件 `MAC26/checks/turn.log`

```text
00:00.500  blend            | Read blend: "D:\iscas2025\code\Not-F1\MAC26\MAC26.blend"
00:03.296  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX NVIDIA GeForce RTX 4060
01:29.953  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\TurnDriver.png'
02:21.484  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\previews\TurnRim.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>remastered 完整输出</summary>

### remastered

文件 `MAC26/checks/remastered.log`

```text
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\MAC26\source\build.py:65: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Preserved source triangles by primitive: {0: 506, 1: 94869, 2: 567, 3: 29667, 4: 2623, 5: 46, 6: 9246, 7: 88, 8: 15012, 9: 956, 10: 46, 11: 9601, 12: 22900, 16: 4787, 17: 72, 18: 10349, 19: 15592, 20: 96, 21: 124, 23: 1388, 27: 12760, 28: 235}
Building wheels.py
Building brakes.py
Building fittings.py
Panel • ray-cast fasteners 116
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
00:12.375  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
MAC26 geometry 1107654 3255
Cycles OPTIX NVIDIA GeForce RTX 4060
D:\iscas2025\code\Not-F1\MAC26\source\studio.py:11: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
D:\iscas2025\code\Not-F1\MAC26\source\studio.py:13: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
00:23.203  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\reference\RemasteredHero.jpg'
00:29.547  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\reference\RemasteredRight.jpg'
00:35.922  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\reference\RemasteredWheel.jpg'
00:47.422  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\reference\RemasteredCockpit.jpg'
00:56.984  render           | Saved: 'D:\iscas2025\code\Not-F1\MAC26\reference\RemasteredTail.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

<details><summary>zblend 完整输出</summary>

### zblend

文件 `MAC26/checks/zblend.log`

```text
00:00.656  blend            | Read blend: "D:\iscas2025\code\Not-F1\MAC26\work\unpacked\MAC26\MAC26.blend"
UNPACKED_BLEND 32 embedded textures, 4 wheel removals, steering and flaps OK
12:42:14 | INFO: Data are loaded, start creating Blender stuff
12:42:14 | INFO: Blender create Mesh node Aero pivot • cap
12:42:14 | INFO: Blender create Mesh node Aero pivot • cap.001
12:42:14 | INFO: Blender create Mesh node Aero pivot • recess
12:42:14 | INFO: Blender create Mesh node Aero pivot • recess.001
12:42:14 | INFO: Blender create Mesh node Aero pivot • seat
12:42:14 | INFO: Blender create Mesh node Aero pivot • seat.001
12:42:14 | INFO: Blender create Mesh node Asymmetric lacquer
12:42:14 | INFO: Blender create Mesh node Belt fitting
12:42:14 | INFO: Blender create Mesh node Belt fitting.001
12:42:14 | INFO: Blender create Mesh node Composite
12:42:14 | INFO: Blender create Mesh node Composite.001
12:42:14 | INFO: Blender create Mesh node Data • gland
12:42:14 | INFO: Blender create Mesh node Data • gland.001
12:42:14 | INFO: Blender create Mesh node Data • gland.002
12:42:14 | INFO: Blender create Mesh node Endplate film
12:42:14 | INFO: Blender create Mesh node ERS • emitter
12:42:14 | INFO: Blender create Mesh node ERS • emitter.001
12:42:14 | INFO: Blender create Mesh node ERS • emitter.002
12:42:14 | INFO: Blender create Mesh node ERS • emitter.003
12:42:14 | INFO: Blender create Mesh node ERS • emitter.004
12:42:14 | INFO: Blender create Mesh node ERS • emitter.005
12:42:14 | INFO: Blender create Mesh node ERS • emitter.006
12:42:14 | INFO: Blender create Mesh node ERS • emitter.007
12:42:14 | INFO: Blender create Mesh node ERS • emitter.008
12:42:14 | INFO: Blender create Mesh node ERS • emitter.009
12:42:14 | INFO: Blender create Mesh node ERS • emitter.010
12:42:14 | INFO: Blender create Mesh node ERS • emitter.011
12:42:14 | INFO: Blender create Mesh node ERS • emitter.012
12:42:14 | INFO: Blender create Mesh node ERS • emitter.013
12:42:14 | INFO: Blender create Mesh node ERS • emitter.014
12:42:14 | INFO: Blender create Mesh node ERS • emitter.015
12:42:14 | INFO: Blender create Mesh node ERS • emitter.016
12:42:14 | INFO: Blender create Mesh node ERS • emitter.017
12:42:14 | INFO: Blender create Mesh node ERS • emitter.018
12:42:14 | INFO: Blender create Mesh node ERS • emitter.019
12:42:14 | INFO: Blender create Mesh node ERS • emitter.020
12:42:14 | INFO: Blender create Mesh node ERS • emitter.021
12:42:14 | INFO: Blender create Mesh node ERS • emitter.022
12:42:14 | INFO: Blender create Mesh node ERS • emitter.023
12:42:14 | INFO: Blender create Mesh node ERS • emitter.024
12:42:14 | INFO: Blender create Mesh node ERS • emitter.025
12:42:14 | INFO: Blender create Mesh node ERS • emitter.026
12:42:14 | INFO: Blender create Mesh node ERS • emitter.027
12:42:14 | INFO: Blender create Mesh node ERS • emitter.028
12:42:14 | INFO: Blender create Mesh node ERS • emitter.029
12:42:14 | INFO: Blender create Mesh node ERS • emitter.030
12:42:14 | INFO: Blender create Mesh node ERS • emitter.031
12:42:14 | INFO: Blender create Mesh node ERS • emitter.032
12:42:14 | INFO: Blender create Mesh node ERS • emitter.033
12:42:14 | INFO: Blender create Mesh node ERS • emitter.034
12:42:14 | INFO: Blender create Mesh node ERS • emitter.035
12:42:14 | INFO: Blender create Mesh node ERS • emitter.036
12:42:14 | INFO: Blender create Mesh node ERS • emitter.037
12:42:14 | INFO: Blender create Mesh node ERS • emitter.038
12:42:14 | INFO: Blender create Mesh node ERS • emitter.039
12:42:14 | INFO: Blender create Mesh node ERS • emitter.040
12:42:14 | INFO: Blender create Mesh node ERS • emitter.041
12:42:14 | INFO: Blender create Mesh node ERS • lens
12:42:14 | INFO: Blender create Mesh node ERS • lens.001
12:42:14 | INFO: Blender create Mesh node ERS • lens.002
12:42:14 | INFO: Blender create Mesh node ERS • lens.003
12:42:14 | INFO: Blender create Mesh node ERS • lens.004
12:42:14 | INFO: Blender create Mesh node ERS • lens.005
12:42:14 | INFO: Blender create Mesh node ERS • lens.006
12:42:14 | INFO: Blender create Mesh node ERS • lens.007
12:42:14 | INFO: Blender create Mesh node ERS • lens.008
12:42:14 | INFO: Blender create Mesh node ERS • lens.009
12:42:14 | INFO: Blender create Mesh node ERS • lens.010
12:42:14 | INFO: Blender create Mesh node ERS • lens.011
12:42:14 | INFO: Blender create Mesh node ERS • lens.012
12:42:14 | INFO: Blender create Mesh node ERS • lens.013
12:42:14 | INFO: Blender create Mesh node ERS • lens.014
12:42:14 | INFO: Blender create Mesh node ERS • lens.015
12:42:14 | INFO: Blender create Mesh node ERS • lens.016
12:42:14 | INFO: Blender create Mesh node ERS • lens.017
12:42:14 | INFO: Blender create Mesh node ERS • lens.018
12:42:14 | INFO: Blender create Mesh node ERS • lens.019
12:42:14 | INFO: Blender create Mesh node ERS • lens.020
12:42:14 | INFO: Blender create Mesh node ERS • lens.021
12:42:14 | INFO: Blender create Mesh node ERS • lens.022
12:42:14 | INFO: Blender create Mesh node ERS • lens.023
12:42:14 | INFO: Blender create Mesh node ERS • lens.024
12:42:14 | INFO: Blender create Mesh node ERS • lens.025
12:42:14 | INFO: Blender create Mesh node ERS • lens.026
12:42:14 | INFO: Blender create Mesh node ERS • lens.027
12:42:14 | INFO: Blender create Mesh node ERS • lens.028
12:42:14 | INFO: Blender create Mesh node ERS • lens.029
12:42:14 | INFO: Blender create Mesh node ERS • lens.030
12:42:14 | INFO: Blender create Mesh node ERS • lens.031
12:42:14 | INFO: Blender create Mesh node ERS • lens.032
12:42:14 | INFO: Blender create Mesh node ERS • lens.033
12:42:14 | INFO: Blender create Mesh node ERS • lens.034
12:42:14 | INFO: Blender create Mesh node ERS • lens.035
12:42:14 | INFO: Blender create Mesh node ERS • lens.036
12:42:14 | INFO: Blender create Mesh node ERS • lens.037
12:42:14 | INFO: Blender create Mesh node ERS • lens.038
12:42:14 | INFO: Blender create Mesh node ERS • lens.039
12:42:14 | INFO: Blender create Mesh node ERS • lens.040
12:42:14 | INFO: Blender create Mesh node ERS • lens.041
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.001
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.002
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.003
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.004
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.005
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.006
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.007
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.008
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.009
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.010
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.011
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.012
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.013
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.014
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.015
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.016
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.017
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.018
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.019
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.020
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.021
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.022
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.023
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.024
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.025
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.026
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.027
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.028
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.029
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.030
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.031
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.032
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.033
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.034
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.035
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.036
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.037
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.038
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.039
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.040
12:42:14 | INFO: Blender create Mesh node ERS • reflector cup.041
12:42:14 | INFO: Blender create Mesh node ERS • waterproof bezel
12:42:14 | INFO: Blender create Mesh node ERS • waterproof bezel.001
12:42:14 | INFO: Blender create Mesh node ERS • waterproof bezel.002
12:42:14 | INFO: Blender create Mesh node Exhaust primary
12:42:14 | INFO: Blender create Mesh node Exhaust • Annealed
12:42:14 | INFO: Blender create Mesh node Exhaust • bore
12:42:14 | INFO: Blender create Mesh node Exhaust • Inner wall
12:42:14 | INFO: Blender create Mesh node Exhaust • Lip
12:42:14 | INFO: Blender create Mesh node Exhaust • Pipe
12:42:14 | INFO: Blender create Mesh node Exhaust • Tint
12:42:14 | INFO: Blender create Mesh node Exhaust • Weld land
12:42:14 | INFO: Blender create Mesh node Fixed actuator fairing
12:42:14 | INFO: Blender create Mesh node Fixed actuator fairing.001
12:42:14 | INFO: Blender create Mesh node Fixed cascade L
12:42:14 | INFO: Blender create Mesh node Fixed cascade L.001
12:42:14 | INFO: Blender create Mesh node Fixed cascade L.002
12:42:14 | INFO: Blender create Mesh node Fixed cascade L.003
12:42:14 | INFO: Blender create Mesh node Fixed cascade L.004
12:42:14 | INFO: Blender create Mesh node Fixed cascade R
12:42:14 | INFO: Blender create Mesh node Fixed cascade R.001
12:42:14 | INFO: Blender create Mesh node Fixed cascade R.002
12:42:14 | INFO: Blender create Mesh node Fixed cascade R.003
12:42:14 | INFO: Blender create Mesh node Fixed cascade R.004
12:42:14 | INFO: Blender create Mesh node Floor • intake • nose • fixed planes
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.005
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.006
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.007
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.008
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.009
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.010
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.011
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.012
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.013
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.014
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.015
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.016
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.017
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.018
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.019
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.020
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.021
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.022
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • cap.023
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.005
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.006
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.007
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.008
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.009
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.010
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.011
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.012
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.013
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.014
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.015
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.016
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.017
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.018
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.019
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.020
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.021
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.022
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • recess.023
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.005
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.006
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.007
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.008
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.009
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.010
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.011
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.012
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.013
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.014
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.015
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.016
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.017
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.018
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.019
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.020
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.021
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.022
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • clevis • seat.023
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.005
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.006
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.007
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.008
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.009
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.010
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • journal.011
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • shaft
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • shaft.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • shaft.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • shaft.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • shaft.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • shaft.005
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • sleeve
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • sleeve.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • sleeve.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • sleeve.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • sleeve.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • sleeve.005
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • stop
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • stop.001
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • stop.002
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • stop.003
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • stop.004
12:42:14 | INFO: Blender create Mesh node Front slot • adjuster • stop.005
12:42:14 | INFO: Blender create Mesh node Blade • fastener • cap
12:42:14 | INFO: Blender create Mesh node Blade • fastener • cap.001
12:42:14 | INFO: Blender create Mesh node Blade • fastener • cap.002
12:42:14 | INFO: Blender create Mesh node Blade • fastener • recess
12:42:14 | INFO: Blender create Mesh node Blade • fastener • recess.001
12:42:14 | INFO: Blender create Mesh node Blade • fastener • recess.002
12:42:14 | INFO: Blender create Mesh node Blade • fastener • seat
12:42:14 | INFO: Blender create Mesh node Blade • fastener • seat.001
12:42:14 | INFO: Blender create Mesh node Blade • fastener • seat.002
12:42:14 | INFO: Blender create Mesh node Movable blade L
12:42:14 | INFO: Blender create Mesh node Movable blade L.001
12:42:14 | INFO: Blender create Mesh node Movable blade L.002
12:42:14 | INFO: Blender create Mesh node Blade • fastener • cap.003
12:42:14 | INFO: Blender create Mesh node Blade • fastener • cap.004
12:42:14 | INFO: Blender create Mesh node Blade • fastener • cap.005
12:42:14 | INFO: Blender create Mesh node Blade • fastener • recess.003
12:42:14 | INFO: Blender create Mesh node Blade • fastener • recess.004
12:42:14 | INFO: Blender create Mesh node Blade • fastener • recess.005
12:42:15 | INFO: Blender create Mesh node Blade • fastener • seat.003
12:42:15 | INFO: Blender create Mesh node Blade • fastener • seat.004
12:42:15 | INFO: Blender create Mesh node Blade • fastener • seat.005
12:42:15 | INFO: Blender create Mesh node Movable blade R
12:42:15 | INFO: Blender create Mesh node Movable blade R.001
12:42:15 | INFO: Blender create Mesh node Movable blade R.002
12:42:15 | INFO: Blender create Mesh node Hardware
12:42:15 | INFO: Blender create Mesh node Harness webbing
12:42:15 | INFO: Blender create Mesh node Interior and inserts
12:42:15 | INFO: Blender create Mesh node Mirror cover L
12:42:15 | INFO: Blender create Mesh node Mirror cover R
12:42:15 | INFO: Blender create Mesh node Mirror L
12:42:15 | INFO: Blender create Mesh node Mirror R
12:42:15 | INFO: Blender create Mesh node Mirror repeater L
12:42:15 | INFO: Blender create Mesh node Mirror repeater R
12:42:15 | INFO: Blender create Mesh node Mirror • EPDM seal L
12:42:15 | INFO: Blender create Mesh node Mirror • EPDM seal R
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • cap
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • cap.001
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • cap.002
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • cap.003
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • recess
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • recess.001
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • recess.002
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • recess.003
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • seat
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • seat.001
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • seat.002
12:42:15 | INFO: Blender create Mesh node Mirror • retainer • seat.003
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • cap
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • cap.001
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • cap.002
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • cap.003
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • recess
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • recess.001
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • recess.002
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • recess.003
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • seat
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • seat.001
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • seat.002
12:42:15 | INFO: Blender create Mesh node Mirror • shell insert • seat.003
12:42:15 | INFO: Blender create Mesh node Monocoque • sidepods • nose
12:42:15 | INFO: Blender create Mesh node Panel locator
12:42:15 | INFO: Blender create Mesh node Panel locator.001
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.001
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.002
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.003
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.004
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.005
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.006
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.007
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.008
12:42:15 | INFO: Blender create Mesh node Pickup • cap • cap.009
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.001
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.002
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.003
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.004
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.005
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.006
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.007
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.008
12:42:15 | INFO: Blender create Mesh node Pickup • cap • recess.009
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.001
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.002
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.003
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.004
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.005
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.006
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.007
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.008
12:42:15 | INFO: Blender create Mesh node Pickup • cap • seat.009
12:42:15 | INFO: Blender create Mesh node Pickup • sensor lead
12:42:15 | INFO: Blender create Mesh node Pickup • sensor lead.001
12:42:15 | INFO: Blender create Mesh node Pickup • sensor lead.002
12:42:15 | INFO: Blender create Mesh node Pickup • sensor lead.003
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.001
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.002
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.003
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.004
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.005
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.006
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.007
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.008
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.009
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.010
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.011
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.012
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.013
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.014
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.015
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.016
12:42:15 | INFO: Blender create Mesh node Plane • insert • cap.017
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.001
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.002
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.003
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.004
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.005
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.006
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.007
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.008
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.009
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.010
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.011
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.012
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.013
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.014
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.015
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.016
12:42:15 | INFO: Blender create Mesh node Plane • insert • recess.017
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.001
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.002
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.003
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.004
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.005
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.006
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.007
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.008
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.009
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.010
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.011
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.012
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.013
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.014
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.015
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.016
12:42:15 | INFO: Blender create Mesh node Plane • insert • seat.017
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.001
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.002
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.003
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.004
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.005
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.006
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.007
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.008
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.009
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.010
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.011
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.012
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.013
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.014
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.015
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.016
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.017
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.018
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.019
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.020
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.021
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.022
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.023
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.024
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.025
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.026
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.027
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.028
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.029
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.030
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.031
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.032
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.033
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.034
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.035
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.036
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.037
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.038
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.039
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.040
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.041
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.042
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.043
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.044
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.045
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.046
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.047
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.048
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.049
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.050
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.051
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.052
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.053
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.054
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.055
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.056
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.057
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.058
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.059
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.060
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.061
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.062
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.063
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.064
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.065
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.066
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.067
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.068
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.069
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.070
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.071
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.072
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.073
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.074
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.075
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.076
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.077
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.078
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.079
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.080
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.081
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.082
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.083
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.084
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.085
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.086
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.087
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.088
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.089
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.090
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.091
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.092
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.093
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.094
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.095
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.096
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.097
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.098
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.099
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.100
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.101
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.102
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.103
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.104
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.105
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.106
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.107
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.108
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.109
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.110
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.111
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.112
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.113
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.114
12:42:15 | INFO: Blender create Mesh node Quarter turn • cap.115
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.001
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.002
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.003
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.004
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.005
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.006
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.007
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.008
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.009
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.010
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.011
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.012
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.013
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.014
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.015
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.016
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.017
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.018
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.019
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.020
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.021
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.022
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.023
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.024
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.025
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.026
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.027
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.028
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.029
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.030
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.031
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.032
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.033
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.034
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.035
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.036
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.037
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.038
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.039
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.040
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.041
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.042
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.043
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.044
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.045
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.046
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.047
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.048
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.049
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.050
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.051
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.052
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.053
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.054
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.055
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.056
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.057
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.058
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.059
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.060
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.061
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.062
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.063
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.064
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.065
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.066
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.067
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.068
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.069
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.070
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.071
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.072
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.073
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.074
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.075
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.076
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.077
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.078
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.079
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.080
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.081
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.082
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.083
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.084
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.085
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.086
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.087
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.088
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.089
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.090
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.091
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.092
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.093
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.094
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.095
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.096
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.097
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.098
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.099
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.100
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.101
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.102
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.103
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.104
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.105
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.106
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.107
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.108
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.109
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.110
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.111
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.112
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.113
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.114
12:42:15 | INFO: Blender create Mesh node Quarter turn • recess.115
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.001
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.002
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.003
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.004
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.005
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.006
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.007
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.008
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.009
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.010
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.011
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.012
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.013
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.014
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.015
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.016
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.017
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.018
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.019
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.020
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.021
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.022
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.023
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.024
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.025
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.026
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.027
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.028
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.029
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.030
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.031
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.032
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.033
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.034
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.035
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.036
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.037
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.038
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.039
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.040
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.041
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.042
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.043
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.044
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.045
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.046
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.047
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.048
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.049
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.050
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.051
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.052
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.053
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.054
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.055
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.056
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.057
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.058
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.059
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.060
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.061
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.062
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.063
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.064
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.065
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.066
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.067
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.068
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.069
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.070
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.071
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.072
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.073
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.074
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.075
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.076
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.077
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.078
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.079
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.080
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.081
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.082
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.083
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.084
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.085
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.086
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.087
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.088
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.089
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.090
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.091
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.092
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.093
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.094
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.095
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.096
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.097
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.098
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.099
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.100
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.101
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.102
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.103
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.104
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.105
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.106
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.107
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.108
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.109
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.110
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.111
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.112
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.113
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.114
12:42:15 | INFO: Blender create Mesh node Quarter turn • seat.115
12:42:15 | INFO: Blender create Mesh node Quick release • spline
12:42:15 | INFO: Blender create Mesh node Quick release • spline.001
12:42:15 | INFO: Blender create Mesh node Quick release • spline.002
12:42:15 | INFO: Blender create Mesh node Quick release • spline.003
12:42:15 | INFO: Blender create Mesh node Quick release • spline.004
12:42:15 | INFO: Blender create Mesh node Quick release • spline.005
12:42:15 | INFO: Blender create Mesh node Quick release • spline.006
12:42:15 | INFO: Blender create Mesh node Quick release • spline.007
12:42:15 | INFO: Blender create Mesh node Quick release • spline.008
12:42:15 | INFO: Blender create Mesh node Quick release • spline.009
12:42:15 | INFO: Blender create Mesh node Quick release • spline.010
12:42:15 | INFO: Blender create Mesh node Quick release • spline.011
12:42:15 | INFO: Blender create Mesh node Quick release • spline.012
12:42:15 | INFO: Blender create Mesh node Quick release • spline.013
12:42:15 | INFO: Blender create Mesh node Quick release • spline.014
12:42:15 | INFO: Blender create Mesh node Quick release • spline.015
12:42:15 | INFO: Blender create Mesh node Race number 11
12:42:15 | INFO: Blender create Mesh node Rain housing • cap
12:42:15 | INFO: Blender create Mesh node Rain housing • cap.001
12:42:15 | INFO: Blender create Mesh node Rain housing • cap.002
12:42:15 | INFO: Blender create Mesh node Rain housing • cap.003
12:42:15 | INFO: Blender create Mesh node Rain housing • recess
12:42:15 | INFO: Blender create Mesh node Rain housing • recess.001
12:42:15 | INFO: Blender create Mesh node Rain housing • recess.002
12:42:15 | INFO: Blender create Mesh node Rain housing • recess.003
12:42:15 | INFO: Blender create Mesh node Rain housing • seat
12:42:15 | INFO: Blender create Mesh node Rain housing • seat.001
12:42:15 | INFO: Blender create Mesh node Rain housing • seat.002
12:42:15 | INFO: Blender create Mesh node Rain housing • seat.003
12:42:15 | INFO: Blender create Mesh node Rear endplate and lower wing
12:42:15 | INFO: Blender create Mesh node Rear endplate and lower wing.001
12:42:15 | INFO: Blender create Mesh node Rear endplate and lower wing.002
12:42:15 | INFO: Blender create Mesh node Rear hinge • ferrule
12:42:15 | INFO: Blender create Mesh node Rear hinge • ferrule.001
12:42:15 | INFO: Blender create Mesh node Aft sponsor film
12:42:15 | INFO: Blender create Mesh node Rear upper aerofoils
12:42:15 | INFO: Blender create Mesh node Rear upper aerofoils.001
12:42:15 | INFO: Blender create Mesh node Rear upper aerofoils.002
12:42:15 | INFO: Blender create Mesh node Tail • insert • cap
12:42:15 | INFO: Blender create Mesh node Tail • insert • cap.001
12:42:15 | INFO: Blender create Mesh node Tail • insert • cap.002
12:42:15 | INFO: Blender create Mesh node Tail • insert • cap.003
12:42:15 | INFO: Blender create Mesh node Tail • insert • cap.004
12:42:15 | INFO: Blender create Mesh node Tail • insert • cap.005
12:42:15 | INFO: Blender create Mesh node Tail • insert • recess
12:42:15 | INFO: Blender create Mesh node Tail • insert • recess.001
12:42:15 | INFO: Blender create Mesh node Tail • insert • recess.002
12:42:15 | INFO: Blender create Mesh node Tail • insert • recess.003
12:42:15 | INFO: Blender create Mesh node Tail • insert • recess.004
12:42:15 | INFO: Blender create Mesh node Tail • insert • recess.005
12:42:15 | INFO: Blender create Mesh node Tail • insert • seat
12:42:15 | INFO: Blender create Mesh node Tail • insert • seat.001
12:42:15 | INFO: Blender create Mesh node Tail • insert • seat.002
12:42:15 | INFO: Blender create Mesh node Tail • insert • seat.003
12:42:15 | INFO: Blender create Mesh node Tail • insert • seat.004
12:42:15 | INFO: Blender create Mesh node Tail • insert • seat.005
12:42:15 | INFO: Blender create Mesh node Cockpit • padded cheek
12:42:15 | INFO: Blender create Mesh node Cockpit • padded cheek.001
12:42:15 | INFO: Blender create Mesh node Cockpit • switch
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.001
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.002
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.003
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.004
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.005
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.006
12:42:15 | INFO: Blender create Mesh node Cockpit • switch cap.007
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.001
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.002
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.003
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.004
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.005
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.006
12:42:15 | INFO: Blender create Mesh node Cockpit • switch.007
12:42:15 | INFO: Blender create Mesh node Cockpit • welt
12:42:15 | INFO: Blender create Mesh node Cockpit • welt.001
12:42:15 | INFO: Blender create Mesh node Footwell • heel stop
12:42:15 | INFO: Blender create Mesh node Footwell • heel stop.001
12:42:15 | INFO: Blender create Mesh node Harness • upper anchor
12:42:15 | INFO: Blender create Mesh node Harness • upper anchor.001
12:42:15 | INFO: Blender create Mesh node Headrest • stitch
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.001
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.002
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.003
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.004
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.005
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.006
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.007
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.008
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.009
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.010
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.011
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.012
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.013
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.014
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.015
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.016
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.017
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.018
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.019
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.020
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.021
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.022
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.023
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.024
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.025
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.026
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.027
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.028
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.029
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.030
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.031
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.032
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.033
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.034
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.035
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.036
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.037
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.038
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.039
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.040
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.041
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.042
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.043
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.044
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.045
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.046
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.047
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.048
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.049
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.050
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.051
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.052
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.053
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.054
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.055
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.056
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.057
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.058
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.059
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.060
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.061
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.062
12:42:15 | INFO: Blender create Mesh node Headrest • stitch.063
12:42:15 | INFO: Blender create Mesh node Pedal • clevis
12:42:15 | INFO: Blender create Mesh node Pedal • clevis.001
12:42:15 | INFO: Blender create Mesh node Pedal • clevis.002
12:42:15 | INFO: Blender create Mesh node Pedal • clevis.003
12:42:15 | INFO: Blender create Mesh node Pedal • pivot pin
12:42:15 | INFO: Blender create Mesh node Pedal • pivot pin.001
12:42:15 | INFO: Blender create Mesh node Pedal • grip
12:42:15 | INFO: Blender create Mesh node Pedal • grip.001
12:42:15 | INFO: Blender create Mesh node Pedal • grip.002
12:42:15 | INFO: Blender create Mesh node Pedal • grip.003
12:42:15 | INFO: Blender create Mesh node Pedal • grip.004
12:42:15 | INFO: Blender create Mesh node Pedal • grip.005
12:42:15 | INFO: Blender create Mesh node Pedal • grip.006
12:42:15 | INFO: Blender create Mesh node Pedal • grip.007
12:42:15 | INFO: Blender create Mesh node Pedal • grip.008
12:42:15 | INFO: Blender create Mesh node Pedal • grip.009
12:42:15 | INFO: Blender create Mesh node Pedal • lever
12:42:15 | INFO: Blender create Mesh node Pedal • tread
12:42:15 | INFO: Blender create Mesh node Pedal • grip.010
12:42:15 | INFO: Blender create Mesh node Pedal • grip.011
12:42:15 | INFO: Blender create Mesh node Pedal • grip.012
12:42:15 | INFO: Blender create Mesh node Pedal • grip.013
12:42:15 | INFO: Blender create Mesh node Pedal • grip.014
12:42:15 | INFO: Blender create Mesh node Pedal • grip.015
12:42:15 | INFO: Blender create Mesh node Pedal • grip.016
12:42:15 | INFO: Blender create Mesh node Pedal • grip.017
12:42:15 | INFO: Blender create Mesh node Pedal • grip.018
12:42:15 | INFO: Blender create Mesh node Pedal • grip.019
12:42:15 | INFO: Blender create Mesh node Pedal • lever.001
12:42:15 | INFO: Blender create Mesh node Pedal • tread.001
12:42:15 | INFO: Blender create Mesh node Boot • grip sole
12:42:15 | INFO: Blender create Mesh node Boot • padded cuff
12:42:15 | INFO: Blender create Mesh node Boot • toe box
12:42:15 | INFO: Blender create Mesh node Boot • grip sole.001
12:42:15 | INFO: Blender create Mesh node Boot • padded cuff.001
12:42:15 | INFO: Blender create Mesh node Boot • toe box.001
12:42:15 | INFO: Blender create Mesh node Chin • slot
12:42:15 | INFO: Blender create Mesh node Chin • slot.001
12:42:15 | INFO: Blender create Mesh node Chin • slot.002
12:42:15 | INFO: Blender create Mesh node Chin • slot.003
12:42:15 | INFO: Blender create Mesh node Chin • slot.004
12:42:15 | INFO: Blender create Mesh node Chin • slot.005
12:42:15 | INFO: Blender create Mesh node Chin • slot.006
12:42:15 | INFO: Blender create Mesh node Chin • slot.007
12:42:15 | INFO: Blender create Mesh node HANS • clasp • cap
12:42:15 | INFO: Blender create Mesh node HANS • clasp • cap.001
12:42:15 | INFO: Blender create Mesh node HANS • clasp • recess
12:42:15 | INFO: Blender create Mesh node HANS • clasp • recess.001
12:42:15 | INFO: Blender create Mesh node HANS • clasp • seat
12:42:15 | INFO: Blender create Mesh node HANS • clasp • seat.001
12:42:15 | INFO: Blender create Mesh node Helmet chin vent
12:42:15 | INFO: Blender create Mesh node Helmet chin vent.001
12:42:15 | INFO: Blender create Mesh node Helmet chin vent.002
12:42:15 | INFO: Blender create Mesh node Helmet chin vent.003
12:42:15 | INFO: Blender create Mesh node Helmet chin vent.004
12:42:15 | INFO: Blender create Mesh node Helmet chin vent.005
12:42:15 | INFO: Blender create Mesh node Helmet crown
12:42:15 | INFO: Blender create Mesh node Helmet • 11 cheek
12:42:15 | INFO: Blender create Mesh node Helmet • 11 cheek.001
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.001
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.002
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.003
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.004
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.005
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.006
12:42:15 | INFO: Blender create Mesh node Helmet • cheek flash.007
12:42:15 | INFO: Blender create Mesh node Helmet • crown piping
12:42:15 | INFO: Blender create Mesh node Helmet • crown piping.001
12:42:15 | INFO: Blender create Mesh node Helmet • crown piping.002
12:42:15 | INFO: Blender create Mesh node Helmet • inlet
12:42:15 | INFO: Blender create Mesh node Helmet • inlet.001
12:42:15 | INFO: Blender create Mesh node Helmet • inlet.002
12:42:15 | INFO: Blender create Mesh node Helmet • inlet.003
12:42:16 | INFO: Blender create Mesh node Helmet • inlet.004
12:42:16 | INFO: Blender create Mesh node Helmet • inlet.005
12:42:16 | INFO: Blender create Mesh node Helmet • number 11
12:42:16 | INFO: Blender create Mesh node Helmet • rear spoiler mount
12:42:16 | INFO: Blender create Mesh node Helmet • rear spoiler mount.001
12:42:16 | INFO: Blender create Mesh node Helmet • restraint tether
12:42:16 | INFO: Blender create Mesh node Helmet • restraint tether.001
12:42:16 | INFO: Blender create Mesh node Helmet • shell
12:42:16 | INFO: Blender create Mesh node Helmet • shell.001
12:42:16 | INFO: Blender create Mesh node Helmet • shell.002
12:42:16 | INFO: Blender create Mesh node Helmet • shell.003
12:42:16 | INFO: Blender create Mesh node Helmet • shell.004
12:42:16 | INFO: Blender create Mesh node Helmet • shell.005
12:42:16 | INFO: Blender create Mesh node Helmet • spoiler
12:42:16 | INFO: Blender create Mesh node Helmet • swept livery
12:42:16 | INFO: Blender create Mesh node Helmet • swept livery.001
12:42:16 | INFO: Blender create Mesh node Helmet • swept livery.002
12:42:16 | INFO: Blender create Mesh node Helmet • swept livery.003
12:42:16 | INFO: Blender create Mesh node Helmet • swept livery.004
12:42:16 | INFO: Blender create Mesh node Helmet • swept livery.005
12:42:16 | INFO: Blender create Mesh node Pivot screw
12:42:16 | INFO: Blender create Mesh node Pivot screw.001
12:42:16 | INFO: Blender create Mesh node Top • centre
12:42:16 | INFO: Blender create Mesh node Visor pivot
12:42:16 | INFO: Blender create Mesh node Visor pivot.001
12:42:16 | INFO: Blender create Mesh node Visor rubber
12:42:16 | INFO: Blender create Mesh node Visor • brow
12:42:16 | INFO: Blender create Mesh node Visor • cap
12:42:16 | INFO: Blender create Mesh node Visor • cap.001
12:42:16 | INFO: Blender create Mesh node Visor • edge
12:42:16 | INFO: Blender create Mesh node Visor • edge.001
12:42:16 | INFO: Blender create Mesh node Visor • iridium
12:42:16 | INFO: Blender create Mesh node Visor • post cap
12:42:16 | INFO: Blender create Mesh node Visor • post cap.001
12:42:16 | INFO: Blender create Mesh node Visor • recess
12:42:16 | INFO: Blender create Mesh node Visor • recess.001
12:42:16 | INFO: Blender create Mesh node Visor • seat
12:42:16 | INFO: Blender create Mesh node Visor • seat.001
12:42:16 | INFO: Blender create Mesh node Visor • tear-off post
12:42:16 | INFO: Blender create Mesh node Visor • tear-off post.001
12:42:16 | INFO: Blender create Mesh node Driver • flared gauntlet and wrist print
12:42:16 | INFO: Blender create Mesh node Driver • Nomex suit and elbow
12:42:16 | INFO: Blender create Mesh node Glove • overlock seam
12:42:16 | INFO: Blender create Mesh node Glove • overlock seam.001
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.001
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.002
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.003
12:42:16 | INFO: Blender create Mesh node Driver • flared gauntlet and wrist print.001
12:42:16 | INFO: Blender create Mesh node Driver • Nomex suit and elbow.001
12:42:16 | INFO: Blender create Mesh node Glove • overlock seam.002
12:42:16 | INFO: Blender create Mesh node Glove • overlock seam.003
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.004
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.005
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.006
12:42:16 | INFO: Blender create Mesh node Glove • rolled binding.007
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.001
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.002
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.003
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.004
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.005
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.006
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.007
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.008
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.009
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.010
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.011
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.012
12:42:16 | INFO: Blender create Mesh node Suit • kneecap pleats.013
12:42:16 | INFO: Blender create Mesh node Suit • quilted knee and shin
12:42:16 | INFO: Blender create Mesh node Suit • quilted knee and shin.001
12:42:16 | INFO: Blender create Mesh node Suit • trouser braid
12:42:16 | INFO: Blender create Mesh node Suit • trouser braid.001
12:42:16 | INFO: Blender create Mesh node Suit • trouser braid.002
12:42:16 | INFO: Blender create Mesh node Suit • trouser braid.003
12:42:16 | INFO: Blender create Mesh node Suit • trouser braid.004
12:42:16 | INFO: Blender create Mesh node Suit • trouser braid.005
12:42:16 | INFO: Blender create Mesh node HANS • collar
12:42:16 | INFO: Blender create Mesh node HANS • collar.001
12:42:16 | INFO: Blender create Mesh node Harness • adjustment tail
12:42:16 | INFO: Blender create Mesh node Harness • adjustment tail.001
12:42:16 | INFO: Blender create Mesh node Harness • back stitch
12:42:16 | INFO: Blender create Mesh node Harness • back stitch.001
12:42:16 | INFO: Blender create Mesh node Harness • back stitch.002
12:42:16 | INFO: Blender create Mesh node Harness • back stitch.003
12:42:16 | INFO: Blender create Mesh node Harness • back stitch.004
12:42:16 | INFO: Blender create Mesh node Harness • back stitch.005
12:42:16 | INFO: Blender create Mesh node Harness • lock stitch
12:42:16 | INFO: Blender create Mesh node Harness • lock stitch.001
12:42:16 | INFO: Blender create Mesh node Harness • lock stitch.002
12:42:16 | INFO: Blender create Mesh node Harness • lock stitch.003
12:42:16 | INFO: Blender create Mesh node Harness • pull tab
12:42:16 | INFO: Blender create Mesh node Harness • pull tab.001
12:42:16 | INFO: Blender create Mesh node Harness • selvage
12:42:16 | INFO: Blender create Mesh node Harness • selvage.001
12:42:16 | INFO: Blender create Mesh node Harness • selvage.002
12:42:16 | INFO: Blender create Mesh node Harness • selvage.003
12:42:16 | INFO: Blender create Mesh node Harness • selvage.004
12:42:16 | INFO: Blender create Mesh node Harness • selvage.005
12:42:16 | INFO: Blender create Mesh node Harness • selvage.006
12:42:16 | INFO: Blender create Mesh node Harness • selvage.007
12:42:16 | INFO: Blender create Mesh node Harness • shoulder web
12:42:16 | INFO: Blender create Mesh node Harness • shoulder web.001
12:42:16 | INFO: Blender create Mesh node Harness • top stitch
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.001
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.002
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.003
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.004
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.005
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.006
12:42:16 | INFO: Blender create Mesh node Harness • top stitch.007
12:42:16 | INFO: Blender create Mesh node Neck seal
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • bridge
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • bridge.001
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • bridge.002
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • bridge.003
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.001
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.002
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.003
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.004
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.005
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.006
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.007
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.008
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.009
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.010
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.011
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.012
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.013
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.014
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.015
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.016
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • knurl.017
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • pin
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • pin.001
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • pin.002
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • pin.003
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • rail
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • rail.001
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • rail.002
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • rail.003
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • roller
12:42:16 | INFO: Blender create Mesh node Shoulder adjuster • roller.001
12:42:16 | INFO: Blender create Mesh node Suit • torso
12:42:16 | INFO: Blender create Mesh node Multifunction controls.001
12:42:16 | INFO: Blender create Mesh node Switch legends.001
12:42:16 | INFO: Blender create Mesh node Encoder • boss • cap
12:42:16 | INFO: Blender create Mesh node Encoder • boss • cap.001
12:42:16 | INFO: Blender create Mesh node Encoder • boss • cap.002
12:42:16 | INFO: Blender create Mesh node Encoder • boss • recess
12:42:16 | INFO: Blender create Mesh node Encoder • boss • recess.001
12:42:16 | INFO: Blender create Mesh node Encoder • boss • recess.002
12:42:16 | INFO: Blender create Mesh node Encoder • boss • seat
12:42:16 | INFO: Blender create Mesh node Encoder • boss • seat.001
12:42:16 | INFO: Blender create Mesh node Encoder • boss • seat.002
12:42:16 | INFO: Blender create Mesh node Encoder • dial
12:42:16 | INFO: Blender create Mesh node Encoder • dial.001
12:42:16 | INFO: Blender create Mesh node Encoder • dial.002
12:42:16 | INFO: Blender create Mesh node Encoder • index
12:42:16 | INFO: Blender create Mesh node Encoder • index.001
12:42:16 | INFO: Blender create Mesh node Encoder • index.002
12:42:16 | INFO: Blender create Mesh node Encoder • knurl
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.001
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.002
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.003
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.004
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.005
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.006
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.007
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.008
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.009
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.010
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.011
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.012
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.013
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.014
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.015
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.016
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.017
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.018
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.019
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.020
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.021
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.022
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.023
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.024
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.025
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.026
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.027
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.028
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.029
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.030
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.031
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.032
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.033
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.034
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.035
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.036
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.037
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.038
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.039
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.040
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.041
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.042
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.043
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.044
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.045
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.046
12:42:16 | INFO: Blender create Mesh node Encoder • knurl.047
12:42:16 | INFO: Blender create Mesh node Flag light
12:42:16 | INFO: Blender create Mesh node Flag light.001
12:42:16 | INFO: Blender create Mesh node Flag light.002
12:42:16 | INFO: Blender create Mesh node Flag light.003
12:42:16 | INFO: Blender create Mesh node Flag light.004
12:42:16 | INFO: Blender create Mesh node Flag light.005
12:42:16 | INFO: Blender create Mesh node Racing glove L
12:42:16 | INFO: Blender create Mesh node Racing glove R
12:42:16 | INFO: Blender create Mesh node Grip L
12:42:16 | INFO: Blender create Mesh node Grip R
12:42:16 | INFO: Blender create Mesh node Indicator bed
12:42:16 | INFO: Blender create Mesh node Indicator bed.001
12:42:16 | INFO: Blender create Mesh node Dashboard • LCD
12:42:16 | INFO: Blender create Mesh node LCD • fixing • cap
12:42:16 | INFO: Blender create Mesh node LCD • fixing • cap.001
12:42:16 | INFO: Blender create Mesh node LCD • fixing • cap.002
12:42:16 | INFO: Blender create Mesh node LCD • fixing • cap.003
12:42:16 | INFO: Blender create Mesh node LCD • fixing • recess
12:42:16 | INFO: Blender create Mesh node LCD • fixing • recess.001
12:42:16 | INFO: Blender create Mesh node LCD • fixing • recess.002
12:42:16 | INFO: Blender create Mesh node LCD • fixing • recess.003
12:42:16 | INFO: Blender create Mesh node LCD • fixing • seat
12:42:16 | INFO: Blender create Mesh node LCD • fixing • seat.001
12:42:16 | INFO: Blender create Mesh node LCD • fixing • seat.002
12:42:16 | INFO: Blender create Mesh node LCD • fixing • seat.003
12:42:16 | INFO: Blender create Mesh node Lower clutch L
12:42:16 | INFO: Blender create Mesh node Lower clutch R
12:42:16 | INFO: Blender create Mesh node Multifunction controls
12:42:16 | INFO: Blender create Mesh node Paddle • journal • cap
12:42:16 | INFO: Blender create Mesh node Paddle • journal • cap.001
12:42:16 | INFO: Blender create Mesh node Paddle • journal • recess
12:42:16 | INFO: Blender create Mesh node Paddle • journal • recess.001
12:42:16 | INFO: Blender create Mesh node Paddle • journal • seat
12:42:16 | INFO: Blender create Mesh node Paddle • journal • seat.001
12:42:16 | INFO: Blender create Mesh node Paddle • pin
12:42:16 | INFO: Blender create Mesh node Paddle • pin.001
12:42:16 | INFO: Blender create Mesh node Paddle • shoulder
12:42:16 | INFO: Blender create Mesh node Paddle • shoulder.001
12:42:16 | INFO: Blender create Mesh node Gear • carbon blade
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.001
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.002
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.003
12:42:16 | INFO: Blender create Mesh node Gear • carbon blade.001
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.004
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.005
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.006
12:42:16 | INFO: Blender create Mesh node Paddle • grip ridge.007
12:42:16 | INFO: Blender create Mesh node Quick release • collar
12:42:16 | INFO: Blender create Mesh node Quick release • collar.001
12:42:16 | INFO: Blender create Mesh node Quick release • collar.002
12:42:16 | INFO: Blender create Mesh node Shift LED
12:42:16 | INFO: Blender create Mesh node Shift LED.001
12:42:16 | INFO: Blender create Mesh node Shift LED.002
12:42:16 | INFO: Blender create Mesh node Shift LED.003
12:42:16 | INFO: Blender create Mesh node Shift LED.004
12:42:16 | INFO: Blender create Mesh node Shift LED.005
12:42:16 | INFO: Blender create Mesh node Shift LED.006
12:42:16 | INFO: Blender create Mesh node Shift LED.007
12:42:16 | INFO: Blender create Mesh node Shift LED.008
12:42:16 | INFO: Blender create Mesh node Shift LED.009
12:42:16 | INFO: Blender create Mesh node Shift LED.010
12:42:16 | INFO: Blender create Mesh node Shift LED.011
12:42:16 | INFO: Blender create Mesh node Shift LED.012
12:42:16 | INFO: Blender create Mesh node Shift LED.013
12:42:16 | INFO: Blender create Mesh node Shift LED.014
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.001
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.002
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.003
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.004
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.005
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.006
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.007
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.008
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.009
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.010
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.011
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.012
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.013
12:42:16 | INFO: Blender create Mesh node Shift LED • baffle.014
12:42:16 | INFO: Blender create Mesh node Switch legends
12:42:16 | INFO: Blender create Mesh node Wheel carbon plate
12:42:17 | INFO: Blender create Mesh node Seat • cap
12:42:17 | INFO: Blender create Mesh node Seat • cap.001
12:42:17 | INFO: Blender create Mesh node Seat • cap.002
12:42:17 | INFO: Blender create Mesh node Seat • cap.003
12:42:17 | INFO: Blender create Mesh node Seat • cap.004
12:42:17 | INFO: Blender create Mesh node Seat • cap.005
12:42:17 | INFO: Blender create Mesh node Seat • recess
12:42:17 | INFO: Blender create Mesh node Seat • recess.001
12:42:17 | INFO: Blender create Mesh node Seat • recess.002
12:42:17 | INFO: Blender create Mesh node Seat • recess.003
12:42:17 | INFO: Blender create Mesh node Seat • recess.004
12:42:17 | INFO: Blender create Mesh node Seat • recess.005
12:42:17 | INFO: Blender create Mesh node Seat • seat
12:42:17 | INFO: Blender create Mesh node Seat • seat.001
12:42:17 | INFO: Blender create Mesh node Seat • seat.002
12:42:17 | INFO: Blender create Mesh node Seat • seat.003
12:42:17 | INFO: Blender create Mesh node Seat • seat.004
12:42:17 | INFO: Blender create Mesh node Seat • seat.005
12:42:17 | INFO: Blender create Mesh node Sensor • heat shrink
12:42:17 | INFO: Blender create Mesh node Sensor • heat shrink.001
12:42:17 | INFO: Blender create Mesh node Sensor • heat shrink.002
12:42:17 | INFO: Blender create Mesh node Sensor • heat shrink.003
12:42:17 | INFO: Blender create Mesh node Sensor • heat shrink.004
12:42:17 | INFO: Blender create Mesh node Sensor • heat shrink.005
12:42:17 | INFO: Blender create Mesh node Sponsor film
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.001
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.002
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.003
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.004
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.005
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.006
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.007
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.008
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.009
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.010
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.011
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.012
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • cap.013
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.001
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.002
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.003
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.004
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.005
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.006
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.007
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.008
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.009
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.010
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.011
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.012
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • recess.013
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.001
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.002
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.003
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.004
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.005
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.006
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.007
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.008
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.009
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.010
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.011
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.012
12:42:17 | INFO: Blender create Mesh node Suspension • inboard • seat.013
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.001
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.002
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.003
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.004
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.005
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.006
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.007
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.008
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.009
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.010
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.011
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.012
12:42:17 | INFO: Blender create Mesh node Suspension • joint seat.013
12:42:17 | INFO: Blender create Mesh node T camera
12:42:17 | INFO: Blender create Mesh node T-camera • optical cell
12:42:17 | INFO: Blender create Mesh node T-camera • optical cell.001
12:42:17 | INFO: Blender create Mesh node T-camera • optical cell.002
12:42:17 | INFO: Blender create Mesh node Tail optic
12:42:17 | INFO: Blender create Mesh node TIG • ripple
12:42:17 | INFO: Blender create Mesh node TIG • ripple.001
12:42:17 | INFO: Blender create Mesh node TIG • ripple.002
12:42:17 | INFO: Blender create Mesh node TIG • ripple.003
12:42:17 | INFO: Blender create Mesh node TIG • ripple.004
12:42:17 | INFO: Blender create Mesh node TIG • ripple.005
12:42:17 | INFO: Blender create Mesh node TIG • ripple.006
12:42:17 | INFO: Blender create Mesh node TIG • ripple.007
12:42:17 | INFO: Blender create Mesh node TIG • ripple.008
12:42:17 | INFO: Blender create Mesh node TIG • ripple.009
12:42:17 | INFO: Blender create Mesh node TIG • ripple.010
12:42:17 | INFO: Blender create Mesh node TIG • ripple.011
12:42:17 | INFO: Blender create Mesh node TIG • ripple.012
12:42:17 | INFO: Blender create Mesh node TIG • ripple.013
12:42:17 | INFO: Blender create Mesh node TIG • ripple.014
12:42:17 | INFO: Blender create Mesh node TIG • ripple.015
12:42:17 | INFO: Blender create Mesh node TIG • ripple.016
12:42:17 | INFO: Blender create Mesh node TIG • ripple.017
12:42:17 | INFO: Blender create Mesh node TIG • ripple.018
12:42:17 | INFO: Blender create Mesh node TIG • ripple.019
12:42:17 | INFO: Blender create Mesh node TIG • ripple.020
12:42:17 | INFO: Blender create Mesh node TIG • ripple.021
12:42:17 | INFO: Blender create Mesh node TIG • ripple.022
12:42:17 | INFO: Blender create Mesh node TIG • ripple.023
12:42:17 | INFO: Blender create Mesh node TIG • ripple.024
12:42:17 | INFO: Blender create Mesh node TIG • ripple.025
12:42:17 | INFO: Blender create Mesh node TIG • ripple.026
12:42:17 | INFO: Blender create Mesh node TIG • ripple.027
12:42:17 | INFO: Blender create Mesh node TIG • ripple.028
12:42:17 | INFO: Blender create Mesh node TIG • ripple.029
12:42:17 | INFO: Blender create Mesh node TIG • ripple.030
12:42:17 | INFO: Blender create Mesh node TIG • ripple.031
12:42:17 | INFO: Blender create Mesh node TIG • ripple.032
12:42:17 | INFO: Blender create Mesh node TIG • ripple.033
12:42:17 | INFO: Blender create Mesh node TIG • ripple.034
12:42:17 | INFO: Blender create Mesh node TIG • ripple.035
12:42:17 | INFO: Blender create Mesh node TIG • ripple.036
12:42:17 | INFO: Blender create Mesh node TIG • ripple.037
12:42:17 | INFO: Blender create Mesh node TIG • ripple.038
12:42:17 | INFO: Blender create Mesh node TIG • ripple.039
12:42:17 | INFO: Blender create Mesh node TIG • ripple.040
12:42:17 | INFO: Blender create Mesh node TIG • ripple.041
12:42:17 | INFO: Blender create Mesh node TIG • ripple.042
12:42:17 | INFO: Blender create Mesh node TIG • ripple.043
12:42:17 | INFO: Blender create Mesh node TIG • ripple.044
12:42:17 | INFO: Blender create Mesh node TIG • ripple.045
12:42:17 | INFO: Blender create Mesh node TIG • ripple.046
12:42:17 | INFO: Blender create Mesh node TIG • ripple.047
12:42:17 | INFO: Blender create Mesh node TIG • ripple.048
12:42:17 | INFO: Blender create Mesh node TIG • ripple.049
12:42:17 | INFO: Blender create Mesh node TIG • ripple.050
12:42:17 | INFO: Blender create Mesh node TIG • ripple.051
12:42:17 | INFO: Blender create Mesh node TIG • ripple.052
12:42:17 | INFO: Blender create Mesh node TIG • ripple.053
12:42:17 | INFO: Blender create Mesh node TIG • ripple.054
12:42:17 | INFO: Blender create Mesh node TIG • ripple.055
12:42:17 | INFO: Blender create Mesh node TIG • ripple.056
12:42:17 | INFO: Blender create Mesh node TIG • ripple.057
12:42:17 | INFO: Blender create Mesh node TIG • ripple.058
12:42:17 | INFO: Blender create Mesh node TIG • ripple.059
12:42:17 | INFO: Blender create Mesh node TIG • ripple.060
12:42:17 | INFO: Blender create Mesh node TIG • ripple.061
12:42:17 | INFO: Blender create Mesh node TIG • ripple.062
12:42:17 | INFO: Blender create Mesh node TIG • ripple.063
12:42:17 | INFO: Blender create Mesh node TIG • ripple.064
12:42:17 | INFO: Blender create Mesh node TIG • ripple.065
12:42:17 | INFO: Blender create Mesh node TIG • ripple.066
12:42:17 | INFO: Blender create Mesh node TIG • ripple.067
12:42:17 | INFO: Blender create Mesh node TIG • ripple.068
12:42:17 | INFO: Blender create Mesh node TIG • ripple.069
12:42:17 | INFO: Blender create Mesh node TIG • ripple.070
12:42:17 | INFO: Blender create Mesh node TIG • ripple.071
12:42:17 | INFO: Blender create Mesh node TIG • ripple.072
12:42:17 | INFO: Blender create Mesh node TIG • ripple.073
12:42:17 | INFO: Blender create Mesh node TIG • ripple.074
12:42:17 | INFO: Blender create Mesh node TIG • ripple.075
12:42:17 | INFO: Blender create Mesh node TIG • ripple.076
12:42:17 | INFO: Blender create Mesh node TIG • ripple.077
12:42:17 | INFO: Blender create Mesh node TIG • ripple.078
12:42:17 | INFO: Blender create Mesh node TIG • ripple.079
12:42:17 | INFO: Blender create Mesh node TIG • ripple.080
12:42:17 | INFO: Blender create Mesh node TIG • ripple.081
12:42:17 | INFO: Blender create Mesh node TIG • ripple.082
12:42:17 | INFO: Blender create Mesh node TIG • ripple.083
12:42:17 | INFO: Blender create Mesh node TIG • ripple.084
12:42:17 | INFO: Blender create Mesh node TIG • ripple.085
12:42:17 | INFO: Blender create Mesh node TIG • ripple.086
12:42:17 | INFO: Blender create Mesh node TIG • ripple.087
12:42:17 | INFO: Blender create Mesh node TIG • ripple.088
12:42:17 | INFO: Blender create Mesh node TIG • ripple.089
12:42:17 | INFO: Blender create Mesh node TIG • ripple.090
12:42:17 | INFO: Blender create Mesh node TIG • ripple.091
12:42:17 | INFO: Blender create Mesh node TIG • ripple.092
12:42:17 | INFO: Blender create Mesh node TIG • ripple.093
12:42:17 | INFO: Blender create Mesh node TIG • ripple.094
12:42:17 | INFO: Blender create Mesh node TIG • ripple.095
12:42:17 | INFO: Blender create Mesh node TIG • ripple.096
12:42:17 | INFO: Blender create Mesh node TIG • ripple.097
12:42:17 | INFO: Blender create Mesh node TIG • ripple.098
12:42:17 | INFO: Blender create Mesh node TIG • ripple.099
12:42:17 | INFO: Blender create Mesh node TIG • ripple.100
12:42:17 | INFO: Blender create Mesh node TIG • ripple.101
12:42:17 | INFO: Blender create Mesh node TIG • ripple.102
12:42:17 | INFO: Blender create Mesh node TIG • ripple.103
12:42:17 | INFO: Blender create Mesh node TIG • ripple.104
12:42:17 | INFO: Blender create Mesh node TIG • ripple.105
12:42:17 | INFO: Blender create Mesh node TIG • ripple.106
12:42:17 | INFO: Blender create Mesh node TIG • ripple.107
12:42:17 | INFO: Blender create Mesh node TIG • ripple.108
12:42:17 | INFO: Blender create Mesh node TIG • ripple.109
12:42:17 | INFO: Blender create Mesh node TIG • ripple.110
12:42:17 | INFO: Blender create Mesh node TIG • ripple.111
12:42:17 | INFO: Blender create Mesh node TIG • ripple.112
12:42:17 | INFO: Blender create Mesh node TIG • ripple.113
12:42:17 | INFO: Blender create Mesh node TIG • ripple.114
12:42:17 | INFO: Blender create Mesh node TIG • ripple.115
12:42:17 | INFO: Blender create Mesh node TIG • ripple.116
12:42:17 | INFO: Blender create Mesh node TIG • ripple.117
12:42:17 | INFO: Blender create Mesh node TIG • ripple.118
12:42:17 | INFO: Blender create Mesh node TIG • ripple.119
12:42:17 | INFO: Blender create Mesh node TIG • ripple.120
12:42:17 | INFO: Blender create Mesh node TIG • ripple.121
12:42:17 | INFO: Blender create Mesh node TIG • ripple.122
12:42:17 | INFO: Blender create Mesh node TIG • ripple.123
12:42:17 | INFO: Blender create Mesh node TIG • ripple.124
12:42:17 | INFO: Blender create Mesh node TIG • ripple.125
12:42:17 | INFO: Blender create Mesh node TIG • ripple.126
12:42:17 | INFO: Blender create Mesh node TIG • ripple.127
12:42:17 | INFO: Blender create Mesh node TIG • ripple.128
12:42:17 | INFO: Blender create Mesh node TIG • ripple.129
12:42:17 | INFO: Blender create Mesh node TIG • ripple.130
12:42:17 | INFO: Blender create Mesh node TIG • ripple.131
12:42:17 | INFO: Blender create Mesh node TIG • ripple.132
12:42:17 | INFO: Blender create Mesh node TIG • ripple.133
12:42:17 | INFO: Blender create Mesh node TIG • ripple.134
12:42:17 | INFO: Blender create Mesh node TIG • ripple.135
12:42:17 | INFO: Blender create Mesh node TIG • ripple.136
12:42:17 | INFO: Blender create Mesh node TIG • ripple.137
12:42:17 | INFO: Blender create Mesh node TIG • ripple.138
12:42:17 | INFO: Blender create Mesh node TIG • ripple.139
12:42:17 | INFO: Blender create Mesh node TIG • ripple.140
12:42:17 | INFO: Blender create Mesh node TIG • ripple.141
12:42:17 | INFO: Blender create Mesh node TIG • ripple.142
12:42:17 | INFO: Blender create Mesh node TIG • ripple.143
12:42:17 | INFO: Blender create Mesh node TIG • ripple.144
12:42:17 | INFO: Blender create Mesh node TIG • ripple.145
12:42:17 | INFO: Blender create Mesh node TIG • ripple.146
12:42:17 | INFO: Blender create Mesh node TIG • ripple.147
12:42:17 | INFO: Blender create Mesh node TIG • ripple.148
12:42:17 | INFO: Blender create Mesh node TIG • ripple.149
12:42:17 | INFO: Blender create Mesh node TIG • ripple.150
12:42:17 | INFO: Blender create Mesh node TIG • ripple.151
12:42:17 | INFO: Blender create Mesh node TIG • ripple.152
12:42:17 | INFO: Blender create Mesh node TIG • ripple.153
12:42:17 | INFO: Blender create Mesh node TIG • ripple.154
12:42:17 | INFO: Blender create Mesh node TIG • ripple.155
12:42:17 | INFO: Blender create Mesh node TIG • ripple.156
12:42:17 | INFO: Blender create Mesh node TIG • ripple.157
12:42:17 | INFO: Blender create Mesh node TIG • ripple.158
12:42:17 | INFO: Blender create Mesh node TIG • ripple.159
12:42:17 | INFO: Blender create Mesh node TIG • ripple.160
12:42:17 | INFO: Blender create Mesh node TIG • ripple.161
12:42:17 | INFO: Blender create Mesh node TIG • ripple.162
12:42:17 | INFO: Blender create Mesh node TIG • ripple.163
12:42:17 | INFO: Blender create Mesh node TIG • ripple.164
12:42:17 | INFO: Blender create Mesh node TIG • ripple.165
12:42:17 | INFO: Blender create Mesh node TIG • ripple.166
12:42:17 | INFO: Blender create Mesh node TIG • ripple.167
12:42:17 | INFO: Blender create Mesh node TIG • ripple.168
12:42:17 | INFO: Blender create Mesh node TIG • ripple.169
12:42:17 | INFO: Blender create Mesh node TIG • ripple.170
12:42:17 | INFO: Blender create Mesh node TIG • ripple.171
12:42:17 | INFO: Blender create Mesh node TIG • ripple.172
12:42:17 | INFO: Blender create Mesh node TIG • ripple.173
12:42:17 | INFO: Blender create Mesh node TIG • ripple.174
12:42:17 | INFO: Blender create Mesh node TIG • ripple.175
12:42:17 | INFO: Blender create Mesh node TIG • ripple.176
12:42:17 | INFO: Blender create Mesh node TIG • ripple.177
12:42:17 | INFO: Blender create Mesh node TIG • ripple.178
12:42:17 | INFO: Blender create Mesh node TIG • ripple.179
12:42:17 | INFO: Blender create Mesh node TIG • ripple.180
12:42:17 | INFO: Blender create Mesh node TIG • ripple.181
12:42:17 | INFO: Blender create Mesh node TIG • ripple.182
12:42:17 | INFO: Blender create Mesh node TIG • ripple.183
12:42:17 | INFO: Blender create Mesh node TIG • ripple.184
12:42:17 | INFO: Blender create Mesh node TIG • ripple.185
12:42:17 | INFO: Blender create Mesh node TIG • weld bead
12:42:17 | INFO: Blender create Mesh node TIG • weld bead.001
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.001
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.002
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.003
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.004
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.005
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.006
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.007
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.008
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.009
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.010
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.011
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.012
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.013
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.014
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.015
12:42:17 | INFO: Blender create Mesh node Vertical lamp • emitter.016
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.017
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.018
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.019
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.020
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.021
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.022
12:42:18 | INFO: Blender create Mesh node Vertical lamp • emitter.023
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.001
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.002
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.003
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.004
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.005
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.006
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.007
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.008
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.009
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.010
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.011
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.012
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.013
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.014
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.015
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.016
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.017
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.018
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.019
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.020
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.021
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.022
12:42:18 | INFO: Blender create Mesh node Vertical lamp • gasket.023
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.001
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.002
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.003
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.004
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.005
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.006
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.007
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.008
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.009
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.010
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.011
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.012
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.013
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.014
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.015
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.016
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.017
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.018
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.019
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.020
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.021
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.022
12:42:18 | INFO: Blender create Mesh node Vertical lamp • optic.023
12:42:18 | INFO: Blender create Mesh node Wheel • braided bus
12:42:18 | INFO: Blender create Mesh node Wheel • braided bus.001
12:42:18 | INFO: Blender create Mesh node Wheel • braided bus.002
12:42:18 | INFO: Blender create Mesh node Windscreen
12:42:18 | INFO: Blender create Mesh node Wishbone FL
12:42:18 | INFO: Blender create Mesh node Wishbone FL.001
12:42:18 | INFO: Blender create Mesh node Wishbone FL.002
12:42:18 | INFO: Blender create Mesh node Wishbone FR
12:42:18 | INFO: Blender create Mesh node Wishbone FR.001
12:42:18 | INFO: Blender create Mesh node Wishbone FR.002
12:42:18 | INFO: Blender create Mesh node Wishbone RL
12:42:18 | INFO: Blender create Mesh node Wishbone RL.001
12:42:18 | INFO: Blender create Mesh node Wishbone RL.002
12:42:18 | INFO: Blender create Mesh node Wishbone RL.003
12:42:18 | INFO: Blender create Mesh node Wishbone RR
12:42:18 | INFO: Blender create Mesh node Wishbone RR.001
12:42:18 | INFO: Blender create Mesh node Wishbone RR.002
12:42:18 | INFO: Blender create Mesh node Wishbone RR.003
12:42:18 | INFO: Blender create Mesh node Bearing • seal FL
12:42:18 | INFO: Blender create Mesh node Bearing • spindle
12:42:18 | INFO: Blender create Mesh node Brake temperature • loom
12:42:18 | INFO: Blender create Mesh node Brake • carbon backing FL
12:42:18 | INFO: Blender create Mesh node Caliper • bleed
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • cap
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • cap.001
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • cap.002
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • cap.003
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • cap.004
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • cap.005
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • recess
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • recess.001
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • recess.002
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • recess.003
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • recess.004
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • recess.005
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • seat
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • seat.001
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • seat.002
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • seat.003
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • seat.004
12:42:18 | INFO: Blender create Mesh node Caliper • bleed port • seat.005
12:42:18 | INFO: Blender create Mesh node Caliper • bleed.001
12:42:18 | INFO: Blender create Mesh node Caliper • brake line
12:42:18 | INFO: Blender create Mesh node Caliper • bridge
12:42:18 | INFO: Blender create Mesh node Caliper • bridge.001
12:42:18 | INFO: Blender create Mesh node Caliper • bridge.002
12:42:18 | INFO: Blender create Mesh node Caliper • cap
12:42:18 | INFO: Blender create Mesh node Caliper • cap.001
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.001
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.002
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.003
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.004
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.005
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.006
12:42:18 | INFO: Blender create Mesh node Caliper • cooling fin.007
12:42:18 | INFO: Blender create Mesh node Caliper • ferrule
12:42:18 | INFO: Blender create Mesh node Caliper • ferrule.001
12:42:18 | INFO: Blender create Mesh node Caliper • machined bridge FL
12:42:18 | INFO: Blender create Mesh node Caliper • shoulder
12:42:18 | INFO: Blender create Mesh node Caliper • shoulder.001
12:42:18 | INFO: Blender create Mesh node Caliper • tie
12:42:18 | INFO: Blender create Mesh node Caliper • tie.001
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.001
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.002
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.003
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.004
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.005
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.006
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.007
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.008
12:42:18 | INFO: Blender create Mesh node Duct rivet • cap.009
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.001
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.002
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.003
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.004
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.005
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.006
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.007
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.008
12:42:18 | INFO: Blender create Mesh node Duct rivet • recess.009
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.001
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.002
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.003
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.004
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.005
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.006
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.007
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.008
12:42:18 | INFO: Blender create Mesh node Duct rivet • seat.009
12:42:18 | INFO: Blender create Mesh node Duct • radial guide
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.001
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.002
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.003
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.004
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.005
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.006
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.007
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.008
12:42:18 | INFO: Blender create Mesh node Duct • radial guide.009
12:42:18 | INFO: Blender create Mesh node Friction pad
12:42:18 | INFO: Blender create Mesh node Friction pad.001
12:42:18 | INFO: Blender create Mesh node Piston • bore
12:42:18 | INFO: Blender create Mesh node Piston • bore.001
12:42:18 | INFO: Blender create Mesh node Piston • bore.002
12:42:18 | INFO: Blender create Mesh node Piston • bore.003
12:42:18 | INFO: Blender create Mesh node Piston • bore.004
12:42:18 | INFO: Blender create Mesh node Piston • bore.005
12:42:18 | INFO: Blender create Mesh node Piston • bore.006
12:42:18 | INFO: Blender create Mesh node Piston • bore.007
12:42:18 | INFO: Blender create Mesh node Piston • bore.008
12:42:18 | INFO: Blender create Mesh node Piston • bore.009
12:42:18 | INFO: Blender create Mesh node Piston • bore.010
12:42:18 | INFO: Blender create Mesh node Piston • bore.011
12:42:18 | INFO: Blender create Mesh node Piston • cap
12:42:18 | INFO: Blender create Mesh node Piston • cap.001
12:42:18 | INFO: Blender create Mesh node Piston • cap.002
12:42:18 | INFO: Blender create Mesh node Piston • recess
12:42:18 | INFO: Blender create Mesh node Piston • recess.001
12:42:18 | INFO: Blender create Mesh node Piston • recess.002
12:42:18 | INFO: Blender create Mesh node Piston • seat
12:42:18 | INFO: Blender create Mesh node Piston • seat.001
12:42:18 | INFO: Blender create Mesh node Piston • seat.002
12:42:18 | INFO: Blender create Mesh node Axle • continuous thread FL
12:42:18 | INFO: Blender create Mesh node Axle • dark bore FL
12:42:18 | INFO: Blender create Mesh node Axle • recess
12:42:18 | INFO: Blender create Mesh node Axle • through bore FL
12:42:18 | INFO: Blender create Mesh node Bell • vane
12:42:18 | INFO: Blender create Mesh node Bell • vane.001
12:42:18 | INFO: Blender create Mesh node Bell • vane.002
12:42:18 | INFO: Blender create Mesh node Bell • vane.003
12:42:18 | INFO: Blender create Mesh node Bell • vane.004
12:42:18 | INFO: Blender create Mesh node Bell • vane.005
12:42:18 | INFO: Blender create Mesh node Bell • vane.006
12:42:18 | INFO: Blender create Mesh node Bell • vane.007
12:42:18 | INFO: Blender create Mesh node Bell • vane.008
12:42:18 | INFO: Blender create Mesh node Bell • vane.009
12:42:18 | INFO: Blender create Mesh node Bell • vane.010
12:42:18 | INFO: Blender create Mesh node Bell • vane.011
12:42:18 | INFO: Blender create Mesh node Anodised locking face FL
12:42:18 | INFO: Blender create Mesh node Diamond cut • edge FL
12:42:18 | INFO: Blender create Mesh node Drive seat FL
12:42:18 | INFO: Blender create Mesh node Hub witness FL
12:42:18 | INFO: Blender create Mesh node Inboard rim seat FL
12:42:18 | INFO: Blender create Mesh node Inner barrel • rib FL
12:42:19 | INFO: Blender create Mesh node Inner barrel • rib FL.001
12:42:19 | INFO: Blender create Mesh node Key • cap
12:42:19 | INFO: Blender create Mesh node Key • cap.001
12:42:19 | INFO: Blender create Mesh node Key • cap.002
12:42:19 | INFO: Blender create Mesh node Key • recess
12:42:19 | INFO: Blender create Mesh node Key • recess.001
12:42:19 | INFO: Blender create Mesh node Key • recess.002
12:42:19 | INFO: Blender create Mesh node Key • seat
12:42:19 | INFO: Blender create Mesh node Key • seat.001
12:42:19 | INFO: Blender create Mesh node Key • seat.002
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.001
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.002
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.003
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.004
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.005
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.006
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.007
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.008
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.009
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.010
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.011
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.012
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.013
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.014
12:42:19 | INFO: Blender create Mesh node Nut • drive tooth.015
12:42:19 | INFO: Blender create Mesh node Nut • relief
12:42:19 | INFO: Blender create Mesh node Nut • relief.001
12:42:19 | INFO: Blender create Mesh node Nut • relief.002
12:42:19 | INFO: Blender create Mesh node Nut • relief.003
12:42:19 | INFO: Blender create Mesh node Nut • relief.004
12:42:19 | INFO: Blender create Mesh node Nut • relief.005
12:42:19 | INFO: Blender create Mesh node Nut • relief.006
12:42:19 | INFO: Blender create Mesh node Nut • relief.007
12:42:19 | INFO: Blender create Mesh node Nut • relief.008
12:42:19 | INFO: Blender create Mesh node Nut • relief.009
12:42:19 | INFO: Blender create Mesh node Nut • relief.010
12:42:19 | INFO: Blender create Mesh node Nut • relief.011
12:42:19 | INFO: Blender create Mesh node Nut • relief.012
12:42:19 | INFO: Blender create Mesh node Nut • relief.013
12:42:19 | INFO: Blender create Mesh node Nut • relief.014
12:42:19 | INFO: Blender create Mesh node Nut • relief.015
12:42:19 | INFO: Blender create Mesh node Open spokes FL
12:42:19 | INFO: Blender create Mesh node P Zero • tread FL
12:42:19 | INFO: Blender create Mesh node Pearl ring FL
12:42:19 | INFO: Blender create Mesh node Pearl • fine edge FL
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • cap
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • cap.001
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • cap.002
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • cap.003
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • cap.004
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • recess
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • recess.001
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • recess.002
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • recess.003
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • recess.004
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • seat
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • seat.001
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • seat.002
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • seat.003
12:42:19 | INFO: Blender create Mesh node Rim • quarter turn • seat.004
12:42:19 | INFO: Blender create Mesh node Safety key
12:42:19 | INFO: Blender create Mesh node Safety key.001
12:42:19 | INFO: Blender create Mesh node Safety key.002
12:42:19 | INFO: Blender create Mesh node Sealing bead FL
12:42:19 | INFO: Blender create Mesh node Spoke • insert • cap
12:42:19 | INFO: Blender create Mesh node Spoke • insert • cap.001
12:42:19 | INFO: Blender create Mesh node Spoke • insert • cap.002
12:42:19 | INFO: Blender create Mesh node Spoke • insert • cap.003
12:42:19 | INFO: Blender create Mesh node Spoke • insert • cap.004
12:42:19 | INFO: Blender create Mesh node Spoke • insert • recess
12:42:19 | INFO: Blender create Mesh node Spoke • insert • recess.001
12:42:19 | INFO: Blender create Mesh node Spoke • insert • recess.002
12:42:19 | INFO: Blender create Mesh node Spoke • insert • recess.003
12:42:19 | INFO: Blender create Mesh node Spoke • insert • recess.004
12:42:19 | INFO: Blender create Mesh node Spoke • insert • seat
12:42:19 | INFO: Blender create Mesh node Spoke • insert • seat.001
12:42:19 | INFO: Blender create Mesh node Spoke • insert • seat.002
12:42:19 | INFO: Blender create Mesh node Spoke • insert • seat.003
12:42:19 | INFO: Blender create Mesh node Spoke • insert • seat.004
12:42:19 | INFO: Blender create Mesh node Titanium spline socket FL
12:42:19 | INFO: Blender create Mesh node TPMS • rubber gland
12:42:19 | INFO: Blender create Mesh node Tyre • mould rib FL
12:42:19 | INFO: Blender create Mesh node Tyre • mould rib FL.001
12:42:19 | INFO: Blender create Mesh node Tyre • mould rib FL.002
12:42:19 | INFO: Blender create Mesh node Tyre • mould rib FL.003
12:42:19 | INFO: Blender create Mesh node Tyre • sidewall inner FL
12:42:19 | INFO: Blender create Mesh node Tyre • sidewall outer FL
12:42:19 | INFO: Blender create Mesh node Valve • grip
12:42:19 | INFO: Blender create Mesh node Valve • grip.001
12:42:19 | INFO: Blender create Mesh node Valve • grip.002
12:42:19 | INFO: Blender create Mesh node Valve • grip.003
12:42:19 | INFO: Blender create Mesh node Valve • hex cap
12:42:19 | INFO: Blender create Mesh node Valve • threaded stem
12:42:19 | INFO: Blender create Mesh node Drive stud • foot
12:42:19 | INFO: Blender create Mesh node Drive stud • foot.001
12:42:19 | INFO: Blender create Mesh node Drive stud • foot.002
12:42:19 | INFO: Blender create Mesh node Drive stud • foot.003
12:42:19 | INFO: Blender create Mesh node Drive stud • foot.004
12:42:19 | INFO: Blender create Mesh node Drive stud • foot.005
12:42:19 | INFO: Blender create Mesh node Drive stud • pin
12:42:19 | INFO: Blender create Mesh node Drive stud • pin.001
12:42:19 | INFO: Blender create Mesh node Drive stud • pin.002
12:42:19 | INFO: Blender create Mesh node Drive stud • pin.003
12:42:19 | INFO: Blender create Mesh node Drive stud • pin.004
12:42:19 | INFO: Blender create Mesh node Drive stud • pin.005
12:42:19 | INFO: Blender create Mesh node Drive stud • socket
12:42:19 | INFO: Blender create Mesh node Drive stud • socket.001
12:42:19 | INFO: Blender create Mesh node Drive stud • socket.002
12:42:19 | INFO: Blender create Mesh node Drive stud • socket.003
12:42:19 | INFO: Blender create Mesh node Drive stud • socket.004
12:42:19 | INFO: Blender create Mesh node Drive stud • socket.005
12:42:19 | INFO: Blender create Mesh node Hat • drive bush
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.001
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.002
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.003
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.004
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.005
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.006
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.007
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.008
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.009
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.010
12:42:19 | INFO: Blender create Mesh node Hat • drive bush.011
12:42:19 | INFO: Blender create Mesh node Hat • drive tab
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.001
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.002
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.003
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.004
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.005
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.006
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.007
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.008
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.009
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.010
12:42:19 | INFO: Blender create Mesh node Hat • drive tab.011
12:42:19 | INFO: Blender create Mesh node Hat • heat shield
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.001
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.002
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.003
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.004
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.005
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.006
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.007
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.008
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.009
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.010
12:42:19 | INFO: Blender create Mesh node Hat • heat shield.011
12:42:19 | INFO: Blender create Mesh node Hat • step FL
12:42:19 | INFO: Blender create Mesh node Hat • step FL.001
12:42:19 | INFO: Blender create Mesh node Hat • step FL.002
12:42:19 | INFO: Blender create Mesh node Hat • step FL.003
12:42:19 | INFO: Blender create Mesh node Hat • torx
12:42:19 | INFO: Blender create Mesh node Hat • torx.001
12:42:19 | INFO: Blender create Mesh node Hat • torx.002
12:42:19 | INFO: Blender create Mesh node Hat • torx.003
12:42:19 | INFO: Blender create Mesh node Hat • torx.004
12:42:19 | INFO: Blender create Mesh node Hat • torx.005
12:42:19 | INFO: Blender create Mesh node Hat • torx.006
12:42:19 | INFO: Blender create Mesh node Hat • torx.007
12:42:19 | INFO: Blender create Mesh node Hat • torx.008
12:42:19 | INFO: Blender create Mesh node Hat • torx.009
12:42:19 | INFO: Blender create Mesh node Hat • torx.010
12:42:19 | INFO: Blender create Mesh node Hat • torx.011
12:42:19 | INFO: Blender create Mesh node Hub • helical thread FL
12:42:19 | INFO: Blender create Mesh node Hub • serration
12:42:19 | INFO: Blender create Mesh node Hub • serration.001
12:42:19 | INFO: Blender create Mesh node Hub • serration.002
12:42:19 | INFO: Blender create Mesh node Hub • serration.003
12:42:19 | INFO: Blender create Mesh node Hub • serration.004
12:42:19 | INFO: Blender create Mesh node Hub • serration.005
12:42:19 | INFO: Blender create Mesh node Hub • serration.006
12:42:19 | INFO: Blender create Mesh node Hub • serration.007
12:42:19 | INFO: Blender create Mesh node Hub • serration.008
12:42:19 | INFO: Blender create Mesh node Hub • serration.009
12:42:19 | INFO: Blender create Mesh node Hub • serration.010
12:42:19 | INFO: Blender create Mesh node Hub • serration.011
12:42:19 | INFO: Blender create Mesh node Hub • serration.012
12:42:19 | INFO: Blender create Mesh node Hub • serration.013
12:42:19 | INFO: Blender create Mesh node Hub • serration.014
12:42:19 | INFO: Blender create Mesh node Hub • serration.015
12:42:20 | INFO: Blender create Mesh node Latch • pin
12:42:20 | INFO: Blender create Mesh node Latch • pin.001
12:42:20 | INFO: Blender create Mesh node Latch • pin.002
12:42:20 | INFO: Blender create Mesh node Matrix • 1008 drilled ports FL
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.001
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.002
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.003
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.004
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.005
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.006
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.007
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.008
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.009
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.010
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • cap.011
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.001
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.002
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.003
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.004
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.005
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.006
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.007
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.008
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.009
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.010
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • recess.011
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.001
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.002
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.003
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.004
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.005
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.006
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.007
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.008
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.009
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.010
12:42:20 | INFO: Blender create Mesh node Rotor bobbin • seat.011
12:42:20 | INFO: Blender create Mesh node Rotor • bell FL
12:42:20 | INFO: Blender create Mesh node Rotor • friction ring FL
12:42:20 | INFO: Blender create Mesh node Rotor • friction ring FL.001
12:42:20 | INFO: Blender create Mesh node Rotor • swept edge FL
12:42:20 | INFO: Blender create Mesh node Rotor • swept edge FL.001
12:42:20 | INFO: Blender create Mesh node Rotor • swept edge FL.002
12:42:20 | INFO: Blender create Mesh node Rotor • swept edge FL.003
12:42:20 | INFO: Blender create Mesh node Rotor • swept edge FL.004
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.001
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.002
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.003
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.004
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.005
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.006
12:42:20 | INFO: Blender create Mesh node Rotor • swept groove FL.007
12:42:20 | INFO: Blender create Mesh node Rotor • ventilation vanes FL
12:42:20 | INFO: Blender create Mesh node Secondary safety spring
12:42:20 | INFO: Blender create Mesh node Secondary safety spring.001
12:42:20 | INFO: Blender create Mesh node Secondary safety spring.002
12:42:20 | INFO: Blender create Mesh node Splined tube FL
12:42:20 | INFO: Blender create Mesh node Spring • retainer
12:42:20 | INFO: Blender create Mesh node Spring • retainer.001
12:42:20 | INFO: Blender create Mesh node Spring • retainer.002
12:42:20 | INFO: Blender create Mesh node Thermocouple • crimp
12:42:20 | INFO: Blender create Mesh node Thermocouple • crimp.001
12:42:20 | INFO: Blender create Mesh node Carbon duct and drum FL
12:42:20 | INFO: Blender create Mesh node Turning vane FL
12:42:20 | INFO: Blender create Mesh node Upright • joint • cap
12:42:20 | INFO: Blender create Mesh node Upright • joint • cap.001
12:42:20 | INFO: Blender create Mesh node Upright • joint • cap.002
12:42:20 | INFO: Blender create Mesh node Upright • joint • cap.003
12:42:20 | INFO: Blender create Mesh node Upright • joint • recess
12:42:20 | INFO: Blender create Mesh node Upright • joint • recess.001
12:42:20 | INFO: Blender create Mesh node Upright • joint • recess.002
12:42:20 | INFO: Blender create Mesh node Upright • joint • recess.003
12:42:20 | INFO: Blender create Mesh node Upright • joint • seat
12:42:20 | INFO: Blender create Mesh node Upright • joint • seat.001
12:42:20 | INFO: Blender create Mesh node Upright • joint • seat.002
12:42:20 | INFO: Blender create Mesh node Upright • joint • seat.003
12:42:20 | INFO: Blender create Mesh node Bearing • seal FR
12:42:20 | INFO: Blender create Mesh node Bearing • spindle.002
12:42:20 | INFO: Blender create Mesh node Brake temperature • loom.002
12:42:20 | INFO: Blender create Mesh node Brake • carbon backing FR
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • cap.012
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • cap.013
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • cap.014
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • cap.015
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • cap.016
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • cap.017
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • recess.012
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • recess.013
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • recess.014
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • recess.015
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • recess.016
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • recess.017
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • seat.012
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • seat.013
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • seat.014
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • seat.015
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • seat.016
12:42:20 | INFO: Blender create Mesh node Caliper • bleed port • seat.017
12:42:20 | INFO: Blender create Mesh node Caliper • bleed.004
12:42:20 | INFO: Blender create Mesh node Caliper • bleed.005
12:42:20 | INFO: Blender create Mesh node Caliper • brake line.002
12:42:20 | INFO: Blender create Mesh node Caliper • bridge.006
12:42:20 | INFO: Blender create Mesh node Caliper • bridge.007
12:42:20 | INFO: Blender create Mesh node Caliper • bridge.008
12:42:20 | INFO: Blender create Mesh node Caliper • cap.004
12:42:20 | INFO: Blender create Mesh node Caliper • cap.005
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.016
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.017
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.018
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.019
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.020
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.021
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.022
12:42:20 | INFO: Blender create Mesh node Caliper • cooling fin.023
12:42:20 | INFO: Blender create Mesh node Caliper • ferrule.004
12:42:20 | INFO: Blender create Mesh node Caliper • ferrule.005
12:42:20 | INFO: Blender create Mesh node Caliper • machined bridge FR
12:42:20 | INFO: Blender create Mesh node Caliper • shoulder.004
12:42:21 | INFO: Blender create Mesh node Caliper • shoulder.005
12:42:21 | INFO: Blender create Mesh node Caliper • tie.004
12:42:21 | INFO: Blender create Mesh node Caliper • tie.005
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.020
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.021
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.022
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.023
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.024
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.025
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.026
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.027
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.028
12:42:21 | INFO: Blender create Mesh node Duct rivet • cap.029
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.020
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.021
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.022
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.023
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.024
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.025
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.026
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.027
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.028
12:42:21 | INFO: Blender create Mesh node Duct rivet • recess.029
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.020
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.021
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.022
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.023
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.024
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.025
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.026
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.027
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.028
12:42:21 | INFO: Blender create Mesh node Duct rivet • seat.029
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.020
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.021
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.022
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.023
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.024
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.025
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.026
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.027
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.028
12:42:21 | INFO: Blender create Mesh node Duct • radial guide.029
12:42:21 | INFO: Blender create Mesh node Friction pad.004
12:42:21 | INFO: Blender create Mesh node Friction pad.005
12:42:21 | INFO: Blender create Mesh node Piston • bore.024
12:42:21 | INFO: Blender create Mesh node Piston • bore.025
12:42:21 | INFO: Blender create Mesh node Piston • bore.026
12:42:21 | INFO: Blender create Mesh node Piston • bore.027
12:42:21 | INFO: Blender create Mesh node Piston • bore.028
12:42:21 | INFO: Blender create Mesh node Piston • bore.029
12:42:21 | INFO: Blender create Mesh node Piston • bore.030
12:42:21 | INFO: Blender create Mesh node Piston • bore.031
12:42:21 | INFO: Blender create Mesh node Piston • bore.032
12:42:21 | INFO: Blender create Mesh node Piston • bore.033
12:42:21 | INFO: Blender create Mesh node Piston • bore.034
12:42:21 | INFO: Blender create Mesh node Piston • bore.035
12:42:21 | INFO: Blender create Mesh node Piston • cap.006
12:42:21 | INFO: Blender create Mesh node Piston • cap.007
12:42:21 | INFO: Blender create Mesh node Piston • cap.008
12:42:21 | INFO: Blender create Mesh node Piston • recess.006
12:42:21 | INFO: Blender create Mesh node Piston • recess.007
12:42:21 | INFO: Blender create Mesh node Piston • recess.008
12:42:21 | INFO: Blender create Mesh node Piston • seat.006
12:42:21 | INFO: Blender create Mesh node Piston • seat.007
12:42:21 | INFO: Blender create Mesh node Piston • seat.008
12:42:21 | INFO: Blender create Mesh node Axle • continuous thread FR
12:42:21 | INFO: Blender create Mesh node Axle • dark bore FR
12:42:21 | INFO: Blender create Mesh node Axle • recess.002
12:42:21 | INFO: Blender create Mesh node Axle • through bore FR
12:42:21 | INFO: Blender create Mesh node Bell • vane.024
12:42:21 | INFO: Blender create Mesh node Bell • vane.025
12:42:21 | INFO: Blender create Mesh node Bell • vane.026
12:42:21 | INFO: Blender create Mesh node Bell • vane.027
12:42:21 | INFO: Blender create Mesh node Bell • vane.028
12:42:21 | INFO: Blender create Mesh node Bell • vane.029
12:42:21 | INFO: Blender create Mesh node Bell • vane.030
12:42:21 | INFO: Blender create Mesh node Bell • vane.031
12:42:21 | INFO: Blender create Mesh node Bell • vane.032
12:42:21 | INFO: Blender create Mesh node Bell • vane.033
12:42:21 | INFO: Blender create Mesh node Bell • vane.034
12:42:21 | INFO: Blender create Mesh node Bell • vane.035
12:42:21 | INFO: Blender create Mesh node Anodised locking face FR
12:42:21 | INFO: Blender create Mesh node Diamond cut • edge FR
12:42:21 | INFO: Blender create Mesh node Drive seat FR
12:42:21 | INFO: Blender create Mesh node Hub witness FR
12:42:21 | INFO: Blender create Mesh node Inboard rim seat FR
12:42:21 | INFO: Blender create Mesh node Inner barrel • rib FR
12:42:21 | INFO: Blender create Mesh node Inner barrel • rib FR.001
12:42:21 | INFO: Blender create Mesh node Key • cap.006
12:42:21 | INFO: Blender create Mesh node Key • cap.007
12:42:21 | INFO: Blender create Mesh node Key • cap.008
12:42:21 | INFO: Blender create Mesh node Key • recess.006
12:42:21 | INFO: Blender create Mesh node Key • recess.007
12:42:21 | INFO: Blender create Mesh node Key • recess.008
12:42:21 | INFO: Blender create Mesh node Key • seat.006
12:42:21 | INFO: Blender create Mesh node Key • seat.007
12:42:21 | INFO: Blender create Mesh node Key • seat.008
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.032
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.033
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.034
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.035
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.036
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.037
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.038
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.039
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.040
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.041
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.042
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.043
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.044
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.045
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.046
12:42:21 | INFO: Blender create Mesh node Nut • drive tooth.047
12:42:21 | INFO: Blender create Mesh node Nut • relief.032
12:42:21 | INFO: Blender create Mesh node Nut • relief.033
12:42:21 | INFO: Blender create Mesh node Nut • relief.034
12:42:21 | INFO: Blender create Mesh node Nut • relief.035
12:42:21 | INFO: Blender create Mesh node Nut • relief.036
12:42:21 | INFO: Blender create Mesh node Nut • relief.037
12:42:21 | INFO: Blender create Mesh node Nut • relief.038
12:42:21 | INFO: Blender create Mesh node Nut • relief.039
12:42:21 | INFO: Blender create Mesh node Nut • relief.040
12:42:21 | INFO: Blender create Mesh node Nut • relief.041
12:42:21 | INFO: Blender create Mesh node Nut • relief.042
12:42:21 | INFO: Blender create Mesh node Nut • relief.043
12:42:21 | INFO: Blender create Mesh node Nut • relief.044
12:42:21 | INFO: Blender create Mesh node Nut • relief.045
12:42:21 | INFO: Blender create Mesh node Nut • relief.046
12:42:21 | INFO: Blender create Mesh node Nut • relief.047
12:42:21 | INFO: Blender create Mesh node Open spokes FR
12:42:21 | INFO: Blender create Mesh node P Zero • tread FR
12:42:21 | INFO: Blender create Mesh node Pearl ring FR
12:42:21 | INFO: Blender create Mesh node Pearl • fine edge FR
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • cap.010
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • cap.011
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • cap.012
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • cap.013
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • cap.014
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • recess.010
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • recess.011
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • recess.012
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • recess.013
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • recess.014
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • seat.010
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • seat.011
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • seat.012
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • seat.013
12:42:21 | INFO: Blender create Mesh node Rim • quarter turn • seat.014
12:42:21 | INFO: Blender create Mesh node Safety key.006
12:42:21 | INFO: Blender create Mesh node Safety key.007
12:42:21 | INFO: Blender create Mesh node Safety key.008
12:42:21 | INFO: Blender create Mesh node Sealing bead FR
12:42:21 | INFO: Blender create Mesh node Spoke • insert • cap.010
12:42:21 | INFO: Blender create Mesh node Spoke • insert • cap.011
12:42:21 | INFO: Blender create Mesh node Spoke • insert • cap.012
12:42:21 | INFO: Blender create Mesh node Spoke • insert • cap.013
12:42:21 | INFO: Blender create Mesh node Spoke • insert • cap.014
12:42:21 | INFO: Blender create Mesh node Spoke • insert • recess.010
12:42:21 | INFO: Blender create Mesh node Spoke • insert • recess.011
12:42:21 | INFO: Blender create Mesh node Spoke • insert • recess.012
12:42:21 | INFO: Blender create Mesh node Spoke • insert • recess.013
12:42:21 | INFO: Blender create Mesh node Spoke • insert • recess.014
12:42:21 | INFO: Blender create Mesh node Spoke • insert • seat.010
12:42:21 | INFO: Blender create Mesh node Spoke • insert • seat.011
12:42:21 | INFO: Blender create Mesh node Spoke • insert • seat.012
12:42:21 | INFO: Blender create Mesh node Spoke • insert • seat.013
12:42:21 | INFO: Blender create Mesh node Spoke • insert • seat.014
12:42:21 | INFO: Blender create Mesh node Titanium spline socket FR
12:42:21 | INFO: Blender create Mesh node TPMS • rubber gland.002
12:42:21 | INFO: Blender create Mesh node Tyre • mould rib FR
12:42:21 | INFO: Blender create Mesh node Tyre • mould rib FR.001
12:42:21 | INFO: Blender create Mesh node Tyre • mould rib FR.002
12:42:21 | INFO: Blender create Mesh node Tyre • mould rib FR.003
12:42:22 | INFO: Blender create Mesh node Tyre • sidewall inner FR
12:42:22 | INFO: Blender create Mesh node Tyre • sidewall outer FR
12:42:22 | INFO: Blender create Mesh node Valve • grip.008
12:42:22 | INFO: Blender create Mesh node Valve • grip.009
12:42:22 | INFO: Blender create Mesh node Valve • grip.010
12:42:22 | INFO: Blender create Mesh node Valve • grip.011
12:42:22 | INFO: Blender create Mesh node Valve • hex cap.002
12:42:22 | INFO: Blender create Mesh node Valve • threaded stem.002
12:42:22 | INFO: Blender create Mesh node Drive stud • foot.012
12:42:22 | INFO: Blender create Mesh node Drive stud • foot.013
12:42:22 | INFO: Blender create Mesh node Drive stud • foot.014
12:42:22 | INFO: Blender create Mesh node Drive stud • foot.015
12:42:22 | INFO: Blender create Mesh node Drive stud • foot.016
12:42:22 | INFO: Blender create Mesh node Drive stud • foot.017
12:42:22 | INFO: Blender create Mesh node Drive stud • pin.012
12:42:22 | INFO: Blender create Mesh node Drive stud • pin.013
12:42:22 | INFO: Blender create Mesh node Drive stud • pin.014
12:42:22 | INFO: Blender create Mesh node Drive stud • pin.015
12:42:22 | INFO: Blender create Mesh node Drive stud • pin.016
12:42:22 | INFO: Blender create Mesh node Drive stud • pin.017
12:42:22 | INFO: Blender create Mesh node Drive stud • socket.012
12:42:22 | INFO: Blender create Mesh node Drive stud • socket.013
12:42:22 | INFO: Blender create Mesh node Drive stud • socket.014
12:42:22 | INFO: Blender create Mesh node Drive stud • socket.015
12:42:22 | INFO: Blender create Mesh node Drive stud • socket.016
12:42:22 | INFO: Blender create Mesh node Drive stud • socket.017
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.024
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.025
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.026
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.027
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.028
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.029
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.030
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.031
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.032
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.033
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.034
12:42:22 | INFO: Blender create Mesh node Hat • drive bush.035
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.024
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.025
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.026
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.027
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.028
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.029
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.030
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.031
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.032
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.033
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.034
12:42:22 | INFO: Blender create Mesh node Hat • drive tab.035
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.024
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.025
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.026
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.027
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.028
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.029
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.030
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.031
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.032
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.033
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.034
12:42:22 | INFO: Blender create Mesh node Hat • heat shield.035
12:42:22 | INFO: Blender create Mesh node Hat • step FR
12:42:22 | INFO: Blender create Mesh node Hat • step FR.001
12:42:22 | INFO: Blender create Mesh node Hat • step FR.002
12:42:22 | INFO: Blender create Mesh node Hat • step FR.003
12:42:22 | INFO: Blender create Mesh node Hat • torx.024
12:42:22 | INFO: Blender create Mesh node Hat • torx.025
12:42:22 | INFO: Blender create Mesh node Hat • torx.026
12:42:22 | INFO: Blender create Mesh node Hat • torx.027
12:42:22 | INFO: Blender create Mesh node Hat • torx.028
12:42:22 | INFO: Blender create Mesh node Hat • torx.029
12:42:22 | INFO: Blender create Mesh node Hat • torx.030
12:42:22 | INFO: Blender create Mesh node Hat • torx.031
12:42:22 | INFO: Blender create Mesh node Hat • torx.032
12:42:22 | INFO: Blender create Mesh node Hat • torx.033
12:42:22 | INFO: Blender create Mesh node Hat • torx.034
12:42:22 | INFO: Blender create Mesh node Hat • torx.035
12:42:22 | INFO: Blender create Mesh node Hub • helical thread FR
12:42:22 | INFO: Blender create Mesh node Hub • serration.032
12:42:22 | INFO: Blender create Mesh node Hub • serration.033
12:42:22 | INFO: Blender create Mesh node Hub • serration.034
12:42:22 | INFO: Blender create Mesh node Hub • serration.035
12:42:22 | INFO: Blender create Mesh node Hub • serration.036
12:42:22 | INFO: Blender create Mesh node Hub • serration.037
12:42:22 | INFO: Blender create Mesh node Hub • serration.038
12:42:22 | INFO: Blender create Mesh node Hub • serration.039
12:42:22 | INFO: Blender create Mesh node Hub • serration.040
12:42:22 | INFO: Blender create Mesh node Hub • serration.041
12:42:22 | INFO: Blender create Mesh node Hub • serration.042
12:42:22 | INFO: Blender create Mesh node Hub • serration.043
12:42:22 | INFO: Blender create Mesh node Hub • serration.044
12:42:22 | INFO: Blender create Mesh node Hub • serration.045
12:42:22 | INFO: Blender create Mesh node Hub • serration.046
12:42:22 | INFO: Blender create Mesh node Hub • serration.047
12:42:22 | INFO: Blender create Mesh node Latch • pin.006
12:42:22 | INFO: Blender create Mesh node Latch • pin.007
12:42:22 | INFO: Blender create Mesh node Latch • pin.008
12:42:22 | INFO: Blender create Mesh node Matrix • 1008 drilled ports FR
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.024
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.025
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.026
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.027
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.028
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.029
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.030
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.031
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.032
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.033
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.034
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • cap.035
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.024
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.025
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.026
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.027
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.028
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.029
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.030
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.031
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.032
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.033
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.034
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • recess.035
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.024
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.025
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.026
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.027
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.028
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.029
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.030
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.031
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.032
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.033
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.034
12:42:22 | INFO: Blender create Mesh node Rotor bobbin • seat.035
12:42:22 | INFO: Blender create Mesh node Rotor • bell FR
12:42:22 | INFO: Blender create Mesh node Rotor • friction ring FR
12:42:22 | INFO: Blender create Mesh node Rotor • friction ring FR.001
12:42:22 | INFO: Blender create Mesh node Rotor • swept edge FR
12:42:22 | INFO: Blender create Mesh node Rotor • swept edge FR.001
12:42:22 | INFO: Blender create Mesh node Rotor • swept edge FR.002
12:42:22 | INFO: Blender create Mesh node Rotor • swept edge FR.003
12:42:22 | INFO: Blender create Mesh node Rotor • swept edge FR.004
12:42:22 | INFO: Blender create Mesh node Rotor • swept groove FR
12:42:22 | INFO: Blender create Mesh node Rotor • swept groove FR.001
12:42:22 | INFO: Blender create Mesh node Rotor • swept groove FR.002
12:42:22 | INFO: Blender create Mesh node Rotor • swept groove FR.003
12:42:23 | INFO: Blender create Mesh node Rotor • swept groove FR.004
12:42:23 | INFO: Blender create Mesh node Rotor • swept groove FR.005
12:42:23 | INFO: Blender create Mesh node Rotor • swept groove FR.006
12:42:23 | INFO: Blender create Mesh node Rotor • swept groove FR.007
12:42:23 | INFO: Blender create Mesh node Rotor • ventilation vanes FR
12:42:23 | INFO: Blender create Mesh node Secondary safety spring.006
12:42:23 | INFO: Blender create Mesh node Secondary safety spring.007
12:42:23 | INFO: Blender create Mesh node Secondary safety spring.008
12:42:23 | INFO: Blender create Mesh node Splined tube FR
12:42:23 | INFO: Blender create Mesh node Spring • retainer.006
12:42:23 | INFO: Blender create Mesh node Spring • retainer.007
12:42:23 | INFO: Blender create Mesh node Spring • retainer.008
12:42:23 | INFO: Blender create Mesh node Thermocouple • crimp.004
12:42:23 | INFO: Blender create Mesh node Thermocouple • crimp.005
12:42:23 | INFO: Blender create Mesh node Carbon duct and drum FR
12:42:23 | INFO: Blender create Mesh node Turning vane FR
12:42:23 | INFO: Blender create Mesh node Upright • joint • cap.007
12:42:23 | INFO: Blender create Mesh node Upright • joint • cap.008
12:42:23 | INFO: Blender create Mesh node Upright • joint • cap.009
12:42:23 | INFO: Blender create Mesh node Upright • joint • cap.010
12:42:23 | INFO: Blender create Mesh node Upright • joint • recess.007
12:42:23 | INFO: Blender create Mesh node Upright • joint • recess.008
12:42:23 | INFO: Blender create Mesh node Upright • joint • recess.009
12:42:23 | INFO: Blender create Mesh node Upright • joint • recess.010
12:42:23 | INFO: Blender create Mesh node Upright • joint • seat.007
12:42:23 | INFO: Blender create Mesh node Upright • joint • seat.008
12:42:23 | INFO: Blender create Mesh node Upright • joint • seat.009
12:42:23 | INFO: Blender create Mesh node Upright • joint • seat.010
12:42:23 | INFO: Blender create Mesh node Bearing • seal RL
12:42:23 | INFO: Blender create Mesh node Bearing • spindle.001
12:42:23 | INFO: Blender create Mesh node Brake temperature • loom.001
12:42:23 | INFO: Blender create Mesh node Brake • carbon backing RL
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • cap.006
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • cap.007
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • cap.008
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • cap.009
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • cap.010
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • cap.011
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • recess.006
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • recess.007
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • recess.008
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • recess.009
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • recess.010
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • recess.011
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • seat.006
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • seat.007
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • seat.008
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • seat.009
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • seat.010
12:42:23 | INFO: Blender create Mesh node Caliper • bleed port • seat.011
12:42:23 | INFO: Blender create Mesh node Caliper • bleed.002
12:42:23 | INFO: Blender create Mesh node Caliper • bleed.003
12:42:23 | INFO: Blender create Mesh node Caliper • brake line.001
12:42:23 | INFO: Blender create Mesh node Caliper • bridge.003
12:42:23 | INFO: Blender create Mesh node Caliper • bridge.004
12:42:23 | INFO: Blender create Mesh node Caliper • bridge.005
12:42:23 | INFO: Blender create Mesh node Caliper • cap.002
12:42:23 | INFO: Blender create Mesh node Caliper • cap.003
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.008
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.009
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.010
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.011
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.012
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.013
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.014
12:42:23 | INFO: Blender create Mesh node Caliper • cooling fin.015
12:42:23 | INFO: Blender create Mesh node Caliper • ferrule.002
12:42:23 | INFO: Blender create Mesh node Caliper • ferrule.003
12:42:23 | INFO: Blender create Mesh node Caliper • machined bridge RL
12:42:23 | INFO: Blender create Mesh node Caliper • shoulder.002
12:42:23 | INFO: Blender create Mesh node Caliper • shoulder.003
12:42:23 | INFO: Blender create Mesh node Caliper • tie.002
12:42:23 | INFO: Blender create Mesh node Caliper • tie.003
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.010
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.011
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.012
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.013
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.014
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.015
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.016
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.017
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.018
12:42:23 | INFO: Blender create Mesh node Duct rivet • cap.019
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.010
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.011
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.012
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.013
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.014
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.015
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.016
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.017
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.018
12:42:23 | INFO: Blender create Mesh node Duct rivet • recess.019
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.010
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.011
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.012
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.013
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.014
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.015
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.016
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.017
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.018
12:42:23 | INFO: Blender create Mesh node Duct rivet • seat.019
12:42:23 | INFO: Blender create Mesh node Duct • radial guide.010
12:42:23 | INFO: Blender create Mesh node Duct • radial guide.011
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.012
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.013
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.014
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.015
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.016
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.017
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.018
12:42:24 | INFO: Blender create Mesh node Duct • radial guide.019
12:42:24 | INFO: Blender create Mesh node Friction pad.002
12:42:24 | INFO: Blender create Mesh node Friction pad.003
12:42:24 | INFO: Blender create Mesh node Piston • bore.012
12:42:24 | INFO: Blender create Mesh node Piston • bore.013
12:42:24 | INFO: Blender create Mesh node Piston • bore.014
12:42:24 | INFO: Blender create Mesh node Piston • bore.015
12:42:24 | INFO: Blender create Mesh node Piston • bore.016
12:42:24 | INFO: Blender create Mesh node Piston • bore.017
12:42:24 | INFO: Blender create Mesh node Piston • bore.018
12:42:24 | INFO: Blender create Mesh node Piston • bore.019
12:42:24 | INFO: Blender create Mesh node Piston • bore.020
12:42:24 | INFO: Blender create Mesh node Piston • bore.021
12:42:24 | INFO: Blender create Mesh node Piston • bore.022
12:42:24 | INFO: Blender create Mesh node Piston • bore.023
12:42:24 | INFO: Blender create Mesh node Piston • cap.003
12:42:24 | INFO: Blender create Mesh node Piston • cap.004
12:42:24 | INFO: Blender create Mesh node Piston • cap.005
12:42:24 | INFO: Blender create Mesh node Piston • recess.003
12:42:24 | INFO: Blender create Mesh node Piston • recess.004
12:42:24 | INFO: Blender create Mesh node Piston • recess.005
12:42:24 | INFO: Blender create Mesh node Piston • seat.003
12:42:24 | INFO: Blender create Mesh node Piston • seat.004
12:42:24 | INFO: Blender create Mesh node Piston • seat.005
12:42:24 | INFO: Blender create Mesh node Axle • continuous thread RL
12:42:24 | INFO: Blender create Mesh node Axle • dark bore RL
12:42:24 | INFO: Blender create Mesh node Axle • recess.001
12:42:24 | INFO: Blender create Mesh node Axle • through bore RL
12:42:24 | INFO: Blender create Mesh node Bell • vane.012
12:42:24 | INFO: Blender create Mesh node Bell • vane.013
12:42:24 | INFO: Blender create Mesh node Bell • vane.014
12:42:24 | INFO: Blender create Mesh node Bell • vane.015
12:42:24 | INFO: Blender create Mesh node Bell • vane.016
12:42:24 | INFO: Blender create Mesh node Bell • vane.017
12:42:24 | INFO: Blender create Mesh node Bell • vane.018
12:42:24 | INFO: Blender create Mesh node Bell • vane.019
12:42:24 | INFO: Blender create Mesh node Bell • vane.020
12:42:24 | INFO: Blender create Mesh node Bell • vane.021
12:42:24 | INFO: Blender create Mesh node Bell • vane.022
12:42:24 | INFO: Blender create Mesh node Bell • vane.023
12:42:24 | INFO: Blender create Mesh node Anodised locking face RL
12:42:24 | INFO: Blender create Mesh node Diamond cut • edge RL
12:42:24 | INFO: Blender create Mesh node Drive seat RL
12:42:24 | INFO: Blender create Mesh node Hub witness RL
12:42:24 | INFO: Blender create Mesh node Inboard rim seat RL
12:42:24 | INFO: Blender create Mesh node Inner barrel • rib RL
12:42:24 | INFO: Blender create Mesh node Inner barrel • rib RL.001
12:42:24 | INFO: Blender create Mesh node Key • cap.003
12:42:24 | INFO: Blender create Mesh node Key • cap.004
12:42:24 | INFO: Blender create Mesh node Key • cap.005
12:42:24 | INFO: Blender create Mesh node Key • recess.003
12:42:24 | INFO: Blender create Mesh node Key • recess.004
12:42:24 | INFO: Blender create Mesh node Key • recess.005
12:42:24 | INFO: Blender create Mesh node Key • seat.003
12:42:24 | INFO: Blender create Mesh node Key • seat.004
12:42:24 | INFO: Blender create Mesh node Key • seat.005
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.016
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.017
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.018
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.019
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.020
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.021
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.022
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.023
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.024
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.025
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.026
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.027
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.028
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.029
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.030
12:42:24 | INFO: Blender create Mesh node Nut • drive tooth.031
12:42:24 | INFO: Blender create Mesh node Nut • relief.016
12:42:24 | INFO: Blender create Mesh node Nut • relief.017
12:42:24 | INFO: Blender create Mesh node Nut • relief.018
12:42:24 | INFO: Blender create Mesh node Nut • relief.019
12:42:24 | INFO: Blender create Mesh node Nut • relief.020
12:42:24 | INFO: Blender create Mesh node Nut • relief.021
12:42:24 | INFO: Blender create Mesh node Nut • relief.022
12:42:24 | INFO: Blender create Mesh node Nut • relief.023
12:42:24 | INFO: Blender create Mesh node Nut • relief.024
12:42:24 | INFO: Blender create Mesh node Nut • relief.025
12:42:24 | INFO: Blender create Mesh node Nut • relief.026
12:42:24 | INFO: Blender create Mesh node Nut • relief.027
12:42:24 | INFO: Blender create Mesh node Nut • relief.028
12:42:24 | INFO: Blender create Mesh node Nut • relief.029
12:42:24 | INFO: Blender create Mesh node Nut • relief.030
12:42:24 | INFO: Blender create Mesh node Nut • relief.031
12:42:24 | INFO: Blender create Mesh node Open spokes RL
12:42:24 | INFO: Blender create Mesh node P Zero • tread RL
12:42:24 | INFO: Blender create Mesh node Pearl ring RL
12:42:24 | INFO: Blender create Mesh node Pearl • fine edge RL
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • cap.005
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • cap.006
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • cap.007
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • cap.008
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • cap.009
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • recess.005
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • recess.006
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • recess.007
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • recess.008
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • recess.009
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • seat.005
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • seat.006
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • seat.007
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • seat.008
12:42:24 | INFO: Blender create Mesh node Rim • quarter turn • seat.009
12:42:24 | INFO: Blender create Mesh node Safety key.003
12:42:24 | INFO: Blender create Mesh node Safety key.004
12:42:24 | INFO: Blender create Mesh node Safety key.005
12:42:24 | INFO: Blender create Mesh node Sealing bead RL
12:42:24 | INFO: Blender create Mesh node Spoke • insert • cap.005
12:42:24 | INFO: Blender create Mesh node Spoke • insert • cap.006
12:42:24 | INFO: Blender create Mesh node Spoke • insert • cap.007
12:42:24 | INFO: Blender create Mesh node Spoke • insert • cap.008
12:42:24 | INFO: Blender create Mesh node Spoke • insert • cap.009
12:42:24 | INFO: Blender create Mesh node Spoke • insert • recess.005
12:42:24 | INFO: Blender create Mesh node Spoke • insert • recess.006
12:42:24 | INFO: Blender create Mesh node Spoke • insert • recess.007
12:42:24 | INFO: Blender create Mesh node Spoke • insert • recess.008
12:42:24 | INFO: Blender create Mesh node Spoke • insert • recess.009
12:42:24 | INFO: Blender create Mesh node Spoke • insert • seat.005
12:42:24 | INFO: Blender create Mesh node Spoke • insert • seat.006
12:42:24 | INFO: Blender create Mesh node Spoke • insert • seat.007
12:42:24 | INFO: Blender create Mesh node Spoke • insert • seat.008
12:42:24 | INFO: Blender create Mesh node Spoke • insert • seat.009
12:42:24 | INFO: Blender create Mesh node Titanium spline socket RL
12:42:25 | INFO: Blender create Mesh node TPMS • rubber gland.001
12:42:25 | INFO: Blender create Mesh node Tyre • mould rib RL
12:42:25 | INFO: Blender create Mesh node Tyre • mould rib RL.001
12:42:25 | INFO: Blender create Mesh node Tyre • mould rib RL.002
12:42:25 | INFO: Blender create Mesh node Tyre • mould rib RL.003
12:42:25 | INFO: Blender create Mesh node Tyre • sidewall inner RL
12:42:25 | INFO: Blender create Mesh node Tyre • sidewall outer RL
12:42:25 | INFO: Blender create Mesh node Valve • grip.004
12:42:25 | INFO: Blender create Mesh node Valve • grip.005
12:42:25 | INFO: Blender create Mesh node Valve • grip.006
12:42:25 | INFO: Blender create Mesh node Valve • grip.007
12:42:25 | INFO: Blender create Mesh node Valve • hex cap.001
12:42:25 | INFO: Blender create Mesh node Valve • threaded stem.001
12:42:25 | INFO: Blender create Mesh node Drive stud • foot.006
12:42:25 | INFO: Blender create Mesh node Drive stud • foot.007
12:42:25 | INFO: Blender create Mesh node Drive stud • foot.008
12:42:25 | INFO: Blender create Mesh node Drive stud • foot.009
12:42:25 | INFO: Blender create Mesh node Drive stud • foot.010
12:42:25 | INFO: Blender create Mesh node Drive stud • foot.011
12:42:25 | INFO: Blender create Mesh node Drive stud • pin.006
12:42:25 | INFO: Blender create Mesh node Drive stud • pin.007
12:42:25 | INFO: Blender create Mesh node Drive stud • pin.008
12:42:25 | INFO: Blender create Mesh node Drive stud • pin.009
12:42:25 | INFO: Blender create Mesh node Drive stud • pin.010
12:42:25 | INFO: Blender create Mesh node Drive stud • pin.011
12:42:25 | INFO: Blender create Mesh node Drive stud • socket.006
12:42:25 | INFO: Blender create Mesh node Drive stud • socket.007
12:42:25 | INFO: Blender create Mesh node Drive stud • socket.008
12:42:25 | INFO: Blender create Mesh node Drive stud • socket.009
12:42:25 | INFO: Blender create Mesh node Drive stud • socket.010
12:42:25 | INFO: Blender create Mesh node Drive stud • socket.011
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.012
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.013
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.014
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.015
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.016
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.017
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.018
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.019
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.020
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.021
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.022
12:42:25 | INFO: Blender create Mesh node Hat • drive bush.023
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.012
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.013
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.014
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.015
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.016
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.017
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.018
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.019
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.020
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.021
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.022
12:42:25 | INFO: Blender create Mesh node Hat • drive tab.023
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.012
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.013
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.014
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.015
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.016
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.017
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.018
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.019
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.020
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.021
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.022
12:42:25 | INFO: Blender create Mesh node Hat • heat shield.023
12:42:25 | INFO: Blender create Mesh node Hat • step RL
12:42:25 | INFO: Blender create Mesh node Hat • step RL.001
12:42:25 | INFO: Blender create Mesh node Hat • step RL.002
12:42:25 | INFO: Blender create Mesh node Hat • step RL.003
12:42:25 | INFO: Blender create Mesh node Hat • torx.012
12:42:25 | INFO: Blender create Mesh node Hat • torx.013
12:42:25 | INFO: Blender create Mesh node Hat • torx.014
12:42:25 | INFO: Blender create Mesh node Hat • torx.015
12:42:25 | INFO: Blender create Mesh node Hat • torx.016
12:42:25 | INFO: Blender create Mesh node Hat • torx.017
12:42:25 | INFO: Blender create Mesh node Hat • torx.018
12:42:25 | INFO: Blender create Mesh node Hat • torx.019
12:42:25 | INFO: Blender create Mesh node Hat • torx.020
12:42:25 | INFO: Blender create Mesh node Hat • torx.021
12:42:25 | INFO: Blender create Mesh node Hat • torx.022
12:42:25 | INFO: Blender create Mesh node Hat • torx.023
12:42:25 | INFO: Blender create Mesh node Hub • helical thread RL
12:42:25 | INFO: Blender create Mesh node Hub • serration.016
12:42:25 | INFO: Blender create Mesh node Hub • serration.017
12:42:25 | INFO: Blender create Mesh node Hub • serration.018
12:42:25 | INFO: Blender create Mesh node Hub • serration.019
12:42:25 | INFO: Blender create Mesh node Hub • serration.020
12:42:25 | INFO: Blender create Mesh node Hub • serration.021
12:42:25 | INFO: Blender create Mesh node Hub • serration.022
12:42:25 | INFO: Blender create Mesh node Hub • serration.023
12:42:25 | INFO: Blender create Mesh node Hub • serration.024
12:42:25 | INFO: Blender create Mesh node Hub • serration.025
12:42:25 | INFO: Blender create Mesh node Hub • serration.026
12:42:25 | INFO: Blender create Mesh node Hub • serration.027
12:42:25 | INFO: Blender create Mesh node Hub • serration.028
12:42:25 | INFO: Blender create Mesh node Hub • serration.029
12:42:25 | INFO: Blender create Mesh node Hub • serration.030
12:42:25 | INFO: Blender create Mesh node Hub • serration.031
12:42:25 | INFO: Blender create Mesh node Latch • pin.003
12:42:25 | INFO: Blender create Mesh node Latch • pin.004
12:42:25 | INFO: Blender create Mesh node Latch • pin.005
12:42:25 | INFO: Blender create Mesh node Matrix • 864 drilled ports RL
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.012
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.013
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.014
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.015
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.016
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.017
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.018
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.019
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.020
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.021
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.022
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • cap.023
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.012
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.013
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.014
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.015
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.016
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.017
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.018
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.019
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.020
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.021
12:42:25 | INFO: Blender create Mesh node Rotor bobbin • recess.022
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • recess.023
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.012
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.013
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.014
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.015
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.016
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.017
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.018
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.019
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.020
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.021
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.022
12:42:26 | INFO: Blender create Mesh node Rotor bobbin • seat.023
12:42:26 | INFO: Blender create Mesh node Rotor • bell RL
12:42:26 | INFO: Blender create Mesh node Rotor • friction ring RL
12:42:26 | INFO: Blender create Mesh node Rotor • friction ring RL.001
12:42:26 | INFO: Blender create Mesh node Rotor • swept edge RL
12:42:26 | INFO: Blender create Mesh node Rotor • swept edge RL.001
12:42:26 | INFO: Blender create Mesh node Rotor • swept edge RL.002
12:42:26 | INFO: Blender create Mesh node Rotor • swept edge RL.003
12:42:26 | INFO: Blender create Mesh node Rotor • swept edge RL.004
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.001
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.002
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.003
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.004
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.005
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.006
12:42:26 | INFO: Blender create Mesh node Rotor • swept groove RL.007
12:42:26 | INFO: Blender create Mesh node Rotor • ventilation vanes RL
12:42:26 | INFO: Blender create Mesh node Secondary safety spring.003
12:42:26 | INFO: Blender create Mesh node Secondary safety spring.004
12:42:26 | INFO: Blender create Mesh node Secondary safety spring.005
12:42:26 | INFO: Blender create Mesh node Splined tube RL
12:42:26 | INFO: Blender create Mesh node Spring • retainer.003
12:42:26 | INFO: Blender create Mesh node Spring • retainer.004
12:42:26 | INFO: Blender create Mesh node Spring • retainer.005
12:42:26 | INFO: Blender create Mesh node Thermocouple • crimp.002
12:42:26 | INFO: Blender create Mesh node Thermocouple • crimp.003
12:42:26 | INFO: Blender create Mesh node Carbon duct and drum RL
12:42:26 | INFO: Blender create Mesh node Upright • joint • cap.004
12:42:26 | INFO: Blender create Mesh node Upright • joint • cap.005
12:42:26 | INFO: Blender create Mesh node Upright • joint • cap.006
12:42:26 | INFO: Blender create Mesh node Upright • joint • recess.004
12:42:26 | INFO: Blender create Mesh node Upright • joint • recess.005
12:42:26 | INFO: Blender create Mesh node Upright • joint • recess.006
12:42:26 | INFO: Blender create Mesh node Upright • joint • seat.004
12:42:26 | INFO: Blender create Mesh node Upright • joint • seat.005
12:42:26 | INFO: Blender create Mesh node Upright • joint • seat.006
12:42:26 | INFO: Blender create Mesh node Bearing • seal RR
12:42:26 | INFO: Blender create Mesh node Bearing • spindle.003
12:42:26 | INFO: Blender create Mesh node Brake temperature • loom.003
12:42:26 | INFO: Blender create Mesh node Brake • carbon backing RR
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • cap.018
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • cap.019
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • cap.020
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • cap.021
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • cap.022
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • cap.023
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • recess.018
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • recess.019
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • recess.020
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • recess.021
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • recess.022
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • recess.023
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • seat.018
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • seat.019
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • seat.020
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • seat.021
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • seat.022
12:42:26 | INFO: Blender create Mesh node Caliper • bleed port • seat.023
12:42:26 | INFO: Blender create Mesh node Caliper • bleed.006
12:42:26 | INFO: Blender create Mesh node Caliper • bleed.007
12:42:26 | INFO: Blender create Mesh node Caliper • brake line.003
12:42:26 | INFO: Blender create Mesh node Caliper • bridge.009
12:42:26 | INFO: Blender create Mesh node Caliper • bridge.010
12:42:26 | INFO: Blender create Mesh node Caliper • bridge.011
12:42:26 | INFO: Blender create Mesh node Caliper • cap.006
12:42:26 | INFO: Blender create Mesh node Caliper • cap.007
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.024
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.025
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.026
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.027
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.028
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.029
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.030
12:42:26 | INFO: Blender create Mesh node Caliper • cooling fin.031
12:42:26 | INFO: Blender create Mesh node Caliper • ferrule.006
12:42:26 | INFO: Blender create Mesh node Caliper • ferrule.007
12:42:26 | INFO: Blender create Mesh node Caliper • machined bridge RR
12:42:26 | INFO: Blender create Mesh node Caliper • shoulder.006
12:42:26 | INFO: Blender create Mesh node Caliper • shoulder.007
12:42:26 | INFO: Blender create Mesh node Caliper • tie.006
12:42:26 | INFO: Blender create Mesh node Caliper • tie.007
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.030
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.031
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.032
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.033
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.034
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.035
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.036
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.037
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.038
12:42:26 | INFO: Blender create Mesh node Duct rivet • cap.039
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.030
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.031
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.032
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.033
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.034
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.035
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.036
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.037
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.038
12:42:26 | INFO: Blender create Mesh node Duct rivet • recess.039
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.030
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.031
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.032
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.033
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.034
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.035
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.036
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.037
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.038
12:42:26 | INFO: Blender create Mesh node Duct rivet • seat.039
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.030
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.031
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.032
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.033
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.034
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.035
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.036
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.037
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.038
12:42:26 | INFO: Blender create Mesh node Duct • radial guide.039
12:42:26 | INFO: Blender create Mesh node Friction pad.006
12:42:27 | INFO: Blender create Mesh node Friction pad.007
12:42:27 | INFO: Blender create Mesh node Piston • bore.036
12:42:27 | INFO: Blender create Mesh node Piston • bore.037
12:42:27 | INFO: Blender create Mesh node Piston • bore.038
12:42:27 | INFO: Blender create Mesh node Piston • bore.039
12:42:27 | INFO: Blender create Mesh node Piston • bore.040
12:42:27 | INFO: Blender create Mesh node Piston • bore.041
12:42:27 | INFO: Blender create Mesh node Piston • bore.042
12:42:27 | INFO: Blender create Mesh node Piston • bore.043
12:42:27 | INFO: Blender create Mesh node Piston • bore.044
12:42:27 | INFO: Blender create Mesh node Piston • bore.045
12:42:27 | INFO: Blender create Mesh node Piston • bore.046
12:42:27 | INFO: Blender create Mesh node Piston • bore.047
12:42:27 | INFO: Blender create Mesh node Piston • cap.009
12:42:27 | INFO: Blender create Mesh node Piston • cap.010
12:42:27 | INFO: Blender create Mesh node Piston • cap.011
12:42:27 | INFO: Blender create Mesh node Piston • recess.009
12:42:27 | INFO: Blender create Mesh node Piston • recess.010
12:42:27 | INFO: Blender create Mesh node Piston • recess.011
12:42:27 | INFO: Blender create Mesh node Piston • seat.009
12:42:27 | INFO: Blender create Mesh node Piston • seat.010
12:42:27 | INFO: Blender create Mesh node Piston • seat.011
12:42:27 | INFO: Blender create Mesh node Axle • continuous thread RR
12:42:27 | INFO: Blender create Mesh node Axle • dark bore RR
12:42:27 | INFO: Blender create Mesh node Axle • recess.003
12:42:27 | INFO: Blender create Mesh node Axle • through bore RR
12:42:27 | INFO: Blender create Mesh node Bell • vane.036
12:42:27 | INFO: Blender create Mesh node Bell • vane.037
12:42:27 | INFO: Blender create Mesh node Bell • vane.038
12:42:27 | INFO: Blender create Mesh node Bell • vane.039
12:42:27 | INFO: Blender create Mesh node Bell • vane.040
12:42:27 | INFO: Blender create Mesh node Bell • vane.041
12:42:27 | INFO: Blender create Mesh node Bell • vane.042
12:42:27 | INFO: Blender create Mesh node Bell • vane.043
12:42:27 | INFO: Blender create Mesh node Bell • vane.044
12:42:27 | INFO: Blender create Mesh node Bell • vane.045
12:42:27 | INFO: Blender create Mesh node Bell • vane.046
12:42:27 | INFO: Blender create Mesh node Bell • vane.047
12:42:27 | INFO: Blender create Mesh node Anodised locking face RR
12:42:27 | INFO: Blender create Mesh node Diamond cut • edge RR
12:42:27 | INFO: Blender create Mesh node Drive seat RR
12:42:27 | INFO: Blender create Mesh node Hub witness RR
12:42:27 | INFO: Blender create Mesh node Inboard rim seat RR
12:42:27 | INFO: Blender create Mesh node Inner barrel • rib RR
12:42:27 | INFO: Blender create Mesh node Inner barrel • rib RR.001
12:42:27 | INFO: Blender create Mesh node Key • cap.009
12:42:27 | INFO: Blender create Mesh node Key • cap.010
12:42:27 | INFO: Blender create Mesh node Key • cap.011
12:42:27 | INFO: Blender create Mesh node Key • recess.009
12:42:27 | INFO: Blender create Mesh node Key • recess.010
12:42:27 | INFO: Blender create Mesh node Key • recess.011
12:42:27 | INFO: Blender create Mesh node Key • seat.009
12:42:27 | INFO: Blender create Mesh node Key • seat.010
12:42:27 | INFO: Blender create Mesh node Key • seat.011
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.048
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.049
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.050
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.051
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.052
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.053
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.054
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.055
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.056
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.057
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.058
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.059
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.060
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.061
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.062
12:42:27 | INFO: Blender create Mesh node Nut • drive tooth.063
12:42:27 | INFO: Blender create Mesh node Nut • relief.048
12:42:27 | INFO: Blender create Mesh node Nut • relief.049
12:42:27 | INFO: Blender create Mesh node Nut • relief.050
12:42:27 | INFO: Blender create Mesh node Nut • relief.051
12:42:27 | INFO: Blender create Mesh node Nut • relief.052
12:42:27 | INFO: Blender create Mesh node Nut • relief.053
12:42:27 | INFO: Blender create Mesh node Nut • relief.054
12:42:27 | INFO: Blender create Mesh node Nut • relief.055
12:42:27 | INFO: Blender create Mesh node Nut • relief.056
12:42:27 | INFO: Blender create Mesh node Nut • relief.057
12:42:27 | INFO: Blender create Mesh node Nut • relief.058
12:42:27 | INFO: Blender create Mesh node Nut • relief.059
12:42:27 | INFO: Blender create Mesh node Nut • relief.060
12:42:27 | INFO: Blender create Mesh node Nut • relief.061
12:42:27 | INFO: Blender create Mesh node Nut • relief.062
12:42:27 | INFO: Blender create Mesh node Nut • relief.063
12:42:27 | INFO: Blender create Mesh node Open spokes RR
12:42:27 | INFO: Blender create Mesh node P Zero • tread RR
12:42:27 | INFO: Blender create Mesh node Pearl ring RR
12:42:27 | INFO: Blender create Mesh node Pearl • fine edge RR
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • cap.015
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • cap.016
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • cap.017
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • cap.018
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • cap.019
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • recess.015
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • recess.016
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • recess.017
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • recess.018
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • recess.019
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • seat.015
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • seat.016
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • seat.017
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • seat.018
12:42:27 | INFO: Blender create Mesh node Rim • quarter turn • seat.019
12:42:27 | INFO: Blender create Mesh node Safety key.009
12:42:27 | INFO: Blender create Mesh node Safety key.010
12:42:27 | INFO: Blender create Mesh node Safety key.011
12:42:27 | INFO: Blender create Mesh node Sealing bead RR
12:42:27 | INFO: Blender create Mesh node Spoke • insert • cap.015
12:42:27 | INFO: Blender create Mesh node Spoke • insert • cap.016
12:42:27 | INFO: Blender create Mesh node Spoke • insert • cap.017
12:42:27 | INFO: Blender create Mesh node Spoke • insert • cap.018
12:42:27 | INFO: Blender create Mesh node Spoke • insert • cap.019
12:42:27 | INFO: Blender create Mesh node Spoke • insert • recess.015
12:42:27 | INFO: Blender create Mesh node Spoke • insert • recess.016
12:42:27 | INFO: Blender create Mesh node Spoke • insert • recess.017
12:42:27 | INFO: Blender create Mesh node Spoke • insert • recess.018
12:42:27 | INFO: Blender create Mesh node Spoke • insert • recess.019
12:42:27 | INFO: Blender create Mesh node Spoke • insert • seat.015
12:42:27 | INFO: Blender create Mesh node Spoke • insert • seat.016
12:42:27 | INFO: Blender create Mesh node Spoke • insert • seat.017
12:42:28 | INFO: Blender create Mesh node Spoke • insert • seat.018
12:42:28 | INFO: Blender create Mesh node Spoke • insert • seat.019
12:42:28 | INFO: Blender create Mesh node Titanium spline socket RR
12:42:28 | INFO: Blender create Mesh node TPMS • rubber gland.003
12:42:28 | INFO: Blender create Mesh node Tyre • mould rib RR
12:42:28 | INFO: Blender create Mesh node Tyre • mould rib RR.001
12:42:28 | INFO: Blender create Mesh node Tyre • mould rib RR.002
12:42:28 | INFO: Blender create Mesh node Tyre • mould rib RR.003
12:42:28 | INFO: Blender create Mesh node Tyre • sidewall inner RR
12:42:28 | INFO: Blender create Mesh node Tyre • sidewall outer RR
12:42:28 | INFO: Blender create Mesh node Valve • grip.012
12:42:28 | INFO: Blender create Mesh node Valve • grip.013
12:42:28 | INFO: Blender create Mesh node Valve • grip.014
12:42:28 | INFO: Blender create Mesh node Valve • grip.015
12:42:28 | INFO: Blender create Mesh node Valve • hex cap.003
12:42:28 | INFO: Blender create Mesh node Valve • threaded stem.003
12:42:28 | INFO: Blender create Mesh node Drive stud • foot.018
12:42:28 | INFO: Blender create Mesh node Drive stud • foot.019
12:42:28 | INFO: Blender create Mesh node Drive stud • foot.020
12:42:28 | INFO: Blender create Mesh node Drive stud • foot.021
12:42:28 | INFO: Blender create Mesh node Drive stud • foot.022
12:42:28 | INFO: Blender create Mesh node Drive stud • foot.023
12:42:28 | INFO: Blender create Mesh node Drive stud • pin.018
12:42:28 | INFO: Blender create Mesh node Drive stud • pin.019
12:42:28 | INFO: Blender create Mesh node Drive stud • pin.020
12:42:28 | INFO: Blender create Mesh node Drive stud • pin.021
12:42:28 | INFO: Blender create Mesh node Drive stud • pin.022
12:42:28 | INFO: Blender create Mesh node Drive stud • pin.023
12:42:28 | INFO: Blender create Mesh node Drive stud • socket.018
12:42:28 | INFO: Blender create Mesh node Drive stud • socket.019
12:42:28 | INFO: Blender create Mesh node Drive stud • socket.020
12:42:28 | INFO: Blender create Mesh node Drive stud • socket.021
12:42:28 | INFO: Blender create Mesh node Drive stud • socket.022
12:42:28 | INFO: Blender create Mesh node Drive stud • socket.023
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.036
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.037
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.038
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.039
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.040
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.041
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.042
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.043
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.044
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.045
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.046
12:42:28 | INFO: Blender create Mesh node Hat • drive bush.047
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.036
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.037
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.038
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.039
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.040
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.041
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.042
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.043
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.044
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.045
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.046
12:42:28 | INFO: Blender create Mesh node Hat • drive tab.047
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.036
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.037
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.038
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.039
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.040
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.041
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.042
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.043
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.044
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.045
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.046
12:42:28 | INFO: Blender create Mesh node Hat • heat shield.047
12:42:28 | INFO: Blender create Mesh node Hat • step RR
12:42:28 | INFO: Blender create Mesh node Hat • step RR.001
12:42:28 | INFO: Blender create Mesh node Hat • step RR.002
12:42:28 | INFO: Blender create Mesh node Hat • step RR.003
12:42:28 | INFO: Blender create Mesh node Hat • torx.036
12:42:28 | INFO: Blender create Mesh node Hat • torx.037
12:42:28 | INFO: Blender create Mesh node Hat • torx.038
12:42:28 | INFO: Blender create Mesh node Hat • torx.039
12:42:28 | INFO: Blender create Mesh node Hat • torx.040
12:42:28 | INFO: Blender create Mesh node Hat • torx.041
12:42:28 | INFO: Blender create Mesh node Hat • torx.042
12:42:28 | INFO: Blender create Mesh node Hat • torx.043
12:42:28 | INFO: Blender create Mesh node Hat • torx.044
12:42:28 | INFO: Blender create Mesh node Hat • torx.045
12:42:28 | INFO: Blender create Mesh node Hat • torx.046
12:42:28 | INFO: Blender create Mesh node Hat • torx.047
12:42:28 | INFO: Blender create Mesh node Hub • helical thread RR
12:42:28 | INFO: Blender create Mesh node Hub • serration.048
12:42:28 | INFO: Blender create Mesh node Hub • serration.049
12:42:28 | INFO: Blender create Mesh node Hub • serration.050
12:42:28 | INFO: Blender create Mesh node Hub • serration.051
12:42:28 | INFO: Blender create Mesh node Hub • serration.052
12:42:28 | INFO: Blender create Mesh node Hub • serration.053
12:42:28 | INFO: Blender create Mesh node Hub • serration.054
12:42:28 | INFO: Blender create Mesh node Hub • serration.055
12:42:28 | INFO: Blender create Mesh node Hub • serration.056
12:42:28 | INFO: Blender create Mesh node Hub • serration.057
12:42:28 | INFO: Blender create Mesh node Hub • serration.058
12:42:28 | INFO: Blender create Mesh node Hub • serration.059
12:42:28 | INFO: Blender create Mesh node Hub • serration.060
12:42:28 | INFO: Blender create Mesh node Hub • serration.061
12:42:28 | INFO: Blender create Mesh node Hub • serration.062
12:42:28 | INFO: Blender create Mesh node Hub • serration.063
12:42:28 | INFO: Blender create Mesh node Latch • pin.009
12:42:28 | INFO: Blender create Mesh node Latch • pin.010
12:42:28 | INFO: Blender create Mesh node Latch • pin.011
12:42:28 | INFO: Blender create Mesh node Matrix • 864 drilled ports RR
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.036
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.037
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.038
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.039
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.040
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.041
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.042
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.043
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.044
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.045
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.046
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • cap.047
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.036
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.037
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.038
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.039
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.040
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.041
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.042
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.043
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.044
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.045
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.046
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • recess.047
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.036
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.037
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.038
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.039
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.040
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.041
12:42:28 | INFO: Blender create Mesh node Rotor bobbin • seat.042
12:42:29 | INFO: Blender create Mesh node Rotor bobbin • seat.043
12:42:29 | INFO: Blender create Mesh node Rotor bobbin • seat.044
12:42:29 | INFO: Blender create Mesh node Rotor bobbin • seat.045
12:42:29 | INFO: Blender create Mesh node Rotor bobbin • seat.046
12:42:29 | INFO: Blender create Mesh node Rotor bobbin • seat.047
12:42:29 | INFO: Blender create Mesh node Rotor • bell RR
12:42:29 | INFO: Blender create Mesh node Rotor • friction ring RR
12:42:29 | INFO: Blender create Mesh node Rotor • friction ring RR.001
12:42:29 | INFO: Blender create Mesh node Rotor • swept edge RR
12:42:29 | INFO: Blender create Mesh node Rotor • swept edge RR.001
12:42:29 | INFO: Blender create Mesh node Rotor • swept edge RR.002
12:42:29 | INFO: Blender create Mesh node Rotor • swept edge RR.003
12:42:29 | INFO: Blender create Mesh node Rotor • swept edge RR.004
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.001
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.002
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.003
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.004
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.005
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.006
12:42:29 | INFO: Blender create Mesh node Rotor • swept groove RR.007
12:42:29 | INFO: Blender create Mesh node Rotor • ventilation vanes RR
12:42:29 | INFO: Blender create Mesh node Secondary safety spring.009
12:42:29 | INFO: Blender create Mesh node Secondary safety spring.010
12:42:29 | INFO: Blender create Mesh node Secondary safety spring.011
12:42:29 | INFO: Blender create Mesh node Splined tube RR
12:42:29 | INFO: Blender create Mesh node Spring • retainer.009
12:42:29 | INFO: Blender create Mesh node Spring • retainer.010
12:42:29 | INFO: Blender create Mesh node Spring • retainer.011
12:42:29 | INFO: Blender create Mesh node Thermocouple • crimp.006
12:42:29 | INFO: Blender create Mesh node Thermocouple • crimp.007
12:42:29 | INFO: Blender create Mesh node Carbon duct and drum RR
12:42:29 | INFO: Blender create Mesh node Upright • joint • cap.011
12:42:29 | INFO: Blender create Mesh node Upright • joint • cap.012
12:42:29 | INFO: Blender create Mesh node Upright • joint • cap.013
12:42:29 | INFO: Blender create Mesh node Upright • joint • recess.011
12:42:29 | INFO: Blender create Mesh node Upright • joint • recess.012
12:42:29 | INFO: Blender create Mesh node Upright • joint • recess.013
12:42:29 | INFO: Blender create Mesh node Upright • joint • seat.011
12:42:29 | INFO: Blender create Mesh node Upright • joint • seat.012
12:42:29 | INFO: Blender create Mesh node Upright • joint • seat.013
12:42:30 | INFO: glTF import finished in 15.92s
IMPORT 1165206 3197 32 images 69 materials
DELTA 0
UNPACKED_GLB OK
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
```

</details>

## 初次失败原文

### gallery-initial

文件 `.codex/MAC26/gallery-initial.log`

```text
AssertionError [ERR_ASSERTION]: The expression evaluated to a falsy value:

  assert(list.every(([w,h])=>w>=1920&&h>=1000))

    at D:\iscas2025\code\Not-F1\MAC26\game\gallery.cjs:57:43 {
  generatedMessage: true,
  code: 'ERR_ASSERTION',
  actual: false,
  expected: true,
  operator: '==',
  diff: 'simple'
}
```

### gallery-missing

文件 `.codex/MAC26/gallery-missing.log`

```text
GALLERY 1536 30 comparisons 46 full image decodes
AssertionError [ERR_ASSERTION]: Expected values to be strictly deep-equal:
+ actual - expected

+ [
+   'file:///D:/iscas2025/code/Not-F1/Hall/Gallery.jpg',
+   'Failed to load resource: net::ERR_FILE_NOT_FOUND'
+ ]
- []

    at D:\iscas2025\code\Not-F1\MAC26\game\gallery.cjs:80:11 {
  generatedMessage: true,
  code: 'ERR_ASSERTION',
  actual: [Array],
  expected: [],
  operator: 'deepStrictEqual',
  diff: 'simple'
}
```

### lap-initial

文件 `.codex/MAC26/lap-initial.log`

```text
page.evaluate: ReferenceError: L is not defined
    at exercise (file:///D:/iscas2025/code/Not-F1/.mac26-lap-8836.html:20545:80)
    at eval (eval at evaluate (:377:30), <anonymous>:1:5)
    at UtilityScript.evaluate (<anonymous>:379:16)
    at UtilityScript.<anonymous> (<anonymous>:1:47)
    at run (D:\iscas2025\code\Not-F1\MAC26\game\lap.cjs:54:22) {
  log: []
}
```

### unit-initial

文件 `.codex/MAC26/unit-initial.log`

```text
node:internal/assert/utils:77
    throw err;
    ^

AssertionError [ERR_ASSERTION]: FL: -0.7726879715919495,0.35685911774635315,-1.7000354735488892
    at Object.<anonymous> (D:\iscas2025\code\Not-F1\MAC26\game\unit.cjs:46:22)
    at Module._compile (node:internal/modules/cjs/loader:1706:14)
    at Object..js (node:internal/modules/cjs/loader:1839:10)
    at Module.load (node:internal/modules/cjs/loader:1441:32)
    at Function._load (node:internal/modules/cjs/loader:1263:12)
    at TracingChannel.traceSync (node:diagnostics_channel:328:14)
    at wrapModuleLoad (node:internal/modules/cjs/loader:237:24)
    at Function.executeUserEntryPoint [as runMain] (node:internal/modules/run_main:171:5)
    at node:internal/main/run_main_module:36:49 {
  generatedMessage: false,
  code: 'ERR_ASSERTION',
  actual: false,
  expected: true,
  operator: '==',
  diff: 'simple'
}

Node.js v22.22.0
```

### unit-lod

文件 `.codex/MAC26/unit-lod.log`

```text
node:internal/assert/utils:77
    throw err;
    ^

AssertionError [ERR_ASSERTION]: The expression evaluated to a falsy value:

  assert(at>=0 && at%4===0 && n>0 && origin+at+n<=buf.length)

    at section (D:\iscas2025\code\Not-F1\MAC26\game\unit.cjs:18:3)
    at Object.<anonymous> (D:\iscas2025\code\Not-F1\MAC26\game\unit.cjs:65:16)
    at Module._compile (node:internal/modules/cjs/loader:1706:14)
    at Object..js (node:internal/modules/cjs/loader:1839:10)
    at Module.load (node:internal/modules/cjs/loader:1441:32)
    at Function._load (node:internal/modules/cjs/loader:1263:12)
    at TracingChannel.traceSync (node:diagnostics_channel:328:14)
    at wrapModuleLoad (node:internal/modules/cjs/loader:237:24)
    at Function.executeUserEntryPoint [as runMain] (node:internal/modules/run_main:171:5)
    at node:internal/main/run_main_module:36:49 {
  generatedMessage: true,
  code: 'ERR_ASSERTION',
  actual: false,
  expected: true,
  operator: '==',
  diff: 'simple'
}

Node.js v22.22.0
```

## 独立副本

### repro-npm

文件 `MAC26/work/repro-npm.log`

```text

added 3 packages in 795ms
```

### repro-build

文件 `MAC26/work/repro-build.log`

```text
MAC-26 / parts
tex (64, 64) P
MAC-26 3.4000707137382435 {'axis': [0.8928423070272595, 0.17466941582457846, 0.41511830838658653], 'pivot': [0.3425, 0.24667131795852298, -2.375713257385076], 'max_residual_m': 0.006362854629683603}
MAC-26 / maps
14 (3272, 5) (3272, 5) 0.0
22 (1657, 5) (1657, 5) 0.0
MAC-26 / textures
Glove1_N (2048, 2048)
Glove1_R (1024, 1024)
MAC-26 / stamp
TyreStamp_N 2048
TyreStamp_R 2048
MAC-26 / build

Blender quit
MAC-26 / check

Blender quit
MAC-26 / clearance

Blender quit
MAC-26 / export

Blender quit
MAC-26 / tangents
MAC26.glb fillet tangent frames completed: 3
MAC-26 / geometry
28 235 235 position 3.81e-08 UV 0.0 normals 0.0205
PASS 1165206 231530 3197
MAC-26 / validate
  ]
}
MAC-26 / bake
cadillac_mac26_detail 1013518 vertices, baking
cadillac_mac26_detail 352 batches
MAC-26 / pack
cadillac_mac26_detail [ 334138, 543831, 1165206 ] 25661746 bytes 352 draws
MAC-26 / unit
UNIT {"vertices":1013518,"triangles":[334138,543831,1165206],"draws":352,"images":32,"ao":[38,255],"locked":[["Chassis","gm_cadillac_decals_03",""],["Chassis","Red diode",""],["Chassis","Glass","Mirror L"],["Chassis","Glass","Mirror R"],["Chassis","gm_cadillac_number_11_06",""],["RearFlap","gm_cadillac_decals_03",""],["AeroButton","gm_cadillac_sw_decals_22",""],["LCD","Telemetry","LCD"],["Rack","gm_cadillac_sw_decals_22",""]],"dimensions":{"gm_cadillac_paint_02":[4096,4096],"Woven":[512,512],"gm_cadillac_decals_03":[4096,4096],"gm_cadillac_detail_07":[2048,2048],"gp21_cinture_26":[1024,1024],"generics2_10":[1024,1024],"gm_cadillac_number_11_06":[512,512],"Microfibre":[512,512],"Cheek":[1024,384],"Roundel":[1024,1024],"Band":[2048,304],"Nomex1":[2048,2048],"Carbon":[512,512],"gm_cadillac_steeringwheel_18":[1024,1024],"gm_cadillac_sw_decals_22":[2048,2048],"Glove1":[2048,2048],"Telemetry":[1024,528],"gm_cadillac_wheel_hub_11":[2048,2048],"Slick":[4096,768],"Sidewall":[4096,4096]},"maxPosition":0.000041544437408447266,"maxUV":0.0003414154052734375,"filmUV":0.000007808208465576172}
UNIT OK
MAC-26 / preview
Prepared preview 286706675 bytes, changed []
MAC-26 / syntax
MAC-26 / publish
Published 286706675 bytes, changed []
```

### repro-test

文件 `MAC26/work/repro-test.log`

```text
MAC-26 / unit
UNIT {"vertices":1013518,"triangles":[334138,543831,1165206],"draws":352,"images":32,"ao":[38,255],"locked":[["Chassis","gm_cadillac_decals_03",""],["Chassis","Red diode",""],["Chassis","Glass","Mirror L"],["Chassis","Glass","Mirror R"],["Chassis","gm_cadillac_number_11_06",""],["RearFlap","gm_cadillac_decals_03",""],["AeroButton","gm_cadillac_sw_decals_22",""],["LCD","Telemetry","LCD"],["Rack","gm_cadillac_sw_decals_22",""]],"dimensions":{"gm_cadillac_paint_02":[4096,4096],"Woven":[512,512],"gm_cadillac_decals_03":[4096,4096],"gm_cadillac_detail_07":[2048,2048],"gp21_cinture_26":[1024,1024],"generics2_10":[1024,1024],"gm_cadillac_number_11_06":[512,512],"Microfibre":[512,512],"Cheek":[1024,384],"Roundel":[1024,1024],"Band":[2048,304],"Nomex1":[2048,2048],"Carbon":[512,512],"gm_cadillac_steeringwheel_18":[1024,1024],"gm_cadillac_sw_decals_22":[2048,2048],"Glove1":[2048,2048],"Telemetry":[1024,528],"gm_cadillac_wheel_hub_11":[2048,2048],"Slick":[4096,768],"Sidewall":[4096,4096]},"maxPosition":0.000041544437408447266,"maxUV":0.0003414154052734375,"filmUV":0.000007808208465576172}
UNIT OK
MAC-26 / smoke
switch {"key":"w14","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"car11":false,"hybrid":false,"load":false}
OK
MAC-26 / race
formation {"key":"mac26","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":7.305463299818188,"angle":0,"spin":-2.0335953208650928,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":0,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
GP OK
MAC-26 / road
braking {"id":"mac26","state":true,"rb":true,"ready":true,"v":23.691641470617032,"rpm":8213.828836468128,"stage":2,"cam":1,"active":0,"output":0,"shifting":0.029333333333333336,"slip":1.982877788103664e-10,"accelerating":false,"energy":3.7444659611587072,"front":0,"rear":0,"wheel":0.0784776441422229,"angle":0.6564587047429418,"spin":-5.604895735651969,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.40656965974057546,"rec":82.00367688624802,"lcd":158,"rain":4.3,"service":false,"inspect":false}
ROAD OK
MAC-26 / pit
pitExit {"service":0,"stops":1,"lane":false,"assisted":false,"exit":0.591666666666667,"wheels":[[0,0,0.18096457899994817,false,17],[0,0,0.18096457899994817,false,17],[0,0,0,false,17],[0,0,0,false,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":2,"speed":26.698181561179812,"angle":0,"spin":-3.59701991420698,"steering":0,"flap":0,"wing":0,"energy":3.996841952285056,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
PIT OK
MAC-26 / lap
LAP {"prior":0,"hybrid":true,"wheelbase":3.400071,"ticks":8056,"max":{"speed":76.52831612709781,"impact":0,"rpm":12827.992724274623,"boost":349.9999621949822,"harvest":350,"steer":0.12356135024661331},"min":{"energy":0},"lap":64.90546693014896,"best":64.90546693014896,"newCar":64.90546693014896,"rb22":0,"records":["vale-dourado.1997.3134.v2.mac26"],"reset":[0,0,0,0,0],"lock":[-0.3141591146409659,1],"release":[0,0]}
LAP OK
MAC-26 / detail
Top [ 'mac26', true, true, 2 ]
PASS detailed MAC-26 / offline
MAC-26 / entry
Box 701757 REST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE PIT PRACTICE Hold W to drive · A / D to take over
ENTRY OK
MAC-26 / gallery
GALLERY 320 4 comparisons 0 full image decodes
GALLERY OK
```

### 第二副本 unit

文件 `MAC26/work/repro-124041/MAC26/checks/unit.log`

```text
UNIT {"vertices":1013518,"triangles":[334138,543831,1165206],"draws":352,"images":32,"ao":[38,255],"locked":[["Chassis","gm_cadillac_decals_03",""],["Chassis","Red diode",""],["Chassis","Glass","Mirror L"],["Chassis","Glass","Mirror R"],["Chassis","gm_cadillac_number_11_06",""],["RearFlap","gm_cadillac_decals_03",""],["AeroButton","gm_cadillac_sw_decals_22",""],["LCD","Telemetry","LCD"],["Rack","gm_cadillac_sw_decals_22",""]],"dimensions":{"gm_cadillac_paint_02":[4096,4096],"Woven":[512,512],"gm_cadillac_decals_03":[4096,4096],"gm_cadillac_detail_07":[2048,2048],"gp21_cinture_26":[1024,1024],"generics2_10":[1024,1024],"gm_cadillac_number_11_06":[512,512],"Microfibre":[512,512],"Cheek":[1024,384],"Roundel":[1024,1024],"Band":[2048,304],"Nomex1":[2048,2048],"Carbon":[512,512],"gm_cadillac_steeringwheel_18":[1024,1024],"gm_cadillac_sw_decals_22":[2048,2048],"Glove1":[2048,2048],"Telemetry":[1024,528],"gm_cadillac_wheel_hub_11":[2048,2048],"Slick":[4096,768],"Sidewall":[4096,4096]},"maxPosition":0.000041544437408447266,"maxUV":0.0003414154052734375,"filmUV":0.000007808208465576172}
UNIT OK
```

### 第二副本 smoke

文件 `MAC26/work/repro-124041/MAC26/checks/smoke.log`

```text
warning THREE.WebGLProgram: Program Info Log: (67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with varying iteration; partial derivatives may have undefined value
(67,12-86): warning X3595: gradient instruction used in a loop with va
grid {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
studio {"key":"mac26","view":0,"studio":true,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
profile {"key":"mac26","view":0,"studio":true,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
front {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
active {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0.12314967873020559,"wing":0.18326,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
rearOpen {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0.12314967873020559,"wing":0.18326,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
rearClosed {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
wheel {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
helmet {"key":"mac26","view":0,"studio":false,"inspect":true,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":2,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
cab {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"level":2,"helmet":false,"wheel":0,"car11":true,"hybrid":true,"load":false}
steer {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":7.928785580516598,"angle":0.3141592653589793,"spin":-3.2838343316039276,"steering":-1.567486552035581,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":1,"helmet":false,"wheel":-0.2938194284190899,"car11":true,"hybrid":true,"load":false}
switch {"key":"w14","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"car11":false,"hybrid":false,"load":false}
OK
```

### 第二副本 race

文件 `MAC26/work/repro-124041/MAC26/checks/race.log`

```text
double {"key":"mac26","view":1,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":false,"wheel":0,"car11":true,"hybrid":true,"load":false}
INDEPENDENT {"remoteLED":15300,"count":2,"separate":[true,true,true,true,true,true,true,true],"before":[0,0.4788293889131141,-0.17630787193775177,0],"after":[0,0.4788293889131141,-0.17630787193775177,0],"peer":[-1.2164116670453502,4.3,-2.058712048488351,0],"visible":true}
start {"key":"mac26","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":0,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
formation {"key":"mac26","view":2,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":false,"gear":1,"speed":7.305463299818188,"angle":0,"spin":-2.0335953208650928,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":true,"tri":2,"level":0,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
GP OK
```

### 第二副本 road

文件 `MAC26/work/repro-124041/MAC26/checks/road.log`

```text
driver {"id":"mac26","state":true,"rb":true,"ready":true,"v":0,"rpm":3862.5473005353933,"stage":1,"cam":0,"active":0,"output":0,"shifting":0,"slip":0,"accelerating":false,"energy":4,"front":0,"rear":0,"wheel":0,"angle":0,"spin":0,"counts":[334138,543831,1165206],"auto":true,"level":2,"brake":0,"rec":0,"lcd":3,"rain":0.5694749041681462,"service":false,"inspect":false}
straight {"id":"mac26","state":true,"rb":true,"ready":true,"v":52.197432922973974,"rpm":12550.537952735103,"stage":4,"cam":1,"active":1,"output":264.71051071869624,"shifting":0,"slip":0.04142219490183024,"accelerating":true,"energy":3.546958653377247,"front":0.12314967873020559,"rear":0.18326,"wheel":0,"angle":0,"spin":-4.015529087279341,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0,"rec":0,"lcd":123,"rain":0.2750485712351072,"service":false,"inspect":false}
release {"id":"mac26","state":true,"rb":true,"ready":true,"v":53.4592413642111,"rpm":11104.267255172042,"stage":5,"cam":1,"active":1,"output":198.22112012877253,"shifting":0,"slip":0.014269440656310039,"accelerating":false,"energy":3.517953439319447,"front":0.12314967873020559,"rear":0.18326,"wheel":0,"angle":0,"spin":-1.2857112048117232,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0,"rec":0,"lcd":127,"rain":0.9612349198318157,"service":false,"inspect":false}
stop {"id":"mac26","state":true,"rb":true,"ready":true,"v":24.759032997516197,"rpm":7391.150226748502,"stage":3,"cam":1,"active":0,"output":0,"shifting":0,"slip":4.232879740618583e-10,"accelerating":false,"energy":3.73947320291753,"front":0,"rear":0,"wheel":0,"angle":0,"spin":-1.8328492653165886,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.9999999999999295,"rec":87.98840026538174,"lcd":157,"rain":4.3,"service":false,"inspect":false}
braking {"id":"mac26","state":true,"rb":true,"ready":true,"v":23.691641470617032,"rpm":8213.828836468128,"stage":2,"cam":1,"active":0,"output":0,"shifting":0.029333333333333336,"slip":1.982877788103664e-10,"accelerating":false,"energy":3.7444659611587072,"front":0,"rear":0,"wheel":0.0784776441422229,"angle":0.6564587047429418,"spin":-5.604895735651969,"counts":[334138,543831,1165206],"auto":true,"level":1,"brake":0.40656965974057546,"rec":82.00367688624802,"lcd":158,"rain":4.3,"service":false,"inspect":false}
ROAD OK
```

### 第二副本 pit

文件 `MAC26/work/repro-124041/MAC26/checks/pit.log`

```text
pitPractice {"service":0,"stops":0,"lane":false,"assisted":false,"exit":99,"wheels":[[0,0,0.18096457899994817,false,0],[0,0,0.18096457899994817,false,0],[0,0,0,false,0],[0,0,0,false,0]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":0,"angle":0,"spin":0,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":0,"started":false,"tri":2,"level":2,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
LANE 28.788034258846185 [
  [ 0, 0, 0.18096457899994817, false, 0 ],
  [ 0, 0, 0.18096457899994817, false, 0 ],
  [ 0, 0, 0, false, 0 ],
  [ 0, 0, 0, false, 0 ]
]
SERVICE {"service":1.1166666666666651,"stops":0,"lane":true,"assisted":true,"exit":117.04166666668102,"wheels":[[0.7360997718436081,0,0.18096457899994817,true,17],[0.8062636498015933,0,0.18096457899994817,true,17],[0.5962863379390034,0,0,true,17],[0.6729900783236381,0,0,true,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":0,"angle":0,"spin":-5.346540053701044,"steering":0,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
pitReturn {"service":3.4,"stops":1,"lane":true,"assisted":true,"exit":120.23333333335023,"wheels":[[0,0,0.18096457899994817,true,17],[0,0,0.18096457899994817,true,17],[0,0,0,true,17],[0,0,0,true,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":1,"speed":7.148709701652164,"angle":-0.07930034769792332,"spin":-0.8561083962637202,"steering":0.6724321892464833,"flap":0,"wing":0,"energy":4,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0.08075252673839307,"car11":true,"hybrid":true,"load":false}
pitExit {"service":0,"stops":1,"lane":false,"assisted":false,"exit":0.591666666666667,"wheels":[[0,0,0.18096457899994817,false,17],[0,0,0.18096457899994817,false,17],[0,0,0,false,17],[0,0,0,false,17]],"key":"mac26","view":0,"studio":false,"inspect":false,"ready":true,"paused":false,"pit":true,"gear":2,"speed":26.698181561179812,"angle":0,"spin":-3.59701991420698,"steering":0,"flap":0,"wing":0,"energy":3.996841952285056,"boost":0,"quality":1,"started":true,"tri":2,"level":1,"helmet":true,"wheel":0,"car11":true,"hybrid":true,"load":false}
PIT OK
```

### 第二副本 lap

文件 `MAC26/work/repro-124041/MAC26/checks/lap.log`

```text
LAP {"prior":0,"hybrid":true,"wheelbase":3.400071,"ticks":8056,"max":{"speed":76.52831612709781,"impact":0,"rpm":12827.992724274623,"boost":349.9999621949822,"harvest":350,"steer":0.12356135024661331},"min":{"energy":0},"lap":64.90546693014896,"best":64.90546693014896,"newCar":64.90546693014896,"rb22":0,"records":["vale-dourado.1997.3134.v2.mac26"],"reset":[0,0,0,0,0],"lock":[-0.3141591146409659,1],"release":[0,0]}
LAP OK
```

### 第二副本 detail

文件 `MAC26/work/repro-124041/MAC26/checks/detail.log`

```text
FrontLeft [ 'mac26', true, true, 2 ]
FrontRight [ 'mac26', true, true, 2 ]
Left [ 'mac26', true, true, 2 ]
Right [ 'mac26', true, true, 2 ]
Wheel [ 'mac26', true, true, 2 ]
Cockpit [ 'mac26', true, true, 2 ]
Wing [ 'mac26', true, true, 2 ]
RearWing [ 'mac26', true, true, 2 ]
Tail [ 'mac26', true, true, 2 ]
Top [ 'mac26', true, true, 2 ]
PASS detailed MAC-26 / offline
```

### 第二副本 entry

文件 `MAC26/work/repro-124041/MAC26/checks/entry.log`

```text
Studio 302133 G FRONT WING L TRACK LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Grid 1048335 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Front 925781 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Wing 874751 G FRONT WING L STUDIO LIGHT V · CADILLAC • MAC-26 11 SHIFT AERO DRAG ORBIT · SCROLL ZOOM · C DETAIL · P EXIT
Cockpit 737333 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
Dash 609439 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
MirrorL 730673 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
MirrorR 706113 100% CORNER J 正赛 O ▶ WATCH PRO B PIT PRACTICE N FOREST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE
Box 701757 REST Y TYRES V CADILLAC • MAC-26 11 2026 / V6 HYBRID / 8 SPEED P INSPECT W ACCELERATE PIT PRACTICE Hold W to drive · A / D to take over
ENTRY OK
```

### 第二副本 gallery

文件 `MAC26/work/repro-124041/MAC26/checks/gallery.log`

```text
GALLERY 1536 30 comparisons 46 full image decodes
GALLERY 390 4 comparisons 0 full image decodes
GALLERY 320 4 comparisons 0 full image decodes
GALLERY OK
```
