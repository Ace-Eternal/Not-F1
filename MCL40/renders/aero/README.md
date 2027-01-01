# MCL40 · 前后翼联动

2026-12-28 · Codex · McLaren MCL40 · Lando Norris 1 号

[四机同步 · 4K](MCL40-Aero-Sync.mp4)　[分机位慢放 · 1080p](MCL40-Aero-Details.mp4)　[可编辑的 Blender 工程](../../MCL40-Aero.blend)　[逐帧表](MCL40-Aero.csv)

![同一时刻的四个机位](Sync.png)

## 观察方法

同步片长 5 秒，四格均为 1920 × 1080，按原尺寸拼成 3840 × 2160。第一列是前翼，第二列是后翼。上排显示翼面相对弯道位置的转角，下排显示推杆两端销轴的中心距。橙线表示从弯道位置到直道位置的相对进度。转角增大时，前推杆伸长，后推杆缩短。同步片可以循环播放。两片都是无声的机构研究。

分机位影片长 20 秒，每个镜头 5 秒，保留完整的原生画面。按下面的时间直接查看，或在播放器的章节里选择机位。在整套工程中，打开 `comparison.html` 的第 13 至 16 组可直接切换机位。暂停，按 ← 或 → 逐帧移动。切换机位保留当前帧所处的开合阶段。点「销轴轨迹」可以在推杆的 4K 照片上查看运动路径。圆圈标出内部铰点，局部放大时十字标出外侧六角孔。两者在照片中的间隔来自透视。另有[铰点投影](../../checks/cinema/delivery-wing-paths.json)、[孔心投影](../../checks/cinema/delivery-socket-projection.json)和[渲染读数](../../checks/cinema/delivery-socket-observed.json)。

| 分机位时间 | Blender 工程 | 部位 | 弯道 | 直道 |
| --- | --- | --- | --- | --- |
| 00–05 秒 | 1–500 帧 | 左前襟翼 | [0°](../comparison/AeroFrontCorner.png) | [9.5°](../comparison/AeroFrontStraight.png) |
| 05–10 秒 | 501–1000 帧 | 左前推杆 | [111.34 mm](../comparison/AeroFrontLinkCorner.png) | [123.21 mm](../comparison/AeroFrontLinkStraight.png) |
| 10–15 秒 | 1001–1500 帧 | 后翼两层襟翼 | [0°](../comparison/AeroRearCorner.png) | [27°](../comparison/AeroRearStraight.png) |
| 15–20 秒 | 1501–2000 帧 | 后翼中央推杆 | [160.08 mm](../comparison/AeroRearLinkCorner.png) | [95.87 mm](../comparison/AeroRearLinkStraight.png) |

## 数据从哪里来

[迈凯伦车队问答](https://www.mclaren.com/racing/formula-1/2026/answering-your-questions-about-f1-regulations/)说明前后翼通常一同动作。模型选择 190 毫秒完成单程动作，按十倍慢放展示 1.9 秒。尺寸取自现有模型的三维坐标，转角与时间曲线用于演示。没有上海站 1 号赛车的液压控制曲线或内部尺寸。

- [2,000 帧工程回读](../../checks/cinema/delivery-wing-study.json)记录机位、焦距、投影矩阵、支点和转角。原生工程按 100 fps 设置。每个机位开启与收回的 190 个间隔分别对应 190 毫秒的模型时间。
- [销轴轨迹](../../checks/cinema/delivery-wing-paths.json)在前后推杆镜头各采 191 个开启位置，并以相反方向逐点核对。坐标为图像宽、高的比例，原点在左上角。照片中的距离还受透视影响。
- [静帧检查](../../checks/cinema/delivery-wing-stills.json)覆盖表中八张独立摄影，均为 Cycles 3840 × 2160，128 采样上限。相同机位保持投影、焦距与曝光一致。
- [同步检查](../../checks/cinema/delivery-wing-synchrony.json)覆盖 4 × 125 个机位帧、2,580 个网格，其中 75 个网格运动。每组影片都以 25 fps 取样。CSV 的 `Frame` 从 1 起，`Time_s` 从 0 起。`Aero` 为模型控制值。带 `deg` 的两列是角度，带 `mm` 的两列是三维长度。四个相机名下为 100 fps 时间轴上的帧号。同名的 `_sample` 是实际渲染用的等姿态工程帧。
- 在每个 5 秒镜头中，本地帧从 2 开始，每隔 4 帧取一个。相机、灯光和材质保持固定，运动模糊关闭。按照实际矩阵，把停留段和返回段映射到对应的开启姿态。每个镜头需要 49 个不同的 Blender 姿态，共 196 幅原生渲染。开合两程均按实测的运动曲线播放，没有二维补帧。详见[序列与读数](../../checks/cinema/delivery-wing-sequence.json)及[成片解码](../../checks/cinema/delivery-wing-media.json)。

## 重制影片

直接播放无需安装工具。重制时使用 Blender 5.3.1 和带 libass 的 FFmpeg。命令在包含 `MCL40-Aero.blend` 的目录运行。指定设备为 CPU。单机位分辨率 1920 × 1080，48 采样上限，OpenImageDenoise 使用 BALANCED 和 FAST。字体为本机 Segoe UI Semibold 和 Consolas。项目内附 5 份 FFconcat 镜头顺序、[同步读数](edit/Instrument.ass)和两份 FFmetadata。逐帧 PNG 由下列命令生成，发布包中保留影片与编辑数据。

```powershell
$blender = 'D:/professional_software/blender/blender.exe'
$folder = 'work/cinema/wing-film'
New-Item -ItemType Directory -Force -Path "$folder/production" | Out-Null
Copy-Item -Path 'renders/aero/edit/*' -Destination $folder
$csv = Import-Csv -Path 'renders/aero/MCL40-Aero.csv'
$setup = "import bpy as b; s=b.context.scene;c=s.cycles;s.render.resolution_percentage=50;s.render.use_persistent_data=True;s.render.use_file_extension=True;s.render.image_settings.color_mode='RGB';c.device='CPU';c.samples=48;c.adaptive_threshold=.014;c.adaptive_min_samples=8;c.use_animated_seed=False;c.denoising_quality='BALANCED';c.denoising_prefilter='FAST';print('AERO FRAME',s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage,c.device,c.samples,c.adaptive_threshold,c.denoising_quality,c.denoising_prefilter,flush=True)"
foreach ($lens in @('AeroFront','AeroFrontLink','AeroRear','AeroRearLink')) {
    $field = $lens + '_sample'
    $frames = ($csv | ForEach-Object { [int]$_.$field } | Sort-Object -Unique) -join ','
    & $blender -b --factory-startup --disable-autoexec MCL40-Aero.blend -t 5 --python-exit-code 1 --python-expr $setup -o //work/cinema/wing-film/production/cam-#### -F PNG -f $frames
    if ($LASTEXITCODE -ne 0) { throw $lens }
}
ffmpeg -hide_banner -loglevel warning -nostdin -y -stats_period 20 -stats -threads 1 -f concat -safe 1 -i 'work/cinema/wing-film/AeroFront.ffconcat' -threads 1 -f concat -safe 1 -i 'work/cinema/wing-film/AeroFrontLink.ffconcat' -threads 1 -f concat -safe 1 -i 'work/cinema/wing-film/AeroRear.ffconcat' -threads 1 -f concat -safe 1 -i 'work/cinema/wing-film/AeroRearLink.ffconcat' -f ffmetadata -i 'work/cinema/wing-film/Sync.ffmeta' -filter_complex_threads 2 -filter_complex "[0:v][1:v][2:v][3:v]xstack=inputs=4:layout=0_0|0_1080|1920_0|1920_1080:shortest=1,format=rgb24,ass=work/cinema/wing-film/Instrument.ass:shaping=complex,format=rgb24,scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]" -map '[out]' -map_metadata 4 -map_chapters 4 -fps_mode passthrough -c:v libx264 -threads:v 4 -profile:v high -level:v 5.1 -preset slow -crf 12 -g 50 -keyint_min 12 -force_key_frames '0' -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv -movflags +faststart -an 'renders/aero/MCL40-Aero-Sync.mp4'
ffmpeg -hide_banner -loglevel warning -nostdin -y -stats_period 20 -stats -threads 1 -f concat -safe 1 -i 'work/cinema/wing-film/Detail.ffconcat' -f ffmetadata -i 'work/cinema/wing-film/Detail.ffmeta' -filter_complex_threads 2 -filter_complex "[0:v]scale=in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]" -map '[out]' -map_metadata 1 -map_chapters 1 -fps_mode passthrough -c:v libx264 -threads:v 4 -profile:v high -level:v 4.2 -preset slow -crf 12 -g 50 -keyint_min 12 -force_key_frames '0,5,10,15' -color_primaries bt709 -colorspace bt709 -color_trc bt709 -color_range tv -movflags +faststart -an 'renders/aero/MCL40-Aero-Details.mp4'
```

以上命令读取现成工程和对应轨迹数据。若更改转轴、支点或时间轴，需要同步重新采样三维位置和更新读数字幕。`edit/Instrument.ass` 只在同步片上使用。分机位片不叠加读数。

## 署名与授权

[Dave Love SketchFab 的 2026 McLaren MCL40](https://sketchfab.com/3d-models/96214ad5624f42a0861f77008f8d29e7)使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。Codex 在原件上拆分活动面、拟合枢轴，重做襟翼字标、材料、销轴与推杆，增加开合动作、灯光和四个机位。改编模型仍按 CC BY 4.0 发布。保留原作者、来源、许可和改动说明。使用项目通用材质，见[项目许可](../../PROJECT-LICENSE.txt)。品牌及商标为各自权利人所有。
