# Not-F1 · Vale Dourado 与纽北

离线赛车游戏、Blender 赛车与赛道工程、展厅和影片制作资料。Git 主分支保留源码、交接文档、车库原始 GLB 和参考图。大型资源存放在同一仓库的 [GitHub Releases](https://github.com/Ace-Eternal/Not-F1/releases)。

[项目交接与验证记录](HANDOFF.md) · [纽北全圈](Play/Nordschleife.html) · [RB14 双车工程](RB14/README.md)

还原游戏资源后，在主赛道自由驾驶发车位或暂停菜单按 `I` 进入纽北全圈。按 `N` 选择路段。全圈使用 20.832 公里的标称里程。

## 纽北大回旋弯

[直接驾驶 Karussell](Play/Karussell.html)　[选择赛道与赛车](Garage/index.html#karussell)　[驾驶说明](Nordschleife/Karussell/game/README.md)　[实测模型与航片](Nordschleife/Karussell/index.html)

在[主游戏](index.html)的自由驾驶发车位或暂停菜单按 `U`，当前赛车就会进入纽北的 452 米计时路段。按 `W` 加速，`A` 和 `D` 转向，`S` 制动，`R` 重新出发，`O` 观看示范驾驶。车辆在混凝土槽内会随四轮接地点的高差倾斜。按 `Esc` 可带着当前赛车返回 Vale Dourado。

## 获取完整项目

请使用支持 SHA-256 仓库的新版 Git，或从 GitHub 下载主分支 ZIP 并解压。资源还原工具使用 Python 3.9 及以上版本的标准库。

```sh
git clone https://github.com/Ace-Eternal/Not-F1.git
cd Not-F1
python3 restore_assets.py
python3 restore_assets.py --verify
```

- [Ferrari SF-26 44 号完整离线包](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26.zip)（1.14 GB）包含独立游戏快照、Blender 工程、GLB、图集和录像。完整解压后打开 `Play/SF26-Cockpit.html` 驾驶，打开 `SF26/index.html` 查看重制对比。[独立分支及还原说明](https://github.com/Ace-Eternal/Not-F1/tree/sf26-44) · [Blender](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26.blend) · [GLB](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26.glb) · [车载录像](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26-Onboard.mp4)
- [三车独立离线包](https://github.com/Ace-Eternal/Not-F1/releases/tag/project-assets-v2) 可直接下载 [W17](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v2/W17.zip)、[MAC-26](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v2/MAC26.zip) 或 [W14](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v2/W14.zip)。完整解压后打开包内 Play 目录下的对应 HTML。各包保留制作时的游戏快照。
- 只需主赛道、纽北全圈、大回旋弯练习和车库时，运行 `python3 restore_assets.py --game`。首次还原所需的分卷约 846 MB，游戏资源约 969 MB。八个共用文件从主页面提取，按清单逐个校验。用支持 WebGL 2 的浏览器打开根目录的 `index.html` 或 `Garage/index.html`。脚本保留内容不同的已有文件，升级时建议使用新目录。[FINE 档渲染更新](Circuit/README.md#fine-多车实测)。
- 完整还原使用 [原始资源与 SF-26 增量](https://github.com/Ace-Eternal/Not-F1/releases/tag/project-assets-v1) 和 [三车与游戏页面增量](https://github.com/Ace-Eternal/Not-F1/releases/tag/project-assets-v2) 的 9,617 个资源文件，下载约 26.72 GB，还原后约 29.00 GB。建议预留 65 GB 空间。
- 只继续某辆车的建模可运行 `python3 restore_assets.py W17 Garage/previews`，将 W17 换成 MAC26、W14 或 E20。需要参考 RB22 时另运行 `python3 restore_assets.py RB22`。
- 下载中断后重新运行原命令会复用已校验的分卷。脚本核对分卷和文件的 SHA-256，保留已有的本地修改。默认在还原成功后删除本轮下载的临时分卷。`--list` 列出所选文件，`--verify` 只做校验。
- `project-assets.json` 记录分卷、分块、解压后路径和文件摘要。分卷经过跨文件去重，请使用脚本还原，勿直接拼接。项目快照排除了虚拟环境、安装的第三方依赖目录、Python 字节码和系统缓存。

## 赛车精细化建模

| 车款 | 原车基准 | 交接文档 |
| --- | --- | --- |
| Mercedes W17 · 2026 · 63 号 | [银黑车身](W17/reference/OriginalHero.jpg) | [交接](W17/HANDOFF.md) · [重制说明](W17/README.md) · [对照图集](W17/index.html) · [驾驶入口](Play/W17.html) |
| Cadillac MAC-26 · 2026 · 11 号 | [左右分色](MAC26/reference/OriginalRight.jpg) | [交接](MAC26/HANDOFF.md) · [重制说明](MAC26/README.md) · [对照图集](MAC26/index.html) · [驾驶入口](Play/MAC26.html) |
| Mercedes W14 · 2023 · 44 号 | [黑色碳纤维](W14/reference/OriginalHero.jpg) | [交接](W14/HANDOFF.md) · [重制说明](W14/README.md) · [对照图集](W14/index.html) · [驾驶入口](Play/W14.html) |
| Lotus E20 · 2012 · 9 号 | [鼻锥车号](E20/reference/OriginalNose.jpg) | [E20](E20/HANDOFF.md) |
| Ferrari SF-26 · 2026 · 44 号 | [重制整车图](https://github.com/Ace-Eternal/Not-F1/releases/download/project-assets-v1/SF26-Hero.png) | [使用说明](https://github.com/Ace-Eternal/Not-F1/blob/sf26-44/SF26/README.md) · [交接文档](SF26/HANDOFF.md) |

[RB22 重制说明](RB22/README.md) · [RB20 工程](RB20/README.md) · [赛道工程](Circuit/README.md)

## 许可

仓库保留 [Apache-2.0](LICENSE)。外部模型、贴图、音视频及其他第三方内容有各自的授权条件。请查阅 [车库署名](Garage/CREDITS.md)、[RB22 说明](RB22/CREDITS.md) 和各目录的许可文件。W14 和 E20 使用 CC BY-NC-SA 4.0，仅供非商业用途，改编须署名并沿用相同许可。车队标识和商标归各自权利人所有。
