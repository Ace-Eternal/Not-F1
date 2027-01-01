# MCL40 · 制作与重建

2026-12-26 制作，2026-12-27 更新 · Codex

[车型交接](../HANDOFF.md)　[车身与方向盘参考](../reference/README.md)　[离线展厅构建](../preview/README.md)　[本地记录](../verification.md)

直接查看交付件无需重建。下列命令用于从原件和保留的项目材质重新制作，会写回本车型的缓存、模型和交付文件。先另存手工修改过的工程。命令在 Windows PowerShell 中从 `MCL40` 目录执行，使用独立的 Blender 后台进程。本版已从表面拟合开始重做装配、导出和回读。旧图样与简化层的对照渲染另保留在 renders/comparison。

## 环境与来源

- Blender 5.3.1，使用随附的 Python、NumPy、glTF 管线与 Cycles。文件构建和打开时均无需启用自动执行 Python。控制器使用简单表达式、约束和原生形态键。
- 项目现有 Python 3.12 环境，包含 NumPy、SciPy、Pillow 与 embreex。Blender 的 Python 和处理图集的独立解释器分开使用。
- 网页工具沿用 Node.js，版本见 [package.json](../preview/package.json) 与锁文件。运行查看器无需 Node、Python 或联网。
- 保留 `original/Sketchfab/source/f1_2026_mcl40.glb`，数据从副本读取。源文件发生变化时，源三角编号及岛划分也可能改变，需重新建立归属。模型只读取本车的 `CREDITS.md`、`work/`、`checks/` 和 `textures/` 等本地输入。
- 使用已经交付的贴图可跳过重制图集。重新制图需要 Windows 系统 Arial 系列和 Georgia Bold 等字体。Carbon、Microfibre 和 Slick 系列各有底色、法线和粗糙度，属于已保留的项目通用材质。不要用空目录覆盖 `textures/`。程序图集中的字符仅作为赛车表面标识。

## 1　导入与原件分片

```powershell
$blender = 'D:\professional_software\blender\blender.exe'
$python = (Resolve-Path '..\.venv\Scripts\python.exe').Path
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:OPENBLAS_NUM_THREADS = '1'
New-Item -ItemType Directory -Force -Path work,checks,textures,renders,'renders/comparison','renders/plates','renders/circuit','renders/film','renders/thumbs','checks/cinema','work/cinema/frames','work/cinema/track' | Out-Null
$baseArgs = @('-b','--factory-startup','--disable-autoexec','-t','5','--python-exit-code','1')
& $python -B source/parts.py
& $blender @baseArgs -P source/inspect_source.py
& $python -B source/wheel_fit.py
& $python -B source/calibrate.py
& $python -B source/match_photo.py
& $blender @baseArgs -P source/overlap.py
& $blender @baseArgs -P source/fit_surfaces.py
& $python -B source/sponsor_fit.py
foreach ($index in @('3','1')) {
    $env:SURFACE_INDEX = $index
    & $blender @baseArgs -P source/carbon_uv.py
}
Remove-Item Env:SURFACE_INDEX
```

`parts.py` 取原始面序并输出 `work/00.npz` 至 `work/26.npz`、`info.json`、`islands` 和 `skin-panels.npy`。已保留原始 Source 贴图时，首条脚本可加 `--cache-only`。同坐标的顶点仅用于连通判断，原法线与 UV 接缝单独存储。方向盘、碳布和共同材质还要按共享边、局部坐标或原 UV 分裂。

`wheel_fit.py` 和 `calibrate.py` 建立轮轴、轮距、转向柱、眼点、镜面与翼铰轴。工作空间为米，X 向车手右侧、Y 向上、Z 向车尾，写入 Blender 的坐标是 `(x, -z, y)`。少量 `station` 截面使用毫米，统一在函数入口换算。摄影视角的读点已保存在 `match_photo.py`，无需下载额外照片。

`overlap.py` 除了按 UV 对比简模，还会记录 `checks/skin-layers.json`。00 号表面的 UV 跨越多个平铺区，必须先用起始面序、顶点归属、最近面和法向确认简化层。`fit_surfaces.py` 计算贴花与紧固件的表面距离。双圆标识需在这一步后拟合。`carbon_uv.py` 两次输出 `03-metric.npy` 与 `01-metric.npy`，不得互换。

## 2　生成表面材质

本节只在需要重制图集时执行。供应的 PNG 可直接进入第 3 节。

```powershell
foreach ($name in @('finish_maps','belt_maps','controls_art','wheel_surface','heat_maps','engine_maps')) {
    & $python -B ("source/{0}.py" -f $name)
    if ($LASTEXITCODE -ne 0) { throw $name }
}
```

底色与标识按 sRGB 读取。粗糙度、金属度和切线法线采用 Non-Color。双通道材料把粗糙度放在 G、金属度放在 B。四区车漆固有色由 `materials.py` 指定，细小表面起伏另由 `finish_maps.py` 提供。不要把摄影棚的反射烘进漆色。

## 3　正式装配与独立 GLB

在新的 PowerShell 窗口执行时，先恢复第 1 节的路径和环境变量。保留默认模块列表。

```powershell
$env:MCL40_LOD = '2'
$env:SAVE = '1'
$env:EXPORT = '1'
& $blender @baseArgs -P source/build.py
if ($LASTEXITCODE -ne 0) { throw 'Blender 装配未完成' }
& $python -B source/glb_finish.py
Remove-Item Env:SAVE,Env:EXPORT,Env:MCL40_LOD
```

| 入口 | 产物与用途 |
| --- | --- |
| [build.py](build.py)、[structure.py](structure.py) | 按父坐标创建轴心、材质、曲面与原始属性。所有模块共享同一 Blender 场景 |
| [shell.py](shell.py)、[fittings.py](fittings.py) | 按面归属拆分大壳、贴花、三个鼻盖、后视镜与紧固件。侧箱和翼面标识贴在实际承印面上 |
| [wheels.py](wheels.py)、[brakes.py](brakes.py)、[wheel_links.py](wheel_links.py) | 四角悬架、变角连杆、轮胎、制动盘、卡钳、拆轮层次 |
| [controls.py](controls.py)、[cockpit.py](cockpit.py)、[lighting_clusters.py](lighting_clusters.py) | 方向盘、柱套、座椅、织带、踏板、镜边与灯光 |
| [aero.py](aero.py)、[rig.py](rig.py)、[pit_pose.py](pit_pose.py) | 铰链、拉杆、踏板、拨片、仪表灯及原生车高控制 |
| [powertrain.py](powertrain.py)、[plumbing.py](plumbing.py)、[cooling.py](cooling.py) | 动力总成分类、六根歧管、焊带与冷却回路 |
| [finish.py](finish.py)、[glb_finish.py](glb_finish.py) | 对应原始三角面，导出中立车辆，恢复分裂法线与切线，移去无用通道，写入署名 |
| [stage.py](stage.py)、[pack.py](pack.py) | 摄影棚、机位、初始视口、原生说明、打包贴图和压缩保存 |

`SAVE` 与 `EXPORT` 均以环境变量是否非空决定。只需原生文件时移除 `EXPORT`。导出的 `work/Blender.glb`、`vectors.npz` 和 `corner_order.npz` 是同一批中间文件。必须在该次导出后运行 `glb_finish.py`，交付根目录的 `MCL40.glb`。原生摄影棚、车高形态键和脚本驱动均不烘入 GLB。网页按显式节点和轴心重建运动。

## 4　交付机位

本次已使用的输出配置如下。运行网页装配不会启动 Blender。网页的其他视角直接使用三维模型。

| 输出 | 画宽 | Cycles 上限 | 机位与环境 |
| --- | ---: | ---: | --- |
| Side、Front、Rear、Top、Driver | 3584、3072、3072、3456、3200 | 72 | 棚拍，`REUSE=1`，`THRESHOLD=.010` |
| WheelFront、WheelBack | 3328 | 80 | 只显示 Rack 子树，`THRESHOLD=.009` |
| PhotoQ、PhotoFP1 | 2688 | 64 | 在 `render.py` 前运行 `shanghai_light.py`，`LIGHT` 分别设为 Q、FP1 |
| PhotoRear | 2100 | 56 | 棚拍，`PitLift=1`，未引入第三方后视图 |
| ClubProof、HaloProof | 2400 | 72 | `DEST=checks/cinema`。原始试片另见 `renders/comparison/BeforeClub.png` 和 `BeforeCat.png` |
| controls-before 与 controls-after | 2048 | 40 | `controls_compare.py`，`CONTROL_TEST` 分别设为 donor、module，`SW_VIEWS=face,rear` |

`render.py` 的参数为 `-- 机位名:宽度`，可同时给多个机位。默认目的地是 `renders`，对照图设置 `DEST=renders/comparison`。独立脚本没有自动开拍的计划任务。`reference.py` 的产物是恢复透明贴花、对齐坐标后的 `work/Reference.blend`，用于原件对照。原件参考和精修版本的方向盘正背面采用同组灯光、正交比例和曝光。本次保留的早期日光试片与最终日光曲线有所不同，见参考说明。

## 5　装配本地查看器

已有 `preview/node_modules` 时只需 `node preview/assemble.cjs`。首次安装和完整机制说明见 [preview/README.md](../preview/README.md)。装配程序对母版几何生成顶点遮蔽与光箱系数，产生 `preview/model.js`、`preview/live.min.js` 和根级 `index.html`。`comparison.html` 直接引用相邻 JPEG 和 PNG，内嵌的两组实拍读点采用 `checks/projection.json`。前后翼推杆机位的投影从 `checks/cinema/delivery-wing-paths.json` 读取。更换机位、动作或原图比例后，需重做对应投影。

## 6　专题摄影与动态摄影

图集使用 [render.py](render.py)、[circuit_stills.py](circuit_stills.py) 和 [cinema.py](cinema.py)。以下命令沿用第 1 节的程序变量。试拍或检查时可将目的地改到 work 下的独立目录。所有三维成片均由本车 Blender 工程渲染。赛道环境和电影摄影棚只在各自的工作场景中生成。

```powershell
$sceneArgs = @('-b','--factory-startup','--disable-autoexec','MCL40.blend','-t','4','--python-exit-code','1')
$stillArgs = $sceneArgs + @('--python-expr',"import bpy;s=bpy.context.scene;s.cycles.denoiser='OPTIX';s.cycles.use_auto_tile=True;s.cycles.tile_size=1024")
$env:CYCLES_BACKEND = 'OPTIX'
$env:DEST = 'renders/plates'
$env:SPP = '96'
$env:THRESHOLD = '.009'
$env:REUSE = '1'
& $blender @stillArgs -P source/render.py -- Hero:4608
$env:REUSE = '0'
$stillArgs = $sceneArgs + @('--python-expr',"import bpy;s=bpy.context.scene;s.cycles.denoiser='OPTIX';s.cycles.use_auto_tile=True;s.cycles.tile_size=512")
& $blender @stillArgs -P source/render.py -- RearQuarter:4200 Service:4320 Underfloor:4608
& $blender @stillArgs -P source/render.py -- Nose:3840 Inlet:3840 Suspension:3840
$env:CYCLES_BACKEND = 'CPU'
& $blender -b --factory-startup --disable-autoexec MCL40.blend -t 5 --python-exit-code 1 --python-expr "import bpy;s=bpy.context.scene;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False;s.cycles.use_auto_tile=True;s.cycles.tile_size=512" -P source/render.py -- Cockpit:3840
$env:CYCLES_BACKEND = 'OPTIX'
& $blender @stillArgs -P source/render.py -- Halo:3840 WheelFace:3840
$env:SPP = '80'
$env:THRESHOLD = '.010'
& $blender @stillArgs -P source/render.py -- Buckle:3840 Pedals:3200
$env:SPP = '96'
$env:THRESHOLD = '.009'
& $blender @stillArgs -P source/render.py -- Brake:3840 Lock:3840
& $blender @stillArgs -P source/render.py -- Shield:3840 RearBrake:3840
& $blender @sceneArgs -P source/wheel_assembly.py
if ($LASTEXITCODE -ne 0) {throw 'wheel_assembly'}
$env:BRAKE_BLEND = 'MCL40-Brake.blend'
& $blender @stillArgs -P source/render.py -- Rotor:3840
Remove-Item Env:BRAKE_BLEND
& $blender -b --factory-startup --disable-autoexec MCL40-Brake.blend -t 3 --python-exit-code 1 -P source/wheel_assembly.py
if ($LASTEXITCODE -ne 0) {throw 'MCL40-Brake'}
& $blender @stillArgs -P source/render.py -- PowerUnit:4320 Cooling:3840 UpperCooler:3840
& $blender @stillArgs -P source/render.py -- Headers:3840 Exhaust:3840
$env:AERO = '1'
& $blender @stillArgs -P source/render.py -- FrontWing:3840 RearWing:3840 FrontActuator:3840
Remove-Item Env:AERO
$env:TILES = '1'
& $blender @sceneArgs -P source/cinema.py -- Obsidian:4608 Profile:4608 Vertical:2160
Remove-Item Env:TILES
$env:DEST = 'renders/circuit'
$env:REUSE = '0'
$env:SPP = '128'
& $blender @stillArgs -P source/circuit_stills.py -- Apex:4096
& $blender @stillArgs -P source/circuit_stills.py -- Afterglow:4096
```

制动盘需按上述次序生成。先在整车中测量左前 860 个十二边通道的内外截面和轴线，保存到 `checks/cinema/rotor-reference.npz`。随后在单独的 Blender 进程中为左前盘重建 48 边圆孔和孔沿圆角，保存 `MCL40-Brake.blend`，并直接拍摄该工程。最后单独读取微距工程，核对孔位、拓扑、轴心和五个转角。此过程仅重建微距工程内的左前盘。原始 GLB、整车和离线展厅保留十二边截面。三幅更新前的同机位对照保存在 `renders/comparison/BeforeShield.png`、`BeforeRearBrake.png` 和 `BeforeRotor.png`，属于制作记录。

使用 CPU 时改为 `CYCLES_BACKEND=CPU`，摄影命令使用 `@sceneArgs`，不加指定 OptiX 的 `--python-expr`。灯光和场景按物理比例设置，影棚与影片使用 Khronos PBR Neutral 变换，赛道使用 Standard。主摄影的底板与台架通过场景显隐取景。影片只切换渲染可见性，实拍摄影对应的图像不会作为电影背景。

## 7　48 秒影片与母带

声音是定时合成的机械拟音。录制流程、检查和参数见 [拟音说明](../.codex/foley.md)。保留已有 WAV 时可跳过第一条重制命令。影片工程从棚拍工程生成，打开后可查看轨道与主摄影机，不需要运行外部回调。脚本按零起始帧号取景。1,152 帧分别对应工程时间轴 1 至 1152，磁盘编号 0000 至 1151。

```powershell
& $python -B source/foley.py
$env:CYCLES_BACKEND = 'OPTIX'
$env:WIDTH = '3840'
$env:SPP = '80'
$env:THRESHOLD = '.0115'
$env:TILES = '1'
$env:TILE_SIZE = '1024'
$env:REUSE = '1'
$env:DENOISE = 'OPENIMAGEDENOISE'
$env:DENOISE_GPU = '0'
$env:GROUP_STATIC = '1'
$denoise = "import bpy as b;c=b.context.scene.cycles;c.denoising_quality='BALANCED';c.denoising_prefilter='FAST'"
$storeArgs = @('-b','--factory-startup','--disable-autoexec','MCL40.blend','-t','2','--python-exit-code','1','--python-expr',$denoise)
$frameArgs = @('-b','--factory-startup','--disable-autoexec','MCL40.blend','-t','6','--python-exit-code','1','--python-expr',$denoise)
$env:DEST = 'work/cinema/frames'
$env:SAVE_FILM = 'MCL40-Film.blend'
& $blender @storeArgs -P source/cinema.py --
Remove-Item Env:SAVE_FILM
$env:RESUME = '1'
foreach ($range in @('0-263','264-503','504-743','744-983','984-1151')) {
    & $blender @frameArgs -P source/cinema.py -- $range
    if ($LASTEXITCODE -ne 0) { throw $range }
}
Remove-Item Env:GROUP_STATIC
& $python -B source/film_check.py frames
```

为控制多进程显存占用，追踪用 OptiX，整帧降噪使用 CPU 上的 OpenImageDenoise，保留色彩、反照率和法线三路输入。GROUP_STATIC 只在保存原生工程之后、开始渲染逐帧序列之前临时合并能一起运动的静态网格。父级、变换、可见性轨道及 UV 层必须相同。具有独立约束、驱动、形态键、子对象或自定义法线的零件保留。每组核对原始顶点、面序、平滑标志、材质、UV 和角点法线。详见 [分镜显隐检查](../checks/cinema/film-grouping.json) 和 [连续帧差异](../checks/cinema/denoise-comparison.json)。

断点重启设置只跳过有完整 PNG 结尾的文件。更改模型、灯光、采样或动作后请换用空输出目录。已渲染的中间帧留在制作机，以 MP4、Blender 工程和母带作为成片交付。若需另作调色，可从工程重出所需分镜。

使用 FFmpeg 进行 BT.709 限幅 YUV 4:2:0 编码。转换后用 `setparams` 标记原色、传递曲线、矩阵和量程，以便播放器读到完整色彩信息。同步保留 [13 个章节](chapters.ffmeta)，在每次切镜强制关键帧。播放器可按章节跳转。需能调用 ffmpeg、ffprobe 及 libx264、AAC 编码器。

```powershell
ffmpeg -hide_banner -nostdin -y -v warning -stats_period 10 -stats -threads 4 -framerate 24 -start_number 0 -i 'work/cinema/frames/%04d.png' -i 'renders/film/MCL40-Foley.wav' -i 'source/chapters.ffmeta' -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -filter_threads 3 -vf "scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -threads:v 6 -profile:v high -level:v 5.1 -preset slow -crf 15 -g 48 -keyint_min 12 -force_key_frames '0,4,7.5,11,14.5,17.5,21,24.5,28.5,31,34,37,41' -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -movflags +faststart 'renders/film/MCL40.mp4'
$images=Get-ChildItem -File -Path 'renders/plates/*.png','renders/circuit/*.png'
foreach ($p in $images) {
    $dst='renders/thumbs/'+$p.BaseName+'.jpg'
    ffmpeg -hide_banner -loglevel error -nostdin -y -threads 2 -i $p.FullName -filter_threads 2 -vf "scale=1080:-2:flags=lanczos,format=yuvj444p" -q:v 3 -frames:v 1 -threads 2 -update 1 $dst
    if ($LASTEXITCODE -ne 0) {throw $p.Name}
    Write-Output $p.Name
}
ffmpeg -hide_banner -loglevel error -nostdin -y -threads 2 -i 'renders/plates/Obsidian.png' -filter_threads 2 -vf "scale=2160:900:flags=lanczos,format=yuvj444p" -q:v 2 -frames:v 1 -threads 2 -update 1 'renders/film/Poster.jpg'
if ($LASTEXITCODE -ne 0) {throw 'Poster'}
ffmpeg -hide_banner -loglevel error -nostdin -y -threads 2 -i 'renders/circuit/Apex.png' -filter_threads 2 -vf "scale=2160:1215:flags=lanczos,format=yuvj444p" -q:v 2 -frames:v 1 -threads 2 -update 1 'renders/film/Circuit.jpg'
& $python -B source/film_check.py prints movie loudness
& $python -B source/film_check.py compare
```

`compare` 需要制作时的 1,152 张无损 PNG。它先按上述编码命令的色彩矩阵、量程和 4:2:0 采样建立参考，再测量 H.264 解码误差。其结果不包括 RGB 变换到 YUV 的差异。归档内另有 `frames.json` 保存了序列每张的 SHA-256。若只检查交付媒体，执行 `prints movie loudness` 与影片网页测试即可。

## 8　10 秒赛道跟拍

[跟拍脚本](circuit_stills.py)在没有设置 `CIRCUIT_MOTION` 时只做静帧。下面两段各有 120 帧，第一段为晴天弯道，第二段为雨后维修区。共用一份十秒声轨，各自裁到当地时间。两份工程都包含摄影机、环境、光源、车轮和转速动画，可独立打开。

在维修区跟拍工程内，中央灯和端板灯分别用两种曝光补偿。尾灯 AOV 只读取通过当前镜头可见的灯珠，在 3840 像素宽的画幅下以 18、69 像素两层高斯模糊产生窄、宽光晕。两层强度及灯罩内补光都使用整车的 `Rain`。取消静帧中照向湿路的红色辅助光，地面反射由 Cycles 计算。对原生工程改变分辨率时可以在 `Afterglow • signal response` 里按比例调整两处模糊半径。影片页面的逐帧读数分别以 F、A、B 区分三份工程，均从第 1 帧开始。

```powershell
& $python -B source/foley.py --circuit
$env:CYCLES_BACKEND = 'OPTIX'
$env:WIDTH = '3840'
$env:SPP = '64'
$env:THRESHOLD = '.0135'
$env:TILES = '1'
$env:TILE_SIZE = '768'
$env:REUSE = '1'
$env:DENOISE = 'OPENIMAGEDENOISE'
$env:DENOISE_GPU = '0'
$denoise = "import bpy as b;c=b.context.scene.cycles;c.denoising_quality='BALANCED';c.denoising_prefilter='FAST'"
$storeArgs = @('-b','--factory-startup','--disable-autoexec','MCL40.blend','-t','2','--python-exit-code','1','--python-expr',$denoise)
$env:RESUME = '1'
$env:DEST = 'work/cinema/track'
foreach ($set in @('Apex','Afterglow')) {
    $env:CIRCUIT_MOTION = $set
    $native = "MCL40-$set.blend"
    $env:SAVE_MOTION = $native
    & $blender @storeArgs -P source/circuit_stills.py --
    if ($LASTEXITCODE -ne 0) { throw $native }
    Remove-Item Env:SAVE_MOTION
    $read = @('-b','--factory-startup','--disable-autoexec',$native,'-t','6','--python-exit-code','1')
    & $blender @read -P source/film_check.py
    if ($LASTEXITCODE -ne 0) { throw $native }
    & $blender @read --python-expr $denoise -P source/circuit_stills.py -- 0-119
    if ($LASTEXITCODE -ne 0) { throw $set }
}
Remove-Item Env:CIRCUIT_MOTION
& $python -B source/film_check.py --circuit frames
ffmpeg -hide_banner -nostdin -y -v warning -stats_period 10 -stats -threads 4 -framerate 24 -start_number 0 -i 'work/cinema/track/%04d.png' -i 'renders/film/MCL40-Circuit.wav' -i 'source/circuit.ffmeta' -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -filter_threads 3 -vf "scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -threads:v 6 -profile:v high -level:v 5.1 -preset slow -crf 14 -g 48 -keyint_min 12 -force_key_frames '0,2.5,5,7.5' -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -movflags +faststart 'renders/film/MCL40-Circuit.mp4'
& $python -B source/film_check.py --circuit movie loudness compare
node source/film_page.cjs
```

每个工程传入本段的局部帧号。第二段自动加 120，输出 0120 到 0239。启用 `CIRCUIT_GLOBAL=1` 可直接给成片序号。启用 `CIRCUIT_INFO=1` 时只读快门两端的数据，不写图片。跑新的影棚摄影前先清除这些变量。正式图像需要复用原始贴图尺寸，所有正式命令均未开启 `SMALL`。

单独验证交付媒体可执行 `source/film_check.py prints movie loudness` 及 `source/film_check.py --circuit movie loudness`，不需要无损帧。全量执行 `node source/film_page.cjs` 还需要展厅已经装配，测试会核对全部原图及 30 个相应 3D 入口。

## 9　回读和检查

在未设置额外 `REPORT`、`GLB` 等测试路径的 PowerShell 会话中，使用上述环境。下列步骤不依赖 CI。清空过成品图目录时，请先按第 11 节生成八张主动翼对照图。更换图样、相机、姿态、贴图、着色或几何后，先更新相关渲染，再做网页装配与浏览器检查。

```powershell
node source/validate.cjs MCL40.glb
& $python -B source/verify_livery.py
& $python -B source/wheel_glb.py MCL40.glb
$env:TESTS = 'front,rear,controls,pedals,socket'
$env:SAMPLES = '48'
foreach ($test in @('verify_livery','engine_check','print_check','mechanisms','controls_check','projection','framing','roundtrip','wheel_assembly','clearance')) {
    & $blender @sceneArgs -P ("source/{0}.py" -f $test)
    if ($LASTEXITCODE -ne 0) { throw $test }
}
& $blender -b --factory-startup --disable-autoexec MCL40-Film.blend -t 3 --python-exit-code 1 -P source/film_check.py
& $blender -b --factory-startup --disable-autoexec MCL40-Brake.blend -t 3 --python-exit-code 1 -P source/wheel_assembly.py
node preview/assemble.cjs
node preview/check.mjs
node source/comparison_test.cjs
node preview/browser.cjs
$env:CHROMIUM = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'
node preview/browser.cjs --mobile
```

图样的有效覆盖从正式 GLB 二进制和 Blender 内嵌图分别计算。在原生文件中另作近摄逐像素视线检查及两侧进气道同向重叠检查。结果见 [本次验证](../verification.md)。

`preview/check.mjs` 检查 55 个实时视角和 7 幅基准照片。浏览器测试从本机离线文件启动，覆盖键盘、滑杆、慢放、拆罩、回装和触摸模拟。`source/comparison_test.cjs` 检查 16 组对照，每组 4 个局部，另检查 22 种页面宽度及快速换图后双击复位的边界。

## 10　独立方向盘回放

[可编辑的仪表工程](../MCL40-Instruments.blend)在独立进程中从正式整车提取方向盘及转向柱。用 BMesh 切分原件圆角面，22 个 UV Warp 修改器分别读取原生对象属性。一个 4096 × 3072 图集含数字、挡位、状态、横向功率和两条竖表。点亮阈值沿用主车，熄灭状态发光为零。音频和动画都读取同一份 192 帧的示例表。名为 `Credits` 的文本保留原作者和许可。

```powershell
& $python -B source/controls_art.py --instruments
& $python -B source/foley.py --instruments
$env:CONTROL_TEST = 'instruments'
& $blender -b --factory-startup --disable-autoexec MCL40.blend -t 2 --python-exit-code 1 -P source/controls_compare.py
$env:CONTROL_TEST = 'check_instruments'
& $blender -b --factory-startup --disable-autoexec MCL40-Instruments.blend -t 2 --python-exit-code 1 -P source/controls_compare.py
```

已有原生工程时可以直接从下列命令开始。这里从 1 起算工程帧，输出图片从 0 起算。求值时用原生驱动，未注册逐帧 Python 回调。图形设备可切换为 CPU。确保复用目录中的图像来自同一版工程，重拍时关闭 RESUME。

```powershell
$env:CONTROL_TEST = 'render_instruments'
$env:CYCLES_BACKEND = 'OPTIX'
$env:SW_WIDTH = '3840'
$env:SW_SAMPLES = '64'
$env:SW_DEST = 'work/cinema/instruments/sequence'
$env:RESUME = '1'
& $blender -b --factory-startup --disable-autoexec MCL40-Instruments.blend -t 6 --python-exit-code 1 -P source/controls_compare.py -- 1-192
Remove-Item Env:CONTROL_TEST,Env:SW_WIDTH,Env:SW_SAMPLES,Env:SW_DEST,Env:RESUME
& $python -B source/film_check.py --instruments frames
ffmpeg -hide_banner -nostdin -y -v warning -stats_period 10 -stats -threads 4 -framerate 24 -start_number 0 -i 'work/cinema/instruments/sequence/%04d.png' -i 'renders/film/MCL40-Instruments.wav' -i 'source/instruments.ffmeta' -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -filter_threads 3 -vf "scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709" -c:v libx264 -threads:v 6 -profile:v high -level:v 5.1 -preset slow -crf 13 -g 48 -keyint_min 12 -force_key_frames '0,2.5,5,6.5' -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 320k -ar 48000 -movflags +faststart 'renders/film/MCL40-Instruments.mp4'
ffmpeg -hide_banner -loglevel error -nostdin -y -threads 2 -i 'work/cinema/instruments/sequence/0142.png' -filter_threads 2 -vf "scale=2160:1215:flags=lanczos,format=yuvj444p" -q:v 2 -frames:v 1 -threads 2 -update 1 'renders/film/Instruments.jpg'
& $python -B source/film_check.py --instruments movie loudness compare
& $python -B source/film_check.py prints
node source/film_page.cjs
```

使用 [FFmetadata](instruments.ffmeta) 指定四个段落。原始 PNG、PCM 和发布片分别校验。最后一项从本机离线网址启动 Chrome 和 Edge，依次测试三部影片、暂停单步、跨片和 30 张相册图。橙色工程帧号可定位到 F、A、B 或 D 加四位数的精确位置。

[五张仪表原片](../renders/instruments/README.md)是单独输出的 CPU 静帧。工程帧比按零开始命名的 PNG 大 1。与正片共用 4K 分辨率和采样上限，原片没有从压缩视频截取。

```powershell
$env:CONTROL_TEST = 'render_instruments'
$env:CYCLES_BACKEND = 'CPU'
$env:SW_DEST = 'work/cinema/instruments/quality'
$env:SW_WIDTH = '3840'
$env:SW_SAMPLES = '64'
New-Item -ItemType Directory -Force -Path $env:SW_DEST,'renders/instruments' | Out-Null
& $blender -b --factory-startup --disable-autoexec MCL40-Instruments.blend -t 2 --python-exit-code 1 -P source/controls_compare.py -- 57 143 120 1 192
if ($LASTEXITCODE -ne 0) { throw 'render_instruments' }
foreach ($frame in @(57,143,120,1,192)) {
    $src = Join-Path $env:SW_DEST ('{0:0000}.png' -f ($frame - 1))
    Copy-Item -LiteralPath $src -Destination ('renders/instruments/D{0:0000}.png' -f $frame)
}
Remove-Item Env:CONTROL_TEST,Env:SW_WIDTH,Env:SW_SAMPLES,Env:SW_DEST
```

## 11　主动翼慢放与四组对照

[原生研究工程](../MCL40-Aero.blend)包含整车、四台定焦相机、四次开合与时间轴切镜。选择 `MCL40`，观察 `Aero` 从 0 到 1 再归零。每个机位 500 帧。每次开启、收回各占 190 个帧间隔。在每秒 100 帧的时间轴上一段开合单程为 1.9 秒，对应展厅动作的 10 倍慢放。数值来自模型设定，不能据此推断实车液压标定。

左右前翼和后翼的三个角度驱动直接输出表达式值。旧版两端的等值映射关键点在接近零的位置被 Blender 吸附，已从 `rig.py` 的这三个驱动中移除。回读逐一核对 2,000 帧、6,000 次转角、上下销轴中心距、相机和八个静帧姿态。记录见 [工程回读](../checks/cinema/delivery-wing-study.json) 和 [整车与 GLB 轨迹](../checks/cinema/delivery-wing-aligned.json)。

```powershell
$env:CYCLES_BACKEND = 'CPU'
$env:DEST = 'renders/comparison'
$env:SPP = '128'
$env:THRESHOLD = '.0085'
$env:WING_BLEND = 'MCL40-Aero.blend'
& $blender @sceneArgs -P source/render.py --
if ($LASTEXITCODE -ne 0) { throw 'MCL40-Aero' }
Remove-Item Env:WING_BLEND
$wingArgs = @('-b','--factory-startup','--disable-autoexec','MCL40-Aero.blend','-t','3','--python-exit-code','1')
& $blender @wingArgs -P source/film_check.py
if ($LASTEXITCODE -ne 0) { throw 'film_check' }
foreach ($lens in @('AeroFront','AeroFrontLink','AeroRear','AeroRearLink')) {
    foreach ($mode in @('Corner','Straight')) {
        & $blender @wingArgs -P source/render.py -- ("{0}{1}:3840" -f $lens,$mode)
        if ($LASTEXITCODE -ne 0) { throw "$lens$mode" }
    }
}
```

重开主动翼工程还会输出[销轴轨迹](../checks/cinema/delivery-wing-paths.json)。两个推杆机位都在开启、收回各取 191 次沿当前相机的投影。图像归一化坐标原点在左上，横轴向右，纵轴向下。开合两次的固定端位置应完全相同，活动端的反向投影偏差须小于 0.01 原图像素。页面无须读取本机 JSON。把记录里的 `tracks` 对象存入 `comparison.html` 的 `pinMotion` 数据块。下面的命令只在轨迹发生变化时需要执行。

```powershell
& $python -B -c "import pathlib,json,re; p=pathlib.Path('comparison.html'); d=json.loads(pathlib.Path('checks/cinema/delivery-wing-paths.json').read_bytes())['tracks']; a=p.read_text(encoding='utf-8'); b,n=re.subn(r'(<script [^>]*id=.pinMotion.>).*?(</script>)',lambda m:m[1]+json.dumps(d,separators=(',',':'))+m[2],a,flags=re.S); assert n==1; p.write_text(b,encoding='utf-8',newline=chr(10))"
node source/comparison_test.cjs
```

同一次回读会将[可见孔心](../checks/cinema/delivery-socket-projection.json)写到独立记录。圆圈指向支架内部的铰点，放大时的十字指向靠近镜头的六角孔外表面。每台推杆相机记录 49 个独立姿态，坐标采用 1920 × 1080 的像素。若相机或销轴几何变化，从每个机位依次取首帧的 `fixed.socket`、首帧的 `tip.socket` 和末帧的 `tip.socket`，更新 `comparison.html` 的 `socketFaces`。左右两图用同一套相机和投影。

测试逐一比较四档放大下的 SVG 圆心、全轨迹和浏览器实际图面坐标。在三个局部视角下再检查孔心十字与分界线的关系。测试还覆盖触摸换图、双击复位及 320 至 2560 像素的页宽。关闭轨迹后保留原始画面。

八张 PNG 都由原生相机直接拍摄。以静止的鼻锥或尾翼两侧端板为参照，可在[前翼](../comparison.html#AeroFront)、[前推杆](../comparison.html#AeroFrontLink)、[后翼](../comparison.html#AeroRear)、[后推杆](../comparison.html#AeroRearLink)四组图中拖动分界线。点击局部后再双击画面可恢复该图的全景和居中分界。

## 12　左前制动剖视

2026-12-28 · Codex

第 6 节的 [左前制动微距](../MCL40-Brake.blend)保留装配状态。下面的命令另存[剖视动画](../MCL40-Section.blend)并在新进程中回读。盘罩沿弧向网格边剖开，钳罩沿轮轴局部坐标 X = 39 mm 分为两片。只在剖口加橙色。剖面和移动路线为观察设计，实车维修顺序尚未核实。若要从整车直接重建这两个文件，可从以下第一条命令开始。已完成第 6 节时跳过第一段。

```powershell
$env:CYCLES_BACKEND = 'CPU'
$env:SPP = '96'
$env:THRESHOLD = '.009'
$env:BRAKE_BLEND = 'MCL40-Brake.blend'
& $blender @sceneArgs -P source/render.py --
if ($LASTEXITCODE -ne 0) { throw 'MCL40-Brake' }
Remove-Item Env:BRAKE_BLEND

$env:DEST = 'renders/brake'
$env:SECTION_BLEND = 'MCL40-Section.blend'
& $blender -b --factory-startup --disable-autoexec MCL40-Brake.blend -t 2 --python-exit-code 1 -P source/render.py --
if ($LASTEXITCODE -ne 0) { throw 'MCL40-Section' }
Remove-Item Env:SECTION_BLEND
$cutArgs = @('-b','--factory-startup','--disable-autoexec','MCL40-Section.blend','-t','4','--python-exit-code','1')
& $blender @cutArgs -P source/film_check.py
if ($LASTEXITCODE -ne 0) { throw 'MCL40-Section check' }
```

检查覆盖 360 帧，另在第 361 帧校验一周后的闭合误差。结果写入[运动与构图记录](../checks/cinema/section-native.json)及[逐帧读数](../renders/brake/MCL40-Section.csv)。五列位移都是相对装配位置的直线距离。角度和速度来自演示工程。剪辑点和出片命令见[剖视说明](../renders/brake/README.md)。[离线查看页](../brake.html#Open)上的标记按各自相机的投影放置。若重新取景，须重新确认标记与零件的交点。

[静止轮轴的装拆路径检查](../checks/cinema/section/path-wide.json)记录平移过程中既有接合与新接触。检查时按 0.5 mm 或更小的单组步长采样。另由 `film_check.py` 逐帧检查旋转的 78 件与其余 117 件。两项测量均为离散几何检查，不涉及液压、刚度或热变形。
