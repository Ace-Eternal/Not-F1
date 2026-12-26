# R26 工程重建

以下命令在解压后的 R26 目录运行。直接打开 `.blend`、`.glb` 或 `Showroom.html` 无需构建。重新生成工程会写入同名输出文件，手工修改过的工程应另存。

## 文件

- `assets/` 提供原始模型、带有署名元数据的 Sketchfab 导出文件和 [作者信息](assets/CREDITS.md)。
- `parts.py` 核对源文件摘要、顶点位置和各材质下的连接区域，输出中间数据至 `work/parts/`。重建过程中按材质与部件选择原始三角面，保留 UV 接缝和自定义法线。
- `build.py`、`race.py`、`shell.py`、`pods.py`、`aero.py`、`details.py`、`wheels.py`、`tyre_profile.py` 和 `tune.py` 生成车身、轮组和附属部件。截面参数采用米，依次为横向、高度、朝向车尾的纵向位置。写入 Blender 时转换到 Z 轴向上。
- `paint.py` 和 `cluster.py` 绘制涂装、轮胎字样及静态 LCD 图像。`textures/` 已包含所需文件。碳纤维、胎面和部分网格辅助代码改编自同项目的 RB20 与 W11。修改标识时应保留图集尺寸和 `layout.json` 的对应关系。
- `rig.py` 设置控制器。`finish.py`、`light.py`、`render.py` 提供摄影棚和各机位。`glb_finish.py` 在倒角尖端的切线为零时，根据邻面求出正交单位切线。
- `showroom.html`、`showroom.js`、`bundle.cjs` 生成离线展厅。页面内嵌的浏览器绘制代码使用 Three.js r180，模型通过 gzip 压缩，图片使用 JPEG。PNG 原图在 `previews/`。

## 依赖和命令

开发环境使用 macOS、Blender 5.2.3、Python 3.12、Node.js 24 和系统的 sips 图像转换工具。Blender 默认位置是 `/Applications/Blender.app/Contents/MacOS/Blender`。可用环境变量 `BLENDER` 和 `PYTHON` 指定其他可执行文件。

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r source/requirements.txt
npm ci --prefix source
source/rebuild.sh
```

`source/rebuild.sh` 在隔离的 Blender 后台进程中生成两个工程、两个 GLB 和检查报告。原模型的 DL_ 贴图从模型提取。若仅修改了现有涂装文件，保留默认设置即可。附加 `PAINT=1` 会重绘自制标识、仪表和胎壁，依赖系统 Arial、Arial Black、DIN Alternate Bold、Times New Roman Bold 等字体。可使用 `R26_FONTS` 指定字体所在目录。没有字体时可直接使用随附贴图。

```sh
# 单个相机或一组相机，冒号后的数字指定像素宽度
SPP=64 source/render.sh R26 Premiere:3840 Halo:2200 'Studio 39:2304'
OUT=previews/27 SPP=64 source/render.sh R26-27 Berlin:3840

# 两套渲染、展厅和浏览器验证
source/shoot.sh
node source/bundle.cjs
npx --prefix source playwright install chromium
node source/browser.cjs
node source/compare-check.cjs
```

也可使用 `STUDIO=1 source/rebuild.sh` 重建模型、渲染和离线展厅。设置 `CPU=1` 可让 Cycles 通过 CPU 运行。验证浏览器时可使用 `CHROMIUM` 指定本机 Chromium 的路径。照片对照的在线检查需要访问 F1 官方图片服务，离线展厅测试全程禁用网络。

## 检查范围

`check.py` 关闭自动脚本执行，重载打包工程并检查控制器、接地、相机画幅和文件结构。`clearance.py` 使用三角网格包围层次结构检查前轮橡胶与固定车身网格在离散转角下的相交情况。`check-glb.cjs` 通过 Khronos glTF Validator 检查二进制模型。`browser.cjs` 在离线 Chromium 中切换车型和相机，调节机械控制，并解码展厅中的全部 32 张内嵌照片。`compare-check.cjs` 另行检查官网图像与本地图片尺寸及官网无法访问时的显示方式。

可用下列命令在新的 Blender 进程里导入导出的 GLB，复查外包尺寸、接地、图像及转轴。辅助检查结果保存在工程目录的 checks 文件夹。

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python-exit-code 1 -P source/import-check.py
```
