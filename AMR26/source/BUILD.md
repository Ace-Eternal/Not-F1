# AMR26 14 号 · 本地重建

2026-12-26 · Codex

在仓库的 AMR26 目录内启动 PowerShell。三维工程和离线页面可独立打开。这里的重建命令需要仓库中的原始输入、相邻车型提供的通用工具及其现有依赖。运行导出和打包命令会更新本目录的同名成果。按最终要求，交付在模型验证后结束。现有对照页已验证 41 张图集图片。后文包含另行完整出图的可选步骤，扩展版对照页脚本需先生成 Profile、Number、Cutback。额外三张图及机械影片不属于本次交付。

## 依赖与输入

- Blender 5.3.1，自带 glTF、BMesh、Cycles 和 NumPy。以 Cycles CPU 为基础，NVIDIA OptiX 可用于静帧和序列加速。
- 项目 Python 3.12.12、NumPy 2.5.5、SciPy 1.18.1、Pillow 13.0.0。LCD 用 Windows Consolas 粗体栅格化。
- Node.js 22.22.0。只读复用 Hall/src 的 three 0.180.0、esbuild 0.25.12、Playwright 1.59.1、sharp 0.34.5 及 W17/game 的 gltf-validator 2.0.0-dev.3.10。浏览器测试默认使用本机 Chrome，其他本机安装可通过 CHROMIUM 环境变量指定。
- 原件 [Sketchfab Original format](../original/Sketchfab/source/f1_2026_amr26.glb) 和 [机械参照](../Racecraft/car.glb) 放在原路径。保留 reference 目录中的三张原照片、airfield.hdr、camera.json 和 onboard.json。详见 [来源](../CREDITS.md)。
- 既有流程见 [SF26](../../SF26/source/BUILD.md)、[W17](../../W17/source/studio.py) 和 [R26](../../R26/source/rig.py)。所有相对工作路径均以 AMR26 为起点。

## 原件和材质

```powershell
$py = '../.venv/Scripts/python.exe'
$b = 'D:/professional_software/blender/blender.exe'
New-Item -ItemType Directory -Force -Path work,checks,renders | Out-Null
Copy-Item -LiteralPath 'original/Sketchfab/source/f1_2026_amr26.glb' -Destination work/base.glb
& $py -X utf8 source/inspect_asset.py > checks/materials.txt
& $py -X utf8 source/mapping.py > checks/mapping.txt
& $py -X utf8 source/textures.py
& $py -X utf8 interior/finishes.py
& $py -X utf8 interior/lcd.py
```

inspect_asset.py 按材质和保留五位小数的位置连通关系输出 work/00.npz 至 25.npz、checks/islands.txt 和 checks/maps.png。原始网格及指纹不能替换为 Racecraft 网格。mapping.py 用 UV 三角形中心与分段归一化的空间位置复核归属。build.py 使用核对后的连通区域编号，面顺序不同的源文件需重新核定编号。

textures.py 以原色板为掩模。Silverstone 负责底色，Lacquer 的 RGB 通道依次为清漆权重、粗糙度、金属度。Mica 为独立 Grain UV 的微法线。Twill、TwillNormal 与 Resin 为二上二下的碳纤维斜纹。Shanghai 单独调暗端板字样，livery.py 投影背鳍和底板小标。纹理随机种子为 14。

## 建模及导出

```powershell
& $b -b --factory-startup -t 6 --python-exit-code 1 -P source/build.py -- stage interior shape rig mechanics export final
& $py -X utf8 ../W17/source/glb_finish.py AMR26.glb
node source/validate.cjs
```

build.py 先从副本导入材质，再按部件生成网格、法线、UV、转向和翼面形变。shape.py 使用同一位移场处理贴花与蒙皮。mechanics.py 加工轴芯、轮锁、制动通风结构、轴销、衬套、尾灯与排气。interior/build.py 整理方向盘与座舱，rig.py 绑定属性。glTF 在布置摄影棚前导出，故不含背景、镜头或灯光。stage.py 为工程添加摄影棚、三种仪表贴图和渲染机位。最后打包图片。W17 的 glb_finish.py 修补两个退化切线，展厅应在这一步完成之后重新打包。

默认工程只显示空座椅。仅作本地姿态检查时单独运行下列命令。occupied 分支不会保存含车手的工程。车手附加资产没有明确的独立再分发许可。

```powershell
& $py -X utf8 source/fit_driver.py
& $b -b --factory-startup -t 3 --python-exit-code 1 -P source/build.py -- stage interior shape rig mechanics occupied
```

## 模型及展厅回归

```powershell
& $b -b --factory-startup AMR26.blend -t 3 --python-exit-code 1 -P source/reimport.py -- blend
& $b -b --factory-startup -t 3 --python-exit-code 1 -P source/reimport.py -- glb
& $b -b --factory-startup AMR26.blend -t 2 --python-exit-code 1 -P source/sweep.py
& $py -X utf8 interior/check.py
node viewer/bundle.cjs
node viewer/browser.cjs --all
& $py -X utf8 source/test_asset.py
```

两次回读分别写 checks 下的 JSON 和 work 下的五组姿态顶点。按直接装配组用 SciPy 的 cKDTree 做双向最近位置检查，允许 UV 缝和硬边处分裂顶点。sweep.py 以 0.05 为步长扫描翼面、转向和轮转的联合路径。测试数据、接触判据及不能据此推断的范围见 [验证](../verification.md)。浏览器测试使用离线上下文，完整跑过所有机位、灯光、四轮拆装、仪表和实时后视镜。

## 机位与出图

复用 [上海站相机](../reference/camera.json) 与 [车载相机](../reference/onboard.json)。若需复算已有车载标记，可先加载带原车壳的工程执行下列命令。取样基准和标记见 tcam.py，不需分发车载照片。

```powershell
& $b -b --factory-startup AMR26.blend -t 3 --python-exit-code 1 -P source/tcam.py
& $py -X utf8 source/fit_tcam.py
```

render.py 接受逗号分隔的机位、宽度、样本上限、输出目录和文件名前缀。短横线表示无前缀。在不支持 OptiX 的机器上去掉 gpu，保留 pits 参数。实车对照和维修区背景在渲染副本内配置，停放画面独立设置空挡。日照组和维修区组须分别启动。

```powershell
$render = @('-b','--factory-startup','AMR26.blend','-t','4','--python-exit-code','1','-P','source/render.py','--')
& $b @render Hero 4096 48 renders -
& $b @render 'shanghai2,shanghai1,shanghai0,team3,Side,Front,Rear,Top,Eye,WheelFront,WheelBack,WheelDetail,Service,Fin,Joint,Joint+Open,Beam,Beam+Open,RearHinge' 1920 32 renders - gpu
& $b @render 'Beauty,RearThreeQuarter,Nose,Pod,Shoulder,Pushrod,Rim,Wing,Wing+Open,Diffuser,Tail,Tail+Open,Cockpit,Seat,EyeWide,Eye+Left,Eye+Right,Onboard' 1920 32 renders - gpu
& $b @render 'Launch+Sun,Launch+Shade' 1920 32 renders -
& $b @render 'Onboard+Shade,Eye+Shade,EyeWide+Sun,Lens+Shade' 1920 32 renders - gpu pits
& $b -b --factory-startup AMR26.blend -t 5 --python-exit-code 1 -P source/lowkey.py -- Profile 4096 64 renders
& $b -b --factory-startup AMR26.blend -t 5 --python-exit-code 1 -P source/lowkey.py -- Number,Cutback 4096 48 renders
& $py -X utf8 source/compare.py
node source/compare-check.cjs
node source/contact.cjs Master 1440 1 Hero
```

compare.py 从 R26/compare.html 读取基础样式和滑块交互后输出独立页面。compare-check.cjs 断网解码 44 张图集图片，切换三组上海站对照、两组翼面与一组漆面对照，生成 renders/Comparison.png。Hero、Profile、Number 和 Cutback 均为 4096 × 2304，另外 43 张 Cycles 图为 1920 × 1080。team3 的拟合原始画幅为 1440 × 600，静帧保留相同水平透视，16∶9 上下多出画面。

## 机械镜头序列

使用同一 AMR26.blend，不覆盖工程。先用项目 Python 生成台架仪表序列，再用 Blender 执行 motion.py。每帧实际移动镜头和机械节点，使用九叶光圈及镜头焦点。24 fps 共 480 帧。序列拍摄中车架固定，升挡、转速、转向与翼位用于展示。没有人物和音轨。

```powershell
& $py -X utf8 source/motion.py
$movie = @('-b','--factory-startup','AMR26.blend','-t','4','--python-exit-code','1','-P','source/motion.py','--')
& $b @movie sample 544 3 work/story
& $b @movie 307:414 1920 16 work/story2 project
& $b @movie 1:480 1920 16 work/motion gpu resume
```

sample 只检查每段的首、中、尾三帧。project 仅计算方向盘所有顶点投影。resume 用于继续同一版序列，若修改构图、材质或机位，请改用新的输出目录或去掉 resume。可将帧范围替换为逗号分隔的帧号。原物件及控制值在进程关闭时恢复，独立交付的工程和模型没有烘焙此段演示。
