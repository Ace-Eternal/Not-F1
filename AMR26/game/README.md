# Vale Dourado · Aston Martin AMR26 · Fernando Alonso 14

2026-12-26 · Codex · 本地游戏接入

[直接进驾驶舱](../../Play/AMR26.html) · [追尾视角](../../Play/AMR26.html#grid) · [车库](../../Garage/index.html) · [赛道查看](../../Play/AMR26.html#inspect) · [正赛设置](../../Play/Race.html)

用支持 WebGL 2、WebP、DecompressionStream 的桌面浏览器直接打开。保留根目录 index.html 和 Garage/data 的相对位置。首次载入要解析整个离线赛道和选中的赛车，等待加载页消失后再操作。

| 按键 | 操作 |
|---|---|
| W / S / A / D | 加速、制动或倒车、向左、向右 |
| C / P | 驾驶时切换机位。发车前按 P 查看模型，C 切换细节，再按 P 返回 |
| Q / E / Z | 第一人称看左镜、右镜或仪表。按住 Z 再加 Q / E 可以看手套 |
| Shift | 直线加速超过 120 km/h，保持油门并按住，满足条件时切换前后翼。制动或转弯会收回 |
| X | 请求电动助推，实际功率由游戏根据车速、可用能量和抓地力决定 |
| G / Y / L | 查看前后翼、轮组。模型查看期间 L 切换赛道与摄影棚照明，Shift 预览翼片开合 |
| B / O | 发车前进入维修区练习或观看示范圈。行驶中 B 预约进站 |
| V / J | 发车前或暂停时切车。发车前 J 打开正赛与观赛设置，可将 AMR26 分给玩家或 AI |
| H / K / Esc | 界面、画质、暂停 |

[方向盘](../../Play/AMR26.html#controls) · [前翼](../../Play/AMR26.html#wing) · [尾翼](../../Play/AMR26.html#tail) · [轮组](../../Play/AMR26.html#tyre) · [维修区](../../Play/AMR26.html#pit) · [摄影棚](../../Play/AMR26.html#studio)

## 接入范围

- 车型键为 `amr26`。选车循环中位于 Audi R26 27 号和 W11 之间。独立圈速键为 `vale-dourado.1997.3134.v2.amr26`。保留现有车库和赛道页面结构。
- 车辆按需从 `Garage/data/aston_martin_amr26_14.js` 加载。复用项目的 getGLB、GLTFLoader、Three.js、meshoptimizer、W17 摄影棚及本车展厅中已有的仪表与接地阴影。按距离、画质和机位选择 99,789 / 214,375 / 438,500 个三角面。对手省略座舱内看不到的方向盘。贴图按游戏预算重新编码，保留 4K 胎侧字样，胎面法线缩至 2K。
- GLB 车头沿 +Z，绕 Y 轴旋转 180° 后对准游戏 −Z。轴距 3.398967 m，前后轮中心 Z 为 −1.479064、1.919903 m。保留转向节、前轮外倾与主轴。四个 Spin 组只挂可卸轮件，换胎时主轴和制动件留在原位。前后翼分别绕原件局部 X 轴转动 −0.15 和 −0.25 rad，连杆与贴花一起运动。
- 独立驾驶时眼位沿用模型的 (0, 0.78, −0.1) m，左右转头查看实时反射。正赛向后移 9 cm，并扩大视角，适配两侧镜子。仪表从赛车状态读取挡位、速度、转速、制动、电量、圈次及翼位。15 枚升挡灯和 6 枚翼位提示灯均可独立显示。
- 采用项目既有 2026 八挡混动参数及 V6 游戏音频。圈速、助推、翼角和显示逻辑是游戏设定。游戏驾驶员为原项目通用骨架，调整服装、头盔及手部位置。[车手校核](../.codex/pilot-game.md) · [模型和资产来源](../CREDITS.md)。独立 BLEND 和 GLB 仍保持空车。

## 本地重建与检测

在已有整合游戏的仓库根目录使用 PowerShell、项目 Python、Node.js、Hall/src 和 W17/game 的现有依赖。安装器按当前主页面的分段标记更新，不重置已有赛道资产。保留 Garage/source/cars.js、Circuit/source 及本车游戏源码。Git 忽略主游戏 HTML、车型数据及预览图，迁移本地版本需另外保留这些文件。没有推送或改动远端资源包。

```powershell
node AMR26/game/pack.cjs
Copy-Item -LiteralPath AMR26/work/aston_martin_amr26_14.js -Destination Garage/data/aston_martin_amr26_14.js
node -e "require('./Hall/src/node_modules/sharp')('AMR26/checks/Master.png').jpeg({quality:91,mozjpeg:true}).toFile('Garage/previews/amr26.jpg')"
.venv/Scripts/python -X utf8 AMR26/game/install.py
node AMR26/game/drive.cjs drive
node AMR26/game/drive.cjs switch
node AMR26/game/drive.cjs pit
node AMR26/game/drive.cjs eyes
.venv/Scripts/python -X utf8 AMR26/game/install.py --publish
node AMR26/game/check.cjs
node AMR26/game/physics.cjs
node AMR26/game/gp.cjs
```

不带 `--publish` 仅生成带测试探针的 work/game-preview.html。带参数才写本地游戏入口。验证通过后可清理这个临时副本。正式页面不包含探针。浏览器检查使用本地 Chrome，可用 VD_CHROMIUM 指定路径。physics.cjs 在存在接入前的 work/current-game.txt 快照时额外做旧车逐秒对比。

详见[验证记录](../verification.md)和[测试原始输出](../.codex/testing.md)。
