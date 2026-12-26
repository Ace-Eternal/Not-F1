# 重建 RB22

在项目的 RB22 目录运行。项目使用 Blender 5.2.3、Python 3.12 和 Node 24。运行重建会覆盖 RB22.blend 和 RB22.glb，手工修改后的文件请另存。常规重建直接使用 textures 目录中已经保存的图片，不需要联网查找模型。

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r source/requirements.txt
npm ci --prefix game
export NODE_PATH="$PWD/game/node_modules"
export PYTHON="$PWD/.venv/bin/python"
export BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
GAME=1 source/rebuild.sh
```

source/parts.py 校验 ../Garage/models/rb22_2026.glb，按连接关系生成缓存。--cache-only 保留已经匹配好的高分辨率贴图。需要独立复核 4K 贴图来源时，将 CREDITS.md 所列 F1-Replay 提交的 assets/cars/2026/redbull-rb22.glb 放到 work/full.glb，运行 source/match.py。它会校验文件摘要和原始顶点与 UV，再导出对应贴图。

source/build.py 创建工程，RIG=0 EXPORT=1 用于导出中立姿态。source/glb_finish.py 修正倒角尖端的切线，source/check_geometry.py 复核位置与涂装。source/check.py 在禁用自动脚本时检查 Blender 驱动器。渲染时可用 SPP、DEST、STEER、AERO、ROLL 指定采样、目录和姿态。

```sh
SPP=96 "$BLENDER" -b RB22.blend -P source/render.py -- Hero:3840 Rim:2160 Driver:2400
export FOLDER=previews WIDTH=1920 SPP=48 SHOTS=Hero,Rim,Nose,Tail,Cockpit,Side
OUT=Before "$BLENDER" -b -P source/reference.py
RIG=0 OUT=After "$BLENDER" -b -P source/build.py
```

game/prepare.py 按运动节点和材质合批并烘焙环境遮蔽。game/pack.cjs 生成共享顶点的三档索引。game/install.py 将离线数据写入 ../Garage/data/rb22_03.js，默认在上级目录准备 .rb22-preview.html。确认预览后执行 game/install.py --publish 更新主页面。后续项目代码已包含 RB22 接入逻辑。game/check.cjs 检查选车和操控，RACE=1 检查双车正赛。测试需要 VD_CHROMIUM 指向兼容的 Chromium 可执行文件。进入 RB22 目录运行测试。

```sh
node game/check.cjs ../.rb22-preview.html
RACE=1 node game/check.cjs ../.rb22-preview.html
"$PYTHON" game/install.py --publish
node game/entry.cjs
node game/road.cjs
node game/gallery.cjs
```
