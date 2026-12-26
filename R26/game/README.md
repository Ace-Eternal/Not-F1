# Vale Dourado · Audi R26

[驾驶柏林发布版](../../Play/R26.html)　[驾驶 27 号比赛版](../../Play/R26-27.html)　[车库选车](../../Garage/index.html)　[正赛设置](../../Play/Race.html)　[离线包](../../Play/R26.zip)

![两款 R26 在五车发车区](previews/grid1.jpg)

项目中的两个入口会打开主游戏的相应车型。离线包包含同一份主游戏与所需的车库资源，完整解压后打开 R26.html 或 R26-27.html。保持 Garage 目录的相对路径。浏览器需要支持 WebGL 2 和 DecompressionStream。

| 操作 | 功能 |
| --- | --- |
| W、S、A、D | 加速、制动或倒车、左右转向 |
| V | 发车前或暂停时切换赛车。发布版后面是 27 号车 |
| C | 行驶时切换驾驶视角，查看模型时切换细节机位 |
| P、G、Y | 发车前查看整车、翼片、轮组。G 可交替查看前翼和尾翼 |
| 按住 Shift | 在铺装路面直线加速超过 120 km/h 时调节前后翼，转弯或制动时自动收回。静态查看时可预览动作 |
| 按住 X | 请求额外电动助推。实际输出取决于车速、电量、轮胎抓地力和当圈用量 |
| 按住 Z | 驾驶舱内查看实时仪表，可配合 Q 和 E 查看左右手 |
| B、O、J | 维修区练习或预约进站、自动示范、正赛和观赛设置 |
| H、K、Esc | 隐藏界面、图形质量、暂停 |

[发布版整车](previews/R26_grid.jpg) · [27 号车整车](previews/27_grid.jpg) · [主动翼片](previews/27_aero.jpg) · [实时仪表](previews/R26_lcd.jpg) · [直线加速](previews/R26_straight.jpg) · [27 号车驾驶舱](previews/27_pilot.jpg) · [正赛选车](previews/menu0.jpg)

两个版本共用一套 R26 游戏动力参数，分别记录个人圈速。轴距 3.4 米，车宽 1.9 米，轮胎半径 0.354 米。柏林发布版使用白字胎，比赛版使用红字胎。两款车的动力、主动翼片控制和电池参数均为游戏设定，未根据车队遥测标定。声音沿用项目中 RB20 的 V6 混动音频。车手的头盔、手套和袖子沿用项目已有的可动骨骼及网格，并按 R26 座舱调整尺寸、位置和颜色。模型作者和改动见[署名文件](../source/assets/CREDITS.md)。

## 构建和检查

使用项目根目录的 index.html、Garage 和 Circuit 资源。Python 3.12 的依赖在 requirements.txt，Node.js 24 的依赖在 package.json。仅需要使用现有游戏时无需安装构建工具。

从项目根目录执行以下命令。prepare.py 读取两个 Blender 导出的 GLB，按活动组件和材质合并，计算顶点遮蔽并编码 WebP。pack.cjs 生成共用顶点的三套索引并写入 Garage/data。仅修改 HTML 游戏逻辑时可直接执行 install.py。它保留当前主游戏中无关的赛道及车辆资源。

```sh
python3.12 -m venv /tmp/r26-env
source /tmp/r26-env/bin/activate
python -m pip install -r R26/game/requirements.txt
npm ci --prefix R26/game
cache=$(mktemp -d)
python R26/game/prepare.py "$cache"
node R26/game/pack.cjs "$cache"
python R26/game/install.py
node R26/game/physics.cjs
node R26/game/smoke.cjs index.html
node R26/game/gp.cjs
node R26/game/launchers.cjs Play/R26.html Play/R26-27.html Garage/index.html
python R26/game/release.py
```

浏览器检查使用 Playwright Chromium，可通过 VD_CHROMIUM 指定本机可执行文件。正赛检查使用项目提供的键盘控制模拟器，在 120 Hz 物理步长下完成暖胎、发车和正赛。检查结果见[试驾](checks/driving.log)、[进站和连续圈](checks/physics.log)、[五车正赛与观赛](checks/race.log)、[三档网格](checks/levels.log)。
