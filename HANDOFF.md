# Not-F1 项目交接 · 2026-12-29

## 从新目录启动

从 [main](https://github.com/Ace-Eternal/Not-F1/tree/main) 下载源码并解压，在项目根目录使用 Python 3.9 或更高版本执行以下命令。

```sh
python3 restore_assets.py --game
python3 restore_assets.py --game --verify
```

显示 `37 of 37 verified` 后，用支持 WebGL 2 的浏览器打开 [主赛道](index.html) 或 [车库](Garage/index.html)。自由驾驶发车位或暂停菜单按 `I` 进入[纽北全圈](Play/Nordschleife.html)，按 `U` 进入[大回旋弯练习](Play/Karussell.html)。已有目录中的旧版主页可能会触发 `Local changes preserved`，请保留原目录，在新副本还原。

| 继续的工作 | 在项目根目录执行的补充命令 |
| --- | --- |
| 展厅与 RB14 双车工程 | `python3 restore_assets.py Hall RB14 Play/RB14.html Play/RB14D.html` |
| 纽北建模与测绘 | `python3 restore_assets.py Nordschleife` |
| 还原清单内所有文件 | `python3 restore_assets.py`，完成后运行 `python3 restore_assets.py --verify` |

## 本次提交与完成位置

| 提交 | 已完成 | 继续工作的位置 |
| --- | --- | --- |
| `3d036fe` | RB14 33 号与 Disruptobull 3 号的车身、座舱、涂装、模型检查和展示页 | [双车说明](RB14/README.md)、[署名与许可](RB14/CREDITS.md) |
| `dac5438` | 主赛道和车库接入两辆 RB14，更新赛车动力、机位、正赛、维修区及赛道切换 | [游戏说明](RB14/game/README.md)、[主赛道源码](Circuit/source) |
| `8392d6c` | 更新步行展厅、展车布置、相机、阴影及交付检查记录 | [展厅](Hall/README.md)、[构建说明](Hall/src/BUILD.md) |
| `2f3b961` | 更新 Karussell 路面、混凝土板、护栏、植被、摄影工程和图集 | [建模说明](Nordschleife/Karussell/source/BUILD.md) |
| `c0ae207` | 452 米计时路段支持示范驾驶、键盘、触控和摄影。按 `O` 示范，按 `J` 摄影 | [驾驶说明](Nordschleife/Karussell/game/README.md)、[摄影入口](Play/Karussell-Photo.html) |
| `679e6f2` | 全圈离线页面、道路和地形数据、护栏碰撞、分段练习及 Blender 工具已入库。按 `N` 选择路段 | [全圈源码](Nordschleife/Ring/source)、[里程定义](Nordschleife/Ring/source/route.py) |

## 纽北全圈工程

全圈标称里程为 20,832 米，工程记录中的参考线长度为 20,815.69 米。当前 Blender 文件为 `Nordschleife/Ring/work/studio/edge.blend`，同目录的 `edge.json` 记录了 22,566 个采样位置、4,057 个对象和 130 张内嵌图像。保留了对应的路面、护栏、横断面、地形、植被和三张路面纹理。运行[构建脚本](Nordschleife/Ring/source/blender_ring.py)时请显式指定本批数据，脚本示例中的默认文件名不同。

在 `Nordschleife/Ring` 目录中使用安装了 NumPy 的 Python 和 Node.js 运行物理检查。浏览器脚本还需要 Playwright 和 Chromium。

```sh
export RING_ROAD="$PWD/work/edge.npz"
export RING_RAILS="$PWD/work/edge-bars.npz"
PYTHON=python3 node source/physics_test.cjs "$RING_ROAD" all "$RING_RAILS"
python3 source/offline.py
python3 source/navigation.py
```

## 验证记录和未完成事项

- 本次在独立目录还原了 37 个游戏资源，并校验了清单中新增的 610 个文件和内容更新的 16 个文件。验证使用本地新分卷和从 Releases 下载的旧分卷。新分卷共 57 个，约 4.98 GB。全量清单共 9,617 个文件，未在空目录重新下载全部历史资源。
- [全圈模拟](Nordschleife/Ring/checks/edge-all.json)的 42 次驾驶均完成一圈，驶离赛道和碰撞护栏次数均为零。另有 7,224 次护栏碰撞检查和 910 次入场检查。模拟结果不能证明实际路面测量精度。
- Chromium 离线检查通过起步、分段选择、示范、摄影和暂停。[跨页面检查](Nordschleife/Ring/checks/navigation.json)覆盖五种窗口宽度、车型和机位传递、返回主赛道、车库选车及进入练习路段。尚未在实体手机上复测。
- 本次保留 [RB14 检查记录](RB14/checks)和[展厅检查记录](Hall/checks)，未重新执行全部建模和渲染检查。发布内容包含两份独立驾驶 HTML。整合包 `Play/RB14.zip` 尚未生成，制作和检查命令见[发行说明](RB14/game/README.md#离线发行与核验)。
- 全圈 Blender 工程保留在 `edge.blend`。后续需要复核工程、输出全圈摄影图集并确认最终交付文件。原始测绘下载缓存、临时渲染、虚拟环境和本机编译产物未纳入新增资源。重新获取全圈测绘数据可查阅 [survey_fetch.py](Nordschleife/Ring/source/survey_fetch.py)。
