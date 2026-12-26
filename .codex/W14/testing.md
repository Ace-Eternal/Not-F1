# W14 · 44 号本地测试

2026-12-26T13:41:21+08:00 · Codex · W14-44 · Windows 本地执行，无远程 CI

[技术报告](../../W14/checks/REPORT.md) · [解压及复核记录](delivery.json) · [操作记录](operations-log.md) · [复现命令](../../W14/source/BUILD.md) · [验收清单](review-report.md)

## 执行结果

- 单元和数据校验涵盖原件 SHA-256、502 个连通区域、73 个原件像素哈希、159 网格的逐面一一映射、原法线与 UV、车身坐标和轮心、轮胎与卡钳运动树。glTF Validator 0 错误、0 警告。另有 129 条信息，类别见验收报告。
- Blender 5.3.1 禁用自动脚本后重开，69 张文件图全部打包，8 个控制属性和 702 个驱动器有效。载入 GLB 得 3,185 网格、1,167,312 面。转向 76、后翼 306、手腕 74、头盔 185、手指 42、换胎 44 组姿态通过指定部件检查。
- 直接在 Chrome 离线访问 13 个入口，摄影棚、18 镜头、按键切车、驾驶、动态仪表、ERS、后翼开闭、油门、制动和真实时钟换胎进出站通过。基准实拍共 14 张。使用 120 Hz 临时测试页分别观测原始主游戏和解压版。两辆 W14 在同一场比赛完赛，时长为 65.808 s 与 71.744 s。另有五车混跑、50 组比赛回归、4,200 次进站请求。
- 图集含 5 组灰底对照、30 组棚拍对照和 32 张游戏画面，320 至 1440 像素宽的 6 种窗口无内容越界。62 张大图均完成加载、切换和解码，逐个摄影棚机位核对滑块两端像素。浏览器模拟触控通过。FFmpeg 解码 42 秒、2,520 帧无声影片通过，七次跳转成功。
- 第二目录从原 GLB 和外部贴图重新生成工程、GLB 与游戏文件，未借用工作目录缓存。游戏 JavaScript、烘焙遮蔽及 97 张图均逐字节一致。GLB 有 18 个切线分量相差至多 0.000101，位置、索引、法线、纹理和层级一致。Blender 文件按功能和数据验收。
- 归档共 456 项。CRC、解压后的 455 个内容 SHA-256、运行后内容复核、工作区 454 个文件及 13 个共享接点都通过。另在带中文和空格的解压目录离线安装缓存中的锁定 Node 依赖，执行 inputs、重复装配、展车读取和全套动力回归，结果与已交付文件一致。
- 归档 SHA-256 为 `4c85020af69c720708a8d261b3d7d548dedf47891603097337f316cbd1cfa18a`。解压后直接使用 Play/W14.html，不需要安装建模依赖。

比赛入口在 Circuit/source/raceui.js 第 242 行为每场比赛生成随机种子。Circuit/source/grandprix.js 第 63 至 80 行用它分配起步反应、车辆偏置、发车和灯灭延时。常规测试保留原始随机机制。在两次独立的临时测试页上将正赛种子设为 44 后，7 个浏览器正赛状态完整一致，两车用时分别为 65.9828 s 和 71.8341 s。7 个数据快照的整份 JSON SHA-256 相同。6 张取景图逐字节相同，余下 1 张 Battle.jpg 在 2,073,600 像素中有 11 个像素出现最大 1/255 的通道差异。交付页与比赛逻辑没有写入该测试参数。

## 实时采样

ANGLE (NVIDIA, NVIDIA GeForce RTX 4060 (0x00002882) Direct3D11 vs_5_0 ps_5_0, D3D11)。Chrome 159.0.8154.113，视口 1600 × 900。每段约 6 秒，解压版在游戏自动驾驶中通过 requestAnimationFrame 间隔统计。未修改模型、物理状态或时钟。帧率不代表渲染机位或其他硬件上的表现。

| 顺序 | 模式 | 视角 | 绘制尺寸 | 平均帧/秒 | 95% 分位间隔 ms | 超 50 ms 次数 |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| 1 | AUTO | 驾驶舱 | 1600 × 900 | 113.0 | 11.20 | 0 |
| 2 | AUTO | 追车 | 1600 × 900 | 104.3 | 11.20 | 0 |
| 3 | FAST | 追车 | 1280 × 720 | 135.3 | 11.20 | 0 |
| 4 | FINE | 追车 | 1600 × 900 | 105.7 | 11.20 | 0 |
| 5 | FINE | 驾驶舱 | 1600 × 900 | 101.5 | 16.60 | 0 |
| 6 | AUTO | 驾驶舱 | 1600 × 900 | 106.1 | 16.60 | 0 |

## 异常复现与处理

| 复现场景 | 观察及修复 | 复核 |
| --- | --- | --- |
| 以后轮胎面法线直接切轮辋 | 左右端面倾角不同。单独拟合端面，胎冠作为重制外倾基准。 | calibration、geometry、clearance |
| 试转前轮及低角度开启 DRS | 早期导流片和轴心发生穿插，限位座在关闭附近接触翼面。改按悬架主销转向，后翼限位块分离为三个可逆装配节点。 | 76 和 306 组无指定穿插 |
| 首次导出 GLB 反查 | 原法线坐标不一致。转换游戏坐标并恢复导出时量化的源方向。 | 最大误差 0.03283°，保留面原始 UV 误差 0 |
| 握把、按键和安全带 | 复核食指、拇指轨迹与空座束带后调整按压弧、拨片轴和座椅节点。 | hands、clearance、check_geometry |
| 首次实跑升挡及收油 | 场地单圈仅至七挡，增加边界速度进入八挡的测试。修复制动时动力逻辑误判升挡。 | 单圈、318.60 km/h 初态及五挡制动保持 |
| 棚拍与游戏切页 | 全屏叠层背景及重采样影响原图显示，隐藏按钮导致焦点丢失。分层合成，先同步对照状态再打开弹窗，关闭按钮获取初始焦点。 | 两份完整图集与触控模拟通过 |
| 并发接入及环境 | 刷新共用入口后重新预装，Hall 使用绝对安装路径。早期测量与渲染并行，只采用解压后单独测试的数据。 | 13 个共享摘要复查，两个解压副本分别运行 |

## 输出原文

下列为最终构建及回归的原始标准输出和错误输出。每段标题对应 W14/checks 下的同名文件。video-decode 使用 ffmpeg -nostdin -v error -xerror -i previews/W14.mp4 -map 0:v:0 -f null -，返回 0 且输出为空。开发过程中的中间试拍、定位及失败处理见操作日志。

### baseline.log

````text
0 Hero
1 Left
2 ThreeQuarter
3 Front
4 Wheel
5 Intake
6 Helmet
7 Cockpit
8 Tail
9 Side
10 Above
11 Wing
12 Diffuser
13 Right
[ 'file:///D:/iscas2025/code/Not-F1/Garage/data/mercedes_w14.js' ] []
````

### baseline-replay.log

````text
0 Hero
1 Left
2 ThreeQuarter
3 Front
4 Wheel
5 Intake
6 Helmet
7 Cockpit
8 Tail
9 Side
10 Above
11 Wing
12 Diffuser
13 Right
[ 'file:///D:/iscas2025/code/Not-F1/Garage/data/mercedes_w14.js' ] []
````

### cache.log

````text
00 0 GEARBOX 4742 1 -0.158 0.239 1.207 0.158 0.694 2.82
01 1 BODY 55004 1 -1.031 0.109 -2.643 1.031 1.319 2.824
02 1 BODY 24314 42 -1.027 0.101 -1.608 1.027 1.31 2.569
03 1 BODY 3116 1 -0.416 0.846 -1.529 0.416 1.189 -0.7
04 1 BODY 1512 2 -0.016 1.05 -1.143 0.017 1.101 -1.078
05 2 STICKERS 472 5 -0.411 1.051 -1.296 0.411 1.189 -0.732
06 1 BODY 2760 2 -0.418 1.113 -1.147 0.418 1.209 -0.694
07 3 baked_REAR_LIGHT 780 15 -0.041 0.5 2.791 0.042 0.642 2.793
08 4 pack_leds 200 1 0.106 0.86 -1.405 0.121 0.87 -1.39
09 4 pack_leds 840 4 0.071 0.859 -1.426 0.127 0.872 -1.38
10 5 CAMERA_TOP 432 1 -0.036 1.313 -0.194 0.036 1.344 -0.081
11 6 ledv 96 1 -0.038 1.32 -0.173 -0.025 1.33 -0.163
12 6 ledv 96 1 -0.042 1.32 -0.147 -0.03 1.33 -0.138
13 6 ledv 96 1 -0.043 1.32 -0.121 -0.031 1.33 -0.111
14 6 ledv 96 1 -0.007 1.32 -0.196 0.006 1.33 -0.187
15 6 ledv 96 1 0.025 1.32 -0.173 0.038 1.33 -0.162
16 6 ledv 96 1 0.03 1.32 -0.147 0.041 1.33 -0.138
17 6 ledv 96 1 0.03 1.32 -0.121 0.041 1.33 -0.111
18 5 CAMERA_TOP 3135 1 -0.198 1.299 -0.191 0.198 1.482 0.183
19 7 cockpit_legs_support 6304 1 -0.208 0.389 -2.121 0.208 0.77 -1.253
20 8 gp21_cockpit_details 216 9 -0.254 0.486 -1.306 0.259 0.622 -1.154
21 8 gp21_cockpit_details 1354 23 -0.266 0.468 -1.311 0.267 0.657 -1.087
22 9 gp21_cockpit_metal 16 2 -0.241 0.474 -1.174 -0.221 0.485 -1.163
23 10 cables_black 5560 2 -0.34 0.332 -1.171 -0.2 0.448 -0.289
24 11 plastic_interior 96 1 -0.257 0.456 -1.275 -0.204 0.513 -1.077
25 8 gp21_cockpit_details 10 5 -0.254 0.489 -1.253 -0.21 0.515 -1.174
26 8 gp21_cockpit_details 96 6 -0.254 0.486 -1.297 0.241 0.574 -1.155
27 8 gp21_cockpit_details 10 5 -0.254 0.486 -1.233 -0.21 0.536 -1.154
28 8 gp21_cockpit_details 276 10 -0.253 0.486 -1.306 0.266 0.623 -1.154
29 11 plastic_interior 204 6 -0.247 0.488 -1.311 0.234 0.645 -1.157
30 12 chrome 5664 12 -0.244 0.493 -1.306 0.232 0.643 -1.155
31 9 gp21_cockpit_metal 644 8 -0.256 0.46 -1.273 -0.208 0.642 -1.15
32 9 gp21_cockpit_metal 40 2 -0.244 0.474 -1.174 -0.218 0.485 -1.163
33 10 cables_black 1012 5 0.299 0.253 -0.941 0.36 0.657 -0.494
34 10 cables_black 72 2 0.305 0.623 -0.903 0.332 0.649 -0.876
35 10 cables_black 32 2 0.305 0.623 -0.903 0.33 0.649 -0.897
36 12 chrome 36 1 0.295 0.623 -0.922 0.306 0.649 -0.896
37 12 chrome 16 1 0.303 0.623 -0.922 0.306 0.649 -0.897
38 12 chrome 16 1 0.295 0.623 -0.922 0.298 0.649 -0.896
39 13 cables_red 36 1 0.289 0.628 -0.921 0.314 0.644 -0.898
40 13 cables_red 16 1 0.289 0.633 -0.918 0.314 0.644 -0.898
41 13 cables_red 16 1 0.289 0.628 -0.921 0.314 0.638 -0.9
42 14 carbon_cockpit 240 4 -0.275 0.377 -1.626 0.273 0.73 -1.271
43 15 Seatbelt_Details 44 4 -0.204 0.647 -0.768 0.204 0.743 -0.406
44 16 Seatbelt 952 7 -0.204 0.412 -1.214 0.204 0.74 -0.245
45 17 INT_Decals 52 11 -0.33 0.619 -1.048 -0.304 0.658 -0.941
46 18 baked_INT_OCC_Carbon3 5538 1 -0.323 0.135 -1.396 0.323 0.864 -0.274
47 19 cpit_in_carbon 2552 1 -0.38 0.134 -1.591 0.38 0.914 -0.194
48 20 INT_Details_Metal 1767 3 -0.05 0.693 -1.287 0.05 0.814 -1.246
49 21 INT_Details_Carbon 260 2 -0.054 0.695 -1.275 0.053 0.82 -1.258
50 22 brakes_in 1186 1 -1.241 0.187 -2.844 -0.808 0.79 -2.241
51 23 SUSPENSIONS 7248 5 -0.952 0.201 -2.958 -0.681 1.006 -2.257
52 2 STICKERS 243 1 -0.828 0.745 -2.795 -0.788 0.971 -2.369
53 24 NUMBERS 176 1 -0.945 0.656 -2.914 -0.79 1.007 -2.506
54 25 FRONT_RIMS 3264 1 -1.32 0.154 -2.876 -0.816 0.851 -2.208
55 26 FLASKS 2328 1 -1.319 0.23 -2.828 -1.221 0.802 -2.256
56 27 baked_FIX_ROUE 888 1 -1.305 0.444 -2.612 -1.224 0.583 -2.472
57 28 Material_105 1890 2 -1.318 0.072 -2.962 -0.816 0.935 -2.122
58 29 Material_97 2870 1 -1.292 0.042 -3.002 -0.84 0.964 -2.083
59 22 brakes_in 1186 1 0.808 0.187 -2.844 1.241 0.79 -2.241
60 24 NUMBERS 176 1 0.79 0.656 -2.914 0.945 1.007 -2.506
61 2 STICKERS 243 1 0.788 0.745 -2.795 0.828 0.971 -2.369
62 23 SUSPENSIONS 7248 5 0.681 0.201 -2.958 0.952 1.006 -2.257
63 25 FRONT_RIMS 3264 1 0.816 0.155 -2.876 1.318 0.851 -2.208
64 26 FLASKS 2328 1 1.229 0.231 -2.828 1.326 0.802 -2.256
65 27 baked_FIX_ROUE 888 1 1.231 0.445 -2.612 1.312 0.584 -2.472
66 28 Material_105 1890 2 0.815 0.072 -2.962 1.319 0.935 -2.122
67 29 Material_97 2870 1 0.838 0.042 -3.002 1.294 0.964 -2.083
68 23 SUSPENSIONS 7010 1 0.641 0.218 1.742 0.983 0.753 2.301
69 30 REAR_RIMS 3600 1 0.743 0.179 1.708 1.334 0.826 2.355
70 26 FLASKS 2328 1 1.208 0.239 1.767 1.336 0.769 2.296
71 27 baked_FIX_ROUE 888 1 1.217 0.433 1.961 1.295 0.572 2.102
72 31 Material_102 945 1 0.736 0.072 1.613 0.784 0.909 2.45
73 29 Material_97 2870 1 0.762 0.036 1.573 1.309 0.959 2.49
74 28 Material_105 945 1 1.287 0.084 1.612 1.337 0.924 2.452
75 23 SUSPENSIONS 1800 1 0.104 0.433 1.899 0.766 0.536 2.318
76 23 SUSPENSIONS 1884 3 -0.0 0.26 1.513 0.805 0.713 2.303
77 23 SUSPENSIONS 1800 1 -0.766 0.433 1.899 -0.104 0.536 2.318
78 23 SUSPENSIONS 1884 3 -0.805 0.26 1.513 0.0 0.713 2.303
79 23 SUSPENSIONS 1280 1 0.19 0.435 -2.668 0.845 0.557 -2.161
80 23 SUSPENSIONS 840 1 0.127 0.646 -2.641 0.834 0.754 -2.445
81 23 SUSPENSIONS 720 1 0.226 0.523 -2.446 0.824 0.652 -2.173
82 23 SUSPENSIONS 240 1 0.271 0.478 -2.529 0.834 0.712 -2.395
83 23 SUSPENSIONS 1280 1 -0.845 0.435 -2.668 -0.19 0.557 -2.161
84 23 SUSPENSIONS 240 1 -0.834 0.478 -2.529 -0.271 0.712 -2.395
85 23 SUSPENSIONS 840 1 -0.834 0.646 -2.641 -0.127 0.754 -2.445
86 23 SUSPENSIONS 720 1 -0.824 0.523 -2.446 -0.226 0.652 -2.173
87 23 SUSPENSIONS 7010 1 -0.983 0.217 1.742 -0.641 0.753 2.301
88 30 REAR_RIMS 3600 1 -1.34 0.176 1.708 -0.738 0.83 2.355
89 26 FLASKS 2328 1 -1.333 0.239 1.767 -1.205 0.768 2.296
90 27 baked_FIX_ROUE 888 1 -1.292 0.432 1.962 -1.214 0.571 2.102
91 29 Material_97 2870 1 -1.309 0.036 1.573 -0.762 0.958 2.49
92 31 Material_102 945 1 -0.784 0.072 1.613 -0.736 0.908 2.45
93 28 Material_105 945 1 -1.337 0.084 1.612 -1.287 0.923 2.452
94 32 EXHAUST 1904 1 -0.058 0.669 1.431 0.06 0.875 2.625
95 1 BODY 2270 1 -0.114 0.641 2.099 0.114 1.298 2.542
96 1 BODY 256 1 -0.004 1.214 2.512 0.004 1.245 2.658
97 2 STICKERS 1680 2 -0.659 1.157 2.576 0.659 1.313 2.72
98 1 BODY 2816 1 -0.66 1.155 2.571 0.66 1.312 2.719
99 1 BODY 12446 8 -0.844 0.615 2.2 0.844 1.309 2.844
100 33 GLASS 96 2 -0.81 0.94 2.831 0.81 1.139 2.848
101 34 CAMERAS 248 4 -0.814 0.935 2.815 0.814 1.14 2.845
102 2 STICKERS 1434 3 -0.778 0.62 2.208 0.778 1.194 2.84
103 1 BODY 1864 1 -0.009 0.879 -1.653 0.009 1.009 -1.634
104 33 GLASS 1776 1 -0.245 0.8 -1.264 0.245 0.889 -1.184
105 1 BODY 1972 2 -0.038 0.813 -2.146 0.038 0.858 -2.0
106 2 STICKERS 1488 4 -0.898 0.919 -1.209 0.898 0.998 -1.037
107 1 BODY 4912 2 -0.898 0.84 -1.232 0.898 0.996 -1.036
108 34 CAMERAS 704 2 -0.259 1.19 -0.075 0.259 1.238 0.15
109 35 DRSON 644 3 0.036 0.791 -1.071 0.058 0.799 -1.071
110 36 12_-_Car_Paint 26 1 -0.062 0.749 -1.072 0.061 0.818 -1.071
111 37 avance 2 1 0.021 0.803 -1.072 0.058 0.816 -1.072
112 36 12_-_Car_Paint 2 1 -0.059 0.751 -1.071 -0.053 0.758 -1.071
113 36 12_-_Car_Paint 2 1 -0.053 0.751 -1.071 -0.047 0.758 -1.071
114 36 12_-_Car_Paint 2 1 -0.0 0.751 -1.071 0.006 0.758 -1.071
115 36 12_-_Car_Paint 2 1 0.006 0.751 -1.071 0.011 0.758 -1.071
116 36 12_-_Car_Paint 2 1 0.011 0.751 -1.071 0.017 0.758 -1.071
117 36 12_-_Car_Paint 2 1 0.017 0.751 -1.071 0.023 0.758 -1.071
118 36 12_-_Car_Paint 2 1 0.023 0.751 -1.071 0.029 0.758 -1.071
119 36 12_-_Car_Paint 2 1 0.029 0.751 -1.071 0.035 0.758 -1.071
120 36 12_-_Car_Paint 2 1 0.035 0.751 -1.071 0.041 0.758 -1.071
121 36 12_-_Car_Paint 2 1 0.041 0.751 -1.071 0.047 0.758 -1.071
122 36 12_-_Car_Paint 2 1 0.047 0.751 -1.071 0.053 0.758 -1.071
123 36 12_-_Car_Paint 2 1 0.053 0.751 -1.071 0.059 0.758 -1.071
124 36 12_-_Car_Paint 2 1 -0.047 0.751 -1.071 -0.041 0.758 -1.071
125 36 12_-_Car_Paint 2 1 -0.041 0.751 -1.071 -0.036 0.758 -1.071
126 36 12_-_Car_Paint 2 1 -0.036 0.751 -1.071 -0.03 0.758 -1.071
127 36 12_-_Car_Paint 2 1 -0.03 0.751 -1.071 -0.024 0.758 -1.071
128 36 12_-_Car_Paint 2 1 -0.024 0.751 -1.071 -0.018 0.758 -1.071
129 36 12_-_Car_Paint 2 1 -0.018 0.751 -1.071 -0.012 0.758 -1.071
130 36 12_-_Car_Paint 2 1 -0.012 0.751 -1.071 -0.006 0.758 -1.071
131 36 12_-_Car_Paint 2 1 -0.006 0.751 -1.071 -0.0 0.758 -1.071
132 37 avance 2 1 -0.033 0.789 -1.072 -0.016 0.802 -1.071
133 37 avance 2 1 0.016 0.789 -1.072 0.033 0.802 -1.071
134 37 avance 2 1 -0.033 0.774 -1.072 -0.016 0.787 -1.071
135 37 avance 2 1 0.016 0.774 -1.072 0.033 0.787 -1.071
136 38 INT_Steer_Details_Metal 2498 3 -0.043 0.678 -1.249 0.043 0.766 -1.134
137 39 INT_Steer_Decals_Alpha 4 2 -0.076 0.797 -1.069 0.076 0.802 -1.069
138 39 INT_Steer_Decals_Alpha 4 2 -0.076 0.812 -1.069 0.076 0.818 -1.069
139 40 Details 2 1 -0.057 0.828 -1.07 -0.052 0.833 -1.07
140 40 Details 2 1 -0.05 0.828 -1.07 -0.044 0.833 -1.07
141 40 Details 2 1 0.02 0.829 -1.07 0.025 0.834 -1.07
142 40 Details 2 1 0.027 0.829 -1.07 0.033 0.834 -1.07
143 40 Details 2 1 0.035 0.829 -1.07 0.04 0.833 -1.07
144 40 Details 2 1 0.043 0.828 -1.07 0.048 0.833 -1.07
145 40 Details 2 1 0.05 0.828 -1.07 0.056 0.833 -1.07
146 40 Details 2 1 -0.042 0.829 -1.07 -0.037 0.833 -1.07
147 40 Details 2 1 -0.034 0.829 -1.07 -0.029 0.834 -1.07
148 40 Details 2 1 -0.026 0.829 -1.07 -0.021 0.834 -1.07
149 40 Details 2 1 -0.019 0.829 -1.07 -0.014 0.834 -1.07
150 40 Details 2 1 -0.011 0.829 -1.07 -0.006 0.834 -1.07
151 40 Details 2 1 -0.003 0.829 -1.07 0.002 0.834 -1.07
152 40 Details 2 1 0.004 0.829 -1.07 0.01 0.834 -1.07
153 40 Details 2 1 0.012 0.829 -1.07 0.017 0.834 -1.07
154 39 INT_Steer_Decals_Alpha 4 2 -0.076 0.805 -1.069 0.076 0.81 -1.069
155 41 mercedes_carbon4 305 1 -0.14 0.748 -1.158 -0.0 0.805 -1.143
156 41 mercedes_carbon4 273 1 -0.0 0.748 -1.158 0.14 0.805 -1.143
157 41 mercedes_carbon4 3260 5 -0.169 0.679 -1.156 0.169 0.855 -1.057
158 42 mercedes_steeringwheel 5914 32 -0.184 0.645 -1.164 0.184 0.85 -1.051
159 43 vehicle_revs_type2 16 1 -0.062 0.826 -1.071 0.062 0.837 -1.07
160 44 marker_sw 128 1 -0.009 0.848 -1.116 0.009 0.85 -1.074
161 45 SW_ALPHA 552 1 -0.105 0.682 -1.076 0.105 0.796 -1.066
162 46 tube 128 1 -0.019 0.699 -1.94 0.019 0.74 -1.214
163 47 mirror_placement 352 1 0.66 0.909 -1.11 0.9 0.978 -1.036
164 1 BODY 1728 1 0.651 0.904 -1.208 0.905 0.983 -1.03
165 47 mirror_placement 432 1 -0.901 0.909 -1.11 -0.66 0.979 -1.036
166 1 BODY 1648 1 -0.905 0.904 -1.208 -0.651 0.983 -1.03
167 1 BODY 2328 1 -0.009 0.457 0.359 -0.006 0.458 0.36
168 1 BODY 2328 1 0.006 0.457 0.359 0.009 0.458 0.36
169 1 BODY 1728 3 -0.004 0.711 -2.645 0.004 0.992 -2.488
170 1 BODY 1864 1 -0.013 0.805 -2.237 0.013 0.998 -2.201
171 48 BLACK 270 1 -0.273 0.398 2.048 0.273 0.878 2.066
172 49 INT_Details_Alu 2605 8 -0.141 0.498 -0.993 0.141 0.673 -0.766
173 1 BODY 4320 1 -0.372 0.79 -1.182 0.372 1.077 -0.193
174 24 NUMBERS 778 3 -0.221 0.722 -2.64 0.221 1.17 1.961
175 2 STICKERS 5480 15 -1.248 0.232 -4.133 1.248 0.736 -2.649
176 1 BODY 44422 29 -1.284 0.209 -4.167 1.284 0.735 -2.642
177 34 CAMERAS 2176 6 -0.363 0.626 -2.913 0.363 0.674 -2.724
178 2 STICKERS 5925 15 -0.831 0.224 -2.264 0.831 1.314 1.425
179 1 BODY 516 2 -0.872 0.631 -0.876 0.872 0.785 -0.7
````

### parts.log

````text
00 0 GEARBOX 4742 1 -0.158 0.239 1.207 0.158 0.694 2.82
tex (256, 256) P
01 1 BODY 55004 1 -1.031 0.109 -2.643 1.031 1.319 2.824
tex (1024, 1024) RGB
02 1 BODY 24314 42 -1.027 0.101 -1.608 1.027 1.31 2.569
03 1 BODY 3116 1 -0.416 0.846 -1.529 0.416 1.189 -0.7
04 1 BODY 1512 2 -0.016 1.05 -1.143 0.017 1.101 -1.078
05 2 STICKERS 472 5 -0.411 1.051 -1.296 0.411 1.189 -0.732
tex (1024, 1024) RGBA
06 1 BODY 2760 2 -0.418 1.113 -1.147 0.418 1.209 -0.694
07 3 baked_REAR_LIGHT 780 15 -0.041 0.5 2.791 0.042 0.642 2.793
tex (256, 256) P
08 4 pack_leds 200 1 0.106 0.86 -1.405 0.121 0.87 -1.39
tex (512, 512) RGB
09 4 pack_leds 840 4 0.071 0.859 -1.426 0.127 0.872 -1.38
10 5 CAMERA_TOP 432 1 -0.036 1.313 -0.194 0.036 1.344 -0.081
tex (512, 512) P
11 6 ledv 96 1 -0.038 1.32 -0.173 -0.025 1.33 -0.163
tex (256, 256) P
12 6 ledv 96 1 -0.042 1.32 -0.147 -0.03 1.33 -0.138
13 6 ledv 96 1 -0.043 1.32 -0.121 -0.031 1.33 -0.111
14 6 ledv 96 1 -0.007 1.32 -0.196 0.006 1.33 -0.187
15 6 ledv 96 1 0.025 1.32 -0.173 0.038 1.33 -0.162
16 6 ledv 96 1 0.03 1.32 -0.147 0.041 1.33 -0.138
17 6 ledv 96 1 0.03 1.32 -0.121 0.041 1.33 -0.111
18 5 CAMERA_TOP 3135 1 -0.198 1.299 -0.191 0.198 1.482 0.183
19 7 cockpit_legs_support 6304 1 -0.208 0.389 -2.121 0.208 0.77 -1.253
tex (512, 512) RGB
20 8 gp21_cockpit_details 216 9 -0.254 0.486 -1.306 0.259 0.622 -1.154
tex (1024, 1024) RGB
21 8 gp21_cockpit_details 1354 23 -0.266 0.468 -1.311 0.267 0.657 -1.087
22 9 gp21_cockpit_metal 16 2 -0.241 0.474 -1.174 -0.221 0.485 -1.163
tex (1024, 1024) RGB
23 10 cables_black 5560 2 -0.34 0.332 -1.171 -0.2 0.448 -0.289
tex (16, 16) 1
24 11 plastic_interior 96 1 -0.257 0.456 -1.275 -0.204 0.513 -1.077
tex (16, 16) 1
25 8 gp21_cockpit_details 10 5 -0.254 0.489 -1.253 -0.21 0.515 -1.174
26 8 gp21_cockpit_details 96 6 -0.254 0.486 -1.297 0.241 0.574 -1.155
27 8 gp21_cockpit_details 10 5 -0.254 0.486 -1.233 -0.21 0.536 -1.154
28 8 gp21_cockpit_details 276 10 -0.253 0.486 -1.306 0.266 0.623 -1.154
29 11 plastic_interior 204 6 -0.247 0.488 -1.311 0.234 0.645 -1.157
30 12 chrome 5664 12 -0.244 0.493 -1.306 0.232 0.643 -1.155
tex (8, 8) RGB
31 9 gp21_cockpit_metal 644 8 -0.256 0.46 -1.273 -0.208 0.642 -1.15
32 9 gp21_cockpit_metal 40 2 -0.244 0.474 -1.174 -0.218 0.485 -1.163
33 10 cables_black 1012 5 0.299 0.253 -0.941 0.36 0.657 -0.494
34 10 cables_black 72 2 0.305 0.623 -0.903 0.332 0.649 -0.876
35 10 cables_black 32 2 0.305 0.623 -0.903 0.33 0.649 -0.897
36 12 chrome 36 1 0.295 0.623 -0.922 0.306 0.649 -0.896
37 12 chrome 16 1 0.303 0.623 -0.922 0.306 0.649 -0.897
38 12 chrome 16 1 0.295 0.623 -0.922 0.298 0.649 -0.896
39 13 cables_red 36 1 0.289 0.628 -0.921 0.314 0.644 -0.898
tex (64, 64) P
40 13 cables_red 16 1 0.289 0.633 -0.918 0.314 0.644 -0.898
41 13 cables_red 16 1 0.289 0.628 -0.921 0.314 0.638 -0.9
42 14 carbon_cockpit 240 4 -0.275 0.377 -1.626 0.273 0.73 -1.271
tex (16, 16) 1
43 15 Seatbelt_Details 44 4 -0.204 0.647 -0.768 0.204 0.743 -0.406
tex (512, 256) RGB
44 16 Seatbelt 952 7 -0.204 0.412 -1.214 0.204 0.74 -0.245
tex (128, 256) P
45 17 INT_Decals 52 11 -0.33 0.619 -1.048 -0.304 0.658 -0.941
tex (1024, 1024) RGB
46 18 baked_INT_OCC_Carbon3 5538 1 -0.323 0.135 -1.396 0.323 0.864 -0.274
tex (512, 512) 1
47 19 cpit_in_carbon 2552 1 -0.38 0.134 -1.591 0.38 0.914 -0.194
tex (128, 128) P
48 20 INT_Details_Metal 1767 3 -0.05 0.693 -1.287 0.05 0.814 -1.246
tex (512, 512) RGB
49 21 INT_Details_Carbon 260 2 -0.054 0.695 -1.275 0.053 0.82 -1.258
tex (512, 512) RGB
50 22 brakes_in 1186 1 -1.241 0.187 -2.844 -0.808 0.79 -2.241
tex (128, 128) P
51 23 SUSPENSIONS 7248 5 -0.952 0.201 -2.958 -0.681 1.006 -2.257
tex (1024, 1024) RGB
52 2 STICKERS 243 1 -0.828 0.745 -2.795 -0.788 0.971 -2.369
53 24 NUMBERS 176 1 -0.945 0.656 -2.914 -0.79 1.007 -2.506
tex (1024, 1024) RGBA
54 25 FRONT_RIMS 3264 1 -1.32 0.154 -2.876 -0.816 0.851 -2.208
tex (1024, 1024) RGB
55 26 FLASKS 2328 1 -1.319 0.23 -2.828 -1.221 0.802 -2.256
tex (1024, 1024) P
56 27 baked_FIX_ROUE 888 1 -1.305 0.444 -2.612 -1.224 0.583 -2.472
tex (1024, 1024) RGB
57 28 Material_105 1890 2 -1.318 0.072 -2.962 -0.816 0.935 -2.122
tex (1024, 1024) RGB
58 29 Material_97 2870 1 -1.292 0.042 -3.002 -0.84 0.964 -2.083
tex (1024, 1024) P
59 22 brakes_in 1186 1 0.808 0.187 -2.844 1.241 0.79 -2.241
60 24 NUMBERS 176 1 0.79 0.656 -2.914 0.945 1.007 -2.506
61 2 STICKERS 243 1 0.788 0.745 -2.795 0.828 0.971 -2.369
62 23 SUSPENSIONS 7248 5 0.681 0.201 -2.958 0.952 1.006 -2.257
63 25 FRONT_RIMS 3264 1 0.816 0.155 -2.876 1.318 0.851 -2.208
64 26 FLASKS 2328 1 1.229 0.231 -2.828 1.326 0.802 -2.256
65 27 baked_FIX_ROUE 888 1 1.231 0.445 -2.612 1.312 0.584 -2.472
66 28 Material_105 1890 2 0.815 0.072 -2.962 1.319 0.935 -2.122
67 29 Material_97 2870 1 0.838 0.042 -3.002 1.294 0.964 -2.083
68 23 SUSPENSIONS 7010 1 0.641 0.218 1.742 0.983 0.753 2.301
69 30 REAR_RIMS 3600 1 0.743 0.179 1.708 1.334 0.826 2.355
tex (1024, 1024) P
70 26 FLASKS 2328 1 1.208 0.239 1.767 1.336 0.769 2.296
71 27 baked_FIX_ROUE 888 1 1.217 0.433 1.961 1.295 0.572 2.102
72 31 Material_102 945 1 0.736 0.072 1.613 0.784 0.909 2.45
tex (512, 512) P
73 29 Material_97 2870 1 0.762 0.036 1.573 1.309 0.959 2.49
74 28 Material_105 945 1 1.287 0.084 1.612 1.337 0.924 2.452
75 23 SUSPENSIONS 1800 1 0.104 0.433 1.899 0.766 0.536 2.318
76 23 SUSPENSIONS 1884 3 -0.0 0.26 1.513 0.805 0.713 2.303
77 23 SUSPENSIONS 1800 1 -0.766 0.433 1.899 -0.104 0.536 2.318
78 23 SUSPENSIONS 1884 3 -0.805 0.26 1.513 0.0 0.713 2.303
79 23 SUSPENSIONS 1280 1 0.19 0.435 -2.668 0.845 0.557 -2.161
80 23 SUSPENSIONS 840 1 0.127 0.646 -2.641 0.834 0.754 -2.445
81 23 SUSPENSIONS 720 1 0.226 0.523 -2.446 0.824 0.652 -2.173
82 23 SUSPENSIONS 240 1 0.271 0.478 -2.529 0.834 0.712 -2.395
83 23 SUSPENSIONS 1280 1 -0.845 0.435 -2.668 -0.19 0.557 -2.161
84 23 SUSPENSIONS 240 1 -0.834 0.478 -2.529 -0.271 0.712 -2.395
85 23 SUSPENSIONS 840 1 -0.834 0.646 -2.641 -0.127 0.754 -2.445
86 23 SUSPENSIONS 720 1 -0.824 0.523 -2.446 -0.226 0.652 -2.173
87 23 SUSPENSIONS 7010 1 -0.983 0.217 1.742 -0.641 0.753 2.301
88 30 REAR_RIMS 3600 1 -1.34 0.176 1.708 -0.738 0.83 2.355
89 26 FLASKS 2328 1 -1.333 0.239 1.767 -1.205 0.768 2.296
90 27 baked_FIX_ROUE 888 1 -1.292 0.432 1.962 -1.214 0.571 2.102
91 29 Material_97 2870 1 -1.309 0.036 1.573 -0.762 0.958 2.49
92 31 Material_102 945 1 -0.784 0.072 1.613 -0.736 0.908 2.45
93 28 Material_105 945 1 -1.337 0.084 1.612 -1.287 0.923 2.452
94 32 EXHAUST 1904 1 -0.058 0.669 1.431 0.06 0.875 2.625
tex (512, 512) RGB
95 1 BODY 2270 1 -0.114 0.641 2.099 0.114 1.298 2.542
96 1 BODY 256 1 -0.004 1.214 2.512 0.004 1.245 2.658
97 2 STICKERS 1680 2 -0.659 1.157 2.576 0.659 1.313 2.72
98 1 BODY 2816 1 -0.66 1.155 2.571 0.66 1.312 2.719
99 1 BODY 12446 8 -0.844 0.615 2.2 0.844 1.309 2.844
100 33 GLASS 96 2 -0.81 0.94 2.831 0.81 1.139 2.848
tex (32, 32) P
101 34 CAMERAS 248 4 -0.814 0.935 2.815 0.814 1.14 2.845
tex (128, 128) P
102 2 STICKERS 1434 3 -0.778 0.62 2.208 0.778 1.194 2.84
103 1 BODY 1864 1 -0.009 0.879 -1.653 0.009 1.009 -1.634
104 33 GLASS 1776 1 -0.245 0.8 -1.264 0.245 0.889 -1.184
105 1 BODY 1972 2 -0.038 0.813 -2.146 0.038 0.858 -2.0
106 2 STICKERS 1488 4 -0.898 0.919 -1.209 0.898 0.998 -1.037
107 1 BODY 4912 2 -0.898 0.84 -1.232 0.898 0.996 -1.036
108 34 CAMERAS 704 2 -0.259 1.19 -0.075 0.259 1.238 0.15
109 35 DRSON 644 3 0.036 0.791 -1.071 0.058 0.799 -1.071
tex (128, 128) P
110 36 12_-_Car_Paint 26 1 -0.062 0.749 -1.072 0.061 0.818 -1.071
tex (512, 512) P
111 37 avance 2 1 0.021 0.803 -1.072 0.058 0.816 -1.072
tex (32, 32) L
112 36 12_-_Car_Paint 2 1 -0.059 0.751 -1.071 -0.053 0.758 -1.071
113 36 12_-_Car_Paint 2 1 -0.053 0.751 -1.071 -0.047 0.758 -1.071
114 36 12_-_Car_Paint 2 1 -0.0 0.751 -1.071 0.006 0.758 -1.071
115 36 12_-_Car_Paint 2 1 0.006 0.751 -1.071 0.011 0.758 -1.071
116 36 12_-_Car_Paint 2 1 0.011 0.751 -1.071 0.017 0.758 -1.071
117 36 12_-_Car_Paint 2 1 0.017 0.751 -1.071 0.023 0.758 -1.071
118 36 12_-_Car_Paint 2 1 0.023 0.751 -1.071 0.029 0.758 -1.071
119 36 12_-_Car_Paint 2 1 0.029 0.751 -1.071 0.035 0.758 -1.071
120 36 12_-_Car_Paint 2 1 0.035 0.751 -1.071 0.041 0.758 -1.071
121 36 12_-_Car_Paint 2 1 0.041 0.751 -1.071 0.047 0.758 -1.071
122 36 12_-_Car_Paint 2 1 0.047 0.751 -1.071 0.053 0.758 -1.071
123 36 12_-_Car_Paint 2 1 0.053 0.751 -1.071 0.059 0.758 -1.071
124 36 12_-_Car_Paint 2 1 -0.047 0.751 -1.071 -0.041 0.758 -1.071
125 36 12_-_Car_Paint 2 1 -0.041 0.751 -1.071 -0.036 0.758 -1.071
126 36 12_-_Car_Paint 2 1 -0.036 0.751 -1.071 -0.03 0.758 -1.071
127 36 12_-_Car_Paint 2 1 -0.03 0.751 -1.071 -0.024 0.758 -1.071
128 36 12_-_Car_Paint 2 1 -0.024 0.751 -1.071 -0.018 0.758 -1.071
129 36 12_-_Car_Paint 2 1 -0.018 0.751 -1.071 -0.012 0.758 -1.071
130 36 12_-_Car_Paint 2 1 -0.012 0.751 -1.071 -0.006 0.758 -1.071
131 36 12_-_Car_Paint 2 1 -0.006 0.751 -1.071 -0.0 0.758 -1.071
132 37 avance 2 1 -0.033 0.789 -1.072 -0.016 0.802 -1.071
133 37 avance 2 1 0.016 0.789 -1.072 0.033 0.802 -1.071
134 37 avance 2 1 -0.033 0.774 -1.072 -0.016 0.787 -1.071
135 37 avance 2 1 0.016 0.774 -1.072 0.033 0.787 -1.071
136 38 INT_Steer_Details_Metal 2498 3 -0.043 0.678 -1.249 0.043 0.766 -1.134
tex (512, 256) RGB
137 39 INT_Steer_Decals_Alpha 4 2 -0.076 0.797 -1.069 0.076 0.802 -1.069
tex (1024, 1024) RGBA
138 39 INT_Steer_Decals_Alpha 4 2 -0.076 0.812 -1.069 0.076 0.818 -1.069
139 40 Details 2 1 -0.057 0.828 -1.07 -0.052 0.833 -1.07
tex (256, 256) RGBA
140 40 Details 2 1 -0.05 0.828 -1.07 -0.044 0.833 -1.07
141 40 Details 2 1 0.02 0.829 -1.07 0.025 0.834 -1.07
142 40 Details 2 1 0.027 0.829 -1.07 0.033 0.834 -1.07
143 40 Details 2 1 0.035 0.829 -1.07 0.04 0.833 -1.07
144 40 Details 2 1 0.043 0.828 -1.07 0.048 0.833 -1.07
145 40 Details 2 1 0.05 0.828 -1.07 0.056 0.833 -1.07
146 40 Details 2 1 -0.042 0.829 -1.07 -0.037 0.833 -1.07
147 40 Details 2 1 -0.034 0.829 -1.07 -0.029 0.834 -1.07
148 40 Details 2 1 -0.026 0.829 -1.07 -0.021 0.834 -1.07
149 40 Details 2 1 -0.019 0.829 -1.07 -0.014 0.834 -1.07
150 40 Details 2 1 -0.011 0.829 -1.07 -0.006 0.834 -1.07
151 40 Details 2 1 -0.003 0.829 -1.07 0.002 0.834 -1.07
152 40 Details 2 1 0.004 0.829 -1.07 0.01 0.834 -1.07
153 40 Details 2 1 0.012 0.829 -1.07 0.017 0.834 -1.07
154 39 INT_Steer_Decals_Alpha 4 2 -0.076 0.805 -1.069 0.076 0.81 -1.069
155 41 mercedes_carbon4 305 1 -0.14 0.748 -1.158 -0.0 0.805 -1.143
tex (512, 512) P
156 41 mercedes_carbon4 273 1 -0.0 0.748 -1.158 0.14 0.805 -1.143
157 41 mercedes_carbon4 3260 5 -0.169 0.679 -1.156 0.169 0.855 -1.057
158 42 mercedes_steeringwheel 5914 32 -0.184 0.645 -1.164 0.184 0.85 -1.051
tex (1024, 1024) RGB
159 43 vehicle_revs_type2 16 1 -0.062 0.826 -1.071 0.062 0.837 -1.07
tex (64, 64) P
160 44 marker_sw 128 1 -0.009 0.848 -1.116 0.009 0.85 -1.074
tex (1024, 1024) RGBA
161 45 SW_ALPHA 552 1 -0.105 0.682 -1.076 0.105 0.796 -1.066
tex (1024, 1024) RGBA
162 46 tube 128 1 -0.019 0.699 -1.94 0.019 0.74 -1.214
tex (128, 128) P
163 47 mirror_placement 352 1 0.66 0.909 -1.11 0.9 0.978 -1.036
tex (512, 256) P
164 1 BODY 1728 1 0.651 0.904 -1.208 0.905 0.983 -1.03
165 47 mirror_placement 432 1 -0.901 0.909 -1.11 -0.66 0.979 -1.036
166 1 BODY 1648 1 -0.905 0.904 -1.208 -0.651 0.983 -1.03
167 1 BODY 2328 1 -0.009 0.457 0.359 -0.006 0.458 0.36
168 1 BODY 2328 1 0.006 0.457 0.359 0.009 0.458 0.36
169 1 BODY 1728 3 -0.004 0.711 -2.645 0.004 0.992 -2.488
170 1 BODY 1864 1 -0.013 0.805 -2.237 0.013 0.998 -2.201
171 48 BLACK 270 1 -0.273 0.398 2.048 0.273 0.878 2.066
tex (16, 16) 1
172 49 INT_Details_Alu 2605 8 -0.141 0.498 -0.993 0.141 0.673 -0.766
tex (512, 512) RGB
173 1 BODY 4320 1 -0.372 0.79 -1.182 0.372 1.077 -0.193
174 24 NUMBERS 778 3 -0.221 0.722 -2.64 0.221 1.17 1.961
175 2 STICKERS 5480 15 -1.248 0.232 -4.133 1.248 0.736 -2.649
176 1 BODY 44422 29 -1.284 0.209 -4.167 1.284 0.735 -2.642
177 34 CAMERAS 2176 6 -0.363 0.626 -2.913 0.363 0.674 -2.724
178 2 STICKERS 5925 15 -0.831 0.224 -2.264 0.831 1.314 1.425
179 1 BODY 516 2 -0.872 0.631 -0.876 0.872 0.785 -0.7
````

### calibrate.log

````text
W14 502 350614 311666 3.5904123 [0.0, 0.5368165345191955, -0.8564938539862633] [[-0.12808655690401793, 0.5573352448344231, -0.8504938539862633], [0.12808655690401793, 0.5573352448344231, -0.8504938539862633]] [0.0, 0.9935179392814637, 2.1252406709194185]
FL {'center': [-0.8367272512427462, 0.3665800424625784, -1.9956338160941285], 'axis': [-0.9978013701690978, 0.06627537769542548, -6.8588614040877025e-09], 'camber_deg': 3.8000848292970275, 'tread_radius': 0.3606677401629767, 'rim_circles': 30, 'rim_camber_deg': 3.8, 'rim_fit_rms_mm': 0.00428674774591027, 'tread_center_offset_mm': [-0.053342674919298894, -0.021189364465490357], 'cover_max': 0.18792973846684569}
FR {'center': [0.8367226877840958, 0.3667123419230462, -1.9956338264034699], 'axis': [0.9978013562612326, 0.06627558708335857, 3.3546012360411055e-08], 'camber_deg': 3.8000968527771395, 'tread_radius': 0.36066761259165425, 'rim_circles': 28, 'rim_camber_deg': 3.8, 'rim_fit_rms_mm': 0.0042916430669405654, 'tread_center_offset_mm': [-0.04455646799000901, -0.021029590470567072], 'cover_max': 0.19383270793420415}
RL {'center': [-0.8129094634375649, 0.36204869096204356, 1.5947785137572992], 'axis': [-0.9996572293146057, 0.02618060119716557, 2.8721293614954695e-08], 'camber_deg': 1.5002093668943035, 'tread_radius': 0.360005946263018, 'rim_circles': 43, 'rim_camber_deg': 2.0, 'rim_fit_rms_mm': 0.012678948680244358, 'tread_center_offset_mm': [-0.02668746794942667, -0.01275280953283442], 'cover_max': 0.2306368192767272}
RR {'center': [0.8129080567768343, 0.3623801657946796, 1.5947785153826488], 'axis': [0.999657225266476, 0.026180755766946322, 3.647502210085856e-08], 'camber_deg': 1.5002182261270842, 'tread_radius': 0.359994653398108, 'rim_circles': 44, 'rim_camber_deg': 1.0, 'rim_fit_rms_mm': 0.012713791206430984, 'tread_center_offset_mm': [-0.05541628901456486, -0.012877839968838956], 'cover_max': 0.232999189312727}
````

### export.log

````text
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
VTX 159 primitives 311666 triangles
Building wheels.py
Crown FL 0.3613901
Crown FR 0.3614463
Crown RL 0.3599567
Crown RR 0.3602882
Building brakes.py
Building fittings.py
Surface seats 152
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
W14 geometry 1103248 3244
INFO Draco is available, use library at D:\professional_software\blender\blender.shared\bf_intern_draco_bridge.dll
INFO MeshOptimizer is available, use library at D:\professional_software\blender\blender.shared\bf_intern_meshopt_bridge.dll
12:46:34 | INFO: Starting glTF 2.0 export
12:46:34 | INFO: Extracting primitive: 000 | GEARBOX
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 001 | 车身与底板
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 002 | 车身与底板
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 003 | Halo 与贴花
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 004 | Halo 与贴花
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 005 | Halo 与贴花
12:46:34 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 006 | Halo 与贴花
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 007 | 灯组
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 008 | pack_leds
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 009 | pack_leds
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 010 | CAMERA_TOP
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 011 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 012 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 013 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 014 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 015 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 016 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 017 | ledv
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 018 | CAMERA_TOP
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 019 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 020 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 021 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 022 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 023 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 024 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 025 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 026 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 027 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 028 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 029 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 030 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 031 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 032 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 033 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 034 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 035 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 036 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 037 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 038 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 039 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 040 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 041 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 042 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 045 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 046 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 047 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 048 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 049 | 驾驶舱、线束与内饰
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 075 | 悬架连杆
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 076 | 悬架连杆
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 077 | 悬架连杆
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 078 | 悬架连杆
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 079 | 悬架连杆
12:46:34 | INFO: Primitives created: 1
12:46:34 | INFO: Extracting primitive: 080 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 081 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 082 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 083 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 084 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 085 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 086 | 悬架连杆
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 094 | 排气外管
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 095 | 固定主翼、端板与支座
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 099 | 固定主翼、端板与支座
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 100 | 灯组
12:46:35 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 101 | 灯组
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 102 | 固定主翼、端板与支座
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 103 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 104 | GLASS
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 105 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 106 | 车身贴花
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 107 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 108 | CAMERAS
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 162 | 驾驶舱、线束与内饰
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 164 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 166 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 167 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 168 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 169 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 170 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 171 | BLACK
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 173 | 驾驶舱、线束与内饰
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 174 | 荧光黄 44
12:46:35 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 175 | 固定前翼及鼻锥
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 176 | 固定前翼及鼻锥
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 177 | 固定前翼及鼻锥
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 178 | 车身贴花
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 179 | 车身与底板
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • piston
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.014
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.015
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.016
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.017
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.018
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.019
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.020
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.021
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.022
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.023
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.024
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.025
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.026
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • bevel.027
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.014
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.015
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.016
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.017
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.018
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.019
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.020
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.021
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.022
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.023
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.024
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.025
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.026
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • hex socket.027
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.014
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.015
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.016
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.017
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.018
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.019
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.020
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.021
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.022
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.023
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.024
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.025
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.026
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Body • Dzus • recess.027
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • optics
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • optics.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • optics.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • bevel.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • bevel.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • bevel.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • bevel.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • hex socket.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • hex socket.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • hex socket.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • hex socket.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • recess.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • recess.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • recess.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Camera • screw • recess.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cockpit • welt
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cockpit • welt.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • bevel.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • hex socket.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Cowling • seat • recess.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • pin
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shaft cap • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shaft cap • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shaft cap • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shaft cap • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shaft cap • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shaft cap • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shoulder • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shoulder • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shoulder • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shoulder • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shoulder • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • shoulder • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • trunnion
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: DRS • trunnion.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • bevel.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • hex socket.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Endplate • clamp • recess.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Exhaust • stacked weld
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Exhaust • stacked weld.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Exhaust • stacked weld.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Flap • stay
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Flap • stay.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Flap • turnbuckle
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Flap • turnbuckle.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.014
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.015
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.016
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • bevel.017
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.014
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.015
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.016
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • hex socket.017
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.004
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.005
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.006
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.007
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.008
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.009
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.010
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.011
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.012
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.013
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.014
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.015
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.016
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Foil • insert • recess.017
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Footwell • heel stop
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Footwell • heel stop.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Front • clevis
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Front • clevis.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Front • clevis.002
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Front • clevis.003
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Halo • screw • bevel
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Halo • screw • bevel.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Halo • screw • hex socket
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Halo • screw • hex socket.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Halo • screw • recess
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Halo • screw • recess.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 043 | 原车束带与锁扣
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 044 | 原车束带与锁扣
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: 172 | 原车束带与锁扣
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Harness • shoulder anchor
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Harness • shoulder anchor.001
12:46:35 | INFO: Primitives created: 1
12:46:35 | INFO: Extracting primitive: Headrest • bolster
12:46:35 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • bolster.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • centre join
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • centre welt
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • forward roll
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • forward roll.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.006
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.007
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.008
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.009
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.010
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.011
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.012
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.013
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.014
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.015
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.016
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.017
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.018
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.019
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.020
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.021
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.022
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.023
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.024
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.025
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.026
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.027
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.028
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.029
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.030
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.031
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.032
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.033
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.034
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.035
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.036
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.037
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.038
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.039
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.040
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.041
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.042
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.043
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.044
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.045
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.046
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.047
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.048
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.049
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.050
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.051
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.052
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.053
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.054
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.055
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.056
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.057
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.058
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.059
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.060
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.061
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.062
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.063
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.064
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.065
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.066
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.067
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.068
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.069
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.070
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.071
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.072
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.073
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.074
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Headrest • stitch.075
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: DRS • cylinder
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: DRS • seal
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Joint • panel gap
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Joint • panel gap.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Joint • panel gap.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Joint • panel gap.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • bevel.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • bevel.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • bevel.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • hex socket.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • hex socket.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • hex socket.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • recess.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • recess.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Lamp • retainer • recess.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • bevel.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • bevel.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • bevel.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • hex socket.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • hex socket.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • hex socket.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • recess.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • recess.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Link • pin • recess.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.006
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • clip.007
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • strain relief • braid
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • strain relief • crimp
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • strain relief • crimp.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • strain relief • crimp.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.006
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Loom • stripe.007
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror L
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror R
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • polished bevel L
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • polished bevel R
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • retainer • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • retainer • bevel.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • retainer • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • retainer • hex socket.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • retainer • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • retainer • recess.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • rubber edge L
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Mirror • rubber edge R
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • clevis
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • clevis.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • clevis.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • clevis.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • pivot pin
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • pivot pin.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.006
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.007
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.008
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.009
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • lever
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • tread
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.010
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.011
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.012
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.013
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.014
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.015
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.016
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.017
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.018
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • grip.019
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • lever.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Pedal • tread.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Boot • grip sole
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Boot • padded cuff
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Boot • toe box
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Boot • grip sole.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Boot • padded cuff.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Boot • toe box.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • intake slat
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • intake slat.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • intake slat.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • intake slat.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • intake slat.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • intake slat.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • mesh
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • mesh.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • mesh.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • mesh.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • mesh.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • mesh.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • vent
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • vent.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • vent.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • vent.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • vent.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Chin • vent.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Crown • inlet
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Crown • inlet.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Crown • inlet.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Crown • inlet.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Crown • inlet.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Crown • inlet.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • crown plug
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • fire seal
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • fire seal.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • fire seal.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • fire seal.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • rear spoiler
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Helmet • shell
12:46:36 | INFO: Primitives created: 2
12:46:36 | INFO: Extracting primitive: Latch • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Latch • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Latch • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Shell • graphic edge
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Shell • graphic edge.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Shell • pinstripe
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Shell • pinstripe.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • bevel.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • hex socket.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • mount
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • mount.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Spoiler • recess.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • bevel.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • gasket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • header
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • hex socket.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • iridium
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • laminate edge
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • laminate edge.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • laminate edge.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • latch
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot housing
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot housing.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot ring
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot ring.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot ring.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot ring.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot ring.004
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot ring.005
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot • bevel
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot • bevel.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot • hex socket
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot • hex socket.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • pivot • recess.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • recess
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • recess.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • release
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • release.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • tear-off post
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Visor • tear-off post.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Driver • flared gauntlet and wrist print
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Driver • Nomex suit and elbow
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • overlock seam
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • overlock seam.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • rolled binding
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • rolled binding.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • rolled binding.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • rolled binding.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Driver • flared gauntlet and wrist print.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Driver • Nomex suit and elbow.001
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • overlock seam.002
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • overlock seam.003
12:46:36 | INFO: Primitives created: 1
12:46:36 | INFO: Extracting primitive: Glove • rolled binding.004
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Glove • rolled binding.005
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Glove • rolled binding.006
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Glove • rolled binding.007
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.003
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.004
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.005
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.006
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.007
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.008
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.009
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.010
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.011
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.012
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • kneecap pleats.013
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • quilted knee and shin
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • quilted knee and shin.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • trouser braid
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • trouser braid.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • trouser braid.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • trouser braid.003
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • trouser braid.004
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • trouser braid.005
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: HANS • collar
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: HANS • collar.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: HANS • tether
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: HANS • tether.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • bound seam
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • bound seam.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • bound seam.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • bound seam.003
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • clasp
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • clasp.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • clasp.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • clasp.003
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • shoulder tape
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • shoulder tape.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • slider
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • slider.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • slider.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Harness • slider.003
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Neck seal
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Suit • torso
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Tether • retention • bevel
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Tether • retention • bevel.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Tether • retention • hex socket
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Tether • retention • hex socket.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Tether • retention • recess
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Tether • retention • recess.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 109 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 110 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 111 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 112 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 113 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 114 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 115 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 116 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 117 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 118 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 119 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 120 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 121 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 122 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 123 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 124 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 125 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 126 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 127 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 128 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 129 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 130 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 131 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 132 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 133 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 134 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 135 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 136 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 137 | 方向盘、金属件、仪表及标识
12:46:37 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 138 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 154 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 157 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 158 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 159 | 方向盘、金属件、仪表及标识
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 160 | 方向盘、金属件、仪表及标识
12:46:37 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: 161 | 方向盘、金属件、仪表及标识
12:46:37 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: DRS • bezel
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: DRS • pad
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: DRS • switch
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.003
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.004
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.005
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.006
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.007
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.008
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.009
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.010
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.011
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.012
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.013
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.014
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.015
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.016
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.017
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.018
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.019
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.020
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.021
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.022
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.023
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.024
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.025
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.026
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.027
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.028
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.029
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.030
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.031
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.032
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.033
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.034
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.035
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.036
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.037
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.038
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.039
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.040
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.041
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.042
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.043
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.044
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.045
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.046
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.047
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.048
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.049
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.050
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.051
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.052
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • rib.053
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • zero
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • zero.001
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Encoder • zero.002
12:46:37 | INFO: Primitives created: 1
12:46:37 | INFO: Extracting primitive: Racing glove L
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Racing glove R
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Instrument • data plate
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Dash • steering display
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: LCD • surround
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 155 | 换挡拨片
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • carbon tip
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 156 | 换挡拨片
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • carbon tip.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Paddle • rubber ridge.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Quick release • land
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Quick release • land.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Quick release • land.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Quick release • land.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 139 | 转速光导
12:46:38 | WARNING: More than one shader node tex image used for a texture. The resulting glTF sampler will behave like the first shader node tex image.
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 140 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 146 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 147 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 148 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 149 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 150 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 151 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 152 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 153 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 141 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 142 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 143 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 144 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 145 | 转速光导
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Shift • diffuser.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rocker • pivot
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rocker • pivot.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • bevel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • bevel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • hex socket.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • hex socket.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • recess.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • cap • recess.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag bezel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag bezel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag bezel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag bezel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag bezel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag bezel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wheel • flag.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • cup.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • die.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • metallized reflector.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Rain • ruby lens.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 097 | 活动片贴花
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 098 | DRS 活动片
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • bevel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • bevel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • hex socket.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • hex socket.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • recess.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • link fastener • recess.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • pin.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • shoulder • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • shoulder • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • shoulder • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • shoulder • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • shoulder • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: DRS • shoulder • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Seat • tab • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.024
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • bevel.025
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.024
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • hex socket.025
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.024
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Slot • captive pin • recess.025
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 099 | DRS 固定限位块 C
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 099 | DRS 固定限位块 L
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: 099 | DRS 固定限位块 R
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • bevel.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • hex socket.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Suspension • keeper • recess.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • LED.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • bevel.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • hex socket.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • lock • recess.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • optic.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Tail • reflector.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • baffle
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • Band
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • Blue oxide
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • Diffusion
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • Inner wall
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • Lip
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turbo • Straw oxide
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turnbuckle • lock
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turnbuckle • lock.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turnbuckle • lock.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Turnbuckle • lock.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • bush.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.024
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.025
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.026
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.027
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.028
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.029
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.030
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.031
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.032
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.033
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.034
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.035
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.036
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.037
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.038
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.039
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.040
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.041
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.042
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • bevel.043
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.010
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.011
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.012
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.013
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.014
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.015
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.016
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.017
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.018
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.019
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.020
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.021
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.022
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.023
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.024
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.025
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.026
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.027
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.028
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.029
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.030
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.031
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.032
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.033
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.034
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.035
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.036
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.037
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.038
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.039
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.040
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.041
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.042
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • hex socket.043
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.001
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.002
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.003
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.004
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.005
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.006
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.007
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.008
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.009
12:46:38 | INFO: Primitives created: 1
12:46:38 | INFO: Extracting primitive: Wishbone • journal • recess.010
12:46:38 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.011
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.036
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.037
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.038
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.039
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.040
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.041
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.042
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wishbone • journal • recess.043
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: 087 | 转向节、轮上导流与标识
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • end cover RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • seal RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • bevel.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • hex socket.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • shoulder • recess.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bearing • spindle.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bleed • banjo.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bleed • banjo.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Brake • cooling slot RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Brake • cooling slot RL.001
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Brake • cooling slot RL.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Brake • crossover.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Brake • crossover.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • bevel.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • bevel.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • bevel.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • bevel.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • bevel.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • bevel.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • hex socket.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • hex socket.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • hex socket.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • hex socket.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • hex socket.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • hex socket.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • recess.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • recess.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • recess.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • recess.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • recess.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed port • recess.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bleed.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • brake line.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bridge.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bridge.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • bridge.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cap.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cap.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • cooling fin.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • ferrule.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • ferrule.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • machined bridge RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • shoulder.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • shoulder.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • tie.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Caliper • tie.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Carrier • caliper lug.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Carrier • caliper lug.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Carrier • cross pin.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Carrier • cross pin.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • collar lug.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • collar lug.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • collar lug.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • collar lug.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • collar lug.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • collar lug.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • return inner RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drum • shroud RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • backplate mounting.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • bell register RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • clamping band RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • bevel.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • bevel.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • bevel.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • bevel.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • bevel.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • bevel.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • hex socket.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • hex socket.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • hex socket.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • hex socket.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • hex socket.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • hex socket.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • recess.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • recess.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • recess.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • recess.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • recess.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • collar • recess.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • bevel.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • hex socket.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Duct • latch • recess.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Friction pad.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Friction pad.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bevel.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bevel.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bevel.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • bore.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • hex socket.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • hex socket.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • hex socket.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • recess.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • recess.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Piston • recess.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Axle • turning mark RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Axle • turning mark RL.001
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Axle • turning mark RL.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bell • vane.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: 089 | 封闭式外罩
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bead seat • oxide RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Bond line RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Captive nut • witness ring RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Carrier • reverse web RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Centre lock • shoulder RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Centre lock • undercut RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • bevel.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • hex socket.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.018
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.019
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.020
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.021
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.022
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Cover • captive screw • recess.023
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Disc cover • perimeter RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Disc seal • inboard RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drop centre RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • drive tooth.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • locating dowel.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • locating dowel.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • locating dowel.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • locating socket.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • locating socket.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • locating socket.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • relief.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • torque witness.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Lock • torque witness.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Machined lip RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: P Zero • tread RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Retaining bead RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Retention • spring clip.004
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Retention • spring clip.005
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Twelve point • collar RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Tyre • mould rib RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Tyre • mould rib RL.001
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Tyre • mould rib RL.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Tyre • mould rib RL.003
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Tyre • sidewall inner RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Tyre • sidewall outer RL
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Valve • ferrule.006
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Valve • ferrule.007
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Valve • ferrule.008
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Valve • grommet.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Valve • hex cap.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Valve • stem.002
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Wheel • inner reinforcing rib.035
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • foot.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • foot.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • foot.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • foot.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • foot.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • foot.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • pin.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • pin.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • pin.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • pin.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • pin.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • pin.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • socket.012
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • socket.013
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • socket.014
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • socket.015
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • socket.016
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Drive stud • socket.017
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.024
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.025
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.026
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.027
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.028
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.029
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.030
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.031
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.032
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.033
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.034
12:46:39 | INFO: Primitives created: 1
12:46:39 | INFO: Extracting primitive: Hat • drive bush.035
12:46:39 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • drive tab.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • heat shield.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • step RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • step RL.001
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • step RL.002
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • step RL.003
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hat • torx.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • helical thread RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.036
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.037
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.038
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.039
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.040
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.041
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.042
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.043
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.044
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.045
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.046
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Hub • serration.047
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • bevel.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • hex socket.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.032
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.033
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.034
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor bobbin • recess.035
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • bell RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • curved cooling vanes RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • friction ring RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • friction ring RL.001
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept edge RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept edge RL.001
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept edge RL.002
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept edge RL.003
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept edge RL.004
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.001
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.002
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.003
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.004
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.005
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Rotor • swept groove RL.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Spindle • recess.002
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Splined tube RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Spring • retainer.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Spring • retainer.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Spring • retainer.008
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • bearing carrier RL
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • socket • bevel.004
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • socket • bevel.005
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • socket • hex socket.004
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • socket • hex socket.005
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • socket • recess.004
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • socket • recess.005
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.016
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.017
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.018
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.019
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.020
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.021
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.022
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Upright • web.023
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: 068 | 转向节、轮上导流与标识
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • end cover RR
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • seal RR
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • bevel.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • hex socket.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • shoulder • recess.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bearing • spindle.003
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bleed • banjo.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Bleed • banjo.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Brake • cooling slot RR
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Brake • cooling slot RR.001
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Brake • cooling slot RR.002
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Brake • crossover.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Brake • crossover.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • bevel.018
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • bevel.019
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • bevel.020
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • bevel.021
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • bevel.022
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • bevel.023
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • hex socket.018
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • hex socket.019
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • hex socket.020
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • hex socket.021
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • hex socket.022
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • hex socket.023
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • recess.018
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • recess.019
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • recess.020
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • recess.021
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • recess.022
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed port • recess.023
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bleed.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • brake line.003
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bridge.009
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bridge.010
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • bridge.011
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cap.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cap.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.024
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.025
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.026
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.027
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.028
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.029
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.030
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • cooling fin.031
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • ferrule.006
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • ferrule.007
12:46:40 | INFO: Primitives created: 1
12:46:40 | INFO: Extracting primitive: Caliper • machined bridge RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • shoulder.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • shoulder.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • tie.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • tie.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • caliper lug.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • caliper lug.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • cross pin.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • cross pin.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • return inner RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • shroud RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.024
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.025
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.026
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.027
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.028
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.029
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.030
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.031
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • bell register RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • clamping band RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Friction pad.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Friction pad.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bevel.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bevel.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bevel.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • hex socket.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • hex socket.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • hex socket.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • recess.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • recess.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • recess.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Axle • turning mark RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Axle • turning mark RR.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Axle • turning mark RR.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: 070 | 封闭式外罩
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bead seat • oxide RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bond line RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Captive nut • witness ring RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • reverse web RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Centre lock • shoulder RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Centre lock • undercut RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.024
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.025
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.026
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.027
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.028
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.029
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.030
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.031
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.024
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.025
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.026
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.027
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.028
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.029
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.030
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.031
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.024
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.025
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.026
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.027
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.028
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.029
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.030
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.031
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Disc cover • perimeter RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Disc seal • inboard RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drop centre RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating dowel.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating dowel.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating dowel.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating socket.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating socket.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating socket.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • torque witness.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • torque witness.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Machined lip RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: P Zero • tread RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Retaining bead RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Retention • spring clip.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Retention • spring clip.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Twelve point • collar RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib RR.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib RR.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib RR.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • sidewall inner RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • sidewall outer RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • ferrule.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • ferrule.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • ferrule.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • grommet.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • hex cap.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • stem.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • pin.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • pin.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • pin.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • pin.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • pin.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • pin.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • socket.018
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • socket.019
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • socket.020
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • socket.021
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • socket.022
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • socket.023
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive bush.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • drive tab.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • heat shield.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • step RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • step RR.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • step RR.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • step RR.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hat • torx.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • helical thread RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.048
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.049
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.050
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.051
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.052
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.053
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.054
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.055
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.056
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.057
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.058
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.059
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.060
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.061
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.062
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Hub • serration.063
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • bevel.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • hex socket.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.036
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.037
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.038
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.039
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.040
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.041
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.042
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.043
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.044
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.045
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.046
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor bobbin • recess.047
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • bell RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • curved cooling vanes RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • friction ring RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • friction ring RR.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept edge RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept edge RR.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept edge RR.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept edge RR.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept edge RR.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Rotor • swept groove RR.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Spindle • recess.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Splined tube RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Spring • retainer.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Spring • retainer.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Spring • retainer.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • bearing carrier RR
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • socket • bevel.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • socket • bevel.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • socket • hex socket.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • socket • hex socket.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • socket • recess.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • socket • recess.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.024
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.025
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.026
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.027
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.028
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.029
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.030
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Upright • web.031
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: 051 | 转向节、轮上导流与标识
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: 052 | 转向节、轮上导流与标识
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: 053 | 转向节、轮上导流与标识
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • end cover FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • seal FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • bevel.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • hex socket.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • shoulder • recess.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bearing • spindle
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bleed • banjo
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bleed • banjo.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Brake • cooling slot FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Brake • cooling slot FL.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Brake • cooling slot FL.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Brake • crossover
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Brake • crossover.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • bevel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • bevel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • bevel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • bevel.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • bevel.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • bevel.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • hex socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • hex socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • hex socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • hex socket.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • hex socket.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • hex socket.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • recess
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • recess.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • recess.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • recess.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • recess.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed port • recess.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bleed.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • brake line
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bridge
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bridge.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • bridge.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cap
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cap.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • cooling fin.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • ferrule
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • ferrule.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • machined bridge FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • shoulder
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • shoulder.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • tie
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Caliper • tie.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • caliper lug
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • caliper lug.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • cross pin
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • cross pin.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • collar lug.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • return inner FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drum • shroud FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • backplate mounting.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • bell register FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • clamping band FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • bevel.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • hex socket.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • collar • recess.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • bevel.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • hex socket.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Duct • latch • recess.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Friction pad
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Friction pad.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bevel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bevel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bevel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • bore.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • hex socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • hex socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • hex socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • recess
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • recess.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Piston • recess.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Axle • turning mark FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Axle • turning mark FL.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Axle • turning mark FL.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bell • vane.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: 055 | 封闭式外罩
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bead seat • oxide FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Bond line FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Captive nut • witness ring FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Carrier • reverse web FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Centre lock • shoulder FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Centre lock • undercut FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • bevel.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • hex socket.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Cover • captive screw • recess.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Disc cover • perimeter FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Disc seal • inboard FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drop centre FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • drive tooth.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating dowel
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating dowel.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating dowel.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating socket
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating socket.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • locating socket.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • relief.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • torque witness
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Lock • torque witness.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Machined lip FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: P Zero • tread FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Retaining bead FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Retention • spring clip
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Retention • spring clip.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Twelve point • collar FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib FL.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib FL.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • mould rib FL.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • sidewall inner FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Tyre • sidewall outer FL
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • ferrule
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • ferrule.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • ferrule.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • grommet
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • hex cap
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Valve • stem
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.001
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.002
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.003
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.004
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.005
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.006
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.007
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.008
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.009
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.010
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Wheel • inner reinforcing rib.011
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot
12:46:41 | INFO: Primitives created: 1
12:46:41 | INFO: Extracting primitive: Drive stud • foot.001
12:46:41 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FL.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FL.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FL.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • helical thread FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • bell FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • curved cooling vanes FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • friction ring FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • friction ring FL.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FL.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FL.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FL.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FL.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FL.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spindle • recess
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Splined tube FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spring • retainer
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spring • retainer.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spring • retainer.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • bearing carrier FL
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • bevel
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • bevel.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • hex socket
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • hex socket.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • recess
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • recess.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: 060 | 转向节、轮上导流与标识
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: 061 | 转向节、轮上导流与标识
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: 062 | 转向节、轮上导流与标识
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • end cover FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • seal FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • bevel.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • hex socket.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • shoulder • recess.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bearing • spindle.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bleed • banjo.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bleed • banjo.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Brake • cooling slot FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Brake • cooling slot FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Brake • cooling slot FR.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Brake • crossover.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Brake • crossover.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • bevel.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • bevel.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • bevel.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • bevel.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • bevel.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • bevel.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • hex socket.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • hex socket.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • hex socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • hex socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • hex socket.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • hex socket.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • recess.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • recess.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • recess.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • recess.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • recess.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed port • recess.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bleed.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • brake line.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bridge.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bridge.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • bridge.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cap.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cap.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • cooling fin.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • ferrule.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • ferrule.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • machined bridge FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • shoulder.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • shoulder.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • tie.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Caliper • tie.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Carrier • caliper lug.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Carrier • caliper lug.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Carrier • cross pin.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Carrier • cross pin.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • collar lug.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • collar lug.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • collar lug.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • collar lug.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • collar lug.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • collar lug.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • return inner FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drum • shroud FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • backplate mounting.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • bell register FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • clamping band FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • bevel.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • bevel.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • bevel.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • bevel.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • bevel.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • bevel.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • hex socket.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • hex socket.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • hex socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • hex socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • hex socket.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • hex socket.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • recess.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • recess.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • recess.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • recess.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • recess.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • collar • recess.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • bevel.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • hex socket.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Duct • latch • recess.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Friction pad.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Friction pad.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bevel.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bevel.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bevel.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • bore.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • hex socket.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • hex socket.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • hex socket.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • recess.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • recess.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Piston • recess.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Axle • turning mark FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Axle • turning mark FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Axle • turning mark FR.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bell • vane.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: 064 | 封闭式外罩
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bead seat • oxide FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Bond line FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Captive nut • witness ring FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Carrier • reverse web FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Centre lock • shoulder FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Centre lock • undercut FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • bevel.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • hex socket.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Cover • captive screw • recess.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Disc cover • perimeter FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Disc seal • inboard FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drop centre FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • drive tooth.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • locating dowel.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • locating dowel.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • locating dowel.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • locating socket.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • locating socket.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • locating socket.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • relief.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • torque witness.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Lock • torque witness.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Machined lip FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: P Zero • tread FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Retaining bead FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Retention • spring clip.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Retention • spring clip.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Twelve point • collar FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Tyre • mould rib FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Tyre • mould rib FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Tyre • mould rib FR.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Tyre • mould rib FR.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Tyre • sidewall inner FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Tyre • sidewall outer FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Valve • ferrule.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Valve • ferrule.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Valve • ferrule.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Valve • grommet.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Valve • hex cap.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Valve • stem.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Wheel • inner reinforcing rib.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • foot.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • pin.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Drive stud • socket.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive bush.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • drive tab.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • heat shield.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FR.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • step FR.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hat • torx.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • helical thread FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.024
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.025
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.026
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.027
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.028
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.029
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.030
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Hub • serration.031
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • bevel.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • hex socket.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.016
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.017
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.018
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.019
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.020
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.021
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.022
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor bobbin • recess.023
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • bell FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • curved cooling vanes FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • friction ring FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • friction ring FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FR.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FR.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept edge FR.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Rotor • swept groove FR.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spindle • recess.001
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Splined tube FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spring • retainer.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spring • retainer.004
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Spring • retainer.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • bearing carrier FR
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • bevel.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • bevel.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • hex socket.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • hex socket.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • recess.002
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • socket • recess.003
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.010
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.011
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.012
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.013
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.014
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Upright • web.015
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • bevel.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • hex socket.009
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.005
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.006
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.007
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.008
12:46:42 | INFO: Primitives created: 1
12:46:42 | INFO: Extracting primitive: Fence • anchor • recess.009
12:46:42 | INFO: Primitives created: 1
12:46:46 | INFO: Finished glTF 2.0 export in 11.831175565719604 s

Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### finish.log

````text
W14.glb VTX normals restored: 220682
W14.glb fillet tangent frames completed: 18
````

### build.log

````text
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
VTX 159 primitives 311666 triangles
Building wheels.py
Crown FL 0.3613901
Crown FR 0.3614463
Crown RL 0.3599567
Crown RR 0.3602882
Building brakes.py
Building fittings.py
Surface seats 152
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
D:\iscas2025\code\Not-F1\W14\source\stage.py:13: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Slate • ambient');s.world.use_nodes=True
W14 geometry 1103248 3244
Info: Packed 69 file(s)
Info: Saved as "W14.blend"
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### validate.log

````text
W14 0 errors 0 warnings {
  UNUSED_MESH_TANGENT: [
    103,
    '/meshes/0/primitives/0/attributes/TANGENT',
    'Tangents are not used because the material has no normal texture.'
  ],
  UNUSED_OBJECT: [
    17,
    '/meshes/23/primitives/0/attributes/TEXCOORD_0',
    'This object may be unused.'
  ],
  IMAGE_NPOT_DIMENSIONS: [
    9,
    '/images/35',
    'Image has non-power-of-two dimensions: 768x768.'
  ]
}
````

### geometry.log

````text
{'meshes': 3185, 'triangles': 1167312, 'preserved': 311666, 'groups_checked': 159, 'bijective': True, 'source_pixels_checked': 73, 'textures_checked': 73, 'max_position_m': np.float64(2.592831907767321e-07), 'max_uv': np.float64(0.0), 'max_normal_deg': np.float64(0.03282565201789775), 'normal_p99_deg': np.float64(0.011520923246905684)}
````

### import.log

````text
13:12:57 | INFO: Data are loaded, start creating Blender stuff
13:12:57 | INFO: Blender create Mesh node 000 | GEARBOX
13:12:57 | INFO: Blender create Mesh node 001 | 车身与底板
13:12:57 | INFO: Blender create Mesh node 002 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 003 | Halo 与贴花
13:12:58 | INFO: Blender create Mesh node 004 | Halo 与贴花
13:12:58 | INFO: Blender create Mesh node 005 | Halo 与贴花
13:12:58 | INFO: Blender create Mesh node 006 | Halo 与贴花
13:12:58 | INFO: Blender create Mesh node 007 | 灯组
13:12:58 | INFO: Blender create Mesh node 008 | pack_leds
13:12:58 | INFO: Blender create Mesh node 009 | pack_leds
13:12:58 | INFO: Blender create Mesh node 010 | CAMERA_TOP
13:12:58 | INFO: Blender create Mesh node 011 | ledv
13:12:58 | INFO: Blender create Mesh node 012 | ledv
13:12:58 | INFO: Blender create Mesh node 013 | ledv
13:12:58 | INFO: Blender create Mesh node 014 | ledv
13:12:58 | INFO: Blender create Mesh node 015 | ledv
13:12:58 | INFO: Blender create Mesh node 016 | ledv
13:12:58 | INFO: Blender create Mesh node 017 | ledv
13:12:58 | INFO: Blender create Mesh node 018 | CAMERA_TOP
13:12:58 | INFO: Blender create Mesh node 019 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 020 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 021 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 022 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 023 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 024 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 025 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 026 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 027 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 028 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 029 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 030 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 031 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 032 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 033 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 034 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 035 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 036 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 037 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 038 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 039 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 040 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 041 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 042 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 045 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 046 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 047 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 048 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 049 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 075 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 076 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 077 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 078 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 079 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 080 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 081 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 082 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 083 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 084 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 085 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 086 | 悬架连杆
13:12:58 | INFO: Blender create Mesh node 094 | 排气外管
13:12:58 | INFO: Blender create Mesh node 095 | 固定主翼、端板与支座
13:12:58 | INFO: Blender create Mesh node 099 | 固定主翼、端板与支座
13:12:58 | INFO: Blender create Mesh node 100 | 灯组
13:12:58 | INFO: Blender create Mesh node 101 | 灯组
13:12:58 | INFO: Blender create Mesh node 102 | 固定主翼、端板与支座
13:12:58 | INFO: Blender create Mesh node 103 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 104 | GLASS
13:12:58 | INFO: Blender create Mesh node 105 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 106 | 车身贴花
13:12:58 | INFO: Blender create Mesh node 107 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 108 | CAMERAS
13:12:58 | INFO: Blender create Mesh node 162 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 164 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 166 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 167 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 168 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 169 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 170 | 车身与底板
13:12:58 | INFO: Blender create Mesh node 171 | BLACK
13:12:58 | INFO: Blender create Mesh node 173 | 驾驶舱、线束与内饰
13:12:58 | INFO: Blender create Mesh node 174 | 荧光黄 44
13:12:58 | INFO: Blender create Mesh node 175 | 固定前翼及鼻锥
13:12:58 | INFO: Blender create Mesh node 176 | 固定前翼及鼻锥
13:12:59 | INFO: Blender create Mesh node 177 | 固定前翼及鼻锥
13:12:59 | INFO: Blender create Mesh node 178 | 车身贴花
13:12:59 | INFO: Blender create Mesh node 179 | 车身与底板
13:12:59 | INFO: Blender create Mesh node DRS • piston
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.001
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.002
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.003
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.004
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.005
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.006
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.007
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.008
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.009
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.010
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.011
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.012
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.013
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.014
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.015
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.016
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.017
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.018
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.019
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.020
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.021
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.022
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.023
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.024
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.025
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.026
13:12:59 | INFO: Blender create Mesh node Body • Dzus • bevel.027
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.001
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.002
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.003
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.004
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.005
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.006
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.007
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.008
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.009
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.010
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.011
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.012
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.013
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.014
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.015
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.016
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.017
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.018
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.019
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.020
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.021
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.022
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.023
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.024
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.025
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.026
13:12:59 | INFO: Blender create Mesh node Body • Dzus • hex socket.027
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.001
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.002
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.003
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.004
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.005
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.006
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.007
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.008
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.009
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.010
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.011
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.012
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.013
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.014
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.015
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.016
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.017
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.018
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.019
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.020
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.021
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.022
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.023
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.024
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.025
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.026
13:12:59 | INFO: Blender create Mesh node Body • Dzus • recess.027
13:12:59 | INFO: Blender create Mesh node Camera • optics
13:12:59 | INFO: Blender create Mesh node Camera • optics.001
13:12:59 | INFO: Blender create Mesh node Camera • optics.002
13:12:59 | INFO: Blender create Mesh node Camera • screw • bevel
13:12:59 | INFO: Blender create Mesh node Camera • screw • bevel.001
13:12:59 | INFO: Blender create Mesh node Camera • screw • bevel.002
13:12:59 | INFO: Blender create Mesh node Camera • screw • bevel.003
13:12:59 | INFO: Blender create Mesh node Camera • screw • bevel.004
13:12:59 | INFO: Blender create Mesh node Camera • screw • bevel.005
13:12:59 | INFO: Blender create Mesh node Camera • screw • hex socket
13:12:59 | INFO: Blender create Mesh node Camera • screw • hex socket.001
13:12:59 | INFO: Blender create Mesh node Camera • screw • hex socket.002
13:12:59 | INFO: Blender create Mesh node Camera • screw • hex socket.003
13:12:59 | INFO: Blender create Mesh node Camera • screw • hex socket.004
13:12:59 | INFO: Blender create Mesh node Camera • screw • hex socket.005
13:12:59 | INFO: Blender create Mesh node Camera • screw • recess
13:12:59 | INFO: Blender create Mesh node Camera • screw • recess.001
13:12:59 | INFO: Blender create Mesh node Camera • screw • recess.002
13:12:59 | INFO: Blender create Mesh node Camera • screw • recess.003
13:12:59 | INFO: Blender create Mesh node Camera • screw • recess.004
13:12:59 | INFO: Blender create Mesh node Camera • screw • recess.005
13:12:59 | INFO: Blender create Mesh node Cockpit • welt
13:12:59 | INFO: Blender create Mesh node Cockpit • welt.001
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.001
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.002
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.003
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.004
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.005
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.006
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.007
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.008
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.009
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.010
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.011
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.012
13:12:59 | INFO: Blender create Mesh node Cowling • seat • bevel.013
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.001
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.002
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.003
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.004
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.005
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.006
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.007
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.008
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.009
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.010
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.011
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.012
13:12:59 | INFO: Blender create Mesh node Cowling • seat • hex socket.013
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.001
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.002
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.003
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.004
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.005
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.006
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.007
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.008
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.009
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.010
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.011
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.012
13:12:59 | INFO: Blender create Mesh node Cowling • seat • recess.013
13:12:59 | INFO: Blender create Mesh node DRS • pin
13:12:59 | INFO: Blender create Mesh node DRS • shaft cap • bevel
13:12:59 | INFO: Blender create Mesh node DRS • shaft cap • bevel.001
13:12:59 | INFO: Blender create Mesh node DRS • shaft cap • hex socket
13:12:59 | INFO: Blender create Mesh node DRS • shaft cap • hex socket.001
13:12:59 | INFO: Blender create Mesh node DRS • shaft cap • recess
13:12:59 | INFO: Blender create Mesh node DRS • shaft cap • recess.001
13:12:59 | INFO: Blender create Mesh node DRS • shoulder • bevel
13:12:59 | INFO: Blender create Mesh node DRS • shoulder • bevel.001
13:12:59 | INFO: Blender create Mesh node DRS • shoulder • hex socket
13:12:59 | INFO: Blender create Mesh node DRS • shoulder • hex socket.001
13:12:59 | INFO: Blender create Mesh node DRS • shoulder • recess
13:12:59 | INFO: Blender create Mesh node DRS • shoulder • recess.001
13:12:59 | INFO: Blender create Mesh node DRS • trunnion
13:12:59 | INFO: Blender create Mesh node DRS • trunnion.001
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.001
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.002
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.003
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.004
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.005
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.006
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.007
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.008
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • bevel.009
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.001
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.002
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.003
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.004
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.005
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.006
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.007
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.008
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • hex socket.009
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.001
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.002
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.003
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.004
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.005
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.006
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.007
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.008
13:12:59 | INFO: Blender create Mesh node Endplate • clamp • recess.009
13:12:59 | INFO: Blender create Mesh node Exhaust • stacked weld
13:12:59 | INFO: Blender create Mesh node Exhaust • stacked weld.001
13:12:59 | INFO: Blender create Mesh node Exhaust • stacked weld.002
13:12:59 | INFO: Blender create Mesh node Flap • stay
13:12:59 | INFO: Blender create Mesh node Flap • stay.001
13:12:59 | INFO: Blender create Mesh node Flap • turnbuckle
13:12:59 | INFO: Blender create Mesh node Flap • turnbuckle.001
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.001
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.002
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.003
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.004
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.005
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.006
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.007
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.008
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.009
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.010
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.011
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.012
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.013
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.014
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.015
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.016
13:12:59 | INFO: Blender create Mesh node Foil • insert • bevel.017
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.001
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.002
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.003
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.004
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.005
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.006
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.007
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.008
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.009
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.010
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.011
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.012
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.013
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.014
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.015
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.016
13:12:59 | INFO: Blender create Mesh node Foil • insert • hex socket.017
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.001
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.002
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.003
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.004
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.005
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.006
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.007
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.008
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.009
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.010
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.011
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.012
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.013
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.014
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.015
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.016
13:12:59 | INFO: Blender create Mesh node Foil • insert • recess.017
13:12:59 | INFO: Blender create Mesh node Footwell • heel stop
13:12:59 | INFO: Blender create Mesh node Footwell • heel stop.001
13:12:59 | INFO: Blender create Mesh node Front • clevis
13:12:59 | INFO: Blender create Mesh node Front • clevis.001
13:12:59 | INFO: Blender create Mesh node Front • clevis.002
13:12:59 | INFO: Blender create Mesh node Front • clevis.003
13:12:59 | INFO: Blender create Mesh node Halo • screw • bevel
13:12:59 | INFO: Blender create Mesh node Halo • screw • bevel.001
13:12:59 | INFO: Blender create Mesh node Halo • screw • hex socket
13:12:59 | INFO: Blender create Mesh node Halo • screw • hex socket.001
13:12:59 | INFO: Blender create Mesh node Halo • screw • recess
13:12:59 | INFO: Blender create Mesh node Halo • screw • recess.001
13:12:59 | INFO: Blender create Mesh node 043 | 原车束带与锁扣
13:12:59 | INFO: Blender create Mesh node 044 | 原车束带与锁扣
13:12:59 | INFO: Blender create Mesh node 172 | 原车束带与锁扣
13:12:59 | INFO: Blender create Mesh node Harness • shoulder anchor
13:12:59 | INFO: Blender create Mesh node Harness • shoulder anchor.001
13:12:59 | INFO: Blender create Mesh node Headrest • bolster
13:12:59 | INFO: Blender create Mesh node Headrest • bolster.001
13:12:59 | INFO: Blender create Mesh node Headrest • centre join
13:12:59 | INFO: Blender create Mesh node Headrest • centre welt
13:12:59 | INFO: Blender create Mesh node Headrest • forward roll
13:12:59 | INFO: Blender create Mesh node Headrest • forward roll.001
13:12:59 | INFO: Blender create Mesh node Headrest • stitch
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.001
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.002
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.003
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.004
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.005
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.006
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.007
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.008
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.009
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.010
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.011
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.012
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.013
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.014
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.015
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.016
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.017
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.018
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.019
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.020
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.021
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.022
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.023
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.024
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.025
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.026
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.027
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.028
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.029
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.030
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.031
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.032
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.033
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.034
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.035
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.036
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.037
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.038
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.039
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.040
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.041
13:12:59 | INFO: Blender create Mesh node Headrest • stitch.042
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.043
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.044
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.045
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.046
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.047
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.048
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.049
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.050
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.051
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.052
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.053
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.054
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.055
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.056
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.057
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.058
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.059
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.060
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.061
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.062
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.063
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.064
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.065
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.066
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.067
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.068
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.069
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.070
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.071
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.072
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.073
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.074
13:13:00 | INFO: Blender create Mesh node Headrest • stitch.075
13:13:00 | INFO: Blender create Mesh node DRS • cylinder
13:13:00 | INFO: Blender create Mesh node DRS • seal
13:13:00 | INFO: Blender create Mesh node Joint • panel gap
13:13:00 | INFO: Blender create Mesh node Joint • panel gap.001
13:13:00 | INFO: Blender create Mesh node Joint • panel gap.002
13:13:00 | INFO: Blender create Mesh node Joint • panel gap.003
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • bevel
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • bevel.001
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • bevel.002
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • bevel.003
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • hex socket
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • hex socket.001
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • hex socket.002
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • hex socket.003
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • recess
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • recess.001
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • recess.002
13:13:00 | INFO: Blender create Mesh node Lamp • retainer • recess.003
13:13:00 | INFO: Blender create Mesh node Link • pin • bevel
13:13:00 | INFO: Blender create Mesh node Link • pin • bevel.001
13:13:00 | INFO: Blender create Mesh node Link • pin • bevel.002
13:13:00 | INFO: Blender create Mesh node Link • pin • bevel.003
13:13:00 | INFO: Blender create Mesh node Link • pin • hex socket
13:13:00 | INFO: Blender create Mesh node Link • pin • hex socket.001
13:13:00 | INFO: Blender create Mesh node Link • pin • hex socket.002
13:13:00 | INFO: Blender create Mesh node Link • pin • hex socket.003
13:13:00 | INFO: Blender create Mesh node Link • pin • recess
13:13:00 | INFO: Blender create Mesh node Link • pin • recess.001
13:13:00 | INFO: Blender create Mesh node Link • pin • recess.002
13:13:00 | INFO: Blender create Mesh node Link • pin • recess.003
13:13:00 | INFO: Blender create Mesh node Loom • clip
13:13:00 | INFO: Blender create Mesh node Loom • clip.001
13:13:00 | INFO: Blender create Mesh node Loom • clip.002
13:13:00 | INFO: Blender create Mesh node Loom • clip.003
13:13:00 | INFO: Blender create Mesh node Loom • clip.004
13:13:00 | INFO: Blender create Mesh node Loom • clip.005
13:13:00 | INFO: Blender create Mesh node Loom • clip.006
13:13:00 | INFO: Blender create Mesh node Loom • clip.007
13:13:00 | INFO: Blender create Mesh node Loom • strain relief • braid
13:13:00 | INFO: Blender create Mesh node Loom • strain relief • crimp
13:13:00 | INFO: Blender create Mesh node Loom • strain relief • crimp.001
13:13:00 | INFO: Blender create Mesh node Loom • strain relief • crimp.002
13:13:00 | INFO: Blender create Mesh node Loom • stripe
13:13:00 | INFO: Blender create Mesh node Loom • stripe.001
13:13:00 | INFO: Blender create Mesh node Loom • stripe.002
13:13:00 | INFO: Blender create Mesh node Loom • stripe.003
13:13:00 | INFO: Blender create Mesh node Loom • stripe.004
13:13:00 | INFO: Blender create Mesh node Loom • stripe.005
13:13:00 | INFO: Blender create Mesh node Loom • stripe.006
13:13:00 | INFO: Blender create Mesh node Loom • stripe.007
13:13:00 | INFO: Blender create Mesh node Mirror L
13:13:00 | INFO: Blender create Mesh node Mirror R
13:13:00 | INFO: Blender create Mesh node Mirror • polished bevel L
13:13:00 | INFO: Blender create Mesh node Mirror • polished bevel R
13:13:00 | INFO: Blender create Mesh node Mirror • retainer • bevel
13:13:00 | INFO: Blender create Mesh node Mirror • retainer • bevel.001
13:13:00 | INFO: Blender create Mesh node Mirror • retainer • hex socket
13:13:00 | INFO: Blender create Mesh node Mirror • retainer • hex socket.001
13:13:00 | INFO: Blender create Mesh node Mirror • retainer • recess
13:13:00 | INFO: Blender create Mesh node Mirror • retainer • recess.001
13:13:00 | INFO: Blender create Mesh node Mirror • rubber edge L
13:13:00 | INFO: Blender create Mesh node Mirror • rubber edge R
13:13:00 | INFO: Blender create Mesh node Pedal • clevis
13:13:00 | INFO: Blender create Mesh node Pedal • clevis.001
13:13:00 | INFO: Blender create Mesh node Pedal • clevis.002
13:13:00 | INFO: Blender create Mesh node Pedal • clevis.003
13:13:00 | INFO: Blender create Mesh node Pedal • pivot pin
13:13:00 | INFO: Blender create Mesh node Pedal • pivot pin.001
13:13:00 | INFO: Blender create Mesh node Pedal • grip
13:13:00 | INFO: Blender create Mesh node Pedal • grip.001
13:13:00 | INFO: Blender create Mesh node Pedal • grip.002
13:13:00 | INFO: Blender create Mesh node Pedal • grip.003
13:13:00 | INFO: Blender create Mesh node Pedal • grip.004
13:13:00 | INFO: Blender create Mesh node Pedal • grip.005
13:13:00 | INFO: Blender create Mesh node Pedal • grip.006
13:13:00 | INFO: Blender create Mesh node Pedal • grip.007
13:13:00 | INFO: Blender create Mesh node Pedal • grip.008
13:13:00 | INFO: Blender create Mesh node Pedal • grip.009
13:13:00 | INFO: Blender create Mesh node Pedal • lever
13:13:00 | INFO: Blender create Mesh node Pedal • tread
13:13:00 | INFO: Blender create Mesh node Pedal • grip.010
13:13:00 | INFO: Blender create Mesh node Pedal • grip.011
13:13:00 | INFO: Blender create Mesh node Pedal • grip.012
13:13:00 | INFO: Blender create Mesh node Pedal • grip.013
13:13:00 | INFO: Blender create Mesh node Pedal • grip.014
13:13:00 | INFO: Blender create Mesh node Pedal • grip.015
13:13:00 | INFO: Blender create Mesh node Pedal • grip.016
13:13:00 | INFO: Blender create Mesh node Pedal • grip.017
13:13:00 | INFO: Blender create Mesh node Pedal • grip.018
13:13:00 | INFO: Blender create Mesh node Pedal • grip.019
13:13:00 | INFO: Blender create Mesh node Pedal • lever.001
13:13:00 | INFO: Blender create Mesh node Pedal • tread.001
13:13:00 | INFO: Blender create Mesh node Boot • grip sole
13:13:00 | INFO: Blender create Mesh node Boot • padded cuff
13:13:00 | INFO: Blender create Mesh node Boot • toe box
13:13:00 | INFO: Blender create Mesh node Boot • grip sole.001
13:13:00 | INFO: Blender create Mesh node Boot • padded cuff.001
13:13:00 | INFO: Blender create Mesh node Boot • toe box.001
13:13:00 | INFO: Blender create Mesh node Chin • intake slat
13:13:00 | INFO: Blender create Mesh node Chin • intake slat.001
13:13:00 | INFO: Blender create Mesh node Chin • intake slat.002
13:13:00 | INFO: Blender create Mesh node Chin • intake slat.003
13:13:00 | INFO: Blender create Mesh node Chin • intake slat.004
13:13:00 | INFO: Blender create Mesh node Chin • intake slat.005
13:13:00 | INFO: Blender create Mesh node Chin • mesh
13:13:00 | INFO: Blender create Mesh node Chin • mesh.001
13:13:00 | INFO: Blender create Mesh node Chin • mesh.002
13:13:00 | INFO: Blender create Mesh node Chin • mesh.003
13:13:00 | INFO: Blender create Mesh node Chin • mesh.004
13:13:00 | INFO: Blender create Mesh node Chin • mesh.005
13:13:00 | INFO: Blender create Mesh node Chin • vent
13:13:00 | INFO: Blender create Mesh node Chin • vent.001
13:13:00 | INFO: Blender create Mesh node Chin • vent.002
13:13:00 | INFO: Blender create Mesh node Chin • vent.003
13:13:00 | INFO: Blender create Mesh node Chin • vent.004
13:13:00 | INFO: Blender create Mesh node Chin • vent.005
13:13:00 | INFO: Blender create Mesh node Crown • inlet
13:13:00 | INFO: Blender create Mesh node Crown • inlet.001
13:13:00 | INFO: Blender create Mesh node Crown • inlet.002
13:13:00 | INFO: Blender create Mesh node Crown • inlet.003
13:13:00 | INFO: Blender create Mesh node Crown • inlet.004
13:13:00 | INFO: Blender create Mesh node Crown • inlet.005
13:13:00 | INFO: Blender create Mesh node Helmet • crown plug
13:13:00 | INFO: Blender create Mesh node Helmet • fire seal
13:13:00 | INFO: Blender create Mesh node Helmet • fire seal.001
13:13:00 | INFO: Blender create Mesh node Helmet • fire seal.002
13:13:00 | INFO: Blender create Mesh node Helmet • fire seal.003
13:13:00 | INFO: Blender create Mesh node Helmet • rear spoiler
13:13:00 | INFO: Blender create Mesh node Helmet • shell
13:13:00 | INFO: Blender create Mesh node Latch • bevel
13:13:00 | INFO: Blender create Mesh node Latch • hex socket
13:13:00 | INFO: Blender create Mesh node Latch • recess
13:13:00 | INFO: Blender create Mesh node Shell • graphic edge
13:13:00 | INFO: Blender create Mesh node Shell • graphic edge.001
13:13:00 | INFO: Blender create Mesh node Shell • pinstripe
13:13:00 | INFO: Blender create Mesh node Shell • pinstripe.001
13:13:00 | INFO: Blender create Mesh node Spoiler • bevel
13:13:00 | INFO: Blender create Mesh node Spoiler • bevel.001
13:13:00 | INFO: Blender create Mesh node Spoiler • hex socket
13:13:00 | INFO: Blender create Mesh node Spoiler • hex socket.001
13:13:00 | INFO: Blender create Mesh node Spoiler • mount
13:13:00 | INFO: Blender create Mesh node Spoiler • mount.001
13:13:00 | INFO: Blender create Mesh node Spoiler • recess
13:13:00 | INFO: Blender create Mesh node Spoiler • recess.001
13:13:00 | INFO: Blender create Mesh node Visor • bevel
13:13:00 | INFO: Blender create Mesh node Visor • bevel.001
13:13:00 | INFO: Blender create Mesh node Visor • gasket
13:13:00 | INFO: Blender create Mesh node Visor • header
13:13:00 | INFO: Blender create Mesh node Visor • hex socket
13:13:00 | INFO: Blender create Mesh node Visor • hex socket.001
13:13:00 | INFO: Blender create Mesh node Visor • iridium
13:13:00 | INFO: Blender create Mesh node Visor • laminate edge
13:13:00 | INFO: Blender create Mesh node Visor • laminate edge.001
13:13:00 | INFO: Blender create Mesh node Visor • laminate edge.002
13:13:00 | INFO: Blender create Mesh node Visor • latch
13:13:00 | INFO: Blender create Mesh node Visor • pivot housing
13:13:00 | INFO: Blender create Mesh node Visor • pivot housing.001
13:13:01 | INFO: Blender create Mesh node Visor • pivot ring
13:13:01 | INFO: Blender create Mesh node Visor • pivot ring.001
13:13:01 | INFO: Blender create Mesh node Visor • pivot ring.002
13:13:01 | INFO: Blender create Mesh node Visor • pivot ring.003
13:13:01 | INFO: Blender create Mesh node Visor • pivot ring.004
13:13:01 | INFO: Blender create Mesh node Visor • pivot ring.005
13:13:01 | INFO: Blender create Mesh node Visor • pivot • bevel
13:13:01 | INFO: Blender create Mesh node Visor • pivot • bevel.001
13:13:01 | INFO: Blender create Mesh node Visor • pivot • hex socket
13:13:01 | INFO: Blender create Mesh node Visor • pivot • hex socket.001
13:13:01 | INFO: Blender create Mesh node Visor • pivot • recess
13:13:01 | INFO: Blender create Mesh node Visor • pivot • recess.001
13:13:01 | INFO: Blender create Mesh node Visor • recess
13:13:01 | INFO: Blender create Mesh node Visor • recess.001
13:13:01 | INFO: Blender create Mesh node Visor • release
13:13:01 | INFO: Blender create Mesh node Visor • release.001
13:13:01 | INFO: Blender create Mesh node Visor • tear-off post
13:13:01 | INFO: Blender create Mesh node Visor • tear-off post.001
13:13:01 | INFO: Blender create Mesh node Driver • flared gauntlet and wrist print
13:13:01 | INFO: Blender create Mesh node Driver • Nomex suit and elbow
13:13:01 | INFO: Blender create Mesh node Glove • overlock seam
13:13:01 | INFO: Blender create Mesh node Glove • overlock seam.001
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.001
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.002
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.003
13:13:01 | INFO: Blender create Mesh node Driver • flared gauntlet and wrist print.001
13:13:01 | INFO: Blender create Mesh node Driver • Nomex suit and elbow.001
13:13:01 | INFO: Blender create Mesh node Glove • overlock seam.002
13:13:01 | INFO: Blender create Mesh node Glove • overlock seam.003
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.004
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.005
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.006
13:13:01 | INFO: Blender create Mesh node Glove • rolled binding.007
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.001
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.002
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.003
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.004
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.005
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.006
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.007
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.008
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.009
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.010
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.011
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.012
13:13:01 | INFO: Blender create Mesh node Suit • kneecap pleats.013
13:13:01 | INFO: Blender create Mesh node Suit • quilted knee and shin
13:13:01 | INFO: Blender create Mesh node Suit • quilted knee and shin.001
13:13:01 | INFO: Blender create Mesh node Suit • trouser braid
13:13:01 | INFO: Blender create Mesh node Suit • trouser braid.001
13:13:01 | INFO: Blender create Mesh node Suit • trouser braid.002
13:13:01 | INFO: Blender create Mesh node Suit • trouser braid.003
13:13:01 | INFO: Blender create Mesh node Suit • trouser braid.004
13:13:01 | INFO: Blender create Mesh node Suit • trouser braid.005
13:13:01 | INFO: Blender create Mesh node HANS • collar
13:13:01 | INFO: Blender create Mesh node HANS • collar.001
13:13:01 | INFO: Blender create Mesh node HANS • tether
13:13:01 | INFO: Blender create Mesh node HANS • tether.001
13:13:01 | INFO: Blender create Mesh node Harness • bound seam
13:13:01 | INFO: Blender create Mesh node Harness • bound seam.001
13:13:01 | INFO: Blender create Mesh node Harness • bound seam.002
13:13:01 | INFO: Blender create Mesh node Harness • bound seam.003
13:13:01 | INFO: Blender create Mesh node Harness • clasp
13:13:01 | INFO: Blender create Mesh node Harness • clasp.001
13:13:01 | INFO: Blender create Mesh node Harness • clasp.002
13:13:01 | INFO: Blender create Mesh node Harness • clasp.003
13:13:01 | INFO: Blender create Mesh node Harness • shoulder tape
13:13:01 | INFO: Blender create Mesh node Harness • shoulder tape.001
13:13:01 | INFO: Blender create Mesh node Harness • slider
13:13:01 | INFO: Blender create Mesh node Harness • slider.001
13:13:01 | INFO: Blender create Mesh node Harness • slider.002
13:13:01 | INFO: Blender create Mesh node Harness • slider.003
13:13:01 | INFO: Blender create Mesh node Neck seal
13:13:01 | INFO: Blender create Mesh node Suit • torso
13:13:01 | INFO: Blender create Mesh node Tether • retention • bevel
13:13:01 | INFO: Blender create Mesh node Tether • retention • bevel.001
13:13:01 | INFO: Blender create Mesh node Tether • retention • hex socket
13:13:01 | INFO: Blender create Mesh node Tether • retention • hex socket.001
13:13:01 | INFO: Blender create Mesh node Tether • retention • recess
13:13:01 | INFO: Blender create Mesh node Tether • retention • recess.001
13:13:01 | INFO: Blender create Mesh node 109 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 110 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 111 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 112 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 113 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 114 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 115 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 116 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 117 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 118 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 119 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 120 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 121 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 122 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 123 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 124 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 125 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 126 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 127 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 128 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 129 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 130 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 131 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 132 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 133 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 134 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 135 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 136 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 137 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 138 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 154 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 157 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 158 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 159 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 160 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node 161 | 方向盘、金属件、仪表及标识
13:13:01 | INFO: Blender create Mesh node DRS • bezel
13:13:01 | INFO: Blender create Mesh node DRS • pad
13:13:01 | INFO: Blender create Mesh node DRS • switch
13:13:01 | INFO: Blender create Mesh node Encoder • rib
13:13:01 | INFO: Blender create Mesh node Encoder • rib.001
13:13:01 | INFO: Blender create Mesh node Encoder • rib.002
13:13:01 | INFO: Blender create Mesh node Encoder • rib.003
13:13:01 | INFO: Blender create Mesh node Encoder • rib.004
13:13:01 | INFO: Blender create Mesh node Encoder • rib.005
13:13:01 | INFO: Blender create Mesh node Encoder • rib.006
13:13:01 | INFO: Blender create Mesh node Encoder • rib.007
13:13:01 | INFO: Blender create Mesh node Encoder • rib.008
13:13:01 | INFO: Blender create Mesh node Encoder • rib.009
13:13:01 | INFO: Blender create Mesh node Encoder • rib.010
13:13:01 | INFO: Blender create Mesh node Encoder • rib.011
13:13:01 | INFO: Blender create Mesh node Encoder • rib.012
13:13:01 | INFO: Blender create Mesh node Encoder • rib.013
13:13:01 | INFO: Blender create Mesh node Encoder • rib.014
13:13:01 | INFO: Blender create Mesh node Encoder • rib.015
13:13:01 | INFO: Blender create Mesh node Encoder • rib.016
13:13:01 | INFO: Blender create Mesh node Encoder • rib.017
13:13:01 | INFO: Blender create Mesh node Encoder • rib.018
13:13:01 | INFO: Blender create Mesh node Encoder • rib.019
13:13:01 | INFO: Blender create Mesh node Encoder • rib.020
13:13:01 | INFO: Blender create Mesh node Encoder • rib.021
13:13:01 | INFO: Blender create Mesh node Encoder • rib.022
13:13:01 | INFO: Blender create Mesh node Encoder • rib.023
13:13:01 | INFO: Blender create Mesh node Encoder • rib.024
13:13:01 | INFO: Blender create Mesh node Encoder • rib.025
13:13:01 | INFO: Blender create Mesh node Encoder • rib.026
13:13:01 | INFO: Blender create Mesh node Encoder • rib.027
13:13:01 | INFO: Blender create Mesh node Encoder • rib.028
13:13:01 | INFO: Blender create Mesh node Encoder • rib.029
13:13:01 | INFO: Blender create Mesh node Encoder • rib.030
13:13:01 | INFO: Blender create Mesh node Encoder • rib.031
13:13:01 | INFO: Blender create Mesh node Encoder • rib.032
13:13:01 | INFO: Blender create Mesh node Encoder • rib.033
13:13:01 | INFO: Blender create Mesh node Encoder • rib.034
13:13:01 | INFO: Blender create Mesh node Encoder • rib.035
13:13:01 | INFO: Blender create Mesh node Encoder • rib.036
13:13:01 | INFO: Blender create Mesh node Encoder • rib.037
13:13:01 | INFO: Blender create Mesh node Encoder • rib.038
13:13:01 | INFO: Blender create Mesh node Encoder • rib.039
13:13:01 | INFO: Blender create Mesh node Encoder • rib.040
13:13:01 | INFO: Blender create Mesh node Encoder • rib.041
13:13:01 | INFO: Blender create Mesh node Encoder • rib.042
13:13:01 | INFO: Blender create Mesh node Encoder • rib.043
13:13:01 | INFO: Blender create Mesh node Encoder • rib.044
13:13:01 | INFO: Blender create Mesh node Encoder • rib.045
13:13:01 | INFO: Blender create Mesh node Encoder • rib.046
13:13:01 | INFO: Blender create Mesh node Encoder • rib.047
13:13:01 | INFO: Blender create Mesh node Encoder • rib.048
13:13:01 | INFO: Blender create Mesh node Encoder • rib.049
13:13:01 | INFO: Blender create Mesh node Encoder • rib.050
13:13:01 | INFO: Blender create Mesh node Encoder • rib.051
13:13:01 | INFO: Blender create Mesh node Encoder • rib.052
13:13:01 | INFO: Blender create Mesh node Encoder • rib.053
13:13:01 | INFO: Blender create Mesh node Encoder • zero
13:13:01 | INFO: Blender create Mesh node Encoder • zero.001
13:13:01 | INFO: Blender create Mesh node Encoder • zero.002
13:13:01 | INFO: Blender create Mesh node Racing glove L
13:13:01 | INFO: Blender create Mesh node Racing glove R
13:13:02 | INFO: Blender create Mesh node Instrument • data plate
13:13:02 | INFO: Blender create Mesh node Dash • steering display
13:13:02 | INFO: Blender create Mesh node LCD • surround
13:13:02 | INFO: Blender create Mesh node 155 | 换挡拨片
13:13:02 | INFO: Blender create Mesh node Paddle • carbon tip
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.001
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.002
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.003
13:13:02 | INFO: Blender create Mesh node 156 | 换挡拨片
13:13:02 | INFO: Blender create Mesh node Paddle • carbon tip.001
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.004
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.005
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.006
13:13:02 | INFO: Blender create Mesh node Paddle • rubber ridge.007
13:13:02 | INFO: Blender create Mesh node Quick release • land
13:13:02 | INFO: Blender create Mesh node Quick release • land.001
13:13:02 | INFO: Blender create Mesh node Quick release • land.002
13:13:02 | INFO: Blender create Mesh node Quick release • land.003
13:13:02 | INFO: Blender create Mesh node 139 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser
13:13:02 | INFO: Blender create Mesh node 140 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.001
13:13:02 | INFO: Blender create Mesh node 146 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.002
13:13:02 | INFO: Blender create Mesh node 147 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.003
13:13:02 | INFO: Blender create Mesh node 148 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.004
13:13:02 | INFO: Blender create Mesh node 149 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.005
13:13:02 | INFO: Blender create Mesh node 150 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.006
13:13:02 | INFO: Blender create Mesh node 151 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.007
13:13:02 | INFO: Blender create Mesh node 152 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.008
13:13:02 | INFO: Blender create Mesh node 153 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.009
13:13:02 | INFO: Blender create Mesh node 141 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.010
13:13:02 | INFO: Blender create Mesh node 142 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.011
13:13:02 | INFO: Blender create Mesh node 143 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.012
13:13:02 | INFO: Blender create Mesh node 144 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.013
13:13:02 | INFO: Blender create Mesh node 145 | 转速光导
13:13:02 | INFO: Blender create Mesh node Shift • diffuser.014
13:13:02 | INFO: Blender create Mesh node Rocker • pivot
13:13:02 | INFO: Blender create Mesh node Rocker • pivot.001
13:13:02 | INFO: Blender create Mesh node Wheel • cap • bevel
13:13:02 | INFO: Blender create Mesh node Wheel • cap • bevel.001
13:13:02 | INFO: Blender create Mesh node Wheel • cap • bevel.002
13:13:02 | INFO: Blender create Mesh node Wheel • cap • bevel.003
13:13:02 | INFO: Blender create Mesh node Wheel • cap • bevel.004
13:13:02 | INFO: Blender create Mesh node Wheel • cap • bevel.005
13:13:02 | INFO: Blender create Mesh node Wheel • cap • hex socket
13:13:02 | INFO: Blender create Mesh node Wheel • cap • hex socket.001
13:13:02 | INFO: Blender create Mesh node Wheel • cap • hex socket.002
13:13:02 | INFO: Blender create Mesh node Wheel • cap • hex socket.003
13:13:02 | INFO: Blender create Mesh node Wheel • cap • hex socket.004
13:13:02 | INFO: Blender create Mesh node Wheel • cap • hex socket.005
13:13:02 | INFO: Blender create Mesh node Wheel • cap • recess
13:13:02 | INFO: Blender create Mesh node Wheel • cap • recess.001
13:13:02 | INFO: Blender create Mesh node Wheel • cap • recess.002
13:13:02 | INFO: Blender create Mesh node Wheel • cap • recess.003
13:13:02 | INFO: Blender create Mesh node Wheel • cap • recess.004
13:13:02 | INFO: Blender create Mesh node Wheel • cap • recess.005
13:13:02 | INFO: Blender create Mesh node Wheel • flag
13:13:02 | INFO: Blender create Mesh node Wheel • flag bezel
13:13:02 | INFO: Blender create Mesh node Wheel • flag bezel.001
13:13:02 | INFO: Blender create Mesh node Wheel • flag bezel.002
13:13:02 | INFO: Blender create Mesh node Wheel • flag bezel.003
13:13:02 | INFO: Blender create Mesh node Wheel • flag bezel.004
13:13:02 | INFO: Blender create Mesh node Wheel • flag bezel.005
13:13:02 | INFO: Blender create Mesh node Wheel • flag.001
13:13:02 | INFO: Blender create Mesh node Wheel • flag.002
13:13:02 | INFO: Blender create Mesh node Wheel • flag.003
13:13:02 | INFO: Blender create Mesh node Wheel • flag.004
13:13:02 | INFO: Blender create Mesh node Wheel • flag.005
13:13:02 | INFO: Blender create Mesh node Rain • cup
13:13:02 | INFO: Blender create Mesh node Rain • cup.001
13:13:02 | INFO: Blender create Mesh node Rain • cup.002
13:13:02 | INFO: Blender create Mesh node Rain • cup.003
13:13:02 | INFO: Blender create Mesh node Rain • cup.004
13:13:02 | INFO: Blender create Mesh node Rain • cup.005
13:13:02 | INFO: Blender create Mesh node Rain • cup.006
13:13:02 | INFO: Blender create Mesh node Rain • cup.007
13:13:02 | INFO: Blender create Mesh node Rain • cup.008
13:13:02 | INFO: Blender create Mesh node Rain • cup.009
13:13:02 | INFO: Blender create Mesh node Rain • cup.010
13:13:02 | INFO: Blender create Mesh node Rain • cup.011
13:13:02 | INFO: Blender create Mesh node Rain • cup.012
13:13:02 | INFO: Blender create Mesh node Rain • cup.013
13:13:02 | INFO: Blender create Mesh node Rain • cup.014
13:13:02 | INFO: Blender create Mesh node Rain • die
13:13:02 | INFO: Blender create Mesh node Rain • die.001
13:13:02 | INFO: Blender create Mesh node Rain • die.002
13:13:02 | INFO: Blender create Mesh node Rain • die.003
13:13:02 | INFO: Blender create Mesh node Rain • die.004
13:13:02 | INFO: Blender create Mesh node Rain • die.005
13:13:02 | INFO: Blender create Mesh node Rain • die.006
13:13:02 | INFO: Blender create Mesh node Rain • die.007
13:13:02 | INFO: Blender create Mesh node Rain • die.008
13:13:02 | INFO: Blender create Mesh node Rain • die.009
13:13:02 | INFO: Blender create Mesh node Rain • die.010
13:13:02 | INFO: Blender create Mesh node Rain • die.011
13:13:02 | INFO: Blender create Mesh node Rain • die.012
13:13:02 | INFO: Blender create Mesh node Rain • die.013
13:13:02 | INFO: Blender create Mesh node Rain • die.014
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.001
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.002
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.003
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.004
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.005
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.006
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.007
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.008
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.009
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.010
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.011
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.012
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.013
13:13:02 | INFO: Blender create Mesh node Rain • metallized reflector.014
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.001
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.002
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.003
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.004
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.005
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.006
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.007
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.008
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.009
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.010
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.011
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.012
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.013
13:13:02 | INFO: Blender create Mesh node Rain • ruby lens.014
13:13:02 | INFO: Blender create Mesh node 097 | 活动片贴花
13:13:02 | INFO: Blender create Mesh node 098 | DRS 活动片
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • bevel
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • bevel.001
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • bevel.002
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • bevel.003
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • bevel.004
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • bevel.005
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • hex socket
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • hex socket.001
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • hex socket.002
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • hex socket.003
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • hex socket.004
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • hex socket.005
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • recess
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • recess.001
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • recess.002
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • recess.003
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • recess.004
13:13:02 | INFO: Blender create Mesh node DRS • link fastener • recess.005
13:13:02 | INFO: Blender create Mesh node DRS • pin.001
13:13:02 | INFO: Blender create Mesh node DRS • shoulder • bevel.002
13:13:02 | INFO: Blender create Mesh node DRS • shoulder • bevel.003
13:13:02 | INFO: Blender create Mesh node DRS • shoulder • hex socket.002
13:13:02 | INFO: Blender create Mesh node DRS • shoulder • hex socket.003
13:13:02 | INFO: Blender create Mesh node DRS • shoulder • recess.002
13:13:02 | INFO: Blender create Mesh node DRS • shoulder • recess.003
13:13:02 | INFO: Blender create Mesh node Seat • tab • bevel
13:13:02 | INFO: Blender create Mesh node Seat • tab • bevel.001
13:13:02 | INFO: Blender create Mesh node Seat • tab • bevel.002
13:13:02 | INFO: Blender create Mesh node Seat • tab • bevel.003
13:13:02 | INFO: Blender create Mesh node Seat • tab • hex socket
13:13:02 | INFO: Blender create Mesh node Seat • tab • hex socket.001
13:13:02 | INFO: Blender create Mesh node Seat • tab • hex socket.002
13:13:02 | INFO: Blender create Mesh node Seat • tab • hex socket.003
13:13:02 | INFO: Blender create Mesh node Seat • tab • recess
13:13:02 | INFO: Blender create Mesh node Seat • tab • recess.001
13:13:02 | INFO: Blender create Mesh node Seat • tab • recess.002
13:13:02 | INFO: Blender create Mesh node Seat • tab • recess.003
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.001
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.002
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.003
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.004
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.005
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.006
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.007
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.008
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.009
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.010
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.011
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.012
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.013
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.014
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.015
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.016
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.017
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.018
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.019
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.020
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.021
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.022
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.023
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.024
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • bevel.025
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.001
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.002
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.003
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.004
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.005
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.006
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.007
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.008
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.009
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.010
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.011
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.012
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.013
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.014
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.015
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.016
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.017
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.018
13:13:02 | INFO: Blender create Mesh node Slot • captive pin • hex socket.019
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • hex socket.020
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • hex socket.021
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • hex socket.022
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • hex socket.023
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • hex socket.024
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • hex socket.025
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.001
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.002
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.003
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.004
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.005
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.006
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.007
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.008
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.009
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.010
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.011
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.012
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.013
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.014
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.015
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.016
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.017
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.018
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.019
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.020
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.021
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.022
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.023
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.024
13:13:03 | INFO: Blender create Mesh node Slot • captive pin • recess.025
13:13:03 | INFO: Blender create Mesh node 099 | DRS 固定限位块 C
13:13:03 | INFO: Blender create Mesh node 099 | DRS 固定限位块 L
13:13:03 | INFO: Blender create Mesh node 099 | DRS 固定限位块 R
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.001
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.002
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.003
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.004
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.005
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.006
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.007
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.008
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.009
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.010
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.011
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.012
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.013
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.014
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.015
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.016
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.017
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.018
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.019
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.020
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • bevel.021
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.001
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.002
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.003
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.004
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.005
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.006
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.007
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.008
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.009
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.010
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.011
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.012
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.013
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.014
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.015
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.016
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.017
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.018
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.019
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.020
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • hex socket.021
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.001
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.002
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.003
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.004
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.005
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.006
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.007
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.008
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.009
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.010
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.011
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.012
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.013
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.014
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.015
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.016
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.017
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.018
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.019
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.020
13:13:03 | INFO: Blender create Mesh node Suspension • keeper • recess.021
13:13:03 | INFO: Blender create Mesh node Tail • LED
13:13:03 | INFO: Blender create Mesh node Tail • LED.001
13:13:03 | INFO: Blender create Mesh node Tail • LED.002
13:13:03 | INFO: Blender create Mesh node Tail • LED.003
13:13:03 | INFO: Blender create Mesh node Tail • LED.004
13:13:03 | INFO: Blender create Mesh node Tail • LED.005
13:13:03 | INFO: Blender create Mesh node Tail • LED.006
13:13:03 | INFO: Blender create Mesh node Tail • LED.007
13:13:03 | INFO: Blender create Mesh node Tail • LED.008
13:13:03 | INFO: Blender create Mesh node Tail • LED.009
13:13:03 | INFO: Blender create Mesh node Tail • LED.010
13:13:03 | INFO: Blender create Mesh node Tail • LED.011
13:13:03 | INFO: Blender create Mesh node Tail • LED.012
13:13:03 | INFO: Blender create Mesh node Tail • LED.013
13:13:03 | INFO: Blender create Mesh node Tail • LED.014
13:13:03 | INFO: Blender create Mesh node Tail • LED.015
13:13:03 | INFO: Blender create Mesh node Tail • LED.016
13:13:03 | INFO: Blender create Mesh node Tail • LED.017
13:13:03 | INFO: Blender create Mesh node Tail • LED.018
13:13:03 | INFO: Blender create Mesh node Tail • LED.019
13:13:03 | INFO: Blender create Mesh node Tail • LED.020
13:13:03 | INFO: Blender create Mesh node Tail • LED.021
13:13:03 | INFO: Blender create Mesh node Tail • LED.022
13:13:03 | INFO: Blender create Mesh node Tail • LED.023
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.001
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.002
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.003
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.004
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.005
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.006
13:13:03 | INFO: Blender create Mesh node Tail • lock • bevel.007
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.001
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.002
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.003
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.004
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.005
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.006
13:13:03 | INFO: Blender create Mesh node Tail • lock • hex socket.007
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.001
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.002
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.003
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.004
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.005
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.006
13:13:03 | INFO: Blender create Mesh node Tail • lock • recess.007
13:13:03 | INFO: Blender create Mesh node Tail • optic
13:13:03 | INFO: Blender create Mesh node Tail • optic.001
13:13:03 | INFO: Blender create Mesh node Tail • optic.002
13:13:03 | INFO: Blender create Mesh node Tail • optic.003
13:13:03 | INFO: Blender create Mesh node Tail • optic.004
13:13:03 | INFO: Blender create Mesh node Tail • optic.005
13:13:03 | INFO: Blender create Mesh node Tail • optic.006
13:13:03 | INFO: Blender create Mesh node Tail • optic.007
13:13:03 | INFO: Blender create Mesh node Tail • optic.008
13:13:03 | INFO: Blender create Mesh node Tail • optic.009
13:13:03 | INFO: Blender create Mesh node Tail • optic.010
13:13:03 | INFO: Blender create Mesh node Tail • optic.011
13:13:03 | INFO: Blender create Mesh node Tail • optic.012
13:13:03 | INFO: Blender create Mesh node Tail • optic.013
13:13:03 | INFO: Blender create Mesh node Tail • optic.014
13:13:03 | INFO: Blender create Mesh node Tail • optic.015
13:13:03 | INFO: Blender create Mesh node Tail • optic.016
13:13:03 | INFO: Blender create Mesh node Tail • optic.017
13:13:03 | INFO: Blender create Mesh node Tail • optic.018
13:13:03 | INFO: Blender create Mesh node Tail • optic.019
13:13:03 | INFO: Blender create Mesh node Tail • optic.020
13:13:03 | INFO: Blender create Mesh node Tail • optic.021
13:13:03 | INFO: Blender create Mesh node Tail • optic.022
13:13:03 | INFO: Blender create Mesh node Tail • optic.023
13:13:03 | INFO: Blender create Mesh node Tail • reflector
13:13:03 | INFO: Blender create Mesh node Tail • reflector.001
13:13:03 | INFO: Blender create Mesh node Tail • reflector.002
13:13:03 | INFO: Blender create Mesh node Tail • reflector.003
13:13:03 | INFO: Blender create Mesh node Tail • reflector.004
13:13:03 | INFO: Blender create Mesh node Tail • reflector.005
13:13:03 | INFO: Blender create Mesh node Tail • reflector.006
13:13:03 | INFO: Blender create Mesh node Tail • reflector.007
13:13:03 | INFO: Blender create Mesh node Tail • reflector.008
13:13:03 | INFO: Blender create Mesh node Tail • reflector.009
13:13:03 | INFO: Blender create Mesh node Tail • reflector.010
13:13:03 | INFO: Blender create Mesh node Tail • reflector.011
13:13:03 | INFO: Blender create Mesh node Tail • reflector.012
13:13:03 | INFO: Blender create Mesh node Tail • reflector.013
13:13:03 | INFO: Blender create Mesh node Tail • reflector.014
13:13:03 | INFO: Blender create Mesh node Tail • reflector.015
13:13:03 | INFO: Blender create Mesh node Tail • reflector.016
13:13:03 | INFO: Blender create Mesh node Tail • reflector.017
13:13:03 | INFO: Blender create Mesh node Tail • reflector.018
13:13:03 | INFO: Blender create Mesh node Tail • reflector.019
13:13:03 | INFO: Blender create Mesh node Tail • reflector.020
13:13:03 | INFO: Blender create Mesh node Tail • reflector.021
13:13:03 | INFO: Blender create Mesh node Tail • reflector.022
13:13:04 | INFO: Blender create Mesh node Tail • reflector.023
13:13:04 | INFO: Blender create Mesh node Turbo • baffle
13:13:04 | INFO: Blender create Mesh node Turbo • Band
13:13:04 | INFO: Blender create Mesh node Turbo • Blue oxide
13:13:04 | INFO: Blender create Mesh node Turbo • Diffusion
13:13:04 | INFO: Blender create Mesh node Turbo • Inner wall
13:13:04 | INFO: Blender create Mesh node Turbo • Lip
13:13:04 | INFO: Blender create Mesh node Turbo • Straw oxide
13:13:04 | INFO: Blender create Mesh node Turnbuckle • lock
13:13:04 | INFO: Blender create Mesh node Turnbuckle • lock.001
13:13:04 | INFO: Blender create Mesh node Turnbuckle • lock.002
13:13:04 | INFO: Blender create Mesh node Turnbuckle • lock.003
13:13:04 | INFO: Blender create Mesh node Wishbone • bush
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.001
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.002
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.003
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.004
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.005
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.006
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.007
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.008
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.009
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.010
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.011
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.012
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.013
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.014
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.015
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.016
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.017
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.018
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.019
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.020
13:13:04 | INFO: Blender create Mesh node Wishbone • bush.021
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.001
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.002
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.003
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.004
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.005
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.006
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.007
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.008
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.009
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.010
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.011
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.012
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.013
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.014
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.015
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.016
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.017
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.018
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.019
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.020
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.021
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.022
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.023
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.024
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.025
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.026
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.027
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.028
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.029
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.030
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.031
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.032
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.033
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.034
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.035
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.036
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.037
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.038
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.039
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.040
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.041
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.042
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • bevel.043
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.001
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.002
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.003
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.004
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.005
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.006
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.007
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.008
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.009
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.010
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.011
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.012
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.013
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.014
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.015
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.016
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.017
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.018
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.019
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.020
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.021
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.022
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.023
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.024
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.025
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.026
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.027
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.028
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.029
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.030
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.031
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.032
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.033
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.034
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.035
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.036
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.037
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.038
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.039
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.040
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.041
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.042
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • hex socket.043
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.001
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.002
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.003
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.004
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.005
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.006
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.007
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.008
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.009
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.010
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.011
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.012
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.013
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.014
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.015
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.016
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.017
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.018
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.019
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.020
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.021
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.022
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.023
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.024
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.025
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.026
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.027
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.028
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.029
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.030
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.031
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.032
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.033
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.034
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.035
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.036
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.037
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.038
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.039
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.040
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.041
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.042
13:13:04 | INFO: Blender create Mesh node Wishbone • journal • recess.043
13:13:04 | INFO: Blender create Mesh node 087 | 转向节、轮上导流与标识
13:13:04 | INFO: Blender create Mesh node Bearing • end cover RL
13:13:04 | INFO: Blender create Mesh node Bearing • seal RL
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.016
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.017
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.018
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.019
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.020
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.021
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.022
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • bevel.023
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.016
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.017
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.018
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.019
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.020
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.021
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.022
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.023
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.016
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.017
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.018
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.019
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.020
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.021
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.022
13:13:04 | INFO: Blender create Mesh node Bearing • shoulder • recess.023
13:13:04 | INFO: Blender create Mesh node Bearing • spindle.002
13:13:05 | INFO: Blender create Mesh node Bleed • banjo.004
13:13:05 | INFO: Blender create Mesh node Bleed • banjo.005
13:13:05 | INFO: Blender create Mesh node Brake • cooling slot RL
13:13:05 | INFO: Blender create Mesh node Brake • cooling slot RL.001
13:13:05 | INFO: Blender create Mesh node Brake • cooling slot RL.002
13:13:05 | INFO: Blender create Mesh node Brake • crossover.004
13:13:05 | INFO: Blender create Mesh node Brake • crossover.005
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • bevel.012
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • bevel.013
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • bevel.014
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • bevel.015
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • bevel.016
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • bevel.017
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.012
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.013
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.014
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.015
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.016
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.017
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • recess.012
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • recess.013
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • recess.014
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • recess.015
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • recess.016
13:13:05 | INFO: Blender create Mesh node Caliper • bleed port • recess.017
13:13:05 | INFO: Blender create Mesh node Caliper • bleed.004
13:13:05 | INFO: Blender create Mesh node Caliper • bleed.005
13:13:05 | INFO: Blender create Mesh node Caliper • brake line.002
13:13:05 | INFO: Blender create Mesh node Caliper • bridge.006
13:13:05 | INFO: Blender create Mesh node Caliper • bridge.007
13:13:05 | INFO: Blender create Mesh node Caliper • bridge.008
13:13:05 | INFO: Blender create Mesh node Caliper • cap.004
13:13:05 | INFO: Blender create Mesh node Caliper • cap.005
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.016
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.017
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.018
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.019
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.020
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.021
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.022
13:13:05 | INFO: Blender create Mesh node Caliper • cooling fin.023
13:13:05 | INFO: Blender create Mesh node Caliper • ferrule.004
13:13:05 | INFO: Blender create Mesh node Caliper • ferrule.005
13:13:05 | INFO: Blender create Mesh node Caliper • machined bridge RL
13:13:05 | INFO: Blender create Mesh node Caliper • shoulder.004
13:13:05 | INFO: Blender create Mesh node Caliper • shoulder.005
13:13:05 | INFO: Blender create Mesh node Caliper • tie.004
13:13:05 | INFO: Blender create Mesh node Caliper • tie.005
13:13:05 | INFO: Blender create Mesh node Carrier • caliper lug.004
13:13:05 | INFO: Blender create Mesh node Carrier • caliper lug.005
13:13:05 | INFO: Blender create Mesh node Carrier • cross pin.004
13:13:05 | INFO: Blender create Mesh node Carrier • cross pin.005
13:13:05 | INFO: Blender create Mesh node Drum • collar lug.012
13:13:05 | INFO: Blender create Mesh node Drum • collar lug.013
13:13:05 | INFO: Blender create Mesh node Drum • collar lug.014
13:13:05 | INFO: Blender create Mesh node Drum • collar lug.015
13:13:05 | INFO: Blender create Mesh node Drum • collar lug.016
13:13:05 | INFO: Blender create Mesh node Drum • collar lug.017
13:13:05 | INFO: Blender create Mesh node Drum • return inner RL
13:13:05 | INFO: Blender create Mesh node Drum • shroud RL
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.016
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.017
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.018
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.019
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.020
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.021
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.022
13:13:05 | INFO: Blender create Mesh node Duct • backplate mounting.023
13:13:05 | INFO: Blender create Mesh node Duct • bell register RL
13:13:05 | INFO: Blender create Mesh node Duct • clamping band RL
13:13:05 | INFO: Blender create Mesh node Duct • collar • bevel.012
13:13:05 | INFO: Blender create Mesh node Duct • collar • bevel.013
13:13:05 | INFO: Blender create Mesh node Duct • collar • bevel.014
13:13:05 | INFO: Blender create Mesh node Duct • collar • bevel.015
13:13:05 | INFO: Blender create Mesh node Duct • collar • bevel.016
13:13:05 | INFO: Blender create Mesh node Duct • collar • bevel.017
13:13:05 | INFO: Blender create Mesh node Duct • collar • hex socket.012
13:13:05 | INFO: Blender create Mesh node Duct • collar • hex socket.013
13:13:05 | INFO: Blender create Mesh node Duct • collar • hex socket.014
13:13:05 | INFO: Blender create Mesh node Duct • collar • hex socket.015
13:13:05 | INFO: Blender create Mesh node Duct • collar • hex socket.016
13:13:05 | INFO: Blender create Mesh node Duct • collar • hex socket.017
13:13:05 | INFO: Blender create Mesh node Duct • collar • recess.012
13:13:05 | INFO: Blender create Mesh node Duct • collar • recess.013
13:13:05 | INFO: Blender create Mesh node Duct • collar • recess.014
13:13:05 | INFO: Blender create Mesh node Duct • collar • recess.015
13:13:05 | INFO: Blender create Mesh node Duct • collar • recess.016
13:13:05 | INFO: Blender create Mesh node Duct • collar • recess.017
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.024
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.025
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.026
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.027
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.028
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.029
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.030
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.031
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.032
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.033
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.034
13:13:05 | INFO: Blender create Mesh node Duct • latch • bevel.035
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.024
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.025
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.026
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.027
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.028
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.029
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.030
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.031
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.032
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.033
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.034
13:13:05 | INFO: Blender create Mesh node Duct • latch • hex socket.035
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.024
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.025
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.026
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.027
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.028
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.029
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.030
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.031
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.032
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.033
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.034
13:13:05 | INFO: Blender create Mesh node Duct • latch • recess.035
13:13:05 | INFO: Blender create Mesh node Friction pad.004
13:13:05 | INFO: Blender create Mesh node Friction pad.005
13:13:05 | INFO: Blender create Mesh node Piston • bevel.006
13:13:05 | INFO: Blender create Mesh node Piston • bevel.007
13:13:05 | INFO: Blender create Mesh node Piston • bevel.008
13:13:05 | INFO: Blender create Mesh node Piston • bore.024
13:13:05 | INFO: Blender create Mesh node Piston • bore.025
13:13:05 | INFO: Blender create Mesh node Piston • bore.026
13:13:05 | INFO: Blender create Mesh node Piston • bore.027
13:13:05 | INFO: Blender create Mesh node Piston • bore.028
13:13:05 | INFO: Blender create Mesh node Piston • bore.029
13:13:05 | INFO: Blender create Mesh node Piston • bore.030
13:13:05 | INFO: Blender create Mesh node Piston • bore.031
13:13:05 | INFO: Blender create Mesh node Piston • bore.032
13:13:05 | INFO: Blender create Mesh node Piston • bore.033
13:13:05 | INFO: Blender create Mesh node Piston • bore.034
13:13:05 | INFO: Blender create Mesh node Piston • bore.035
13:13:05 | INFO: Blender create Mesh node Piston • hex socket.006
13:13:05 | INFO: Blender create Mesh node Piston • hex socket.007
13:13:05 | INFO: Blender create Mesh node Piston • hex socket.008
13:13:05 | INFO: Blender create Mesh node Piston • recess.006
13:13:05 | INFO: Blender create Mesh node Piston • recess.007
13:13:05 | INFO: Blender create Mesh node Piston • recess.008
13:13:05 | INFO: Blender create Mesh node Axle • turning mark RL
13:13:05 | INFO: Blender create Mesh node Axle • turning mark RL.001
13:13:05 | INFO: Blender create Mesh node Axle • turning mark RL.002
13:13:05 | INFO: Blender create Mesh node Bell • vane.024
13:13:05 | INFO: Blender create Mesh node Bell • vane.025
13:13:05 | INFO: Blender create Mesh node Bell • vane.026
13:13:05 | INFO: Blender create Mesh node Bell • vane.027
13:13:05 | INFO: Blender create Mesh node Bell • vane.028
13:13:05 | INFO: Blender create Mesh node Bell • vane.029
13:13:05 | INFO: Blender create Mesh node Bell • vane.030
13:13:05 | INFO: Blender create Mesh node Bell • vane.031
13:13:05 | INFO: Blender create Mesh node Bell • vane.032
13:13:05 | INFO: Blender create Mesh node Bell • vane.033
13:13:05 | INFO: Blender create Mesh node Bell • vane.034
13:13:05 | INFO: Blender create Mesh node Bell • vane.035
13:13:05 | INFO: Blender create Mesh node 089 | 封闭式外罩
13:13:05 | INFO: Blender create Mesh node Bead seat • oxide RL
13:13:05 | INFO: Blender create Mesh node Bond line RL
13:13:05 | INFO: Blender create Mesh node Captive nut • witness ring RL
13:13:05 | INFO: Blender create Mesh node Carrier • reverse web RL
13:13:05 | INFO: Blender create Mesh node Centre lock • shoulder RL
13:13:05 | INFO: Blender create Mesh node Centre lock • undercut RL
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.016
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.017
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.018
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.019
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.020
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.021
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.022
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • bevel.023
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.016
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.017
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.018
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.019
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.020
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.021
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.022
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • hex socket.023
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.016
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.017
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.018
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.019
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.020
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.021
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.022
13:13:05 | INFO: Blender create Mesh node Cover • captive screw • recess.023
13:13:05 | INFO: Blender create Mesh node Disc cover • perimeter RL
13:13:05 | INFO: Blender create Mesh node Disc seal • inboard RL
13:13:05 | INFO: Blender create Mesh node Drop centre RL
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.024
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.025
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.026
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.027
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.028
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.029
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.030
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.031
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.032
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.033
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.034
13:13:05 | INFO: Blender create Mesh node Lock • drive tooth.035
13:13:05 | INFO: Blender create Mesh node Lock • locating dowel.006
13:13:05 | INFO: Blender create Mesh node Lock • locating dowel.007
13:13:05 | INFO: Blender create Mesh node Lock • locating dowel.008
13:13:05 | INFO: Blender create Mesh node Lock • locating socket.006
13:13:05 | INFO: Blender create Mesh node Lock • locating socket.007
13:13:05 | INFO: Blender create Mesh node Lock • locating socket.008
13:13:05 | INFO: Blender create Mesh node Lock • relief.024
13:13:05 | INFO: Blender create Mesh node Lock • relief.025
13:13:05 | INFO: Blender create Mesh node Lock • relief.026
13:13:05 | INFO: Blender create Mesh node Lock • relief.027
13:13:05 | INFO: Blender create Mesh node Lock • relief.028
13:13:05 | INFO: Blender create Mesh node Lock • relief.029
13:13:05 | INFO: Blender create Mesh node Lock • relief.030
13:13:05 | INFO: Blender create Mesh node Lock • relief.031
13:13:05 | INFO: Blender create Mesh node Lock • relief.032
13:13:05 | INFO: Blender create Mesh node Lock • relief.033
13:13:05 | INFO: Blender create Mesh node Lock • relief.034
13:13:05 | INFO: Blender create Mesh node Lock • relief.035
13:13:05 | INFO: Blender create Mesh node Lock • torque witness.004
13:13:05 | INFO: Blender create Mesh node Lock • torque witness.005
13:13:05 | INFO: Blender create Mesh node Machined lip RL
13:13:06 | INFO: Blender create Mesh node P Zero • tread RL
13:13:06 | INFO: Blender create Mesh node Retaining bead RL
13:13:06 | INFO: Blender create Mesh node Retention • spring clip.004
13:13:06 | INFO: Blender create Mesh node Retention • spring clip.005
13:13:06 | INFO: Blender create Mesh node Twelve point • collar RL
13:13:06 | INFO: Blender create Mesh node Tyre • mould rib RL
13:13:06 | INFO: Blender create Mesh node Tyre • mould rib RL.001
13:13:06 | INFO: Blender create Mesh node Tyre • mould rib RL.002
13:13:06 | INFO: Blender create Mesh node Tyre • mould rib RL.003
13:13:06 | INFO: Blender create Mesh node Tyre • sidewall inner RL
13:13:06 | INFO: Blender create Mesh node Tyre • sidewall outer RL
13:13:06 | INFO: Blender create Mesh node Valve • ferrule.006
13:13:06 | INFO: Blender create Mesh node Valve • ferrule.007
13:13:06 | INFO: Blender create Mesh node Valve • ferrule.008
13:13:06 | INFO: Blender create Mesh node Valve • grommet.002
13:13:06 | INFO: Blender create Mesh node Valve • hex cap.002
13:13:06 | INFO: Blender create Mesh node Valve • stem.002
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.024
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.025
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.026
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.027
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.028
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.029
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.030
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.031
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.032
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.033
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.034
13:13:06 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.035
13:13:06 | INFO: Blender create Mesh node Drive stud • foot.012
13:13:06 | INFO: Blender create Mesh node Drive stud • foot.013
13:13:06 | INFO: Blender create Mesh node Drive stud • foot.014
13:13:06 | INFO: Blender create Mesh node Drive stud • foot.015
13:13:06 | INFO: Blender create Mesh node Drive stud • foot.016
13:13:06 | INFO: Blender create Mesh node Drive stud • foot.017
13:13:06 | INFO: Blender create Mesh node Drive stud • pin.012
13:13:06 | INFO: Blender create Mesh node Drive stud • pin.013
13:13:06 | INFO: Blender create Mesh node Drive stud • pin.014
13:13:06 | INFO: Blender create Mesh node Drive stud • pin.015
13:13:06 | INFO: Blender create Mesh node Drive stud • pin.016
13:13:06 | INFO: Blender create Mesh node Drive stud • pin.017
13:13:06 | INFO: Blender create Mesh node Drive stud • socket.012
13:13:06 | INFO: Blender create Mesh node Drive stud • socket.013
13:13:06 | INFO: Blender create Mesh node Drive stud • socket.014
13:13:06 | INFO: Blender create Mesh node Drive stud • socket.015
13:13:06 | INFO: Blender create Mesh node Drive stud • socket.016
13:13:06 | INFO: Blender create Mesh node Drive stud • socket.017
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.024
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.025
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.026
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.027
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.028
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.029
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.030
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.031
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.032
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.033
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.034
13:13:06 | INFO: Blender create Mesh node Hat • drive bush.035
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.024
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.025
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.026
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.027
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.028
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.029
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.030
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.031
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.032
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.033
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.034
13:13:06 | INFO: Blender create Mesh node Hat • drive tab.035
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.024
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.025
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.026
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.027
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.028
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.029
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.030
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.031
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.032
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.033
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.034
13:13:06 | INFO: Blender create Mesh node Hat • heat shield.035
13:13:06 | INFO: Blender create Mesh node Hat • step RL
13:13:06 | INFO: Blender create Mesh node Hat • step RL.001
13:13:06 | INFO: Blender create Mesh node Hat • step RL.002
13:13:06 | INFO: Blender create Mesh node Hat • step RL.003
13:13:06 | INFO: Blender create Mesh node Hat • torx.024
13:13:06 | INFO: Blender create Mesh node Hat • torx.025
13:13:06 | INFO: Blender create Mesh node Hat • torx.026
13:13:06 | INFO: Blender create Mesh node Hat • torx.027
13:13:06 | INFO: Blender create Mesh node Hat • torx.028
13:13:06 | INFO: Blender create Mesh node Hat • torx.029
13:13:06 | INFO: Blender create Mesh node Hat • torx.030
13:13:06 | INFO: Blender create Mesh node Hat • torx.031
13:13:06 | INFO: Blender create Mesh node Hat • torx.032
13:13:06 | INFO: Blender create Mesh node Hat • torx.033
13:13:06 | INFO: Blender create Mesh node Hat • torx.034
13:13:06 | INFO: Blender create Mesh node Hat • torx.035
13:13:06 | INFO: Blender create Mesh node Hub • helical thread RL
13:13:06 | INFO: Blender create Mesh node Hub • serration.032
13:13:06 | INFO: Blender create Mesh node Hub • serration.033
13:13:06 | INFO: Blender create Mesh node Hub • serration.034
13:13:06 | INFO: Blender create Mesh node Hub • serration.035
13:13:06 | INFO: Blender create Mesh node Hub • serration.036
13:13:06 | INFO: Blender create Mesh node Hub • serration.037
13:13:06 | INFO: Blender create Mesh node Hub • serration.038
13:13:06 | INFO: Blender create Mesh node Hub • serration.039
13:13:06 | INFO: Blender create Mesh node Hub • serration.040
13:13:06 | INFO: Blender create Mesh node Hub • serration.041
13:13:06 | INFO: Blender create Mesh node Hub • serration.042
13:13:06 | INFO: Blender create Mesh node Hub • serration.043
13:13:06 | INFO: Blender create Mesh node Hub • serration.044
13:13:06 | INFO: Blender create Mesh node Hub • serration.045
13:13:06 | INFO: Blender create Mesh node Hub • serration.046
13:13:06 | INFO: Blender create Mesh node Hub • serration.047
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.024
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.025
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.026
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.027
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.028
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.029
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.030
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.031
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.032
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.033
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.034
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • bevel.035
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.024
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.025
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.026
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.027
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.028
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.029
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.030
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.031
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.032
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.033
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.034
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • hex socket.035
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.024
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.025
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.026
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.027
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.028
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.029
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.030
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.031
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.032
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.033
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.034
13:13:06 | INFO: Blender create Mesh node Rotor bobbin • recess.035
13:13:06 | INFO: Blender create Mesh node Rotor • bell RL
13:13:06 | INFO: Blender create Mesh node Rotor • curved cooling vanes RL
13:13:06 | INFO: Blender create Mesh node Rotor • friction ring RL
13:13:06 | INFO: Blender create Mesh node Rotor • friction ring RL.001
13:13:06 | INFO: Blender create Mesh node Rotor • swept edge RL
13:13:06 | INFO: Blender create Mesh node Rotor • swept edge RL.001
13:13:06 | INFO: Blender create Mesh node Rotor • swept edge RL.002
13:13:06 | INFO: Blender create Mesh node Rotor • swept edge RL.003
13:13:06 | INFO: Blender create Mesh node Rotor • swept edge RL.004
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.001
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.002
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.003
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.004
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.005
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.006
13:13:06 | INFO: Blender create Mesh node Rotor • swept groove RL.007
13:13:06 | INFO: Blender create Mesh node Spindle • recess.002
13:13:06 | INFO: Blender create Mesh node Splined tube RL
13:13:06 | INFO: Blender create Mesh node Spring • retainer.006
13:13:06 | INFO: Blender create Mesh node Spring • retainer.007
13:13:06 | INFO: Blender create Mesh node Spring • retainer.008
13:13:06 | INFO: Blender create Mesh node Upright • bearing carrier RL
13:13:06 | INFO: Blender create Mesh node Upright • socket • bevel.004
13:13:06 | INFO: Blender create Mesh node Upright • socket • bevel.005
13:13:06 | INFO: Blender create Mesh node Upright • socket • hex socket.004
13:13:06 | INFO: Blender create Mesh node Upright • socket • hex socket.005
13:13:06 | INFO: Blender create Mesh node Upright • socket • recess.004
13:13:06 | INFO: Blender create Mesh node Upright • socket • recess.005
13:13:06 | INFO: Blender create Mesh node Upright • web.016
13:13:06 | INFO: Blender create Mesh node Upright • web.017
13:13:06 | INFO: Blender create Mesh node Upright • web.018
13:13:06 | INFO: Blender create Mesh node Upright • web.019
13:13:06 | INFO: Blender create Mesh node Upright • web.020
13:13:06 | INFO: Blender create Mesh node Upright • web.021
13:13:06 | INFO: Blender create Mesh node Upright • web.022
13:13:06 | INFO: Blender create Mesh node Upright • web.023
13:13:06 | INFO: Blender create Mesh node 068 | 转向节、轮上导流与标识
13:13:06 | INFO: Blender create Mesh node Bearing • end cover RR
13:13:06 | INFO: Blender create Mesh node Bearing • seal RR
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.024
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.025
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.026
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.027
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.028
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.029
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.030
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • bevel.031
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.024
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.025
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.026
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.027
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.028
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.029
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.030
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.031
13:13:06 | INFO: Blender create Mesh node Bearing • shoulder • recess.024
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.025
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.026
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.027
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.028
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.029
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.030
13:13:07 | INFO: Blender create Mesh node Bearing • shoulder • recess.031
13:13:07 | INFO: Blender create Mesh node Bearing • spindle.003
13:13:07 | INFO: Blender create Mesh node Bleed • banjo.006
13:13:07 | INFO: Blender create Mesh node Bleed • banjo.007
13:13:07 | INFO: Blender create Mesh node Brake • cooling slot RR
13:13:07 | INFO: Blender create Mesh node Brake • cooling slot RR.001
13:13:07 | INFO: Blender create Mesh node Brake • cooling slot RR.002
13:13:07 | INFO: Blender create Mesh node Brake • crossover.006
13:13:07 | INFO: Blender create Mesh node Brake • crossover.007
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • bevel.018
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • bevel.019
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • bevel.020
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • bevel.021
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • bevel.022
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • bevel.023
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.018
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.019
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.020
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.021
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.022
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.023
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • recess.018
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • recess.019
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • recess.020
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • recess.021
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • recess.022
13:13:07 | INFO: Blender create Mesh node Caliper • bleed port • recess.023
13:13:07 | INFO: Blender create Mesh node Caliper • bleed.006
13:13:07 | INFO: Blender create Mesh node Caliper • bleed.007
13:13:07 | INFO: Blender create Mesh node Caliper • brake line.003
13:13:07 | INFO: Blender create Mesh node Caliper • bridge.009
13:13:07 | INFO: Blender create Mesh node Caliper • bridge.010
13:13:07 | INFO: Blender create Mesh node Caliper • bridge.011
13:13:07 | INFO: Blender create Mesh node Caliper • cap.006
13:13:07 | INFO: Blender create Mesh node Caliper • cap.007
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.024
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.025
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.026
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.027
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.028
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.029
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.030
13:13:07 | INFO: Blender create Mesh node Caliper • cooling fin.031
13:13:07 | INFO: Blender create Mesh node Caliper • ferrule.006
13:13:07 | INFO: Blender create Mesh node Caliper • ferrule.007
13:13:07 | INFO: Blender create Mesh node Caliper • machined bridge RR
13:13:07 | INFO: Blender create Mesh node Caliper • shoulder.006
13:13:07 | INFO: Blender create Mesh node Caliper • shoulder.007
13:13:07 | INFO: Blender create Mesh node Caliper • tie.006
13:13:07 | INFO: Blender create Mesh node Caliper • tie.007
13:13:07 | INFO: Blender create Mesh node Carrier • caliper lug.006
13:13:07 | INFO: Blender create Mesh node Carrier • caliper lug.007
13:13:07 | INFO: Blender create Mesh node Carrier • cross pin.006
13:13:07 | INFO: Blender create Mesh node Carrier • cross pin.007
13:13:07 | INFO: Blender create Mesh node Drum • collar lug.018
13:13:07 | INFO: Blender create Mesh node Drum • collar lug.019
13:13:07 | INFO: Blender create Mesh node Drum • collar lug.020
13:13:07 | INFO: Blender create Mesh node Drum • collar lug.021
13:13:07 | INFO: Blender create Mesh node Drum • collar lug.022
13:13:07 | INFO: Blender create Mesh node Drum • collar lug.023
13:13:07 | INFO: Blender create Mesh node Drum • return inner RR
13:13:07 | INFO: Blender create Mesh node Drum • shroud RR
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.024
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.025
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.026
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.027
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.028
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.029
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.030
13:13:07 | INFO: Blender create Mesh node Duct • backplate mounting.031
13:13:07 | INFO: Blender create Mesh node Duct • bell register RR
13:13:07 | INFO: Blender create Mesh node Duct • clamping band RR
13:13:07 | INFO: Blender create Mesh node Duct • collar • bevel.018
13:13:07 | INFO: Blender create Mesh node Duct • collar • bevel.019
13:13:07 | INFO: Blender create Mesh node Duct • collar • bevel.020
13:13:07 | INFO: Blender create Mesh node Duct • collar • bevel.021
13:13:07 | INFO: Blender create Mesh node Duct • collar • bevel.022
13:13:07 | INFO: Blender create Mesh node Duct • collar • bevel.023
13:13:07 | INFO: Blender create Mesh node Duct • collar • hex socket.018
13:13:07 | INFO: Blender create Mesh node Duct • collar • hex socket.019
13:13:07 | INFO: Blender create Mesh node Duct • collar • hex socket.020
13:13:07 | INFO: Blender create Mesh node Duct • collar • hex socket.021
13:13:07 | INFO: Blender create Mesh node Duct • collar • hex socket.022
13:13:07 | INFO: Blender create Mesh node Duct • collar • hex socket.023
13:13:07 | INFO: Blender create Mesh node Duct • collar • recess.018
13:13:07 | INFO: Blender create Mesh node Duct • collar • recess.019
13:13:07 | INFO: Blender create Mesh node Duct • collar • recess.020
13:13:07 | INFO: Blender create Mesh node Duct • collar • recess.021
13:13:07 | INFO: Blender create Mesh node Duct • collar • recess.022
13:13:07 | INFO: Blender create Mesh node Duct • collar • recess.023
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.036
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.037
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.038
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.039
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.040
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.041
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.042
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.043
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.044
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.045
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.046
13:13:07 | INFO: Blender create Mesh node Duct • latch • bevel.047
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.036
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.037
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.038
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.039
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.040
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.041
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.042
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.043
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.044
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.045
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.046
13:13:07 | INFO: Blender create Mesh node Duct • latch • hex socket.047
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.036
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.037
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.038
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.039
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.040
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.041
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.042
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.043
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.044
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.045
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.046
13:13:07 | INFO: Blender create Mesh node Duct • latch • recess.047
13:13:07 | INFO: Blender create Mesh node Friction pad.006
13:13:07 | INFO: Blender create Mesh node Friction pad.007
13:13:07 | INFO: Blender create Mesh node Piston • bevel.009
13:13:07 | INFO: Blender create Mesh node Piston • bevel.010
13:13:07 | INFO: Blender create Mesh node Piston • bevel.011
13:13:07 | INFO: Blender create Mesh node Piston • bore.036
13:13:07 | INFO: Blender create Mesh node Piston • bore.037
13:13:07 | INFO: Blender create Mesh node Piston • bore.038
13:13:07 | INFO: Blender create Mesh node Piston • bore.039
13:13:07 | INFO: Blender create Mesh node Piston • bore.040
13:13:07 | INFO: Blender create Mesh node Piston • bore.041
13:13:07 | INFO: Blender create Mesh node Piston • bore.042
13:13:07 | INFO: Blender create Mesh node Piston • bore.043
13:13:07 | INFO: Blender create Mesh node Piston • bore.044
13:13:07 | INFO: Blender create Mesh node Piston • bore.045
13:13:07 | INFO: Blender create Mesh node Piston • bore.046
13:13:07 | INFO: Blender create Mesh node Piston • bore.047
13:13:07 | INFO: Blender create Mesh node Piston • hex socket.009
13:13:07 | INFO: Blender create Mesh node Piston • hex socket.010
13:13:07 | INFO: Blender create Mesh node Piston • hex socket.011
13:13:07 | INFO: Blender create Mesh node Piston • recess.009
13:13:07 | INFO: Blender create Mesh node Piston • recess.010
13:13:07 | INFO: Blender create Mesh node Piston • recess.011
13:13:07 | INFO: Blender create Mesh node Axle • turning mark RR
13:13:07 | INFO: Blender create Mesh node Axle • turning mark RR.001
13:13:07 | INFO: Blender create Mesh node Axle • turning mark RR.002
13:13:07 | INFO: Blender create Mesh node Bell • vane.036
13:13:07 | INFO: Blender create Mesh node Bell • vane.037
13:13:07 | INFO: Blender create Mesh node Bell • vane.038
13:13:07 | INFO: Blender create Mesh node Bell • vane.039
13:13:07 | INFO: Blender create Mesh node Bell • vane.040
13:13:07 | INFO: Blender create Mesh node Bell • vane.041
13:13:07 | INFO: Blender create Mesh node Bell • vane.042
13:13:07 | INFO: Blender create Mesh node Bell • vane.043
13:13:07 | INFO: Blender create Mesh node Bell • vane.044
13:13:07 | INFO: Blender create Mesh node Bell • vane.045
13:13:07 | INFO: Blender create Mesh node Bell • vane.046
13:13:07 | INFO: Blender create Mesh node Bell • vane.047
13:13:07 | INFO: Blender create Mesh node 070 | 封闭式外罩
13:13:07 | INFO: Blender create Mesh node Bead seat • oxide RR
13:13:07 | INFO: Blender create Mesh node Bond line RR
13:13:07 | INFO: Blender create Mesh node Captive nut • witness ring RR
13:13:07 | INFO: Blender create Mesh node Carrier • reverse web RR
13:13:07 | INFO: Blender create Mesh node Centre lock • shoulder RR
13:13:07 | INFO: Blender create Mesh node Centre lock • undercut RR
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.024
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.025
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.026
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.027
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.028
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.029
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.030
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • bevel.031
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.024
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.025
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.026
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.027
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.028
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.029
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.030
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • hex socket.031
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.024
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.025
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.026
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.027
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.028
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.029
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.030
13:13:07 | INFO: Blender create Mesh node Cover • captive screw • recess.031
13:13:07 | INFO: Blender create Mesh node Disc cover • perimeter RR
13:13:07 | INFO: Blender create Mesh node Disc seal • inboard RR
13:13:07 | INFO: Blender create Mesh node Drop centre RR
13:13:07 | INFO: Blender create Mesh node Lock • drive tooth.036
13:13:07 | INFO: Blender create Mesh node Lock • drive tooth.037
13:13:07 | INFO: Blender create Mesh node Lock • drive tooth.038
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.039
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.040
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.041
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.042
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.043
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.044
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.045
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.046
13:13:08 | INFO: Blender create Mesh node Lock • drive tooth.047
13:13:08 | INFO: Blender create Mesh node Lock • locating dowel.009
13:13:08 | INFO: Blender create Mesh node Lock • locating dowel.010
13:13:08 | INFO: Blender create Mesh node Lock • locating dowel.011
13:13:08 | INFO: Blender create Mesh node Lock • locating socket.009
13:13:08 | INFO: Blender create Mesh node Lock • locating socket.010
13:13:08 | INFO: Blender create Mesh node Lock • locating socket.011
13:13:08 | INFO: Blender create Mesh node Lock • relief.036
13:13:08 | INFO: Blender create Mesh node Lock • relief.037
13:13:08 | INFO: Blender create Mesh node Lock • relief.038
13:13:08 | INFO: Blender create Mesh node Lock • relief.039
13:13:08 | INFO: Blender create Mesh node Lock • relief.040
13:13:08 | INFO: Blender create Mesh node Lock • relief.041
13:13:08 | INFO: Blender create Mesh node Lock • relief.042
13:13:08 | INFO: Blender create Mesh node Lock • relief.043
13:13:08 | INFO: Blender create Mesh node Lock • relief.044
13:13:08 | INFO: Blender create Mesh node Lock • relief.045
13:13:08 | INFO: Blender create Mesh node Lock • relief.046
13:13:08 | INFO: Blender create Mesh node Lock • relief.047
13:13:08 | INFO: Blender create Mesh node Lock • torque witness.006
13:13:08 | INFO: Blender create Mesh node Lock • torque witness.007
13:13:08 | INFO: Blender create Mesh node Machined lip RR
13:13:08 | INFO: Blender create Mesh node P Zero • tread RR
13:13:08 | INFO: Blender create Mesh node Retaining bead RR
13:13:08 | INFO: Blender create Mesh node Retention • spring clip.006
13:13:08 | INFO: Blender create Mesh node Retention • spring clip.007
13:13:08 | INFO: Blender create Mesh node Twelve point • collar RR
13:13:08 | INFO: Blender create Mesh node Tyre • mould rib RR
13:13:08 | INFO: Blender create Mesh node Tyre • mould rib RR.001
13:13:08 | INFO: Blender create Mesh node Tyre • mould rib RR.002
13:13:08 | INFO: Blender create Mesh node Tyre • mould rib RR.003
13:13:08 | INFO: Blender create Mesh node Tyre • sidewall inner RR
13:13:08 | INFO: Blender create Mesh node Tyre • sidewall outer RR
13:13:08 | INFO: Blender create Mesh node Valve • ferrule.009
13:13:08 | INFO: Blender create Mesh node Valve • ferrule.010
13:13:08 | INFO: Blender create Mesh node Valve • ferrule.011
13:13:08 | INFO: Blender create Mesh node Valve • grommet.003
13:13:08 | INFO: Blender create Mesh node Valve • hex cap.003
13:13:08 | INFO: Blender create Mesh node Valve • stem.003
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.036
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.037
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.038
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.039
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.040
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.041
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.042
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.043
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.044
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.045
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.046
13:13:08 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.047
13:13:08 | INFO: Blender create Mesh node Drive stud • foot.018
13:13:08 | INFO: Blender create Mesh node Drive stud • foot.019
13:13:08 | INFO: Blender create Mesh node Drive stud • foot.020
13:13:08 | INFO: Blender create Mesh node Drive stud • foot.021
13:13:08 | INFO: Blender create Mesh node Drive stud • foot.022
13:13:08 | INFO: Blender create Mesh node Drive stud • foot.023
13:13:08 | INFO: Blender create Mesh node Drive stud • pin.018
13:13:08 | INFO: Blender create Mesh node Drive stud • pin.019
13:13:08 | INFO: Blender create Mesh node Drive stud • pin.020
13:13:08 | INFO: Blender create Mesh node Drive stud • pin.021
13:13:08 | INFO: Blender create Mesh node Drive stud • pin.022
13:13:08 | INFO: Blender create Mesh node Drive stud • pin.023
13:13:08 | INFO: Blender create Mesh node Drive stud • socket.018
13:13:08 | INFO: Blender create Mesh node Drive stud • socket.019
13:13:08 | INFO: Blender create Mesh node Drive stud • socket.020
13:13:08 | INFO: Blender create Mesh node Drive stud • socket.021
13:13:08 | INFO: Blender create Mesh node Drive stud • socket.022
13:13:08 | INFO: Blender create Mesh node Drive stud • socket.023
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.036
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.037
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.038
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.039
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.040
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.041
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.042
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.043
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.044
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.045
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.046
13:13:08 | INFO: Blender create Mesh node Hat • drive bush.047
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.036
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.037
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.038
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.039
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.040
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.041
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.042
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.043
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.044
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.045
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.046
13:13:08 | INFO: Blender create Mesh node Hat • drive tab.047
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.036
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.037
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.038
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.039
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.040
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.041
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.042
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.043
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.044
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.045
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.046
13:13:08 | INFO: Blender create Mesh node Hat • heat shield.047
13:13:08 | INFO: Blender create Mesh node Hat • step RR
13:13:08 | INFO: Blender create Mesh node Hat • step RR.001
13:13:08 | INFO: Blender create Mesh node Hat • step RR.002
13:13:08 | INFO: Blender create Mesh node Hat • step RR.003
13:13:08 | INFO: Blender create Mesh node Hat • torx.036
13:13:08 | INFO: Blender create Mesh node Hat • torx.037
13:13:08 | INFO: Blender create Mesh node Hat • torx.038
13:13:08 | INFO: Blender create Mesh node Hat • torx.039
13:13:08 | INFO: Blender create Mesh node Hat • torx.040
13:13:08 | INFO: Blender create Mesh node Hat • torx.041
13:13:08 | INFO: Blender create Mesh node Hat • torx.042
13:13:08 | INFO: Blender create Mesh node Hat • torx.043
13:13:08 | INFO: Blender create Mesh node Hat • torx.044
13:13:08 | INFO: Blender create Mesh node Hat • torx.045
13:13:08 | INFO: Blender create Mesh node Hat • torx.046
13:13:08 | INFO: Blender create Mesh node Hat • torx.047
13:13:08 | INFO: Blender create Mesh node Hub • helical thread RR
13:13:08 | INFO: Blender create Mesh node Hub • serration.048
13:13:08 | INFO: Blender create Mesh node Hub • serration.049
13:13:08 | INFO: Blender create Mesh node Hub • serration.050
13:13:08 | INFO: Blender create Mesh node Hub • serration.051
13:13:08 | INFO: Blender create Mesh node Hub • serration.052
13:13:08 | INFO: Blender create Mesh node Hub • serration.053
13:13:08 | INFO: Blender create Mesh node Hub • serration.054
13:13:08 | INFO: Blender create Mesh node Hub • serration.055
13:13:08 | INFO: Blender create Mesh node Hub • serration.056
13:13:08 | INFO: Blender create Mesh node Hub • serration.057
13:13:08 | INFO: Blender create Mesh node Hub • serration.058
13:13:08 | INFO: Blender create Mesh node Hub • serration.059
13:13:08 | INFO: Blender create Mesh node Hub • serration.060
13:13:08 | INFO: Blender create Mesh node Hub • serration.061
13:13:08 | INFO: Blender create Mesh node Hub • serration.062
13:13:08 | INFO: Blender create Mesh node Hub • serration.063
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.036
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.037
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.038
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.039
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.040
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.041
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.042
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.043
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.044
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.045
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.046
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • bevel.047
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.036
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.037
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.038
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.039
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.040
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.041
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.042
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.043
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.044
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.045
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.046
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • hex socket.047
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.036
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.037
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.038
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.039
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.040
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.041
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.042
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.043
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.044
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.045
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.046
13:13:08 | INFO: Blender create Mesh node Rotor bobbin • recess.047
13:13:08 | INFO: Blender create Mesh node Rotor • bell RR
13:13:08 | INFO: Blender create Mesh node Rotor • curved cooling vanes RR
13:13:08 | INFO: Blender create Mesh node Rotor • friction ring RR
13:13:08 | INFO: Blender create Mesh node Rotor • friction ring RR.001
13:13:08 | INFO: Blender create Mesh node Rotor • swept edge RR
13:13:08 | INFO: Blender create Mesh node Rotor • swept edge RR.001
13:13:08 | INFO: Blender create Mesh node Rotor • swept edge RR.002
13:13:08 | INFO: Blender create Mesh node Rotor • swept edge RR.003
13:13:08 | INFO: Blender create Mesh node Rotor • swept edge RR.004
13:13:08 | INFO: Blender create Mesh node Rotor • swept groove RR
13:13:08 | INFO: Blender create Mesh node Rotor • swept groove RR.001
13:13:08 | INFO: Blender create Mesh node Rotor • swept groove RR.002
13:13:09 | INFO: Blender create Mesh node Rotor • swept groove RR.003
13:13:09 | INFO: Blender create Mesh node Rotor • swept groove RR.004
13:13:09 | INFO: Blender create Mesh node Rotor • swept groove RR.005
13:13:09 | INFO: Blender create Mesh node Rotor • swept groove RR.006
13:13:09 | INFO: Blender create Mesh node Rotor • swept groove RR.007
13:13:09 | INFO: Blender create Mesh node Spindle • recess.003
13:13:09 | INFO: Blender create Mesh node Splined tube RR
13:13:09 | INFO: Blender create Mesh node Spring • retainer.009
13:13:09 | INFO: Blender create Mesh node Spring • retainer.010
13:13:09 | INFO: Blender create Mesh node Spring • retainer.011
13:13:09 | INFO: Blender create Mesh node Upright • bearing carrier RR
13:13:09 | INFO: Blender create Mesh node Upright • socket • bevel.006
13:13:09 | INFO: Blender create Mesh node Upright • socket • bevel.007
13:13:09 | INFO: Blender create Mesh node Upright • socket • hex socket.006
13:13:09 | INFO: Blender create Mesh node Upright • socket • hex socket.007
13:13:09 | INFO: Blender create Mesh node Upright • socket • recess.006
13:13:09 | INFO: Blender create Mesh node Upright • socket • recess.007
13:13:09 | INFO: Blender create Mesh node Upright • web.024
13:13:09 | INFO: Blender create Mesh node Upright • web.025
13:13:09 | INFO: Blender create Mesh node Upright • web.026
13:13:09 | INFO: Blender create Mesh node Upright • web.027
13:13:09 | INFO: Blender create Mesh node Upright • web.028
13:13:09 | INFO: Blender create Mesh node Upright • web.029
13:13:09 | INFO: Blender create Mesh node Upright • web.030
13:13:09 | INFO: Blender create Mesh node Upright • web.031
13:13:09 | INFO: Blender create Mesh node 051 | 转向节、轮上导流与标识
13:13:09 | INFO: Blender create Mesh node 052 | 转向节、轮上导流与标识
13:13:09 | INFO: Blender create Mesh node 053 | 转向节、轮上导流与标识
13:13:09 | INFO: Blender create Mesh node Bearing • end cover FL
13:13:09 | INFO: Blender create Mesh node Bearing • seal FL
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.001
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.002
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.003
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.004
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.005
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.006
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • bevel.007
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.001
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.002
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.003
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.004
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.005
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.006
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.007
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.001
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.002
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.003
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.004
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.005
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.006
13:13:09 | INFO: Blender create Mesh node Bearing • shoulder • recess.007
13:13:09 | INFO: Blender create Mesh node Bearing • spindle
13:13:09 | INFO: Blender create Mesh node Bleed • banjo
13:13:09 | INFO: Blender create Mesh node Bleed • banjo.001
13:13:09 | INFO: Blender create Mesh node Brake • cooling slot FL
13:13:09 | INFO: Blender create Mesh node Brake • cooling slot FL.001
13:13:09 | INFO: Blender create Mesh node Brake • cooling slot FL.002
13:13:09 | INFO: Blender create Mesh node Brake • crossover
13:13:09 | INFO: Blender create Mesh node Brake • crossover.001
13:13:09 | INFO: Blender create Mesh node Caliper • bleed
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • bevel
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • bevel.001
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • bevel.002
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • bevel.003
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • bevel.004
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • bevel.005
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • hex socket
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.001
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.002
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.003
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.004
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.005
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • recess
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • recess.001
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • recess.002
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • recess.003
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • recess.004
13:13:09 | INFO: Blender create Mesh node Caliper • bleed port • recess.005
13:13:09 | INFO: Blender create Mesh node Caliper • bleed.001
13:13:09 | INFO: Blender create Mesh node Caliper • brake line
13:13:09 | INFO: Blender create Mesh node Caliper • bridge
13:13:09 | INFO: Blender create Mesh node Caliper • bridge.001
13:13:09 | INFO: Blender create Mesh node Caliper • bridge.002
13:13:09 | INFO: Blender create Mesh node Caliper • cap
13:13:09 | INFO: Blender create Mesh node Caliper • cap.001
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.001
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.002
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.003
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.004
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.005
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.006
13:13:09 | INFO: Blender create Mesh node Caliper • cooling fin.007
13:13:09 | INFO: Blender create Mesh node Caliper • ferrule
13:13:09 | INFO: Blender create Mesh node Caliper • ferrule.001
13:13:09 | INFO: Blender create Mesh node Caliper • machined bridge FL
13:13:09 | INFO: Blender create Mesh node Caliper • shoulder
13:13:09 | INFO: Blender create Mesh node Caliper • shoulder.001
13:13:09 | INFO: Blender create Mesh node Caliper • tie
13:13:09 | INFO: Blender create Mesh node Caliper • tie.001
13:13:09 | INFO: Blender create Mesh node Carrier • caliper lug
13:13:09 | INFO: Blender create Mesh node Carrier • caliper lug.001
13:13:09 | INFO: Blender create Mesh node Carrier • cross pin
13:13:09 | INFO: Blender create Mesh node Carrier • cross pin.001
13:13:09 | INFO: Blender create Mesh node Drum • collar lug
13:13:09 | INFO: Blender create Mesh node Drum • collar lug.001
13:13:09 | INFO: Blender create Mesh node Drum • collar lug.002
13:13:09 | INFO: Blender create Mesh node Drum • collar lug.003
13:13:09 | INFO: Blender create Mesh node Drum • collar lug.004
13:13:09 | INFO: Blender create Mesh node Drum • collar lug.005
13:13:09 | INFO: Blender create Mesh node Drum • return inner FL
13:13:09 | INFO: Blender create Mesh node Drum • shroud FL
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.001
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.002
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.003
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.004
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.005
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.006
13:13:09 | INFO: Blender create Mesh node Duct • backplate mounting.007
13:13:09 | INFO: Blender create Mesh node Duct • bell register FL
13:13:09 | INFO: Blender create Mesh node Duct • clamping band FL
13:13:09 | INFO: Blender create Mesh node Duct • collar • bevel
13:13:09 | INFO: Blender create Mesh node Duct • collar • bevel.001
13:13:09 | INFO: Blender create Mesh node Duct • collar • bevel.002
13:13:09 | INFO: Blender create Mesh node Duct • collar • bevel.003
13:13:09 | INFO: Blender create Mesh node Duct • collar • bevel.004
13:13:09 | INFO: Blender create Mesh node Duct • collar • bevel.005
13:13:09 | INFO: Blender create Mesh node Duct • collar • hex socket
13:13:09 | INFO: Blender create Mesh node Duct • collar • hex socket.001
13:13:09 | INFO: Blender create Mesh node Duct • collar • hex socket.002
13:13:09 | INFO: Blender create Mesh node Duct • collar • hex socket.003
13:13:09 | INFO: Blender create Mesh node Duct • collar • hex socket.004
13:13:09 | INFO: Blender create Mesh node Duct • collar • hex socket.005
13:13:09 | INFO: Blender create Mesh node Duct • collar • recess
13:13:09 | INFO: Blender create Mesh node Duct • collar • recess.001
13:13:09 | INFO: Blender create Mesh node Duct • collar • recess.002
13:13:09 | INFO: Blender create Mesh node Duct • collar • recess.003
13:13:09 | INFO: Blender create Mesh node Duct • collar • recess.004
13:13:09 | INFO: Blender create Mesh node Duct • collar • recess.005
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.001
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.002
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.003
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.004
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.005
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.006
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.007
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.008
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.009
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.010
13:13:09 | INFO: Blender create Mesh node Duct • latch • bevel.011
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.001
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.002
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.003
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.004
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.005
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.006
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.007
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.008
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.009
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.010
13:13:09 | INFO: Blender create Mesh node Duct • latch • hex socket.011
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.001
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.002
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.003
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.004
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.005
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.006
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.007
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.008
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.009
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.010
13:13:09 | INFO: Blender create Mesh node Duct • latch • recess.011
13:13:09 | INFO: Blender create Mesh node Friction pad
13:13:09 | INFO: Blender create Mesh node Friction pad.001
13:13:09 | INFO: Blender create Mesh node Piston • bevel
13:13:09 | INFO: Blender create Mesh node Piston • bevel.001
13:13:09 | INFO: Blender create Mesh node Piston • bevel.002
13:13:09 | INFO: Blender create Mesh node Piston • bore
13:13:09 | INFO: Blender create Mesh node Piston • bore.001
13:13:09 | INFO: Blender create Mesh node Piston • bore.002
13:13:09 | INFO: Blender create Mesh node Piston • bore.003
13:13:09 | INFO: Blender create Mesh node Piston • bore.004
13:13:09 | INFO: Blender create Mesh node Piston • bore.005
13:13:09 | INFO: Blender create Mesh node Piston • bore.006
13:13:09 | INFO: Blender create Mesh node Piston • bore.007
13:13:10 | INFO: Blender create Mesh node Piston • bore.008
13:13:10 | INFO: Blender create Mesh node Piston • bore.009
13:13:10 | INFO: Blender create Mesh node Piston • bore.010
13:13:10 | INFO: Blender create Mesh node Piston • bore.011
13:13:10 | INFO: Blender create Mesh node Piston • hex socket
13:13:10 | INFO: Blender create Mesh node Piston • hex socket.001
13:13:10 | INFO: Blender create Mesh node Piston • hex socket.002
13:13:10 | INFO: Blender create Mesh node Piston • recess
13:13:10 | INFO: Blender create Mesh node Piston • recess.001
13:13:10 | INFO: Blender create Mesh node Piston • recess.002
13:13:10 | INFO: Blender create Mesh node Axle • turning mark FL
13:13:10 | INFO: Blender create Mesh node Axle • turning mark FL.001
13:13:10 | INFO: Blender create Mesh node Axle • turning mark FL.002
13:13:10 | INFO: Blender create Mesh node Bell • vane
13:13:10 | INFO: Blender create Mesh node Bell • vane.001
13:13:10 | INFO: Blender create Mesh node Bell • vane.002
13:13:10 | INFO: Blender create Mesh node Bell • vane.003
13:13:10 | INFO: Blender create Mesh node Bell • vane.004
13:13:10 | INFO: Blender create Mesh node Bell • vane.005
13:13:10 | INFO: Blender create Mesh node Bell • vane.006
13:13:10 | INFO: Blender create Mesh node Bell • vane.007
13:13:10 | INFO: Blender create Mesh node Bell • vane.008
13:13:10 | INFO: Blender create Mesh node Bell • vane.009
13:13:10 | INFO: Blender create Mesh node Bell • vane.010
13:13:10 | INFO: Blender create Mesh node Bell • vane.011
13:13:10 | INFO: Blender create Mesh node 055 | 封闭式外罩
13:13:10 | INFO: Blender create Mesh node Bead seat • oxide FL
13:13:10 | INFO: Blender create Mesh node Bond line FL
13:13:10 | INFO: Blender create Mesh node Captive nut • witness ring FL
13:13:10 | INFO: Blender create Mesh node Carrier • reverse web FL
13:13:10 | INFO: Blender create Mesh node Centre lock • shoulder FL
13:13:10 | INFO: Blender create Mesh node Centre lock • undercut FL
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.001
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.002
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.003
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.004
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.005
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.006
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • bevel.007
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.001
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.002
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.003
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.004
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.005
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.006
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • hex socket.007
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.001
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.002
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.003
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.004
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.005
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.006
13:13:10 | INFO: Blender create Mesh node Cover • captive screw • recess.007
13:13:10 | INFO: Blender create Mesh node Disc cover • perimeter FL
13:13:10 | INFO: Blender create Mesh node Disc seal • inboard FL
13:13:10 | INFO: Blender create Mesh node Drop centre FL
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.001
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.002
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.003
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.004
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.005
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.006
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.007
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.008
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.009
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.010
13:13:10 | INFO: Blender create Mesh node Lock • drive tooth.011
13:13:10 | INFO: Blender create Mesh node Lock • locating dowel
13:13:10 | INFO: Blender create Mesh node Lock • locating dowel.001
13:13:10 | INFO: Blender create Mesh node Lock • locating dowel.002
13:13:10 | INFO: Blender create Mesh node Lock • locating socket
13:13:10 | INFO: Blender create Mesh node Lock • locating socket.001
13:13:10 | INFO: Blender create Mesh node Lock • locating socket.002
13:13:10 | INFO: Blender create Mesh node Lock • relief
13:13:10 | INFO: Blender create Mesh node Lock • relief.001
13:13:10 | INFO: Blender create Mesh node Lock • relief.002
13:13:10 | INFO: Blender create Mesh node Lock • relief.003
13:13:10 | INFO: Blender create Mesh node Lock • relief.004
13:13:10 | INFO: Blender create Mesh node Lock • relief.005
13:13:10 | INFO: Blender create Mesh node Lock • relief.006
13:13:10 | INFO: Blender create Mesh node Lock • relief.007
13:13:10 | INFO: Blender create Mesh node Lock • relief.008
13:13:10 | INFO: Blender create Mesh node Lock • relief.009
13:13:10 | INFO: Blender create Mesh node Lock • relief.010
13:13:10 | INFO: Blender create Mesh node Lock • relief.011
13:13:10 | INFO: Blender create Mesh node Lock • torque witness
13:13:10 | INFO: Blender create Mesh node Lock • torque witness.001
13:13:10 | INFO: Blender create Mesh node Machined lip FL
13:13:10 | INFO: Blender create Mesh node P Zero • tread FL
13:13:10 | INFO: Blender create Mesh node Retaining bead FL
13:13:10 | INFO: Blender create Mesh node Retention • spring clip
13:13:10 | INFO: Blender create Mesh node Retention • spring clip.001
13:13:10 | INFO: Blender create Mesh node Twelve point • collar FL
13:13:10 | INFO: Blender create Mesh node Tyre • mould rib FL
13:13:10 | INFO: Blender create Mesh node Tyre • mould rib FL.001
13:13:10 | INFO: Blender create Mesh node Tyre • mould rib FL.002
13:13:10 | INFO: Blender create Mesh node Tyre • mould rib FL.003
13:13:10 | INFO: Blender create Mesh node Tyre • sidewall inner FL
13:13:10 | INFO: Blender create Mesh node Tyre • sidewall outer FL
13:13:10 | INFO: Blender create Mesh node Valve • ferrule
13:13:10 | INFO: Blender create Mesh node Valve • ferrule.001
13:13:10 | INFO: Blender create Mesh node Valve • ferrule.002
13:13:10 | INFO: Blender create Mesh node Valve • grommet
13:13:10 | INFO: Blender create Mesh node Valve • hex cap
13:13:10 | INFO: Blender create Mesh node Valve • stem
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.001
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.002
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.003
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.004
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.005
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.006
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.007
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.008
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.009
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.010
13:13:10 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.011
13:13:10 | INFO: Blender create Mesh node Drive stud • foot
13:13:10 | INFO: Blender create Mesh node Drive stud • foot.001
13:13:10 | INFO: Blender create Mesh node Drive stud • foot.002
13:13:10 | INFO: Blender create Mesh node Drive stud • foot.003
13:13:10 | INFO: Blender create Mesh node Drive stud • foot.004
13:13:10 | INFO: Blender create Mesh node Drive stud • foot.005
13:13:10 | INFO: Blender create Mesh node Drive stud • pin
13:13:10 | INFO: Blender create Mesh node Drive stud • pin.001
13:13:10 | INFO: Blender create Mesh node Drive stud • pin.002
13:13:10 | INFO: Blender create Mesh node Drive stud • pin.003
13:13:10 | INFO: Blender create Mesh node Drive stud • pin.004
13:13:10 | INFO: Blender create Mesh node Drive stud • pin.005
13:13:10 | INFO: Blender create Mesh node Drive stud • socket
13:13:10 | INFO: Blender create Mesh node Drive stud • socket.001
13:13:10 | INFO: Blender create Mesh node Drive stud • socket.002
13:13:10 | INFO: Blender create Mesh node Drive stud • socket.003
13:13:10 | INFO: Blender create Mesh node Drive stud • socket.004
13:13:10 | INFO: Blender create Mesh node Drive stud • socket.005
13:13:10 | INFO: Blender create Mesh node Hat • drive bush
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.001
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.002
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.003
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.004
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.005
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.006
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.007
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.008
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.009
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.010
13:13:10 | INFO: Blender create Mesh node Hat • drive bush.011
13:13:10 | INFO: Blender create Mesh node Hat • drive tab
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.001
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.002
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.003
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.004
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.005
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.006
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.007
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.008
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.009
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.010
13:13:11 | INFO: Blender create Mesh node Hat • drive tab.011
13:13:11 | INFO: Blender create Mesh node Hat • heat shield
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.001
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.002
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.003
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.004
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.005
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.006
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.007
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.008
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.009
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.010
13:13:11 | INFO: Blender create Mesh node Hat • heat shield.011
13:13:11 | INFO: Blender create Mesh node Hat • step FL
13:13:11 | INFO: Blender create Mesh node Hat • step FL.001
13:13:11 | INFO: Blender create Mesh node Hat • step FL.002
13:13:11 | INFO: Blender create Mesh node Hat • step FL.003
13:13:11 | INFO: Blender create Mesh node Hat • torx
13:13:11 | INFO: Blender create Mesh node Hat • torx.001
13:13:11 | INFO: Blender create Mesh node Hat • torx.002
13:13:11 | INFO: Blender create Mesh node Hat • torx.003
13:13:11 | INFO: Blender create Mesh node Hat • torx.004
13:13:11 | INFO: Blender create Mesh node Hat • torx.005
13:13:11 | INFO: Blender create Mesh node Hat • torx.006
13:13:11 | INFO: Blender create Mesh node Hat • torx.007
13:13:11 | INFO: Blender create Mesh node Hat • torx.008
13:13:11 | INFO: Blender create Mesh node Hat • torx.009
13:13:11 | INFO: Blender create Mesh node Hat • torx.010
13:13:11 | INFO: Blender create Mesh node Hat • torx.011
13:13:11 | INFO: Blender create Mesh node Hub • helical thread FL
13:13:11 | INFO: Blender create Mesh node Hub • serration
13:13:11 | INFO: Blender create Mesh node Hub • serration.001
13:13:11 | INFO: Blender create Mesh node Hub • serration.002
13:13:11 | INFO: Blender create Mesh node Hub • serration.003
13:13:11 | INFO: Blender create Mesh node Hub • serration.004
13:13:11 | INFO: Blender create Mesh node Hub • serration.005
13:13:11 | INFO: Blender create Mesh node Hub • serration.006
13:13:11 | INFO: Blender create Mesh node Hub • serration.007
13:13:11 | INFO: Blender create Mesh node Hub • serration.008
13:13:11 | INFO: Blender create Mesh node Hub • serration.009
13:13:11 | INFO: Blender create Mesh node Hub • serration.010
13:13:11 | INFO: Blender create Mesh node Hub • serration.011
13:13:11 | INFO: Blender create Mesh node Hub • serration.012
13:13:11 | INFO: Blender create Mesh node Hub • serration.013
13:13:11 | INFO: Blender create Mesh node Hub • serration.014
13:13:11 | INFO: Blender create Mesh node Hub • serration.015
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.001
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.002
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.003
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.004
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.005
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.006
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.007
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.008
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.009
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.010
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • bevel.011
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.001
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.002
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.003
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.004
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.005
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.006
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.007
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.008
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.009
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.010
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • hex socket.011
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.001
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.002
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.003
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.004
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.005
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.006
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.007
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.008
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.009
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.010
13:13:11 | INFO: Blender create Mesh node Rotor bobbin • recess.011
13:13:11 | INFO: Blender create Mesh node Rotor • bell FL
13:13:11 | INFO: Blender create Mesh node Rotor • curved cooling vanes FL
13:13:11 | INFO: Blender create Mesh node Rotor • friction ring FL
13:13:11 | INFO: Blender create Mesh node Rotor • friction ring FL.001
13:13:11 | INFO: Blender create Mesh node Rotor • swept edge FL
13:13:11 | INFO: Blender create Mesh node Rotor • swept edge FL.001
13:13:11 | INFO: Blender create Mesh node Rotor • swept edge FL.002
13:13:11 | INFO: Blender create Mesh node Rotor • swept edge FL.003
13:13:11 | INFO: Blender create Mesh node Rotor • swept edge FL.004
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.001
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.002
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.003
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.004
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.005
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.006
13:13:11 | INFO: Blender create Mesh node Rotor • swept groove FL.007
13:13:11 | INFO: Blender create Mesh node Spindle • recess
13:13:11 | INFO: Blender create Mesh node Splined tube FL
13:13:11 | INFO: Blender create Mesh node Spring • retainer
13:13:11 | INFO: Blender create Mesh node Spring • retainer.001
13:13:11 | INFO: Blender create Mesh node Spring • retainer.002
13:13:11 | INFO: Blender create Mesh node Upright • bearing carrier FL
13:13:11 | INFO: Blender create Mesh node Upright • socket • bevel
13:13:11 | INFO: Blender create Mesh node Upright • socket • bevel.001
13:13:11 | INFO: Blender create Mesh node Upright • socket • hex socket
13:13:11 | INFO: Blender create Mesh node Upright • socket • hex socket.001
13:13:11 | INFO: Blender create Mesh node Upright • socket • recess
13:13:11 | INFO: Blender create Mesh node Upright • socket • recess.001
13:13:11 | INFO: Blender create Mesh node Upright • web
13:13:11 | INFO: Blender create Mesh node Upright • web.001
13:13:11 | INFO: Blender create Mesh node Upright • web.002
13:13:11 | INFO: Blender create Mesh node Upright • web.003
13:13:11 | INFO: Blender create Mesh node Upright • web.004
13:13:11 | INFO: Blender create Mesh node Upright • web.005
13:13:11 | INFO: Blender create Mesh node Upright • web.006
13:13:11 | INFO: Blender create Mesh node Upright • web.007
13:13:11 | INFO: Blender create Mesh node Fence • anchor • bevel
13:13:12 | INFO: Blender create Mesh node Fence • anchor • bevel.001
13:13:12 | INFO: Blender create Mesh node Fence • anchor • bevel.002
13:13:12 | INFO: Blender create Mesh node Fence • anchor • bevel.003
13:13:12 | INFO: Blender create Mesh node Fence • anchor • bevel.004
13:13:12 | INFO: Blender create Mesh node Fence • anchor • hex socket
13:13:12 | INFO: Blender create Mesh node Fence • anchor • hex socket.001
13:13:12 | INFO: Blender create Mesh node Fence • anchor • hex socket.002
13:13:12 | INFO: Blender create Mesh node Fence • anchor • hex socket.003
13:13:12 | INFO: Blender create Mesh node Fence • anchor • hex socket.004
13:13:12 | INFO: Blender create Mesh node Fence • anchor • recess
13:13:12 | INFO: Blender create Mesh node Fence • anchor • recess.001
13:13:12 | INFO: Blender create Mesh node Fence • anchor • recess.002
13:13:12 | INFO: Blender create Mesh node Fence • anchor • recess.003
13:13:12 | INFO: Blender create Mesh node Fence • anchor • recess.004
13:13:12 | INFO: Blender create Mesh node 060 | 转向节、轮上导流与标识
13:13:12 | INFO: Blender create Mesh node 061 | 转向节、轮上导流与标识
13:13:12 | INFO: Blender create Mesh node 062 | 转向节、轮上导流与标识
13:13:12 | INFO: Blender create Mesh node Bearing • end cover FR
13:13:12 | INFO: Blender create Mesh node Bearing • seal FR
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.008
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.009
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.010
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.011
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.012
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.013
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.014
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • bevel.015
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.008
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.009
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.010
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.011
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.012
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.013
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.014
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.015
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.008
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.009
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.010
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.011
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.012
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.013
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.014
13:13:12 | INFO: Blender create Mesh node Bearing • shoulder • recess.015
13:13:12 | INFO: Blender create Mesh node Bearing • spindle.001
13:13:12 | INFO: Blender create Mesh node Bleed • banjo.002
13:13:12 | INFO: Blender create Mesh node Bleed • banjo.003
13:13:12 | INFO: Blender create Mesh node Brake • cooling slot FR
13:13:12 | INFO: Blender create Mesh node Brake • cooling slot FR.001
13:13:12 | INFO: Blender create Mesh node Brake • cooling slot FR.002
13:13:12 | INFO: Blender create Mesh node Brake • crossover.002
13:13:12 | INFO: Blender create Mesh node Brake • crossover.003
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • bevel.006
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • bevel.007
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • bevel.008
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • bevel.009
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • bevel.010
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • bevel.011
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.006
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.007
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.008
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.009
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.010
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.011
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • recess.006
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • recess.007
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • recess.008
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • recess.009
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • recess.010
13:13:12 | INFO: Blender create Mesh node Caliper • bleed port • recess.011
13:13:12 | INFO: Blender create Mesh node Caliper • bleed.002
13:13:12 | INFO: Blender create Mesh node Caliper • bleed.003
13:13:12 | INFO: Blender create Mesh node Caliper • brake line.001
13:13:12 | INFO: Blender create Mesh node Caliper • bridge.003
13:13:12 | INFO: Blender create Mesh node Caliper • bridge.004
13:13:12 | INFO: Blender create Mesh node Caliper • bridge.005
13:13:12 | INFO: Blender create Mesh node Caliper • cap.002
13:13:12 | INFO: Blender create Mesh node Caliper • cap.003
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.008
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.009
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.010
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.011
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.012
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.013
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.014
13:13:12 | INFO: Blender create Mesh node Caliper • cooling fin.015
13:13:12 | INFO: Blender create Mesh node Caliper • ferrule.002
13:13:12 | INFO: Blender create Mesh node Caliper • ferrule.003
13:13:12 | INFO: Blender create Mesh node Caliper • machined bridge FR
13:13:12 | INFO: Blender create Mesh node Caliper • shoulder.002
13:13:12 | INFO: Blender create Mesh node Caliper • shoulder.003
13:13:12 | INFO: Blender create Mesh node Caliper • tie.002
13:13:12 | INFO: Blender create Mesh node Caliper • tie.003
13:13:12 | INFO: Blender create Mesh node Carrier • caliper lug.002
13:13:12 | INFO: Blender create Mesh node Carrier • caliper lug.003
13:13:12 | INFO: Blender create Mesh node Carrier • cross pin.002
13:13:12 | INFO: Blender create Mesh node Carrier • cross pin.003
13:13:12 | INFO: Blender create Mesh node Drum • collar lug.006
13:13:12 | INFO: Blender create Mesh node Drum • collar lug.007
13:13:12 | INFO: Blender create Mesh node Drum • collar lug.008
13:13:12 | INFO: Blender create Mesh node Drum • collar lug.009
13:13:12 | INFO: Blender create Mesh node Drum • collar lug.010
13:13:12 | INFO: Blender create Mesh node Drum • collar lug.011
13:13:12 | INFO: Blender create Mesh node Drum • return inner FR
13:13:12 | INFO: Blender create Mesh node Drum • shroud FR
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.008
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.009
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.010
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.011
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.012
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.013
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.014
13:13:12 | INFO: Blender create Mesh node Duct • backplate mounting.015
13:13:12 | INFO: Blender create Mesh node Duct • bell register FR
13:13:12 | INFO: Blender create Mesh node Duct • clamping band FR
13:13:12 | INFO: Blender create Mesh node Duct • collar • bevel.006
13:13:12 | INFO: Blender create Mesh node Duct • collar • bevel.007
13:13:12 | INFO: Blender create Mesh node Duct • collar • bevel.008
13:13:12 | INFO: Blender create Mesh node Duct • collar • bevel.009
13:13:12 | INFO: Blender create Mesh node Duct • collar • bevel.010
13:13:12 | INFO: Blender create Mesh node Duct • collar • bevel.011
13:13:12 | INFO: Blender create Mesh node Duct • collar • hex socket.006
13:13:12 | INFO: Blender create Mesh node Duct • collar • hex socket.007
13:13:12 | INFO: Blender create Mesh node Duct • collar • hex socket.008
13:13:12 | INFO: Blender create Mesh node Duct • collar • hex socket.009
13:13:12 | INFO: Blender create Mesh node Duct • collar • hex socket.010
13:13:12 | INFO: Blender create Mesh node Duct • collar • hex socket.011
13:13:12 | INFO: Blender create Mesh node Duct • collar • recess.006
13:13:12 | INFO: Blender create Mesh node Duct • collar • recess.007
13:13:12 | INFO: Blender create Mesh node Duct • collar • recess.008
13:13:12 | INFO: Blender create Mesh node Duct • collar • recess.009
13:13:12 | INFO: Blender create Mesh node Duct • collar • recess.010
13:13:12 | INFO: Blender create Mesh node Duct • collar • recess.011
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.012
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.013
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.014
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.015
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.016
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.017
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.018
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.019
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.020
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.021
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.022
13:13:12 | INFO: Blender create Mesh node Duct • latch • bevel.023
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.012
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.013
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.014
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.015
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.016
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.017
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.018
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.019
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.020
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.021
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.022
13:13:12 | INFO: Blender create Mesh node Duct • latch • hex socket.023
13:13:12 | INFO: Blender create Mesh node Duct • latch • recess.012
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.013
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.014
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.015
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.016
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.017
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.018
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.019
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.020
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.021
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.022
13:13:13 | INFO: Blender create Mesh node Duct • latch • recess.023
13:13:13 | INFO: Blender create Mesh node Friction pad.002
13:13:13 | INFO: Blender create Mesh node Friction pad.003
13:13:13 | INFO: Blender create Mesh node Piston • bevel.003
13:13:13 | INFO: Blender create Mesh node Piston • bevel.004
13:13:13 | INFO: Blender create Mesh node Piston • bevel.005
13:13:13 | INFO: Blender create Mesh node Piston • bore.012
13:13:13 | INFO: Blender create Mesh node Piston • bore.013
13:13:13 | INFO: Blender create Mesh node Piston • bore.014
13:13:13 | INFO: Blender create Mesh node Piston • bore.015
13:13:13 | INFO: Blender create Mesh node Piston • bore.016
13:13:13 | INFO: Blender create Mesh node Piston • bore.017
13:13:13 | INFO: Blender create Mesh node Piston • bore.018
13:13:13 | INFO: Blender create Mesh node Piston • bore.019
13:13:13 | INFO: Blender create Mesh node Piston • bore.020
13:13:13 | INFO: Blender create Mesh node Piston • bore.021
13:13:13 | INFO: Blender create Mesh node Piston • bore.022
13:13:13 | INFO: Blender create Mesh node Piston • bore.023
13:13:13 | INFO: Blender create Mesh node Piston • hex socket.003
13:13:13 | INFO: Blender create Mesh node Piston • hex socket.004
13:13:13 | INFO: Blender create Mesh node Piston • hex socket.005
13:13:13 | INFO: Blender create Mesh node Piston • recess.003
13:13:13 | INFO: Blender create Mesh node Piston • recess.004
13:13:13 | INFO: Blender create Mesh node Piston • recess.005
13:13:13 | INFO: Blender create Mesh node Axle • turning mark FR
13:13:13 | INFO: Blender create Mesh node Axle • turning mark FR.001
13:13:13 | INFO: Blender create Mesh node Axle • turning mark FR.002
13:13:13 | INFO: Blender create Mesh node Bell • vane.012
13:13:13 | INFO: Blender create Mesh node Bell • vane.013
13:13:13 | INFO: Blender create Mesh node Bell • vane.014
13:13:13 | INFO: Blender create Mesh node Bell • vane.015
13:13:13 | INFO: Blender create Mesh node Bell • vane.016
13:13:13 | INFO: Blender create Mesh node Bell • vane.017
13:13:13 | INFO: Blender create Mesh node Bell • vane.018
13:13:13 | INFO: Blender create Mesh node Bell • vane.019
13:13:13 | INFO: Blender create Mesh node Bell • vane.020
13:13:13 | INFO: Blender create Mesh node Bell • vane.021
13:13:13 | INFO: Blender create Mesh node Bell • vane.022
13:13:13 | INFO: Blender create Mesh node Bell • vane.023
13:13:13 | INFO: Blender create Mesh node 064 | 封闭式外罩
13:13:13 | INFO: Blender create Mesh node Bead seat • oxide FR
13:13:13 | INFO: Blender create Mesh node Bond line FR
13:13:13 | INFO: Blender create Mesh node Captive nut • witness ring FR
13:13:13 | INFO: Blender create Mesh node Carrier • reverse web FR
13:13:13 | INFO: Blender create Mesh node Centre lock • shoulder FR
13:13:13 | INFO: Blender create Mesh node Centre lock • undercut FR
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.008
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.009
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.010
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.011
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.012
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.013
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.014
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • bevel.015
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.008
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.009
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.010
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.011
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.012
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.013
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.014
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • hex socket.015
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.008
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.009
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.010
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.011
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.012
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.013
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.014
13:13:13 | INFO: Blender create Mesh node Cover • captive screw • recess.015
13:13:13 | INFO: Blender create Mesh node Disc cover • perimeter FR
13:13:13 | INFO: Blender create Mesh node Disc seal • inboard FR
13:13:13 | INFO: Blender create Mesh node Drop centre FR
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.012
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.013
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.014
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.015
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.016
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.017
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.018
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.019
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.020
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.021
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.022
13:13:13 | INFO: Blender create Mesh node Lock • drive tooth.023
13:13:13 | INFO: Blender create Mesh node Lock • locating dowel.003
13:13:13 | INFO: Blender create Mesh node Lock • locating dowel.004
13:13:13 | INFO: Blender create Mesh node Lock • locating dowel.005
13:13:13 | INFO: Blender create Mesh node Lock • locating socket.003
13:13:13 | INFO: Blender create Mesh node Lock • locating socket.004
13:13:13 | INFO: Blender create Mesh node Lock • locating socket.005
13:13:13 | INFO: Blender create Mesh node Lock • relief.012
13:13:13 | INFO: Blender create Mesh node Lock • relief.013
13:13:13 | INFO: Blender create Mesh node Lock • relief.014
13:13:13 | INFO: Blender create Mesh node Lock • relief.015
13:13:13 | INFO: Blender create Mesh node Lock • relief.016
13:13:13 | INFO: Blender create Mesh node Lock • relief.017
13:13:13 | INFO: Blender create Mesh node Lock • relief.018
13:13:13 | INFO: Blender create Mesh node Lock • relief.019
13:13:13 | INFO: Blender create Mesh node Lock • relief.020
13:13:13 | INFO: Blender create Mesh node Lock • relief.021
13:13:13 | INFO: Blender create Mesh node Lock • relief.022
13:13:13 | INFO: Blender create Mesh node Lock • relief.023
13:13:13 | INFO: Blender create Mesh node Lock • torque witness.002
13:13:13 | INFO: Blender create Mesh node Lock • torque witness.003
13:13:13 | INFO: Blender create Mesh node Machined lip FR
13:13:13 | INFO: Blender create Mesh node P Zero • tread FR
13:13:13 | INFO: Blender create Mesh node Retaining bead FR
13:13:13 | INFO: Blender create Mesh node Retention • spring clip.002
13:13:13 | INFO: Blender create Mesh node Retention • spring clip.003
13:13:13 | INFO: Blender create Mesh node Twelve point • collar FR
13:13:13 | INFO: Blender create Mesh node Tyre • mould rib FR
13:13:13 | INFO: Blender create Mesh node Tyre • mould rib FR.001
13:13:13 | INFO: Blender create Mesh node Tyre • mould rib FR.002
13:13:13 | INFO: Blender create Mesh node Tyre • mould rib FR.003
13:13:13 | INFO: Blender create Mesh node Tyre • sidewall inner FR
13:13:13 | INFO: Blender create Mesh node Tyre • sidewall outer FR
13:13:13 | INFO: Blender create Mesh node Valve • ferrule.003
13:13:13 | INFO: Blender create Mesh node Valve • ferrule.004
13:13:13 | INFO: Blender create Mesh node Valve • ferrule.005
13:13:13 | INFO: Blender create Mesh node Valve • grommet.001
13:13:13 | INFO: Blender create Mesh node Valve • hex cap.001
13:13:13 | INFO: Blender create Mesh node Valve • stem.001
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.012
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.013
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.014
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.015
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.016
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.017
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.018
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.019
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.020
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.021
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.022
13:13:13 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.023
13:13:13 | INFO: Blender create Mesh node Drive stud • foot.006
13:13:13 | INFO: Blender create Mesh node Drive stud • foot.007
13:13:13 | INFO: Blender create Mesh node Drive stud • foot.008
13:13:13 | INFO: Blender create Mesh node Drive stud • foot.009
13:13:14 | INFO: Blender create Mesh node Drive stud • foot.010
13:13:14 | INFO: Blender create Mesh node Drive stud • foot.011
13:13:14 | INFO: Blender create Mesh node Drive stud • pin.006
13:13:14 | INFO: Blender create Mesh node Drive stud • pin.007
13:13:14 | INFO: Blender create Mesh node Drive stud • pin.008
13:13:14 | INFO: Blender create Mesh node Drive stud • pin.009
13:13:14 | INFO: Blender create Mesh node Drive stud • pin.010
13:13:14 | INFO: Blender create Mesh node Drive stud • pin.011
13:13:14 | INFO: Blender create Mesh node Drive stud • socket.006
13:13:14 | INFO: Blender create Mesh node Drive stud • socket.007
13:13:14 | INFO: Blender create Mesh node Drive stud • socket.008
13:13:14 | INFO: Blender create Mesh node Drive stud • socket.009
13:13:14 | INFO: Blender create Mesh node Drive stud • socket.010
13:13:14 | INFO: Blender create Mesh node Drive stud • socket.011
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.012
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.013
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.014
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.015
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.016
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.017
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.018
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.019
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.020
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.021
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.022
13:13:14 | INFO: Blender create Mesh node Hat • drive bush.023
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.012
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.013
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.014
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.015
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.016
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.017
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.018
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.019
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.020
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.021
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.022
13:13:14 | INFO: Blender create Mesh node Hat • drive tab.023
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.012
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.013
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.014
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.015
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.016
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.017
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.018
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.019
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.020
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.021
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.022
13:13:14 | INFO: Blender create Mesh node Hat • heat shield.023
13:13:14 | INFO: Blender create Mesh node Hat • step FR
13:13:14 | INFO: Blender create Mesh node Hat • step FR.001
13:13:14 | INFO: Blender create Mesh node Hat • step FR.002
13:13:14 | INFO: Blender create Mesh node Hat • step FR.003
13:13:14 | INFO: Blender create Mesh node Hat • torx.012
13:13:14 | INFO: Blender create Mesh node Hat • torx.013
13:13:14 | INFO: Blender create Mesh node Hat • torx.014
13:13:14 | INFO: Blender create Mesh node Hat • torx.015
13:13:14 | INFO: Blender create Mesh node Hat • torx.016
13:13:14 | INFO: Blender create Mesh node Hat • torx.017
13:13:14 | INFO: Blender create Mesh node Hat • torx.018
13:13:14 | INFO: Blender create Mesh node Hat • torx.019
13:13:14 | INFO: Blender create Mesh node Hat • torx.020
13:13:14 | INFO: Blender create Mesh node Hat • torx.021
13:13:14 | INFO: Blender create Mesh node Hat • torx.022
13:13:14 | INFO: Blender create Mesh node Hat • torx.023
13:13:14 | INFO: Blender create Mesh node Hub • helical thread FR
13:13:14 | INFO: Blender create Mesh node Hub • serration.016
13:13:14 | INFO: Blender create Mesh node Hub • serration.017
13:13:14 | INFO: Blender create Mesh node Hub • serration.018
13:13:14 | INFO: Blender create Mesh node Hub • serration.019
13:13:14 | INFO: Blender create Mesh node Hub • serration.020
13:13:14 | INFO: Blender create Mesh node Hub • serration.021
13:13:14 | INFO: Blender create Mesh node Hub • serration.022
13:13:14 | INFO: Blender create Mesh node Hub • serration.023
13:13:14 | INFO: Blender create Mesh node Hub • serration.024
13:13:14 | INFO: Blender create Mesh node Hub • serration.025
13:13:14 | INFO: Blender create Mesh node Hub • serration.026
13:13:14 | INFO: Blender create Mesh node Hub • serration.027
13:13:14 | INFO: Blender create Mesh node Hub • serration.028
13:13:14 | INFO: Blender create Mesh node Hub • serration.029
13:13:14 | INFO: Blender create Mesh node Hub • serration.030
13:13:14 | INFO: Blender create Mesh node Hub • serration.031
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.012
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.013
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.014
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.015
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.016
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.017
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.018
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.019
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.020
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.021
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.022
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • bevel.023
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.012
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.013
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.014
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.015
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.016
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.017
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.018
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.019
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.020
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.021
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.022
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • hex socket.023
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.012
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.013
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.014
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.015
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.016
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.017
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.018
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.019
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.020
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.021
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.022
13:13:14 | INFO: Blender create Mesh node Rotor bobbin • recess.023
13:13:14 | INFO: Blender create Mesh node Rotor • bell FR
13:13:14 | INFO: Blender create Mesh node Rotor • curved cooling vanes FR
13:13:14 | INFO: Blender create Mesh node Rotor • friction ring FR
13:13:14 | INFO: Blender create Mesh node Rotor • friction ring FR.001
13:13:14 | INFO: Blender create Mesh node Rotor • swept edge FR
13:13:14 | INFO: Blender create Mesh node Rotor • swept edge FR.001
13:13:14 | INFO: Blender create Mesh node Rotor • swept edge FR.002
13:13:14 | INFO: Blender create Mesh node Rotor • swept edge FR.003
13:13:14 | INFO: Blender create Mesh node Rotor • swept edge FR.004
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.001
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.002
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.003
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.004
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.005
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.006
13:13:14 | INFO: Blender create Mesh node Rotor • swept groove FR.007
13:13:14 | INFO: Blender create Mesh node Spindle • recess.001
13:13:14 | INFO: Blender create Mesh node Splined tube FR
13:13:14 | INFO: Blender create Mesh node Spring • retainer.003
13:13:14 | INFO: Blender create Mesh node Spring • retainer.004
13:13:14 | INFO: Blender create Mesh node Spring • retainer.005
13:13:14 | INFO: Blender create Mesh node Upright • bearing carrier FR
13:13:14 | INFO: Blender create Mesh node Upright • socket • bevel.002
13:13:14 | INFO: Blender create Mesh node Upright • socket • bevel.003
13:13:14 | INFO: Blender create Mesh node Upright • socket • hex socket.002
13:13:14 | INFO: Blender create Mesh node Upright • socket • hex socket.003
13:13:14 | INFO: Blender create Mesh node Upright • socket • recess.002
13:13:14 | INFO: Blender create Mesh node Upright • socket • recess.003
13:13:14 | INFO: Blender create Mesh node Upright • web.008
13:13:14 | INFO: Blender create Mesh node Upright • web.009
13:13:14 | INFO: Blender create Mesh node Upright • web.010
13:13:14 | INFO: Blender create Mesh node Upright • web.011
13:13:14 | INFO: Blender create Mesh node Upright • web.012
13:13:14 | INFO: Blender create Mesh node Upright • web.013
13:13:14 | INFO: Blender create Mesh node Upright • web.014
13:13:14 | INFO: Blender create Mesh node Upright • web.015
13:13:14 | INFO: Blender create Mesh node Fence • anchor • bevel.005
13:13:14 | INFO: Blender create Mesh node Fence • anchor • bevel.006
13:13:14 | INFO: Blender create Mesh node Fence • anchor • bevel.007
13:13:14 | INFO: Blender create Mesh node Fence • anchor • bevel.008
13:13:14 | INFO: Blender create Mesh node Fence • anchor • bevel.009
13:13:14 | INFO: Blender create Mesh node Fence • anchor • hex socket.005
13:13:14 | INFO: Blender create Mesh node Fence • anchor • hex socket.006
13:13:14 | INFO: Blender create Mesh node Fence • anchor • hex socket.007
13:13:14 | INFO: Blender create Mesh node Fence • anchor • hex socket.008
13:13:14 | INFO: Blender create Mesh node Fence • anchor • hex socket.009
13:13:14 | INFO: Blender create Mesh node Fence • anchor • recess.005
13:13:14 | INFO: Blender create Mesh node Fence • anchor • recess.006
13:13:14 | INFO: Blender create Mesh node Fence • anchor • recess.007
13:13:14 | INFO: Blender create Mesh node Fence • anchor • recess.008
13:13:14 | INFO: Blender create Mesh node Fence • anchor • recess.009
13:13:15 | INFO: glTF import finished in 17.48s
GLB Blender 3185 meshes 1167312 triangles 69 packed images
GLB IMPORT OK
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### blend.log

````text
00:00.391  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
{'version': '5.3.1', 'autoexec': False, 'images': 69, 'missing': [], 'cameras': 30, 'collections': 34, 'drivers': 702, 'invalid': [], 'props': ('Steer', 'Roll', 'Throttle', 'Brake', 'DRS', 'Upshift', 'Downshift', 'Service'), 'brake_closes': True, 'service_m': {'FL': 0.7100000370703103, 'FR': 0.7099999629580209, 'RL': 0.7099999709308312, 'RR': 0.7099999740461709}, 'max_actuator_error_m': 2.384185791015625e-07, 'drs_steps': 31, 'front_wing_static': ['175 | 固定前翼及鼻锥', '176 | 固定前翼及鼻锥', '177 | 固定前翼及鼻锥'], 'steering': True, 'neutral': True}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### hands.log

````text
00:00.406  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
UV 0.01467464491724968 0.9612833857536316
L 28236 vertices. Closed and UV checked.
UV 0.01467464491724968 0.9612833857536316
R 28236 vertices. Closed and UV checked.
POSE {'frame': 0, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4088897705078125}
POSE {'frame': 0, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4088897705078125, 'thumb_mm': 0.4828849136829376}
POSE {'frame': 1, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40831059217453003}
POSE {'frame': 1, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40831059217453003, 'thumb_mm': 0.4500732123851776}
POSE {'frame': 2, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4079195559024811}
POSE {'frame': 2, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40791577100753784, 'thumb_mm': 0.4525446891784668}
POSE {'frame': 3, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4076862335205078}
POSE {'frame': 3, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4076862335205078, 'thumb_mm': 0.46469202637672424}
POSE {'frame': 4, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4075991213321686}
POSE {'frame': 4, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4075991213321686, 'thumb_mm': 0.47486889362335205}
POSE {'frame': 5, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4076317548751831}
POSE {'frame': 5, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40763145685195923, 'thumb_mm': 0.49929773807525635}
POSE {'frame': 6, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4077645242214203}
POSE {'frame': 6, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4077610671520233, 'thumb_mm': 0.5321102142333984}
POSE {'frame': 7, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40797170996665955}
POSE {'frame': 7, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40797170996665955, 'thumb_mm': 0.5589962005615234}
POSE {'frame': 8, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40824878215789795}
POSE {'frame': 8, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4082449674606323, 'thumb_mm': 0.5381026864051819}
POSE {'frame': 9, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4085543155670166}
POSE {'frame': 9, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4085543155670166, 'thumb_mm': 0.46252408623695374}
POSE {'frame': 10, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4088878929615021}
POSE {'frame': 10, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40888407826423645, 'thumb_mm': 0.38484254479408264}
POSE {'frame': 11, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40922024846076965}
POSE {'frame': 11, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4092158079147339, 'thumb_mm': 0.304372638463974}
POSE {'frame': 12, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40952304005622864}
POSE {'frame': 12, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40952304005622864, 'thumb_mm': 0.22081246972084045}
POSE {'frame': 13, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40978938341140747}
POSE {'frame': 13, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40978482365608215, 'thumb_mm': 0.13524861633777618}
POSE {'frame': 14, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4099957346916199}
POSE {'frame': 14, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4099957346916199, 'thumb_mm': 0.0638953447341919}
POSE {'frame': 15, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.41012313961982727}
POSE {'frame': 15, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.41012313961982727, 'thumb_mm': 0.12026023864746094}
POSE {'frame': 16, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.410148024559021}
POSE {'frame': 16, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.41015180945396423, 'thumb_mm': 0.1975574493408203}
POSE {'frame': 17, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4100600481033325}
POSE {'frame': 17, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.41005903482437134, 'thumb_mm': 0.2645835876464844}
POSE {'frame': 18, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40983253717422485}
POSE {'frame': 18, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4098287522792816, 'thumb_mm': 0.32122039794921875}
POSE {'frame': 19, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40944474935531616}
POSE {'frame': 19, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4094458520412445, 'thumb_mm': 0.3675270080566406}
POSE {'frame': 20, 'side': 'L', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.40888431668281555}
POSE {'frame': 20, 'side': 'R', 'self_hits': 0, 'grip': 0, 'paddle': 0, 'button': 0, 'finger_mm': 0.4088805615901947, 'thumb_mm': 0.4035663604736328}
self_hits 0 0 end 0
grip 0 0 end 0
paddle 0 0 end 0
button 0 0 end 0
finger_mm 0.4075991213321686 0.41015180945396423 end 0.4088805615901947
thumb_mm 0.0638953447341919 0.5589962005615234 end 0.4035663604736328
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### clearance.log

````text
00:01.204  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
fixed parts 987
Helmet {'shell': {}, 'visor': {}}
Knuckles {'FL': {}, 'FR': {}, 'RL': {}, 'RR': {}}
Tyres 76 max pavement residual (mm) 2.9802322387695312e-05
Wrist 74 min overlaps 99 173
Helmet motion 185 poses
Tyre service 44 poses
DRS 306 poses 0 intersections
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### bake.log

````text
mercedes_w14_detail 828225 vertices, baking
mercedes_w14_detail 397 batches
````

### pack.log

````text
{
  id: 'mercedes_w14_detail',
  triangles: [ 194961, 447637, 1167312 ],
  vertices: 828225,
  bytes: 22182479,
  batches: 397,
  maps: 69,
  groups: 59
}
````

### payload.log

````text
{
  "vertices": 828225,
  "triangles": [
    194961,
    447637,
    1167312
  ],
  "protected_batches": 61,
  "batches": 397,
  "vertex_max_component_m": 4.202127456665039e-05,
  "uv_max_component": 0.0009700264781713486,
  "grain_max_component": 0.0009700264781713486,
  "normal_max_component": 1.525920744283038e-05,
  "ao": [
    38,
    255
  ],
  "original_rgba": {
    "BODY_01": {
      "size": [
        1024,
        1024
      ],
      "rgba_sha256": "4cac7cf27d8da7107e57b1c330f3b0a01b5340aa105d79e3358dc7adc634d149"
    },
    "STICKERS_02": {
      "size": [
        1024,
        1024
      ],
      "rgba_sha256": "1e8e0802bfb6a19a691943c3485ad7ca8292c928c6a43c7bc5c1da5354ab0e40"
    },
    "GLASS_33": {
      "size": [
        32,
        32
      ],
      "rgba_sha256": "9de7d6a2f0ed7d56ec87b26592720d325385b00ed0b22c9f161609d98cfe3746"
    },
    "NUMBERS_24": {
      "size": [
        1024,
        1024
      ],
      "rgba_sha256": "0750b0c8f01057153a9c954002968e0d33168577000f03e79b3abda51f5376f0"
    }
  },
  "sha256": "48cd42a6d93e1d2bd41ebf48989140ce0c76832ab7d28d6c8f700723fb1db177"
}
W14 PAYLOAD OK
````

### preflight.log

````text
W17 模块保持一致
MAC26 模块保持一致
RB22 模块保持一致
单文件内嵌资源一致 9
````

### publish.log

````text
Published 286799209 bytes, changed ['Garage\\source\\cars.js', 'Garage\\index.html', 'Garage\\CREDITS.md', 'Hall\\src\\collection.json', 'Circuit\\source\\dynamics.js', 'Circuit\\source\\acoustics.js', 'Circuit\\source\\camera.js', 'Circuit\\source\\pitmap.js', 'Circuit\\source\\pitcrew.js', 'Circuit\\source\\rendering.js', 'Circuit\\source\\grandprix.js', 'Circuit\\source\\raceui.js', 'index.html', 'Garage\\previews\\w14.jpg']
````

### hall.log

````text
[ 2.101318359375, 1.1348557639867067, 5.507352352142334 ] [ 2.097992420196533, 1.1350066679380089, 5.511852502822876 ] 956874 HALL OK
````

### physics.log

````text
W14 {
  automatic: 81.93787538449358,
  manual: 119.78329909729825,
  firstDRS: 120.54774573567609,
  regen: 0,
  gears: 5,
  vmax: 0
} 208.88154394395008 5
solo {
  automatic: 81.93787538449358,
  manual: 119.78329909729825,
  firstDRS: 120.54774573567609,
  regen: 138.58623257403644,
  gears: 7,
  vmax: 275.53949627064935,
  brakingGears: [ 5, 5 ]
} 2 62.197395953492006 [ 'vale-dourado.1997.3134.v2.w14' ]
GP results [ 'w14', 'w14' ] [ 65.44188900669549, 77.60128407038297 ] 316
GP results [ 'w14', 'rb20', 'w11', 'rb22', 'w14' ] [
  65.66575174778919,
  77.41254623952744,
  79.29889126213779,
  80.37765656791406,
  82.24140539128827
] 304
PHYSICS OK
w14 assist 59.92 km/h, manual 55.61 km/h, pass 55.61 km/h — stop, timing, reverse, recovery, takeover and walls OK
2482 guided entries clear of barriers and under the speed limit, 1718 deferred without changing driver inputs
{
  tests: 50,
  delays: 32,
  towSeconds: 4767,
  drsSeconds: 1508,
  passes: 50,
  attempts: 571,
  lockSeconds: 3.24
}
W14 EXTENDED OK
````

### browser.log

````text
已载入 w14-inspect
Hero w14 2 0.0 1 0 0.00  0.00
Left w14 2 0.0 1 1 0.00  0.00
Right w14 2 0.0 1 9 0.00  0.00
Rear w14 2 0.0 1 2 0.00  0.00
Driver w14 2 0.0 1 6 0.00  0.00
Tail w14 2 0.0 1 8 0.00  0.00
Tyre w14 2 0.0 1 15 0.00  0.00
Front w14 2 0.0 1 11 0.00  0.00
Wing w14 2 0.0 1 12 0.00  0.00
DRS w14 2 0.0 1 12 1.00  0.00
Studio w14 2 0.0 1 0 0.00  0.00
Service w14 2 0.0 1 16 0.00  0.00
Dashboard w14 2 0.0 1 7 0.00  0.00
Helmet w14 2 0.0 1 13 0.00  0.00
PASS gallery
已载入 mac26
Grid w14 2 0.0 1 0 0.00  0.00
Cockpit w14 2 0.0 1 0 0.00  0.00
Launch w14 2 93.2 1 0 0.00  0.00
Speed w14 2 221.6 5 0 1.00  0.00
Brake w14 2 206.5 5 0 0.00  0.00
Chase w14 1 195.7 5 0 0.00  0.00
TYRE {"min":0.18,"max":1,"wet":{"film":0.9999115730113401,"flat":0.006544444444444445,"blur":0.9208671066787889,"level":0},"dry":{"film":0.0018983786531388163,"flat":0.006544444444444445,"blur":0.9208671066787889,"level":0},"atRest":{"film":0.0018254627467384002,"flat":0.0053,"blur":0,"level":0},"corner":{"film":0.0017553475088966004,"flat":0.009446644444444444,"blur":0.9208671066787889,"level":0}}
PASS road
已载入 w14
Approach w14 1 59.7 1 0 0.00  0.00
Hold w14 2 0.0 1 0 0.00  0.76
Pit w14 1 0.0 1 0 0.00  1.37
Release w14 1 0.0 1 0 0.00  3.40
Merge w14 1 105.4 2 0 0.00  0.00
PASS pit
已载入 w14
RaceGrid w14 2 0.0 1 0 0.00 ready 0.00
Lights w14 2 0.0 1 0 0.00 lights 0.00
Go w14 2 10.8 1 0 0.00 race 0.00
Race w14 1 47.4 1 0 0.00 race 0.00
Battle w14 1 188.6 4 0 0.00 race 0.00
Turn w14 1 238.0 7 0 0.00 race 0.00
Result w14 1 268.9 7 0 0.00 results 0.00
PASS gp
W14 / BROWSER OK
````

### road.log

````text
Start {"model":"MERCEDES • W14 44","power":"2023 / V6 HYBRID / 8 SPEED","hybridReadout":"ERS 100%","flap":"SHIFT · DRS","clock":"0:00.000","pitBoard":""}
Power {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 98%","flap":"DRS OPEN / X","clock":"0:02.677","pitBoard":""}
Brake {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 99%","flap":"DRS —","clock":"0:03.168","pitBoard":""}
PIT IN {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:00.000","pitBoard":"PIT IN 115 m\nASSIST · 60 km/h at the line"}
BOX {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:00.000","pitBoard":"BOX 111 m\nASSIST · 60 km/h · A / D to steer"}
Stop {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:06.580","pitBoard":"HOLD 2.3 s\nService in progress"}
GO {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:08.872","pitBoard":"GO · 3.4 s\nW to leave the box"}
MERGE LEFT {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:16.880","pitBoard":"MERGE LEFT\nASSIST · Follow the exit line"}
PIT OUT {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:20.339","pitBoard":"PIT OUT\nBack on circuit"}
W14 LIVE OK
````

### entry.log

````text
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#studio
ready {"title":"VALE DOURADO — 1997","hash":"#w14-studio","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#inspect
ready {"title":"VALE DOURADO — 1997","hash":"#w14-inspect","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#cockpit
ready {"title":"VALE DOURADO — 1997","hash":"#w14-cockpit","canvas":true,"w14":"LAP\n01\nLAP TIME\n0:00.000\nBEST\n–:––.–––\n–.–––\nK\nAUTO\n43 FPS\nVALE DOURADO\n1997\nERS 100%\nSHIFT · DRS\nJ\n正赛\nO\n▶ WATCH PRO\nB\nPIT PRACTICE\nN\nFOREST\nY\nTY"}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#service
ready {"title":"VALE DOURADO — 1997","hash":"#w14-service","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#dashboard
ready {"title":"VALE DOURADO — 1997","hash":"#w14-dashboard","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#wing
ready {"title":"VALE DOURADO — 1997","hash":"#w14-wing","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#tyre
ready {"title":"VALE DOURADO — 1997","hash":"#w14-tyre","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#driver
ready {"title":"VALE DOURADO — 1997","hash":"#w14-driver","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#tail
ready {"title":"VALE DOURADO — 1997","hash":"#w14-tail","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#helmet
ready {"title":"VALE DOURADO — 1997","hash":"#w14-helmet","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#original
ready {"title":"VALE DOURADO — 1997","hash":"#w14-original","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#pit
ready {"title":"VALE DOURADO — 1997","hash":"#w14-pit","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/Play/W14.html#grid
ready {"title":"VALE DOURADO — 1997","hash":"#w14","canvas":true,"w14":""}
[
  'file:///D:/iscas2025/code/Not-F1/Garage/data/mercedes_w14_detail.js'
] []
````

### launch.log

````text
ALL GARAGE PREVIEWS [
  1440, 2304, 2048,
   960,  960, 1800,
  1280, 1280
]
GARAGE [ 2048, 1024 ] [
  '../index.html#w14-inspect',
  '../W14/index.html',
  '../index.html#w14-inspect',
  '../index.html#w14'
]
DEFAULT LAUNCH OK / 18 view cycle / G Shift / P L / W14 to E20 / file:///D:/iscas2025/code/Not-F1/Garage/data/mercedes_w14_detail.js
UI OK / 0 errors
````

### orthographic.log

````text
00:00.547  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
00:03.938  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
00:59.282  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Top.png'
01:55.766  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Deck.png'
02:50.672  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\HeadOn.png'
03:21.594  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Sculpt.png'
04:12.797  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Trackside.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### hero4K.log

````text
00:00.360  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
00:02.344  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
00:58.375  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Hero.png'
01:43.766  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Flank.png'
02:29.625  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Starboard.png'
03:24.344  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Tail.png'
04:16.735  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Ground.png'
05:09.016  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Spine.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### tail.log

````text
00:00.406  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
00:02.875  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
00:45.406  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Rear.png'
01:24.984  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\DRS.png'
02:07.593  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Exhaust.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### hardware.log

````text
00:00.485  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
00:03.407  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
00:59.828  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Rim.png'
01:49.000  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Service.png'
02:33.141  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Brake.png'
03:14.453  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Axle.png'
04:17.485  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Rotor.png'
05:20.407  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Hardware.png'
06:00.141  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Suspension.png'
06:41.766  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Front.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### cockpit.log

````text
00:00.422  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
00:03.531  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
01:43.312  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Driver.png'
02:33.015  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Halo.png'
03:20.969  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Crown.png'
04:14.422  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Helmet44.png'
05:05.250  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Hands.png'
05:56.515  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Shift.png'
06:54.578  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Inlet.png'
07:37.375  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\Carbon.png'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### compareBefore2560.log

````text
12:40:43 | INFO: Data are loaded, start creating Blender stuff
12:40:43 | INFO: Blender create Mesh node Object_0
12:40:43 | INFO: Blender create Mesh node Object_1
12:40:43 | INFO: Blender create Mesh node Object_2
12:40:43 | INFO: Blender create Mesh node Object_3
12:40:43 | INFO: Blender create Mesh node Object_4
12:40:43 | INFO: Blender create Mesh node Object_5
12:40:43 | INFO: Blender create Mesh node Object_6
12:40:43 | INFO: Blender create Mesh node Object_7
12:40:43 | INFO: Blender create Mesh node Object_8
12:40:43 | INFO: Blender create Mesh node Object_9
12:40:43 | INFO: Blender create Mesh node Object_10
12:40:43 | INFO: Blender create Mesh node Object_11
12:40:43 | INFO: Blender create Mesh node Object_12
12:40:43 | INFO: Blender create Mesh node Object_13
12:40:43 | INFO: Blender create Mesh node Object_14
12:40:43 | INFO: Blender create Mesh node Object_15
12:40:43 | INFO: Blender create Mesh node Object_16
12:40:43 | INFO: Blender create Mesh node Object_17
12:40:43 | INFO: Blender create Mesh node Object_18
12:40:43 | INFO: Blender create Mesh node Object_19
12:40:43 | INFO: Blender create Mesh node Object_20
12:40:43 | INFO: Blender create Mesh node Object_21
12:40:43 | INFO: Blender create Mesh node Object_22
12:40:43 | INFO: Blender create Mesh node Object_23
12:40:43 | INFO: Blender create Mesh node Object_24
12:40:43 | INFO: Blender create Mesh node Object_25
12:40:43 | INFO: Blender create Mesh node Object_26
12:40:43 | INFO: Blender create Mesh node Object_27
12:40:43 | INFO: Blender create Mesh node Object_28
12:40:43 | INFO: Blender create Mesh node Object_29
12:40:43 | INFO: Blender create Mesh node Object_30
12:40:44 | INFO: Blender create Mesh node Object_31
12:40:44 | INFO: Blender create Mesh node Object_32
12:40:44 | INFO: Blender create Mesh node Object_33
12:40:44 | INFO: Blender create Mesh node Object_34
12:40:44 | INFO: Blender create Mesh node Object_35
12:40:44 | INFO: Blender create Mesh node Object_36
12:40:44 | INFO: Blender create Mesh node Object_37
12:40:44 | INFO: Blender create Mesh node Object_38
12:40:44 | INFO: Blender create Mesh node Object_39
12:40:44 | INFO: Blender create Mesh node Object_40
12:40:44 | INFO: Blender create Mesh node Object_41
12:40:44 | INFO: Blender create Mesh node Object_42
12:40:44 | INFO: Blender create Mesh node Object_43
12:40:44 | INFO: Blender create Mesh node Object_44
12:40:44 | INFO: Blender create Mesh node Object_45
12:40:44 | INFO: Blender create Mesh node Object_46
12:40:44 | INFO: Blender create Mesh node Object_47
12:40:44 | INFO: Blender create Mesh node Object_48
12:40:44 | INFO: Blender create Mesh node Object_49
12:40:44 | INFO: Blender create Mesh node Object_50
12:40:44 | INFO: Blender create Mesh node Object_51
12:40:44 | INFO: Blender create Mesh node Object_52
12:40:44 | INFO: Blender create Mesh node Object_53
12:40:44 | INFO: Blender create Mesh node Object_54
12:40:44 | INFO: Blender create Mesh node Object_55
12:40:44 | INFO: Blender create Mesh node Object_56
12:40:44 | INFO: Blender create Mesh node Object_57
12:40:44 | INFO: Blender create Mesh node Object_58
12:40:44 | INFO: Blender create Mesh node Object_59
12:40:44 | INFO: Blender create Mesh node Object_60
12:40:44 | INFO: Blender create Mesh node Object_61
12:40:44 | INFO: Blender create Mesh node Object_62
12:40:44 | INFO: Blender create Mesh node Object_63
12:40:44 | INFO: Blender create Mesh node Object_64
12:40:44 | INFO: Blender create Mesh node Object_65
12:40:44 | INFO: Blender create Mesh node Object_66
12:40:44 | INFO: Blender create Mesh node Object_67
12:40:44 | INFO: Blender create Mesh node Object_68
12:40:44 | INFO: Blender create Mesh node Object_69
12:40:44 | INFO: Blender create Mesh node Object_70
12:40:44 | INFO: Blender create Mesh node Object_71
12:40:44 | INFO: Blender create Mesh node Object_72
12:40:44 | INFO: Blender create Mesh node Object_73
12:40:44 | INFO: Blender create Mesh node Object_74
12:40:44 | INFO: Blender create Mesh node Object_75
12:40:44 | INFO: Blender create Mesh node Object_76
12:40:44 | INFO: Blender create Mesh node Object_77
12:40:44 | INFO: Blender create Mesh node Object_78
12:40:44 | INFO: Blender create Mesh node Object_79
12:40:44 | INFO: Blender create Mesh node Object_80
12:40:44 | INFO: Blender create Mesh node Object_81
12:40:44 | INFO: Blender create Mesh node Object_82
12:40:44 | INFO: Blender create Mesh node Object_83
12:40:44 | INFO: Blender create Mesh node Object_84
12:40:44 | INFO: Blender create Mesh node Object_85
12:40:44 | INFO: Blender create Mesh node Object_86
12:40:44 | INFO: Blender create Mesh node Object_87
12:40:44 | INFO: Blender create Mesh node Object_88
12:40:44 | INFO: Blender create Mesh node Object_89
12:40:44 | INFO: Blender create Mesh node Object_90
12:40:44 | INFO: Blender create Mesh node Object_91
12:40:44 | INFO: Blender create Mesh node Object_92
12:40:44 | INFO: Blender create Mesh node Object_93
12:40:44 | INFO: Blender create Mesh node Object_94
12:40:44 | INFO: Blender create Mesh node Object_95
12:40:44 | INFO: Blender create Mesh node Object_96
12:40:44 | INFO: Blender create Mesh node Object_97
12:40:44 | INFO: Blender create Mesh node Object_98
12:40:44 | INFO: Blender create Mesh node Object_99
12:40:44 | INFO: Blender create Mesh node Object_100
12:40:44 | INFO: Blender create Mesh node Object_101
12:40:44 | INFO: Blender create Mesh node Object_102
12:40:44 | INFO: Blender create Mesh node Object_103
12:40:44 | INFO: Blender create Mesh node Object_104
12:40:44 | INFO: Blender create Mesh node Object_105
12:40:44 | INFO: Blender create Mesh node Object_106
12:40:44 | INFO: Blender create Mesh node Object_107
12:40:44 | INFO: Blender create Mesh node Object_108
12:40:44 | INFO: Blender create Mesh node Object_109
12:40:44 | INFO: Blender create Mesh node Object_110
12:40:44 | INFO: Blender create Mesh node Object_111
12:40:44 | INFO: Blender create Mesh node Object_112
12:40:44 | INFO: Blender create Mesh node Object_113
12:40:44 | INFO: Blender create Mesh node Object_114
12:40:44 | INFO: Blender create Mesh node Object_115
12:40:44 | INFO: Blender create Mesh node Object_116
12:40:44 | INFO: Blender create Mesh node Object_117
12:40:44 | INFO: Blender create Mesh node Object_118
12:40:44 | INFO: Blender create Mesh node Object_119
12:40:44 | INFO: Blender create Mesh node Object_120
12:40:44 | INFO: Blender create Mesh node Object_121
12:40:44 | INFO: Blender create Mesh node Object_122
12:40:44 | INFO: Blender create Mesh node Object_123
12:40:44 | INFO: Blender create Mesh node Object_124
12:40:44 | INFO: Blender create Mesh node Object_125
12:40:44 | INFO: Blender create Mesh node Object_126
12:40:44 | INFO: Blender create Mesh node Object_127
12:40:44 | INFO: Blender create Mesh node Object_128
12:40:44 | INFO: Blender create Mesh node Object_129
12:40:44 | INFO: Blender create Mesh node Object_130
12:40:44 | INFO: Blender create Mesh node Object_131
12:40:44 | INFO: Blender create Mesh node Object_132
12:40:44 | INFO: Blender create Mesh node Object_133
12:40:44 | INFO: Blender create Mesh node Object_134
12:40:44 | INFO: Blender create Mesh node Object_135
12:40:44 | INFO: Blender create Mesh node Object_136
12:40:44 | INFO: Blender create Mesh node Object_137
12:40:44 | INFO: Blender create Mesh node Object_138
12:40:44 | INFO: Blender create Mesh node Object_139
12:40:44 | INFO: Blender create Mesh node Object_140
12:40:44 | INFO: Blender create Mesh node Object_141
12:40:44 | INFO: Blender create Mesh node Object_142
12:40:44 | INFO: Blender create Mesh node Object_143
12:40:44 | INFO: Blender create Mesh node Object_144
12:40:44 | INFO: Blender create Mesh node Object_145
12:40:44 | INFO: Blender create Mesh node Object_146
12:40:44 | INFO: Blender create Mesh node Object_147
12:40:44 | INFO: Blender create Mesh node Object_148
12:40:44 | INFO: Blender create Mesh node Object_149
12:40:44 | INFO: Blender create Mesh node Object_150
12:40:44 | INFO: Blender create Mesh node Object_151
12:40:44 | INFO: Blender create Mesh node Object_152
12:40:44 | INFO: Blender create Mesh node Object_153
12:40:44 | INFO: Blender create Mesh node Object_154
12:40:44 | INFO: Blender create Mesh node Object_155
12:40:44 | INFO: Blender create Mesh node Object_156
12:40:44 | INFO: Blender create Mesh node Object_157
12:40:44 | INFO: Blender create Mesh node Object_158
12:40:44 | INFO: Blender create Mesh node Object_159
12:40:44 | INFO: Blender create Mesh node Object_160
12:40:44 | INFO: Blender create Mesh node Object_161
12:40:44 | INFO: Blender create Mesh node Object_162
12:40:44 | INFO: Blender create Mesh node Object_163
12:40:44 | INFO: Blender create Mesh node Object_164
12:40:44 | INFO: Blender create Mesh node Object_165
12:40:44 | INFO: Blender create Mesh node Object_166
12:40:44 | INFO: Blender create Mesh node Object_167
12:40:44 | INFO: Blender create Mesh node Object_168
12:40:44 | INFO: Blender create Mesh node Object_169
12:40:44 | INFO: Blender create Mesh node Object_170
12:40:44 | INFO: Blender create Mesh node Object_171
12:40:44 | INFO: Blender create Mesh node Object_172
12:40:44 | INFO: Blender create Mesh node Object_173
12:40:44 | INFO: Blender create Mesh node Object_174
12:40:44 | INFO: Blender create Mesh node Object_175
12:40:44 | INFO: Blender create Mesh node Object_176
12:40:44 | INFO: Blender create Mesh node Object_177
12:40:44 | INFO: Blender create Mesh node Object_178
12:40:44 | INFO: Blender create Mesh node Object_179
12:40:44 | INFO: glTF import finished in 1.12s
00:03.844  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
D:\iscas2025\code\Not-F1\W14\source\reference.py:28: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
D:\iscas2025\code\Not-F1\W14\source\reference.py:30: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
00:25.782  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\BeforeHero.jpg'
00:48.188  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\BeforeRight.jpg'
01:09.516  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\BeforeWheel.jpg'
01:31.578  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\BeforeCockpit.jpg'
01:53.844  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\BeforeTail.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### compareAfter2560.log

````text
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
VTX 159 primitives 311666 triangles
Building wheels.py
Crown FL 0.3613901
Crown FR 0.3614463
Crown RL 0.3599567
Crown RR 0.3602882
Building brakes.py
Building fittings.py
Surface seats 152
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
00:08.469  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
W14 geometry 1103248 3244
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
D:\iscas2025\code\Not-F1\W14\source\reference.py:28: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
D:\iscas2025\code\Not-F1\W14\source\reference.py:30: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
00:33.313  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\AfterHero.jpg'
00:55.610  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\AfterRight.jpg'
01:19.594  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\AfterWheel.jpg'
01:42.985  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\AfterCockpit.jpg'
02:06.828  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\AfterTail.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### compareAfter1440.log

````text
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
Building shell.py
D:\iscas2025\code\Not-F1\W14\source\build.py:67: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=bpy.data.materials.new(key);m.use_nodes=True
VTX 159 primitives 311666 triangles
Building wheels.py
Crown FL 0.3613901
Crown FR 0.3614463
Crown RL 0.3599567
Crown RR 0.3602882
Building brakes.py
Building fittings.py
Surface seats 152
Building driver.py
Building helmet.py
Building rig.py
Building finish.py
00:08.906  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
W14 geometry 1103248 3244
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
D:\iscas2025\code\Not-F1\W14\source\reference.py:28: DeprecationWarning: 'World.use_nodes' is expected to be removed in Blender 6.0
  s.world=b.data.worlds.new('Pearl grey • fill');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.28,.31,.37,1)
D:\iscas2025\code\Not-F1\W14\source\reference.py:30: DeprecationWarning: 'Material.use_nodes' is expected to be removed in Blender 6.0
  m=b.data.materials.new('Studio floor');m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs[0].default_value=(.25,.275,.31,1);bs.inputs['Roughness'].default_value=.35;b.context.object.data.materials.append(m)
00:18.796  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\reference\AfterHero.jpg'
00:26.765  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\reference\AfterRight.jpg'
00:35.453  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\reference\AfterWheel.jpg'
00:43.640  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\reference\AfterCockpit.jpg'
00:51.828  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\reference\AfterTail.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### stock.log

````text
00:00.437  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\W14.blend"
13:06:14 | INFO: Data are loaded, start creating Blender stuff
13:06:14 | INFO: Blender create Mesh node Object_0
13:06:14 | INFO: Blender create Mesh node Object_1
13:06:14 | INFO: Blender create Mesh node Object_2
13:06:14 | INFO: Blender create Mesh node Object_3
13:06:14 | INFO: Blender create Mesh node Object_4
13:06:14 | INFO: Blender create Mesh node Object_5
13:06:14 | INFO: Blender create Mesh node Object_6
13:06:14 | INFO: Blender create Mesh node Object_7
13:06:14 | INFO: Blender create Mesh node Object_8
13:06:14 | INFO: Blender create Mesh node Object_9
13:06:14 | INFO: Blender create Mesh node Object_10
13:06:14 | INFO: Blender create Mesh node Object_11
13:06:14 | INFO: Blender create Mesh node Object_12
13:06:14 | INFO: Blender create Mesh node Object_13
13:06:14 | INFO: Blender create Mesh node Object_14
13:06:14 | INFO: Blender create Mesh node Object_15
13:06:14 | INFO: Blender create Mesh node Object_16
13:06:14 | INFO: Blender create Mesh node Object_17
13:06:14 | INFO: Blender create Mesh node Object_18
13:06:14 | INFO: Blender create Mesh node Object_19
13:06:14 | INFO: Blender create Mesh node Object_20
13:06:14 | INFO: Blender create Mesh node Object_21
13:06:14 | INFO: Blender create Mesh node Object_22
13:06:14 | INFO: Blender create Mesh node Object_23
13:06:14 | INFO: Blender create Mesh node Object_24
13:06:14 | INFO: Blender create Mesh node Object_25
13:06:14 | INFO: Blender create Mesh node Object_26
13:06:14 | INFO: Blender create Mesh node Object_27
13:06:14 | INFO: Blender create Mesh node Object_28
13:06:14 | INFO: Blender create Mesh node Object_29
13:06:14 | INFO: Blender create Mesh node Object_30
13:06:14 | INFO: Blender create Mesh node Object_31
13:06:14 | INFO: Blender create Mesh node Object_32
13:06:14 | INFO: Blender create Mesh node Object_33
13:06:14 | INFO: Blender create Mesh node Object_34
13:06:14 | INFO: Blender create Mesh node Object_35
13:06:14 | INFO: Blender create Mesh node Object_36
13:06:14 | INFO: Blender create Mesh node Object_37
13:06:14 | INFO: Blender create Mesh node Object_38
13:06:14 | INFO: Blender create Mesh node Object_39
13:06:14 | INFO: Blender create Mesh node Object_40
13:06:14 | INFO: Blender create Mesh node Object_41
13:06:14 | INFO: Blender create Mesh node Object_42
13:06:14 | INFO: Blender create Mesh node Object_43
13:06:14 | INFO: Blender create Mesh node Object_44
13:06:14 | INFO: Blender create Mesh node Object_45
13:06:14 | INFO: Blender create Mesh node Object_46
13:06:14 | INFO: Blender create Mesh node Object_47
13:06:14 | INFO: Blender create Mesh node Object_48
13:06:14 | INFO: Blender create Mesh node Object_49
13:06:14 | INFO: Blender create Mesh node Object_50
13:06:14 | INFO: Blender create Mesh node Object_51
13:06:15 | INFO: Blender create Mesh node Object_52
13:06:15 | INFO: Blender create Mesh node Object_53
13:06:15 | INFO: Blender create Mesh node Object_54
13:06:15 | INFO: Blender create Mesh node Object_55
13:06:15 | INFO: Blender create Mesh node Object_56
13:06:15 | INFO: Blender create Mesh node Object_57
13:06:15 | INFO: Blender create Mesh node Object_58
13:06:15 | INFO: Blender create Mesh node Object_59
13:06:15 | INFO: Blender create Mesh node Object_60
13:06:15 | INFO: Blender create Mesh node Object_61
13:06:15 | INFO: Blender create Mesh node Object_62
13:06:15 | INFO: Blender create Mesh node Object_63
13:06:15 | INFO: Blender create Mesh node Object_64
13:06:15 | INFO: Blender create Mesh node Object_65
13:06:15 | INFO: Blender create Mesh node Object_66
13:06:15 | INFO: Blender create Mesh node Object_67
13:06:15 | INFO: Blender create Mesh node Object_68
13:06:15 | INFO: Blender create Mesh node Object_69
13:06:15 | INFO: Blender create Mesh node Object_70
13:06:15 | INFO: Blender create Mesh node Object_71
13:06:15 | INFO: Blender create Mesh node Object_72
13:06:15 | INFO: Blender create Mesh node Object_73
13:06:15 | INFO: Blender create Mesh node Object_74
13:06:15 | INFO: Blender create Mesh node Object_75
13:06:15 | INFO: Blender create Mesh node Object_76
13:06:15 | INFO: Blender create Mesh node Object_77
13:06:15 | INFO: Blender create Mesh node Object_78
13:06:15 | INFO: Blender create Mesh node Object_79
13:06:15 | INFO: Blender create Mesh node Object_80
13:06:15 | INFO: Blender create Mesh node Object_81
13:06:15 | INFO: Blender create Mesh node Object_82
13:06:15 | INFO: Blender create Mesh node Object_83
13:06:15 | INFO: Blender create Mesh node Object_84
13:06:15 | INFO: Blender create Mesh node Object_85
13:06:15 | INFO: Blender create Mesh node Object_86
13:06:15 | INFO: Blender create Mesh node Object_87
13:06:15 | INFO: Blender create Mesh node Object_88
13:06:15 | INFO: Blender create Mesh node Object_89
13:06:15 | INFO: Blender create Mesh node Object_90
13:06:15 | INFO: Blender create Mesh node Object_91
13:06:15 | INFO: Blender create Mesh node Object_92
13:06:15 | INFO: Blender create Mesh node Object_93
13:06:15 | INFO: Blender create Mesh node Object_94
13:06:15 | INFO: Blender create Mesh node Object_95
13:06:15 | INFO: Blender create Mesh node Object_96
13:06:15 | INFO: Blender create Mesh node Object_97
13:06:15 | INFO: Blender create Mesh node Object_98
13:06:15 | INFO: Blender create Mesh node Object_99
13:06:15 | INFO: Blender create Mesh node Object_100
13:06:15 | INFO: Blender create Mesh node Object_101
13:06:15 | INFO: Blender create Mesh node Object_102
13:06:15 | INFO: Blender create Mesh node Object_103
13:06:15 | INFO: Blender create Mesh node Object_104
13:06:15 | INFO: Blender create Mesh node Object_105
13:06:15 | INFO: Blender create Mesh node Object_106
13:06:15 | INFO: Blender create Mesh node Object_107
13:06:15 | INFO: Blender create Mesh node Object_108
13:06:15 | INFO: Blender create Mesh node Object_109
13:06:15 | INFO: Blender create Mesh node Object_110
13:06:15 | INFO: Blender create Mesh node Object_111
13:06:15 | INFO: Blender create Mesh node Object_112
13:06:15 | INFO: Blender create Mesh node Object_113
13:06:15 | INFO: Blender create Mesh node Object_114
13:06:15 | INFO: Blender create Mesh node Object_115
13:06:15 | INFO: Blender create Mesh node Object_116
13:06:15 | INFO: Blender create Mesh node Object_117
13:06:15 | INFO: Blender create Mesh node Object_118
13:06:15 | INFO: Blender create Mesh node Object_119
13:06:15 | INFO: Blender create Mesh node Object_120
13:06:15 | INFO: Blender create Mesh node Object_121
13:06:15 | INFO: Blender create Mesh node Object_122
13:06:15 | INFO: Blender create Mesh node Object_123
13:06:15 | INFO: Blender create Mesh node Object_124
13:06:15 | INFO: Blender create Mesh node Object_125
13:06:15 | INFO: Blender create Mesh node Object_126
13:06:15 | INFO: Blender create Mesh node Object_127
13:06:15 | INFO: Blender create Mesh node Object_128
13:06:15 | INFO: Blender create Mesh node Object_129
13:06:15 | INFO: Blender create Mesh node Object_130
13:06:15 | INFO: Blender create Mesh node Object_131
13:06:15 | INFO: Blender create Mesh node Object_132
13:06:15 | INFO: Blender create Mesh node Object_133
13:06:15 | INFO: Blender create Mesh node Object_134
13:06:15 | INFO: Blender create Mesh node Object_135
13:06:15 | INFO: Blender create Mesh node Object_136
13:06:15 | INFO: Blender create Mesh node Object_137
13:06:15 | INFO: Blender create Mesh node Object_138
13:06:15 | INFO: Blender create Mesh node Object_139
13:06:15 | INFO: Blender create Mesh node Object_140
13:06:15 | INFO: Blender create Mesh node Object_141
13:06:15 | INFO: Blender create Mesh node Object_142
13:06:15 | INFO: Blender create Mesh node Object_143
13:06:15 | INFO: Blender create Mesh node Object_144
13:06:15 | INFO: Blender create Mesh node Object_145
13:06:15 | INFO: Blender create Mesh node Object_146
13:06:15 | INFO: Blender create Mesh node Object_147
13:06:15 | INFO: Blender create Mesh node Object_148
13:06:15 | INFO: Blender create Mesh node Object_149
13:06:15 | INFO: Blender create Mesh node Object_150
13:06:15 | INFO: Blender create Mesh node Object_151
13:06:15 | INFO: Blender create Mesh node Object_152
13:06:15 | INFO: Blender create Mesh node Object_153
13:06:15 | INFO: Blender create Mesh node Object_154
13:06:15 | INFO: Blender create Mesh node Object_155
13:06:15 | INFO: Blender create Mesh node Object_156
13:06:15 | INFO: Blender create Mesh node Object_157
13:06:15 | INFO: Blender create Mesh node Object_158
13:06:15 | INFO: Blender create Mesh node Object_159
13:06:15 | INFO: Blender create Mesh node Object_160
13:06:15 | INFO: Blender create Mesh node Object_161
13:06:15 | INFO: Blender create Mesh node Object_162
13:06:15 | INFO: Blender create Mesh node Object_163
13:06:15 | INFO: Blender create Mesh node Object_164
13:06:15 | INFO: Blender create Mesh node Object_165
13:06:15 | INFO: Blender create Mesh node Object_166
13:06:15 | INFO: Blender create Mesh node Object_167
13:06:15 | INFO: Blender create Mesh node Object_168
13:06:15 | INFO: Blender create Mesh node Object_169
13:06:15 | INFO: Blender create Mesh node Object_170
13:06:15 | INFO: Blender create Mesh node Object_171
13:06:15 | INFO: Blender create Mesh node Object_172
13:06:15 | INFO: Blender create Mesh node Object_173
13:06:16 | INFO: Blender create Mesh node Object_174
13:06:16 | INFO: Blender create Mesh node Object_175
13:06:16 | INFO: Blender create Mesh node Object_176
13:06:16 | INFO: Blender create Mesh node Object_177
13:06:16 | INFO: Blender create Mesh node Object_178
13:06:16 | INFO: Blender create Mesh node Object_179
13:06:16 | INFO: glTF import finished in 2.02s
00:07.281  cycles           | WARNING HIPEW initialization failed: Error opening HIP dynamic library
Cycles OPTIX ['NVIDIA GeForce RTX 4060']
VTX studio 180 meshes 22 wheel parts 30 cameras
01:15.750  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Top.jpg'
02:30.437  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Deck.jpg'
03:27.547  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\HeadOn.jpg'
03:55.406  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Sculpt.jpg'
05:06.172  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Trackside.jpg'
06:03.562  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Hero.jpg'
06:53.625  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Flank.jpg'
07:42.203  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Starboard.jpg'
08:38.344  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Tail.jpg'
09:33.391  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Ground.jpg'
10:26.797  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Spine.jpg'
11:06.969  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Rear.jpg'
11:42.391  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\DRS.jpg'
12:19.578  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Exhaust.jpg'
13:02.734  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Rim.jpg'
13:47.375  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Service.jpg'
14:28.484  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Brake.jpg'
15:02.484  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Axle.jpg'
15:38.844  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Rotor.jpg'
16:12.031  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Hardware.jpg'
16:45.875  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Suspension.jpg'
17:28.453  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Front.jpg'
18:23.922  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Driver.jpg'
19:01.781  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Halo.jpg'
19:35.594  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Crown.jpg'
20:14.703  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Helmet44.jpg'
20:52.250  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Hands.jpg'
21:24.891  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Shift.jpg'
22:03.953  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Inlet.jpg'
22:39.750  render           | Saved: 'D:\iscas2025\code\Not-F1\W14\previews\original\Carbon.jpg'
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### album.log

````text
render 30 previews
game 32 previews
````

### image-audit.log

````text
IMAGES OK 30 studio pairs 5 reference angles, 14 original game, 32 in-game, 62 thumbs
At least 3840px ['Top', 'HeadOn', 'Trackside', 'Hero', 'Flank', 'Starboard', 'Tail', 'Ground', 'Driver']
````

### repro.log

````text
W14 / cache
174 24 NUMBERS 778 3 -0.221 0.722 -2.64 0.221 1.17 1.961
175 2 STICKERS 5480 15 -1.248 0.232 -4.133 1.248 0.736 -2.649
176 1 BODY 44422 29 -1.284 0.209 -4.167 1.284 0.735 -2.642
177 34 CAMERAS 2176 6 -0.363 0.626 -2.913 0.363 0.674 -2.724
178 2 STICKERS 5925 15 -0.831 0.224 -2.264 0.831 1.314 1.425
179 1 BODY 516 2 -0.872 0.631 -0.876 0.872 0.785 -0.7
W14 / calibrate
W14 502 350614 311666 3.5904123 [0.0, 0.5368165345191955, -0.8564938539862633] [[-0.12808655690401793, 0.5573352448344231, -0.8504938539862633], [0.12808655690401793, 0.5573352448344231, -0.8504938539862633]] [0.0, 0.9935179392814637, 2.1252406709194185]
FL {'center': [-0.8367272512427462, 0.3665800424625784, -1.9956338160941285], 'axis': [-0.9978013701690978, 0.06627537769542548, -6.8588614040877025e-09], 'camber_deg': 3.8000848292970275, 'tread_radius': 0.3606677401629767, 'rim_circles': 30, 'rim_camber_deg': 3.8, 'rim_fit_rms_mm': 0.00428674774591027, 'tread_center_offset_mm': [-0.053342674919298894, -0.021189364465490357], 'cover_max': 0.18792973846684569}
FR {'center': [0.8367226877840958, 0.3667123419230462, -1.9956338264034699], 'axis': [0.9978013562612326, 0.06627558708335857, 3.3546012360411055e-08], 'camber_deg': 3.8000968527771395, 'tread_radius': 0.36066761259165425, 'rim_circles': 28, 'rim_camber_deg': 3.8, 'rim_fit_rms_mm': 0.0042916430669405654, 'tread_center_offset_mm': [-0.04455646799000901, -0.021029590470567072], 'cover_max': 0.19383270793420415}
RL {'center': [-0.8129094634375649, 0.36204869096204356, 1.5947785137572992], 'axis': [-0.9996572293146057, 0.02618060119716557, 2.8721293614954695e-08], 'camber_deg': 1.5002093668943035, 'tread_radius': 0.360005946263018, 'rim_circles': 43, 'rim_camber_deg': 2.0, 'rim_fit_rms_mm': 0.012678948680244358, 'tread_center_offset_mm': [-0.02668746794942667, -0.01275280953283442], 'cover_max': 0.2306368192767272}
RR {'center': [0.8129080567768343, 0.3623801657946796, 1.5947785153826488], 'axis': [0.999657225266476, 0.026180755766946322, 3.647502210085856e-08], 'camber_deg': 1.5002182261270842, 'tread_radius': 0.359994653398108, 'rim_circles': 44, 'rim_camber_deg': 1.0, 'rim_fit_rms_mm': 0.012713791206430984, 'tread_center_offset_mm': [-0.05541628901456486, -0.012877839968838956], 'cover_max': 0.232999189312727}
W14 / instruments
W14 44 · garment, helmet and steering maps ready
W14 / export
13:00:59 | INFO: Primitives created: 1
13:01:02 | INFO: Finished glTF 2.0 export in 9.601365804672241 s

Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
W14 / finish
W14.glb VTX normals restored: 220682
W14.glb fillet tangent frames completed: 18
W14 / build
W14 geometry 1103248 3244
Info: Packed 69 file(s)
Info: Saved as "W14.blend"
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
W14 / validate
  IMAGE_NPOT_DIMENSIONS: [
    9,
    '/images/35',
    'Image has non-power-of-two dimensions: 768x768.'
  ]
}
W14 / geometry
{'meshes': 3185, 'triangles': 1167312, 'preserved': 311666, 'groups_checked': 159, 'textures_checked': 73, 'max_position_m': np.float64(2.592831907767321e-07), 'max_uv': np.float64(0.0), 'max_normal_deg': np.float64(0.03282565201789775), 'normal_p99_deg': np.float64(0.011520923246905684)}
W14 / blend
00:00.328  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\work\repro\W14\W14.blend"
{'version': '5.3.1', 'autoexec': False, 'images': 69, 'missing': [], 'cameras': 30, 'collections': 34, 'drivers': 702, 'invalid': [], 'props': ('Steer', 'Roll', 'Throttle', 'Brake', 'DRS', 'Upshift', 'Downshift', 'Service'), 'brake_closes': True, 'service_m': {'FL': 0.7100000370703103, 'FR': 0.7099999629580209, 'RL': 0.7099999709308312, 'RR': 0.7099999740461709}, 'max_actuator_error_m': 2.384185791015625e-07, 'drs_steps': 31, 'front_wing_static': ['175 | 固定前翼及鼻锥', '176 | 固定前翼及鼻锥', '177 | 固定前翼及鼻锥'], 'steering': True, 'neutral': True}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
W14 / hands
button 0 0 end 0
finger_mm 0.4075991213321686 0.41015180945396423 end 0.4088805615901947
thumb_mm 0.0638953447341919 0.5589962005615234 end 0.4035663604736328
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
W14 / clearance
Tyres 76 max pavement residual (mm) 2.9802322387695312e-05
Wrist 74 min overlaps 99 173
DRS 306 poses 0 intersections
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### repro-geo.log

````text
{'meshes': 3185, 'triangles': 1167312, 'preserved': 311666, 'groups_checked': 159, 'bijective': True, 'source_pixels_checked': 73, 'textures_checked': 73, 'max_position_m': np.float64(2.592831907767321e-07), 'max_uv': np.float64(0.0), 'max_normal_deg': np.float64(0.03282565201789775), 'normal_p99_deg': np.float64(0.011520923246905684)}
````

### repro-bake.log

````text
mercedes_w14_detail 828225 vertices, baking
mercedes_w14_detail 397 batches
````

### repro-pack.log

````text
{
  id: 'mercedes_w14_detail',
  triangles: [ 194961, 447637, 1167312 ],
  vertices: 828225,
  bytes: 22182479,
  batches: 397,
  maps: 69,
  groups: 59
}
````

### repro-payload.log

````text
{
  "vertices": 828225,
  "triangles": [
    194961,
    447637,
    1167312
  ],
  "protected_batches": 61,
  "batches": 397,
  "vertex_max_component_m": 4.202127456665039e-05,
  "uv_max_component": 0.0009700264781713486,
  "grain_max_component": 0.0009700264781713486,
  "normal_max_component": 1.525920744283038e-05,
  "ao": [
    38,
    255
  ],
  "original_rgba": {
    "BODY_01": {
      "size": [
        1024,
        1024
      ],
      "rgba_sha256": "4cac7cf27d8da7107e57b1c330f3b0a01b5340aa105d79e3358dc7adc634d149"
    },
    "STICKERS_02": {
      "size": [
        1024,
        1024
      ],
      "rgba_sha256": "1e8e0802bfb6a19a691943c3485ad7ca8292c928c6a43c7bc5c1da5354ab0e40"
    },
    "GLASS_33": {
      "size": [
        32,
        32
      ],
      "rgba_sha256": "9de7d6a2f0ed7d56ec87b26592720d325385b00ed0b22c9f161609d98cfe3746"
    },
    "NUMBERS_24": {
      "size": [
        1024,
        1024
      ],
      "rgba_sha256": "0750b0c8f01057153a9c954002968e0d33168577000f03e79b3abda51f5376f0"
    }
  },
  "sha256": "48cd42a6d93e1d2bd41ebf48989140ce0c76832ab7d28d6c8f700723fb1db177"
}
W14 PAYLOAD OK
````

### repro-clearance.log

````text
00:00.453  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\work\repro\W14\W14.blend"
fixed parts 987
Helmet {'shell': {}, 'visor': {}}
Knuckles {'FL': {}, 'FR': {}, 'RL': {}, 'RR': {}}
Tyres 76 max pavement residual (mm) 2.9802322387695312e-05
Wrist 74 min overlaps 99 173
Helmet motion 185 poses
Tyre service 44 poses
DRS 306 poses 0 intersections
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### repro-compare.log

````text
REBUILD OK 10065 6 18 tangent components max 0.00010001659393310547 maps 97 game 48cd42a6d93e1d2bd41ebf48989140ce0c76832ab7d28d6c8f700723fb1db177
````

### gallery-photos.log

````text
{ width: 1440, overflow: 0, cut: [] }
{ width: 1180, overflow: 0, cut: [] }
{ width: 820, overflow: 0, cut: [] }
{ width: 390, overflow: 0, cut: [] }
{ width: 360, overflow: 0, cut: [] }
{ width: 320, overflow: 0, cut: [] }
整车 9 OK
车体与翼片 9 OK
轮组与制动 5 OK
车手与座舱 7 OK
驾驶 6 OK
查看模型 14 OK
进站 5 OK
双车正赛 7 OK
IMAGE AND TOUCH OK 62 30
````

### film.log

````text
已载入 w14-studio
CLIP Hero 0 210 0 0.0 0.00
CLIP Rim 210 120 0 0.0 0.00
CLIP Rotor 330 150 0 0.0 0.00
CLIP Helmet 480 135 0 0.0 0.00
CLIP DRS 615 180 0 0.0 1.00
CLIP Speed 795 360 1 197.6 1.00
CLIP Chase 1155 195 0 232.6 1.00
CLIP Driver 1350 210 1 254.3 0.91
已载入 w14-pit
CLIP Service 1560 255 2 26.5 0.00
已载入 w14
CLIP Lights 1815 105 1 0.0 0.00
CLIP Race 1920 180 2 68.7 0.00
CLIP Battle 2100 240 0 215.2 0.00
已载入 w14-inspect
CLIP Tail 2340 180 0 0.0 0.00
WEBGL FILM OK 60 2520 42
````

### ffprobe.log

````text
{
    "streams": [
        {
            "index": 0,
            "codec_name": "h264",
            "codec_type": "video",
            "width": 1920,
            "height": 1080,
            "pix_fmt": "yuv420p",
            "r_frame_rate": "60/1",
            "duration": "42.000000",
            "nb_frames": "2520",
            "side_data_list": [
                {

                }
            ]
        }
    ],
    "format": {
        "duration": "42.000000",
        "size": "166855148"
    }
}
````

### video-decode.log

````text

````

### gallery.log

````text
{ width: 1440, overflow: 0, cut: [] }
{ width: 1180, overflow: 0, cut: [] }
{ width: 820, overflow: 0, cut: [] }
{ width: 390, overflow: 0, cut: [] }
{ width: 360, overflow: 0, cut: [] }
{ width: 320, overflow: 0, cut: [] }
整车 9 OK
车体与翼片 9 OK
轮组与制动 5 OK
车手与座舱 7 OK
驾驶 6 OK
查看模型 14 OK
进站 5 OK
双车正赛 7 OK
VIDEO OK 1920 1080 42
GALLERY OK
````

### audit.log

````text
Candidate members 455
Relative Markdown links 122 failed []
Python syntax OK
Inline JavaScript syntax OK
Published shared file drift []
Shared source SHA-256 verified 13
Preview entry True
RESOURCE AUDIT OK
````

### package.log

````text
ZIP OK 456 1006571095 4c85020af69c720708a8d261b3d7d548dedf47891603097337f316cbd1cfa18a
EXTRACT OK {"time": "2026-12-26T13:34:09.224068+08:00", "author": "Codex", "archive": "W14.zip", "bytes": 1006571095, "sha256": "4c85020af69c720708a8d261b3d7d548dedf47891603097337f316cbd1cfa18a", "files": 456, "verified": 455, "crc_errors": 0, "unpacked_bytes": 1208514293, "unpacked": "work/unpack-c7iuc1bk"}
````

### packed-blend.log

````text
00:00.359  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\work\unpack-c7iuc1bk\W14\W14.blend"
{'version': '5.3.1', 'autoexec': False, 'images': 69, 'missing': [], 'cameras': 30, 'collections': 34, 'drivers': 702, 'invalid': [], 'props': ('Steer', 'Roll', 'Throttle', 'Brake', 'DRS', 'Upshift', 'Downshift', 'Service'), 'brake_closes': True, 'service_m': {'FL': 0.7100000370703103, 'FR': 0.7099999629580209, 'RL': 0.7099999709308312, 'RR': 0.7099999740461709}, 'max_actuator_error_m': 2.384185791015625e-07, 'drs_steps': 31, 'front_wing_static': ['175 | 固定前翼及鼻锥', '176 | 固定前翼及鼻锥', '177 | 固定前翼及鼻锥'], 'steering': True, 'neutral': True}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### packed-import.log

````text
13:34:12 | INFO: Data are loaded, start creating Blender stuff
13:34:12 | INFO: Blender create Mesh node 000 | GEARBOX
13:34:12 | INFO: Blender create Mesh node 001 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 002 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 003 | Halo 与贴花
13:34:12 | INFO: Blender create Mesh node 004 | Halo 与贴花
13:34:12 | INFO: Blender create Mesh node 005 | Halo 与贴花
13:34:12 | INFO: Blender create Mesh node 006 | Halo 与贴花
13:34:12 | INFO: Blender create Mesh node 007 | 灯组
13:34:12 | INFO: Blender create Mesh node 008 | pack_leds
13:34:12 | INFO: Blender create Mesh node 009 | pack_leds
13:34:12 | INFO: Blender create Mesh node 010 | CAMERA_TOP
13:34:12 | INFO: Blender create Mesh node 011 | ledv
13:34:12 | INFO: Blender create Mesh node 012 | ledv
13:34:12 | INFO: Blender create Mesh node 013 | ledv
13:34:12 | INFO: Blender create Mesh node 014 | ledv
13:34:12 | INFO: Blender create Mesh node 015 | ledv
13:34:12 | INFO: Blender create Mesh node 016 | ledv
13:34:12 | INFO: Blender create Mesh node 017 | ledv
13:34:12 | INFO: Blender create Mesh node 018 | CAMERA_TOP
13:34:12 | INFO: Blender create Mesh node 019 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 020 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 021 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 022 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 023 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 024 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 025 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 026 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 027 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 028 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 029 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 030 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 031 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 032 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 033 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 034 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 035 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 036 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 037 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 038 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 039 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 040 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 041 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 042 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 045 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 046 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 047 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 048 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 049 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 075 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 076 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 077 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 078 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 079 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 080 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 081 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 082 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 083 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 084 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 085 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 086 | 悬架连杆
13:34:12 | INFO: Blender create Mesh node 094 | 排气外管
13:34:12 | INFO: Blender create Mesh node 095 | 固定主翼、端板与支座
13:34:12 | INFO: Blender create Mesh node 099 | 固定主翼、端板与支座
13:34:12 | INFO: Blender create Mesh node 100 | 灯组
13:34:12 | INFO: Blender create Mesh node 101 | 灯组
13:34:12 | INFO: Blender create Mesh node 102 | 固定主翼、端板与支座
13:34:12 | INFO: Blender create Mesh node 103 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 104 | GLASS
13:34:12 | INFO: Blender create Mesh node 105 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 106 | 车身贴花
13:34:12 | INFO: Blender create Mesh node 107 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 108 | CAMERAS
13:34:12 | INFO: Blender create Mesh node 162 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 164 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 166 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 167 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 168 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 169 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 170 | 车身与底板
13:34:12 | INFO: Blender create Mesh node 171 | BLACK
13:34:12 | INFO: Blender create Mesh node 173 | 驾驶舱、线束与内饰
13:34:12 | INFO: Blender create Mesh node 174 | 荧光黄 44
13:34:12 | INFO: Blender create Mesh node 175 | 固定前翼及鼻锥
13:34:12 | INFO: Blender create Mesh node 176 | 固定前翼及鼻锥
13:34:12 | INFO: Blender create Mesh node 177 | 固定前翼及鼻锥
13:34:12 | INFO: Blender create Mesh node 178 | 车身贴花
13:34:12 | INFO: Blender create Mesh node 179 | 车身与底板
13:34:12 | INFO: Blender create Mesh node DRS • piston
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.001
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.002
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.003
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.004
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.005
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.006
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.007
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.008
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.009
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.010
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.011
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.012
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.013
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.014
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.015
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.016
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.017
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.018
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.019
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.020
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.021
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.022
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.023
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.024
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.025
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.026
13:34:12 | INFO: Blender create Mesh node Body • Dzus • bevel.027
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.001
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.002
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.003
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.004
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.005
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.006
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.007
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.008
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.009
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.010
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.011
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.012
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.013
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.014
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.015
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.016
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.017
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.018
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.019
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.020
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.021
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.022
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.023
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.024
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.025
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.026
13:34:12 | INFO: Blender create Mesh node Body • Dzus • hex socket.027
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.001
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.002
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.003
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.004
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.005
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.006
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.007
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.008
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.009
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.010
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.011
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.012
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.013
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.014
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.015
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.016
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.017
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.018
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.019
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.020
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.021
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.022
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.023
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.024
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.025
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.026
13:34:12 | INFO: Blender create Mesh node Body • Dzus • recess.027
13:34:12 | INFO: Blender create Mesh node Camera • optics
13:34:12 | INFO: Blender create Mesh node Camera • optics.001
13:34:12 | INFO: Blender create Mesh node Camera • optics.002
13:34:12 | INFO: Blender create Mesh node Camera • screw • bevel
13:34:12 | INFO: Blender create Mesh node Camera • screw • bevel.001
13:34:12 | INFO: Blender create Mesh node Camera • screw • bevel.002
13:34:12 | INFO: Blender create Mesh node Camera • screw • bevel.003
13:34:12 | INFO: Blender create Mesh node Camera • screw • bevel.004
13:34:12 | INFO: Blender create Mesh node Camera • screw • bevel.005
13:34:12 | INFO: Blender create Mesh node Camera • screw • hex socket
13:34:12 | INFO: Blender create Mesh node Camera • screw • hex socket.001
13:34:12 | INFO: Blender create Mesh node Camera • screw • hex socket.002
13:34:12 | INFO: Blender create Mesh node Camera • screw • hex socket.003
13:34:12 | INFO: Blender create Mesh node Camera • screw • hex socket.004
13:34:12 | INFO: Blender create Mesh node Camera • screw • hex socket.005
13:34:12 | INFO: Blender create Mesh node Camera • screw • recess
13:34:12 | INFO: Blender create Mesh node Camera • screw • recess.001
13:34:12 | INFO: Blender create Mesh node Camera • screw • recess.002
13:34:12 | INFO: Blender create Mesh node Camera • screw • recess.003
13:34:12 | INFO: Blender create Mesh node Camera • screw • recess.004
13:34:12 | INFO: Blender create Mesh node Camera • screw • recess.005
13:34:12 | INFO: Blender create Mesh node Cockpit • welt
13:34:12 | INFO: Blender create Mesh node Cockpit • welt.001
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.001
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.002
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.003
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.004
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.005
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.006
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.007
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.008
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.009
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.010
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.011
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.012
13:34:12 | INFO: Blender create Mesh node Cowling • seat • bevel.013
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.001
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.002
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.003
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.004
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.005
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.006
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.007
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.008
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.009
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.010
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.011
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.012
13:34:12 | INFO: Blender create Mesh node Cowling • seat • hex socket.013
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.001
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.002
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.003
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.004
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.005
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.006
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.007
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.008
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.009
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.010
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.011
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.012
13:34:12 | INFO: Blender create Mesh node Cowling • seat • recess.013
13:34:12 | INFO: Blender create Mesh node DRS • pin
13:34:12 | INFO: Blender create Mesh node DRS • shaft cap • bevel
13:34:12 | INFO: Blender create Mesh node DRS • shaft cap • bevel.001
13:34:12 | INFO: Blender create Mesh node DRS • shaft cap • hex socket
13:34:12 | INFO: Blender create Mesh node DRS • shaft cap • hex socket.001
13:34:12 | INFO: Blender create Mesh node DRS • shaft cap • recess
13:34:12 | INFO: Blender create Mesh node DRS • shaft cap • recess.001
13:34:12 | INFO: Blender create Mesh node DRS • shoulder • bevel
13:34:12 | INFO: Blender create Mesh node DRS • shoulder • bevel.001
13:34:12 | INFO: Blender create Mesh node DRS • shoulder • hex socket
13:34:12 | INFO: Blender create Mesh node DRS • shoulder • hex socket.001
13:34:12 | INFO: Blender create Mesh node DRS • shoulder • recess
13:34:12 | INFO: Blender create Mesh node DRS • shoulder • recess.001
13:34:12 | INFO: Blender create Mesh node DRS • trunnion
13:34:12 | INFO: Blender create Mesh node DRS • trunnion.001
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.001
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.002
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.003
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.004
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.005
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.006
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.007
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.008
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • bevel.009
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.001
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.002
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.003
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.004
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.005
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.006
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.007
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.008
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • hex socket.009
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • recess
13:34:12 | INFO: Blender create Mesh node Endplate • clamp • recess.001
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.002
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.003
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.004
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.005
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.006
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.007
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.008
13:34:13 | INFO: Blender create Mesh node Endplate • clamp • recess.009
13:34:13 | INFO: Blender create Mesh node Exhaust • stacked weld
13:34:13 | INFO: Blender create Mesh node Exhaust • stacked weld.001
13:34:13 | INFO: Blender create Mesh node Exhaust • stacked weld.002
13:34:13 | INFO: Blender create Mesh node Flap • stay
13:34:13 | INFO: Blender create Mesh node Flap • stay.001
13:34:13 | INFO: Blender create Mesh node Flap • turnbuckle
13:34:13 | INFO: Blender create Mesh node Flap • turnbuckle.001
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.001
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.002
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.003
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.004
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.005
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.006
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.007
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.008
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.009
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.010
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.011
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.012
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.013
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.014
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.015
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.016
13:34:13 | INFO: Blender create Mesh node Foil • insert • bevel.017
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.001
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.002
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.003
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.004
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.005
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.006
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.007
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.008
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.009
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.010
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.011
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.012
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.013
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.014
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.015
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.016
13:34:13 | INFO: Blender create Mesh node Foil • insert • hex socket.017
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.001
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.002
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.003
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.004
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.005
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.006
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.007
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.008
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.009
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.010
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.011
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.012
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.013
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.014
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.015
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.016
13:34:13 | INFO: Blender create Mesh node Foil • insert • recess.017
13:34:13 | INFO: Blender create Mesh node Footwell • heel stop
13:34:13 | INFO: Blender create Mesh node Footwell • heel stop.001
13:34:13 | INFO: Blender create Mesh node Front • clevis
13:34:13 | INFO: Blender create Mesh node Front • clevis.001
13:34:13 | INFO: Blender create Mesh node Front • clevis.002
13:34:13 | INFO: Blender create Mesh node Front • clevis.003
13:34:13 | INFO: Blender create Mesh node Halo • screw • bevel
13:34:13 | INFO: Blender create Mesh node Halo • screw • bevel.001
13:34:13 | INFO: Blender create Mesh node Halo • screw • hex socket
13:34:13 | INFO: Blender create Mesh node Halo • screw • hex socket.001
13:34:13 | INFO: Blender create Mesh node Halo • screw • recess
13:34:13 | INFO: Blender create Mesh node Halo • screw • recess.001
13:34:13 | INFO: Blender create Mesh node 043 | 原车束带与锁扣
13:34:13 | INFO: Blender create Mesh node 044 | 原车束带与锁扣
13:34:13 | INFO: Blender create Mesh node 172 | 原车束带与锁扣
13:34:13 | INFO: Blender create Mesh node Harness • shoulder anchor
13:34:13 | INFO: Blender create Mesh node Harness • shoulder anchor.001
13:34:13 | INFO: Blender create Mesh node Headrest • bolster
13:34:13 | INFO: Blender create Mesh node Headrest • bolster.001
13:34:13 | INFO: Blender create Mesh node Headrest • centre join
13:34:13 | INFO: Blender create Mesh node Headrest • centre welt
13:34:13 | INFO: Blender create Mesh node Headrest • forward roll
13:34:13 | INFO: Blender create Mesh node Headrest • forward roll.001
13:34:13 | INFO: Blender create Mesh node Headrest • stitch
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.001
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.002
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.003
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.004
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.005
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.006
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.007
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.008
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.009
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.010
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.011
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.012
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.013
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.014
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.015
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.016
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.017
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.018
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.019
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.020
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.021
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.022
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.023
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.024
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.025
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.026
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.027
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.028
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.029
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.030
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.031
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.032
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.033
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.034
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.035
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.036
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.037
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.038
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.039
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.040
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.041
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.042
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.043
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.044
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.045
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.046
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.047
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.048
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.049
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.050
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.051
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.052
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.053
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.054
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.055
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.056
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.057
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.058
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.059
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.060
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.061
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.062
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.063
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.064
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.065
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.066
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.067
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.068
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.069
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.070
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.071
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.072
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.073
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.074
13:34:13 | INFO: Blender create Mesh node Headrest • stitch.075
13:34:13 | INFO: Blender create Mesh node DRS • cylinder
13:34:13 | INFO: Blender create Mesh node DRS • seal
13:34:13 | INFO: Blender create Mesh node Joint • panel gap
13:34:13 | INFO: Blender create Mesh node Joint • panel gap.001
13:34:13 | INFO: Blender create Mesh node Joint • panel gap.002
13:34:13 | INFO: Blender create Mesh node Joint • panel gap.003
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • bevel
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • bevel.001
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • bevel.002
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • bevel.003
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • hex socket
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • hex socket.001
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • hex socket.002
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • hex socket.003
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • recess
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • recess.001
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • recess.002
13:34:13 | INFO: Blender create Mesh node Lamp • retainer • recess.003
13:34:13 | INFO: Blender create Mesh node Link • pin • bevel
13:34:13 | INFO: Blender create Mesh node Link • pin • bevel.001
13:34:13 | INFO: Blender create Mesh node Link • pin • bevel.002
13:34:13 | INFO: Blender create Mesh node Link • pin • bevel.003
13:34:13 | INFO: Blender create Mesh node Link • pin • hex socket
13:34:13 | INFO: Blender create Mesh node Link • pin • hex socket.001
13:34:13 | INFO: Blender create Mesh node Link • pin • hex socket.002
13:34:13 | INFO: Blender create Mesh node Link • pin • hex socket.003
13:34:13 | INFO: Blender create Mesh node Link • pin • recess
13:34:13 | INFO: Blender create Mesh node Link • pin • recess.001
13:34:13 | INFO: Blender create Mesh node Link • pin • recess.002
13:34:13 | INFO: Blender create Mesh node Link • pin • recess.003
13:34:13 | INFO: Blender create Mesh node Loom • clip
13:34:13 | INFO: Blender create Mesh node Loom • clip.001
13:34:13 | INFO: Blender create Mesh node Loom • clip.002
13:34:13 | INFO: Blender create Mesh node Loom • clip.003
13:34:13 | INFO: Blender create Mesh node Loom • clip.004
13:34:13 | INFO: Blender create Mesh node Loom • clip.005
13:34:13 | INFO: Blender create Mesh node Loom • clip.006
13:34:13 | INFO: Blender create Mesh node Loom • clip.007
13:34:13 | INFO: Blender create Mesh node Loom • strain relief • braid
13:34:13 | INFO: Blender create Mesh node Loom • strain relief • crimp
13:34:13 | INFO: Blender create Mesh node Loom • strain relief • crimp.001
13:34:13 | INFO: Blender create Mesh node Loom • strain relief • crimp.002
13:34:13 | INFO: Blender create Mesh node Loom • stripe
13:34:13 | INFO: Blender create Mesh node Loom • stripe.001
13:34:13 | INFO: Blender create Mesh node Loom • stripe.002
13:34:13 | INFO: Blender create Mesh node Loom • stripe.003
13:34:13 | INFO: Blender create Mesh node Loom • stripe.004
13:34:13 | INFO: Blender create Mesh node Loom • stripe.005
13:34:13 | INFO: Blender create Mesh node Loom • stripe.006
13:34:13 | INFO: Blender create Mesh node Loom • stripe.007
13:34:13 | INFO: Blender create Mesh node Mirror L
13:34:13 | INFO: Blender create Mesh node Mirror R
13:34:13 | INFO: Blender create Mesh node Mirror • polished bevel L
13:34:13 | INFO: Blender create Mesh node Mirror • polished bevel R
13:34:13 | INFO: Blender create Mesh node Mirror • retainer • bevel
13:34:13 | INFO: Blender create Mesh node Mirror • retainer • bevel.001
13:34:13 | INFO: Blender create Mesh node Mirror • retainer • hex socket
13:34:13 | INFO: Blender create Mesh node Mirror • retainer • hex socket.001
13:34:13 | INFO: Blender create Mesh node Mirror • retainer • recess
13:34:13 | INFO: Blender create Mesh node Mirror • retainer • recess.001
13:34:13 | INFO: Blender create Mesh node Mirror • rubber edge L
13:34:13 | INFO: Blender create Mesh node Mirror • rubber edge R
13:34:13 | INFO: Blender create Mesh node Pedal • clevis
13:34:13 | INFO: Blender create Mesh node Pedal • clevis.001
13:34:13 | INFO: Blender create Mesh node Pedal • clevis.002
13:34:13 | INFO: Blender create Mesh node Pedal • clevis.003
13:34:13 | INFO: Blender create Mesh node Pedal • pivot pin
13:34:13 | INFO: Blender create Mesh node Pedal • pivot pin.001
13:34:13 | INFO: Blender create Mesh node Pedal • grip
13:34:13 | INFO: Blender create Mesh node Pedal • grip.001
13:34:13 | INFO: Blender create Mesh node Pedal • grip.002
13:34:13 | INFO: Blender create Mesh node Pedal • grip.003
13:34:13 | INFO: Blender create Mesh node Pedal • grip.004
13:34:13 | INFO: Blender create Mesh node Pedal • grip.005
13:34:13 | INFO: Blender create Mesh node Pedal • grip.006
13:34:13 | INFO: Blender create Mesh node Pedal • grip.007
13:34:13 | INFO: Blender create Mesh node Pedal • grip.008
13:34:13 | INFO: Blender create Mesh node Pedal • grip.009
13:34:13 | INFO: Blender create Mesh node Pedal • lever
13:34:13 | INFO: Blender create Mesh node Pedal • tread
13:34:13 | INFO: Blender create Mesh node Pedal • grip.010
13:34:13 | INFO: Blender create Mesh node Pedal • grip.011
13:34:13 | INFO: Blender create Mesh node Pedal • grip.012
13:34:13 | INFO: Blender create Mesh node Pedal • grip.013
13:34:13 | INFO: Blender create Mesh node Pedal • grip.014
13:34:13 | INFO: Blender create Mesh node Pedal • grip.015
13:34:13 | INFO: Blender create Mesh node Pedal • grip.016
13:34:13 | INFO: Blender create Mesh node Pedal • grip.017
13:34:13 | INFO: Blender create Mesh node Pedal • grip.018
13:34:13 | INFO: Blender create Mesh node Pedal • grip.019
13:34:13 | INFO: Blender create Mesh node Pedal • lever.001
13:34:13 | INFO: Blender create Mesh node Pedal • tread.001
13:34:13 | INFO: Blender create Mesh node Boot • grip sole
13:34:13 | INFO: Blender create Mesh node Boot • padded cuff
13:34:13 | INFO: Blender create Mesh node Boot • toe box
13:34:13 | INFO: Blender create Mesh node Boot • grip sole.001
13:34:13 | INFO: Blender create Mesh node Boot • padded cuff.001
13:34:13 | INFO: Blender create Mesh node Boot • toe box.001
13:34:13 | INFO: Blender create Mesh node Chin • intake slat
13:34:13 | INFO: Blender create Mesh node Chin • intake slat.001
13:34:13 | INFO: Blender create Mesh node Chin • intake slat.002
13:34:13 | INFO: Blender create Mesh node Chin • intake slat.003
13:34:13 | INFO: Blender create Mesh node Chin • intake slat.004
13:34:13 | INFO: Blender create Mesh node Chin • intake slat.005
13:34:13 | INFO: Blender create Mesh node Chin • mesh
13:34:13 | INFO: Blender create Mesh node Chin • mesh.001
13:34:13 | INFO: Blender create Mesh node Chin • mesh.002
13:34:13 | INFO: Blender create Mesh node Chin • mesh.003
13:34:13 | INFO: Blender create Mesh node Chin • mesh.004
13:34:13 | INFO: Blender create Mesh node Chin • mesh.005
13:34:13 | INFO: Blender create Mesh node Chin • vent
13:34:13 | INFO: Blender create Mesh node Chin • vent.001
13:34:13 | INFO: Blender create Mesh node Chin • vent.002
13:34:13 | INFO: Blender create Mesh node Chin • vent.003
13:34:13 | INFO: Blender create Mesh node Chin • vent.004
13:34:13 | INFO: Blender create Mesh node Chin • vent.005
13:34:13 | INFO: Blender create Mesh node Crown • inlet
13:34:13 | INFO: Blender create Mesh node Crown • inlet.001
13:34:13 | INFO: Blender create Mesh node Crown • inlet.002
13:34:13 | INFO: Blender create Mesh node Crown • inlet.003
13:34:13 | INFO: Blender create Mesh node Crown • inlet.004
13:34:13 | INFO: Blender create Mesh node Crown • inlet.005
13:34:13 | INFO: Blender create Mesh node Helmet • crown plug
13:34:13 | INFO: Blender create Mesh node Helmet • fire seal
13:34:13 | INFO: Blender create Mesh node Helmet • fire seal.001
13:34:13 | INFO: Blender create Mesh node Helmet • fire seal.002
13:34:13 | INFO: Blender create Mesh node Helmet • fire seal.003
13:34:13 | INFO: Blender create Mesh node Helmet • rear spoiler
13:34:13 | INFO: Blender create Mesh node Helmet • shell
13:34:13 | INFO: Blender create Mesh node Latch • bevel
13:34:13 | INFO: Blender create Mesh node Latch • hex socket
13:34:13 | INFO: Blender create Mesh node Latch • recess
13:34:13 | INFO: Blender create Mesh node Shell • graphic edge
13:34:13 | INFO: Blender create Mesh node Shell • graphic edge.001
13:34:13 | INFO: Blender create Mesh node Shell • pinstripe
13:34:13 | INFO: Blender create Mesh node Shell • pinstripe.001
13:34:13 | INFO: Blender create Mesh node Spoiler • bevel
13:34:13 | INFO: Blender create Mesh node Spoiler • bevel.001
13:34:13 | INFO: Blender create Mesh node Spoiler • hex socket
13:34:13 | INFO: Blender create Mesh node Spoiler • hex socket.001
13:34:13 | INFO: Blender create Mesh node Spoiler • mount
13:34:13 | INFO: Blender create Mesh node Spoiler • mount.001
13:34:13 | INFO: Blender create Mesh node Spoiler • recess
13:34:13 | INFO: Blender create Mesh node Spoiler • recess.001
13:34:13 | INFO: Blender create Mesh node Visor • bevel
13:34:13 | INFO: Blender create Mesh node Visor • bevel.001
13:34:13 | INFO: Blender create Mesh node Visor • gasket
13:34:13 | INFO: Blender create Mesh node Visor • header
13:34:13 | INFO: Blender create Mesh node Visor • hex socket
13:34:13 | INFO: Blender create Mesh node Visor • hex socket.001
13:34:13 | INFO: Blender create Mesh node Visor • iridium
13:34:13 | INFO: Blender create Mesh node Visor • laminate edge
13:34:13 | INFO: Blender create Mesh node Visor • laminate edge.001
13:34:13 | INFO: Blender create Mesh node Visor • laminate edge.002
13:34:13 | INFO: Blender create Mesh node Visor • latch
13:34:13 | INFO: Blender create Mesh node Visor • pivot housing
13:34:13 | INFO: Blender create Mesh node Visor • pivot housing.001
13:34:13 | INFO: Blender create Mesh node Visor • pivot ring
13:34:13 | INFO: Blender create Mesh node Visor • pivot ring.001
13:34:13 | INFO: Blender create Mesh node Visor • pivot ring.002
13:34:13 | INFO: Blender create Mesh node Visor • pivot ring.003
13:34:13 | INFO: Blender create Mesh node Visor • pivot ring.004
13:34:13 | INFO: Blender create Mesh node Visor • pivot ring.005
13:34:13 | INFO: Blender create Mesh node Visor • pivot • bevel
13:34:13 | INFO: Blender create Mesh node Visor • pivot • bevel.001
13:34:13 | INFO: Blender create Mesh node Visor • pivot • hex socket
13:34:13 | INFO: Blender create Mesh node Visor • pivot • hex socket.001
13:34:13 | INFO: Blender create Mesh node Visor • pivot • recess
13:34:13 | INFO: Blender create Mesh node Visor • pivot • recess.001
13:34:13 | INFO: Blender create Mesh node Visor • recess
13:34:13 | INFO: Blender create Mesh node Visor • recess.001
13:34:13 | INFO: Blender create Mesh node Visor • release
13:34:13 | INFO: Blender create Mesh node Visor • release.001
13:34:13 | INFO: Blender create Mesh node Visor • tear-off post
13:34:13 | INFO: Blender create Mesh node Visor • tear-off post.001
13:34:13 | INFO: Blender create Mesh node Driver • flared gauntlet and wrist print
13:34:13 | INFO: Blender create Mesh node Driver • Nomex suit and elbow
13:34:13 | INFO: Blender create Mesh node Glove • overlock seam
13:34:13 | INFO: Blender create Mesh node Glove • overlock seam.001
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.001
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.002
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.003
13:34:13 | INFO: Blender create Mesh node Driver • flared gauntlet and wrist print.001
13:34:13 | INFO: Blender create Mesh node Driver • Nomex suit and elbow.001
13:34:13 | INFO: Blender create Mesh node Glove • overlock seam.002
13:34:13 | INFO: Blender create Mesh node Glove • overlock seam.003
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.004
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.005
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.006
13:34:13 | INFO: Blender create Mesh node Glove • rolled binding.007
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.001
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.002
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.003
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.004
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.005
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.006
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.007
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.008
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.009
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.010
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.011
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.012
13:34:13 | INFO: Blender create Mesh node Suit • kneecap pleats.013
13:34:13 | INFO: Blender create Mesh node Suit • quilted knee and shin
13:34:13 | INFO: Blender create Mesh node Suit • quilted knee and shin.001
13:34:13 | INFO: Blender create Mesh node Suit • trouser braid
13:34:13 | INFO: Blender create Mesh node Suit • trouser braid.001
13:34:13 | INFO: Blender create Mesh node Suit • trouser braid.002
13:34:13 | INFO: Blender create Mesh node Suit • trouser braid.003
13:34:13 | INFO: Blender create Mesh node Suit • trouser braid.004
13:34:13 | INFO: Blender create Mesh node Suit • trouser braid.005
13:34:13 | INFO: Blender create Mesh node HANS • collar
13:34:13 | INFO: Blender create Mesh node HANS • collar.001
13:34:13 | INFO: Blender create Mesh node HANS • tether
13:34:13 | INFO: Blender create Mesh node HANS • tether.001
13:34:13 | INFO: Blender create Mesh node Harness • bound seam
13:34:13 | INFO: Blender create Mesh node Harness • bound seam.001
13:34:13 | INFO: Blender create Mesh node Harness • bound seam.002
13:34:13 | INFO: Blender create Mesh node Harness • bound seam.003
13:34:13 | INFO: Blender create Mesh node Harness • clasp
13:34:13 | INFO: Blender create Mesh node Harness • clasp.001
13:34:13 | INFO: Blender create Mesh node Harness • clasp.002
13:34:13 | INFO: Blender create Mesh node Harness • clasp.003
13:34:13 | INFO: Blender create Mesh node Harness • shoulder tape
13:34:13 | INFO: Blender create Mesh node Harness • shoulder tape.001
13:34:13 | INFO: Blender create Mesh node Harness • slider
13:34:13 | INFO: Blender create Mesh node Harness • slider.001
13:34:13 | INFO: Blender create Mesh node Harness • slider.002
13:34:13 | INFO: Blender create Mesh node Harness • slider.003
13:34:13 | INFO: Blender create Mesh node Neck seal
13:34:13 | INFO: Blender create Mesh node Suit • torso
13:34:13 | INFO: Blender create Mesh node Tether • retention • bevel
13:34:13 | INFO: Blender create Mesh node Tether • retention • bevel.001
13:34:13 | INFO: Blender create Mesh node Tether • retention • hex socket
13:34:13 | INFO: Blender create Mesh node Tether • retention • hex socket.001
13:34:13 | INFO: Blender create Mesh node Tether • retention • recess
13:34:13 | INFO: Blender create Mesh node Tether • retention • recess.001
13:34:13 | INFO: Blender create Mesh node 109 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 110 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 111 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 112 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 113 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 114 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 115 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 116 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 117 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 118 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 119 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 120 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 121 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 122 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 123 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 124 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 125 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 126 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 127 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 128 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 129 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 130 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 131 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 132 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 133 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 134 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 135 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 136 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 137 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 138 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 154 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 157 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 158 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 159 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 160 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node 161 | 方向盘、金属件、仪表及标识
13:34:13 | INFO: Blender create Mesh node DRS • bezel
13:34:13 | INFO: Blender create Mesh node DRS • pad
13:34:13 | INFO: Blender create Mesh node DRS • switch
13:34:13 | INFO: Blender create Mesh node Encoder • rib
13:34:13 | INFO: Blender create Mesh node Encoder • rib.001
13:34:13 | INFO: Blender create Mesh node Encoder • rib.002
13:34:13 | INFO: Blender create Mesh node Encoder • rib.003
13:34:13 | INFO: Blender create Mesh node Encoder • rib.004
13:34:13 | INFO: Blender create Mesh node Encoder • rib.005
13:34:13 | INFO: Blender create Mesh node Encoder • rib.006
13:34:13 | INFO: Blender create Mesh node Encoder • rib.007
13:34:13 | INFO: Blender create Mesh node Encoder • rib.008
13:34:13 | INFO: Blender create Mesh node Encoder • rib.009
13:34:13 | INFO: Blender create Mesh node Encoder • rib.010
13:34:13 | INFO: Blender create Mesh node Encoder • rib.011
13:34:13 | INFO: Blender create Mesh node Encoder • rib.012
13:34:13 | INFO: Blender create Mesh node Encoder • rib.013
13:34:13 | INFO: Blender create Mesh node Encoder • rib.014
13:34:13 | INFO: Blender create Mesh node Encoder • rib.015
13:34:13 | INFO: Blender create Mesh node Encoder • rib.016
13:34:13 | INFO: Blender create Mesh node Encoder • rib.017
13:34:13 | INFO: Blender create Mesh node Encoder • rib.018
13:34:13 | INFO: Blender create Mesh node Encoder • rib.019
13:34:13 | INFO: Blender create Mesh node Encoder • rib.020
13:34:13 | INFO: Blender create Mesh node Encoder • rib.021
13:34:13 | INFO: Blender create Mesh node Encoder • rib.022
13:34:13 | INFO: Blender create Mesh node Encoder • rib.023
13:34:13 | INFO: Blender create Mesh node Encoder • rib.024
13:34:13 | INFO: Blender create Mesh node Encoder • rib.025
13:34:13 | INFO: Blender create Mesh node Encoder • rib.026
13:34:13 | INFO: Blender create Mesh node Encoder • rib.027
13:34:13 | INFO: Blender create Mesh node Encoder • rib.028
13:34:13 | INFO: Blender create Mesh node Encoder • rib.029
13:34:13 | INFO: Blender create Mesh node Encoder • rib.030
13:34:13 | INFO: Blender create Mesh node Encoder • rib.031
13:34:13 | INFO: Blender create Mesh node Encoder • rib.032
13:34:13 | INFO: Blender create Mesh node Encoder • rib.033
13:34:13 | INFO: Blender create Mesh node Encoder • rib.034
13:34:13 | INFO: Blender create Mesh node Encoder • rib.035
13:34:13 | INFO: Blender create Mesh node Encoder • rib.036
13:34:13 | INFO: Blender create Mesh node Encoder • rib.037
13:34:13 | INFO: Blender create Mesh node Encoder • rib.038
13:34:13 | INFO: Blender create Mesh node Encoder • rib.039
13:34:13 | INFO: Blender create Mesh node Encoder • rib.040
13:34:13 | INFO: Blender create Mesh node Encoder • rib.041
13:34:13 | INFO: Blender create Mesh node Encoder • rib.042
13:34:13 | INFO: Blender create Mesh node Encoder • rib.043
13:34:13 | INFO: Blender create Mesh node Encoder • rib.044
13:34:13 | INFO: Blender create Mesh node Encoder • rib.045
13:34:13 | INFO: Blender create Mesh node Encoder • rib.046
13:34:13 | INFO: Blender create Mesh node Encoder • rib.047
13:34:13 | INFO: Blender create Mesh node Encoder • rib.048
13:34:13 | INFO: Blender create Mesh node Encoder • rib.049
13:34:13 | INFO: Blender create Mesh node Encoder • rib.050
13:34:13 | INFO: Blender create Mesh node Encoder • rib.051
13:34:13 | INFO: Blender create Mesh node Encoder • rib.052
13:34:13 | INFO: Blender create Mesh node Encoder • rib.053
13:34:13 | INFO: Blender create Mesh node Encoder • zero
13:34:13 | INFO: Blender create Mesh node Encoder • zero.001
13:34:13 | INFO: Blender create Mesh node Encoder • zero.002
13:34:13 | INFO: Blender create Mesh node Racing glove L
13:34:13 | INFO: Blender create Mesh node Racing glove R
13:34:13 | INFO: Blender create Mesh node Instrument • data plate
13:34:13 | INFO: Blender create Mesh node Dash • steering display
13:34:13 | INFO: Blender create Mesh node LCD • surround
13:34:13 | INFO: Blender create Mesh node 155 | 换挡拨片
13:34:13 | INFO: Blender create Mesh node Paddle • carbon tip
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.001
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.002
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.003
13:34:13 | INFO: Blender create Mesh node 156 | 换挡拨片
13:34:13 | INFO: Blender create Mesh node Paddle • carbon tip.001
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.004
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.005
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.006
13:34:13 | INFO: Blender create Mesh node Paddle • rubber ridge.007
13:34:13 | INFO: Blender create Mesh node Quick release • land
13:34:13 | INFO: Blender create Mesh node Quick release • land.001
13:34:13 | INFO: Blender create Mesh node Quick release • land.002
13:34:13 | INFO: Blender create Mesh node Quick release • land.003
13:34:13 | INFO: Blender create Mesh node 139 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser
13:34:13 | INFO: Blender create Mesh node 140 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.001
13:34:13 | INFO: Blender create Mesh node 146 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.002
13:34:13 | INFO: Blender create Mesh node 147 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.003
13:34:13 | INFO: Blender create Mesh node 148 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.004
13:34:13 | INFO: Blender create Mesh node 149 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.005
13:34:13 | INFO: Blender create Mesh node 150 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.006
13:34:13 | INFO: Blender create Mesh node 151 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.007
13:34:13 | INFO: Blender create Mesh node 152 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.008
13:34:13 | INFO: Blender create Mesh node 153 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.009
13:34:13 | INFO: Blender create Mesh node 141 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.010
13:34:13 | INFO: Blender create Mesh node 142 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.011
13:34:13 | INFO: Blender create Mesh node 143 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.012
13:34:13 | INFO: Blender create Mesh node 144 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.013
13:34:13 | INFO: Blender create Mesh node 145 | 转速光导
13:34:13 | INFO: Blender create Mesh node Shift • diffuser.014
13:34:13 | INFO: Blender create Mesh node Rocker • pivot
13:34:13 | INFO: Blender create Mesh node Rocker • pivot.001
13:34:13 | INFO: Blender create Mesh node Wheel • cap • bevel
13:34:13 | INFO: Blender create Mesh node Wheel • cap • bevel.001
13:34:13 | INFO: Blender create Mesh node Wheel • cap • bevel.002
13:34:13 | INFO: Blender create Mesh node Wheel • cap • bevel.003
13:34:13 | INFO: Blender create Mesh node Wheel • cap • bevel.004
13:34:13 | INFO: Blender create Mesh node Wheel • cap • bevel.005
13:34:13 | INFO: Blender create Mesh node Wheel • cap • hex socket
13:34:13 | INFO: Blender create Mesh node Wheel • cap • hex socket.001
13:34:13 | INFO: Blender create Mesh node Wheel • cap • hex socket.002
13:34:13 | INFO: Blender create Mesh node Wheel • cap • hex socket.003
13:34:13 | INFO: Blender create Mesh node Wheel • cap • hex socket.004
13:34:13 | INFO: Blender create Mesh node Wheel • cap • hex socket.005
13:34:13 | INFO: Blender create Mesh node Wheel • cap • recess
13:34:13 | INFO: Blender create Mesh node Wheel • cap • recess.001
13:34:13 | INFO: Blender create Mesh node Wheel • cap • recess.002
13:34:13 | INFO: Blender create Mesh node Wheel • cap • recess.003
13:34:13 | INFO: Blender create Mesh node Wheel • cap • recess.004
13:34:13 | INFO: Blender create Mesh node Wheel • cap • recess.005
13:34:13 | INFO: Blender create Mesh node Wheel • flag
13:34:13 | INFO: Blender create Mesh node Wheel • flag bezel
13:34:13 | INFO: Blender create Mesh node Wheel • flag bezel.001
13:34:13 | INFO: Blender create Mesh node Wheel • flag bezel.002
13:34:13 | INFO: Blender create Mesh node Wheel • flag bezel.003
13:34:13 | INFO: Blender create Mesh node Wheel • flag bezel.004
13:34:13 | INFO: Blender create Mesh node Wheel • flag bezel.005
13:34:13 | INFO: Blender create Mesh node Wheel • flag.001
13:34:13 | INFO: Blender create Mesh node Wheel • flag.002
13:34:13 | INFO: Blender create Mesh node Wheel • flag.003
13:34:13 | INFO: Blender create Mesh node Wheel • flag.004
13:34:13 | INFO: Blender create Mesh node Wheel • flag.005
13:34:13 | INFO: Blender create Mesh node Rain • cup
13:34:13 | INFO: Blender create Mesh node Rain • cup.001
13:34:13 | INFO: Blender create Mesh node Rain • cup.002
13:34:13 | INFO: Blender create Mesh node Rain • cup.003
13:34:13 | INFO: Blender create Mesh node Rain • cup.004
13:34:13 | INFO: Blender create Mesh node Rain • cup.005
13:34:13 | INFO: Blender create Mesh node Rain • cup.006
13:34:13 | INFO: Blender create Mesh node Rain • cup.007
13:34:13 | INFO: Blender create Mesh node Rain • cup.008
13:34:13 | INFO: Blender create Mesh node Rain • cup.009
13:34:13 | INFO: Blender create Mesh node Rain • cup.010
13:34:13 | INFO: Blender create Mesh node Rain • cup.011
13:34:13 | INFO: Blender create Mesh node Rain • cup.012
13:34:13 | INFO: Blender create Mesh node Rain • cup.013
13:34:13 | INFO: Blender create Mesh node Rain • cup.014
13:34:13 | INFO: Blender create Mesh node Rain • die
13:34:13 | INFO: Blender create Mesh node Rain • die.001
13:34:13 | INFO: Blender create Mesh node Rain • die.002
13:34:13 | INFO: Blender create Mesh node Rain • die.003
13:34:13 | INFO: Blender create Mesh node Rain • die.004
13:34:13 | INFO: Blender create Mesh node Rain • die.005
13:34:13 | INFO: Blender create Mesh node Rain • die.006
13:34:13 | INFO: Blender create Mesh node Rain • die.007
13:34:13 | INFO: Blender create Mesh node Rain • die.008
13:34:13 | INFO: Blender create Mesh node Rain • die.009
13:34:13 | INFO: Blender create Mesh node Rain • die.010
13:34:13 | INFO: Blender create Mesh node Rain • die.011
13:34:13 | INFO: Blender create Mesh node Rain • die.012
13:34:13 | INFO: Blender create Mesh node Rain • die.013
13:34:13 | INFO: Blender create Mesh node Rain • die.014
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.001
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.002
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.003
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.004
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.005
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.006
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.007
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.008
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.009
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.010
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.011
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.012
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.013
13:34:13 | INFO: Blender create Mesh node Rain • metallized reflector.014
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.001
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.002
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.003
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.004
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.005
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.006
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.007
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.008
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.009
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.010
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.011
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.012
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.013
13:34:13 | INFO: Blender create Mesh node Rain • ruby lens.014
13:34:13 | INFO: Blender create Mesh node 097 | 活动片贴花
13:34:13 | INFO: Blender create Mesh node 098 | DRS 活动片
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • bevel
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • bevel.001
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • bevel.002
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • bevel.003
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • bevel.004
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • bevel.005
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • hex socket
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • hex socket.001
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • hex socket.002
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • hex socket.003
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • hex socket.004
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • hex socket.005
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • recess
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • recess.001
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • recess.002
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • recess.003
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • recess.004
13:34:13 | INFO: Blender create Mesh node DRS • link fastener • recess.005
13:34:13 | INFO: Blender create Mesh node DRS • pin.001
13:34:13 | INFO: Blender create Mesh node DRS • shoulder • bevel.002
13:34:13 | INFO: Blender create Mesh node DRS • shoulder • bevel.003
13:34:13 | INFO: Blender create Mesh node DRS • shoulder • hex socket.002
13:34:13 | INFO: Blender create Mesh node DRS • shoulder • hex socket.003
13:34:13 | INFO: Blender create Mesh node DRS • shoulder • recess.002
13:34:13 | INFO: Blender create Mesh node DRS • shoulder • recess.003
13:34:13 | INFO: Blender create Mesh node Seat • tab • bevel
13:34:13 | INFO: Blender create Mesh node Seat • tab • bevel.001
13:34:13 | INFO: Blender create Mesh node Seat • tab • bevel.002
13:34:13 | INFO: Blender create Mesh node Seat • tab • bevel.003
13:34:13 | INFO: Blender create Mesh node Seat • tab • hex socket
13:34:13 | INFO: Blender create Mesh node Seat • tab • hex socket.001
13:34:13 | INFO: Blender create Mesh node Seat • tab • hex socket.002
13:34:13 | INFO: Blender create Mesh node Seat • tab • hex socket.003
13:34:13 | INFO: Blender create Mesh node Seat • tab • recess
13:34:13 | INFO: Blender create Mesh node Seat • tab • recess.001
13:34:13 | INFO: Blender create Mesh node Seat • tab • recess.002
13:34:13 | INFO: Blender create Mesh node Seat • tab • recess.003
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.001
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.002
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.003
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.004
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.005
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.006
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.007
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.008
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.009
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.010
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.011
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.012
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.013
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.014
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.015
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.016
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.017
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.018
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.019
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.020
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.021
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.022
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.023
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.024
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • bevel.025
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.001
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.002
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.003
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.004
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.005
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.006
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.007
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.008
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.009
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.010
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.011
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.012
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.013
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.014
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.015
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.016
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.017
13:34:13 | INFO: Blender create Mesh node Slot • captive pin • hex socket.018
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.019
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.020
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.021
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.022
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.023
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.024
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • hex socket.025
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.001
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.002
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.003
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.004
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.005
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.006
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.007
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.008
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.009
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.010
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.011
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.012
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.013
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.014
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.015
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.016
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.017
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.018
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.019
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.020
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.021
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.022
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.023
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.024
13:34:14 | INFO: Blender create Mesh node Slot • captive pin • recess.025
13:34:14 | INFO: Blender create Mesh node 099 | DRS 固定限位块 C
13:34:14 | INFO: Blender create Mesh node 099 | DRS 固定限位块 L
13:34:14 | INFO: Blender create Mesh node 099 | DRS 固定限位块 R
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.001
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.002
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.003
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.004
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.005
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.006
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.007
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.008
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.009
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.010
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.011
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.012
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.013
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.014
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.015
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.016
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.017
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.018
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.019
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.020
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • bevel.021
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.001
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.002
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.003
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.004
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.005
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.006
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.007
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.008
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.009
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.010
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.011
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.012
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.013
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.014
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.015
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.016
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.017
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.018
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.019
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.020
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • hex socket.021
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.001
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.002
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.003
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.004
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.005
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.006
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.007
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.008
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.009
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.010
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.011
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.012
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.013
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.014
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.015
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.016
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.017
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.018
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.019
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.020
13:34:14 | INFO: Blender create Mesh node Suspension • keeper • recess.021
13:34:14 | INFO: Blender create Mesh node Tail • LED
13:34:14 | INFO: Blender create Mesh node Tail • LED.001
13:34:14 | INFO: Blender create Mesh node Tail • LED.002
13:34:14 | INFO: Blender create Mesh node Tail • LED.003
13:34:14 | INFO: Blender create Mesh node Tail • LED.004
13:34:14 | INFO: Blender create Mesh node Tail • LED.005
13:34:14 | INFO: Blender create Mesh node Tail • LED.006
13:34:14 | INFO: Blender create Mesh node Tail • LED.007
13:34:14 | INFO: Blender create Mesh node Tail • LED.008
13:34:14 | INFO: Blender create Mesh node Tail • LED.009
13:34:14 | INFO: Blender create Mesh node Tail • LED.010
13:34:14 | INFO: Blender create Mesh node Tail • LED.011
13:34:14 | INFO: Blender create Mesh node Tail • LED.012
13:34:14 | INFO: Blender create Mesh node Tail • LED.013
13:34:14 | INFO: Blender create Mesh node Tail • LED.014
13:34:14 | INFO: Blender create Mesh node Tail • LED.015
13:34:14 | INFO: Blender create Mesh node Tail • LED.016
13:34:14 | INFO: Blender create Mesh node Tail • LED.017
13:34:14 | INFO: Blender create Mesh node Tail • LED.018
13:34:14 | INFO: Blender create Mesh node Tail • LED.019
13:34:14 | INFO: Blender create Mesh node Tail • LED.020
13:34:14 | INFO: Blender create Mesh node Tail • LED.021
13:34:14 | INFO: Blender create Mesh node Tail • LED.022
13:34:14 | INFO: Blender create Mesh node Tail • LED.023
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.001
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.002
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.003
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.004
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.005
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.006
13:34:14 | INFO: Blender create Mesh node Tail • lock • bevel.007
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.001
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.002
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.003
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.004
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.005
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.006
13:34:14 | INFO: Blender create Mesh node Tail • lock • hex socket.007
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.001
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.002
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.003
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.004
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.005
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.006
13:34:14 | INFO: Blender create Mesh node Tail • lock • recess.007
13:34:14 | INFO: Blender create Mesh node Tail • optic
13:34:14 | INFO: Blender create Mesh node Tail • optic.001
13:34:14 | INFO: Blender create Mesh node Tail • optic.002
13:34:14 | INFO: Blender create Mesh node Tail • optic.003
13:34:14 | INFO: Blender create Mesh node Tail • optic.004
13:34:14 | INFO: Blender create Mesh node Tail • optic.005
13:34:14 | INFO: Blender create Mesh node Tail • optic.006
13:34:14 | INFO: Blender create Mesh node Tail • optic.007
13:34:14 | INFO: Blender create Mesh node Tail • optic.008
13:34:14 | INFO: Blender create Mesh node Tail • optic.009
13:34:14 | INFO: Blender create Mesh node Tail • optic.010
13:34:14 | INFO: Blender create Mesh node Tail • optic.011
13:34:14 | INFO: Blender create Mesh node Tail • optic.012
13:34:14 | INFO: Blender create Mesh node Tail • optic.013
13:34:14 | INFO: Blender create Mesh node Tail • optic.014
13:34:14 | INFO: Blender create Mesh node Tail • optic.015
13:34:14 | INFO: Blender create Mesh node Tail • optic.016
13:34:14 | INFO: Blender create Mesh node Tail • optic.017
13:34:14 | INFO: Blender create Mesh node Tail • optic.018
13:34:14 | INFO: Blender create Mesh node Tail • optic.019
13:34:14 | INFO: Blender create Mesh node Tail • optic.020
13:34:14 | INFO: Blender create Mesh node Tail • optic.021
13:34:14 | INFO: Blender create Mesh node Tail • optic.022
13:34:14 | INFO: Blender create Mesh node Tail • optic.023
13:34:14 | INFO: Blender create Mesh node Tail • reflector
13:34:14 | INFO: Blender create Mesh node Tail • reflector.001
13:34:14 | INFO: Blender create Mesh node Tail • reflector.002
13:34:14 | INFO: Blender create Mesh node Tail • reflector.003
13:34:14 | INFO: Blender create Mesh node Tail • reflector.004
13:34:14 | INFO: Blender create Mesh node Tail • reflector.005
13:34:14 | INFO: Blender create Mesh node Tail • reflector.006
13:34:14 | INFO: Blender create Mesh node Tail • reflector.007
13:34:14 | INFO: Blender create Mesh node Tail • reflector.008
13:34:14 | INFO: Blender create Mesh node Tail • reflector.009
13:34:14 | INFO: Blender create Mesh node Tail • reflector.010
13:34:14 | INFO: Blender create Mesh node Tail • reflector.011
13:34:14 | INFO: Blender create Mesh node Tail • reflector.012
13:34:14 | INFO: Blender create Mesh node Tail • reflector.013
13:34:14 | INFO: Blender create Mesh node Tail • reflector.014
13:34:14 | INFO: Blender create Mesh node Tail • reflector.015
13:34:14 | INFO: Blender create Mesh node Tail • reflector.016
13:34:14 | INFO: Blender create Mesh node Tail • reflector.017
13:34:14 | INFO: Blender create Mesh node Tail • reflector.018
13:34:14 | INFO: Blender create Mesh node Tail • reflector.019
13:34:14 | INFO: Blender create Mesh node Tail • reflector.020
13:34:14 | INFO: Blender create Mesh node Tail • reflector.021
13:34:14 | INFO: Blender create Mesh node Tail • reflector.022
13:34:14 | INFO: Blender create Mesh node Tail • reflector.023
13:34:14 | INFO: Blender create Mesh node Turbo • baffle
13:34:14 | INFO: Blender create Mesh node Turbo • Band
13:34:14 | INFO: Blender create Mesh node Turbo • Blue oxide
13:34:14 | INFO: Blender create Mesh node Turbo • Diffusion
13:34:14 | INFO: Blender create Mesh node Turbo • Inner wall
13:34:14 | INFO: Blender create Mesh node Turbo • Lip
13:34:14 | INFO: Blender create Mesh node Turbo • Straw oxide
13:34:14 | INFO: Blender create Mesh node Turnbuckle • lock
13:34:14 | INFO: Blender create Mesh node Turnbuckle • lock.001
13:34:14 | INFO: Blender create Mesh node Turnbuckle • lock.002
13:34:14 | INFO: Blender create Mesh node Turnbuckle • lock.003
13:34:14 | INFO: Blender create Mesh node Wishbone • bush
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.001
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.002
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.003
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.004
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.005
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.006
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.007
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.008
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.009
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.010
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.011
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.012
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.013
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.014
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.015
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.016
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.017
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.018
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.019
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.020
13:34:14 | INFO: Blender create Mesh node Wishbone • bush.021
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.001
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.002
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.003
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.004
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.005
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.006
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.007
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.008
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.009
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.010
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.011
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.012
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.013
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.014
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.015
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.016
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.017
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.018
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.019
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.020
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.021
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.022
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.023
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.024
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.025
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.026
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.027
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.028
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.029
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.030
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.031
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.032
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.033
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.034
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.035
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.036
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.037
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.038
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.039
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.040
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.041
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.042
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • bevel.043
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.001
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.002
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.003
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.004
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.005
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.006
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.007
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.008
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.009
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.010
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.011
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.012
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.013
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.014
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.015
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.016
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.017
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.018
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.019
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.020
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.021
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.022
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.023
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.024
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.025
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.026
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.027
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.028
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.029
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.030
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.031
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.032
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.033
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.034
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.035
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.036
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.037
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.038
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.039
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.040
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.041
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.042
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • hex socket.043
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.001
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.002
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.003
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.004
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.005
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.006
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.007
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.008
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.009
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.010
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.011
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.012
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.013
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.014
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.015
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.016
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.017
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.018
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.019
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.020
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.021
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.022
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.023
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.024
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.025
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.026
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.027
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.028
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.029
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.030
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.031
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.032
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.033
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.034
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.035
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.036
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.037
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.038
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.039
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.040
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.041
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.042
13:34:14 | INFO: Blender create Mesh node Wishbone • journal • recess.043
13:34:14 | INFO: Blender create Mesh node 087 | 转向节、轮上导流与标识
13:34:14 | INFO: Blender create Mesh node Bearing • end cover RL
13:34:14 | INFO: Blender create Mesh node Bearing • seal RL
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.016
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.017
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.018
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.019
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.020
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.021
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.022
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • bevel.023
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.016
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.017
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.018
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.019
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.020
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.021
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.022
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.023
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.016
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.017
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.018
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.019
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.020
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.021
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.022
13:34:14 | INFO: Blender create Mesh node Bearing • shoulder • recess.023
13:34:14 | INFO: Blender create Mesh node Bearing • spindle.002
13:34:14 | INFO: Blender create Mesh node Bleed • banjo.004
13:34:14 | INFO: Blender create Mesh node Bleed • banjo.005
13:34:14 | INFO: Blender create Mesh node Brake • cooling slot RL
13:34:14 | INFO: Blender create Mesh node Brake • cooling slot RL.001
13:34:14 | INFO: Blender create Mesh node Brake • cooling slot RL.002
13:34:14 | INFO: Blender create Mesh node Brake • crossover.004
13:34:14 | INFO: Blender create Mesh node Brake • crossover.005
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • bevel.012
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • bevel.013
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • bevel.014
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • bevel.015
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • bevel.016
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • bevel.017
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.012
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.013
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.014
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.015
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.016
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.017
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • recess.012
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • recess.013
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • recess.014
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • recess.015
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • recess.016
13:34:14 | INFO: Blender create Mesh node Caliper • bleed port • recess.017
13:34:14 | INFO: Blender create Mesh node Caliper • bleed.004
13:34:14 | INFO: Blender create Mesh node Caliper • bleed.005
13:34:14 | INFO: Blender create Mesh node Caliper • brake line.002
13:34:14 | INFO: Blender create Mesh node Caliper • bridge.006
13:34:14 | INFO: Blender create Mesh node Caliper • bridge.007
13:34:14 | INFO: Blender create Mesh node Caliper • bridge.008
13:34:14 | INFO: Blender create Mesh node Caliper • cap.004
13:34:14 | INFO: Blender create Mesh node Caliper • cap.005
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.016
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.017
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.018
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.019
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.020
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.021
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.022
13:34:14 | INFO: Blender create Mesh node Caliper • cooling fin.023
13:34:14 | INFO: Blender create Mesh node Caliper • ferrule.004
13:34:14 | INFO: Blender create Mesh node Caliper • ferrule.005
13:34:14 | INFO: Blender create Mesh node Caliper • machined bridge RL
13:34:14 | INFO: Blender create Mesh node Caliper • shoulder.004
13:34:14 | INFO: Blender create Mesh node Caliper • shoulder.005
13:34:14 | INFO: Blender create Mesh node Caliper • tie.004
13:34:14 | INFO: Blender create Mesh node Caliper • tie.005
13:34:14 | INFO: Blender create Mesh node Carrier • caliper lug.004
13:34:14 | INFO: Blender create Mesh node Carrier • caliper lug.005
13:34:14 | INFO: Blender create Mesh node Carrier • cross pin.004
13:34:14 | INFO: Blender create Mesh node Carrier • cross pin.005
13:34:14 | INFO: Blender create Mesh node Drum • collar lug.012
13:34:14 | INFO: Blender create Mesh node Drum • collar lug.013
13:34:14 | INFO: Blender create Mesh node Drum • collar lug.014
13:34:14 | INFO: Blender create Mesh node Drum • collar lug.015
13:34:14 | INFO: Blender create Mesh node Drum • collar lug.016
13:34:14 | INFO: Blender create Mesh node Drum • collar lug.017
13:34:14 | INFO: Blender create Mesh node Drum • return inner RL
13:34:14 | INFO: Blender create Mesh node Drum • shroud RL
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.016
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.017
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.018
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.019
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.020
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.021
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.022
13:34:14 | INFO: Blender create Mesh node Duct • backplate mounting.023
13:34:14 | INFO: Blender create Mesh node Duct • bell register RL
13:34:14 | INFO: Blender create Mesh node Duct • clamping band RL
13:34:14 | INFO: Blender create Mesh node Duct • collar • bevel.012
13:34:14 | INFO: Blender create Mesh node Duct • collar • bevel.013
13:34:14 | INFO: Blender create Mesh node Duct • collar • bevel.014
13:34:14 | INFO: Blender create Mesh node Duct • collar • bevel.015
13:34:14 | INFO: Blender create Mesh node Duct • collar • bevel.016
13:34:14 | INFO: Blender create Mesh node Duct • collar • bevel.017
13:34:14 | INFO: Blender create Mesh node Duct • collar • hex socket.012
13:34:14 | INFO: Blender create Mesh node Duct • collar • hex socket.013
13:34:14 | INFO: Blender create Mesh node Duct • collar • hex socket.014
13:34:14 | INFO: Blender create Mesh node Duct • collar • hex socket.015
13:34:14 | INFO: Blender create Mesh node Duct • collar • hex socket.016
13:34:14 | INFO: Blender create Mesh node Duct • collar • hex socket.017
13:34:14 | INFO: Blender create Mesh node Duct • collar • recess.012
13:34:14 | INFO: Blender create Mesh node Duct • collar • recess.013
13:34:14 | INFO: Blender create Mesh node Duct • collar • recess.014
13:34:14 | INFO: Blender create Mesh node Duct • collar • recess.015
13:34:14 | INFO: Blender create Mesh node Duct • collar • recess.016
13:34:14 | INFO: Blender create Mesh node Duct • collar • recess.017
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.024
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.025
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.026
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.027
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.028
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.029
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.030
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.031
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.032
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.033
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.034
13:34:14 | INFO: Blender create Mesh node Duct • latch • bevel.035
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.024
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.025
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.026
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.027
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.028
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.029
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.030
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.031
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.032
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.033
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.034
13:34:14 | INFO: Blender create Mesh node Duct • latch • hex socket.035
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.024
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.025
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.026
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.027
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.028
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.029
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.030
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.031
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.032
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.033
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.034
13:34:14 | INFO: Blender create Mesh node Duct • latch • recess.035
13:34:14 | INFO: Blender create Mesh node Friction pad.004
13:34:14 | INFO: Blender create Mesh node Friction pad.005
13:34:14 | INFO: Blender create Mesh node Piston • bevel.006
13:34:14 | INFO: Blender create Mesh node Piston • bevel.007
13:34:14 | INFO: Blender create Mesh node Piston • bevel.008
13:34:14 | INFO: Blender create Mesh node Piston • bore.024
13:34:14 | INFO: Blender create Mesh node Piston • bore.025
13:34:14 | INFO: Blender create Mesh node Piston • bore.026
13:34:14 | INFO: Blender create Mesh node Piston • bore.027
13:34:14 | INFO: Blender create Mesh node Piston • bore.028
13:34:14 | INFO: Blender create Mesh node Piston • bore.029
13:34:14 | INFO: Blender create Mesh node Piston • bore.030
13:34:14 | INFO: Blender create Mesh node Piston • bore.031
13:34:14 | INFO: Blender create Mesh node Piston • bore.032
13:34:14 | INFO: Blender create Mesh node Piston • bore.033
13:34:14 | INFO: Blender create Mesh node Piston • bore.034
13:34:14 | INFO: Blender create Mesh node Piston • bore.035
13:34:14 | INFO: Blender create Mesh node Piston • hex socket.006
13:34:14 | INFO: Blender create Mesh node Piston • hex socket.007
13:34:14 | INFO: Blender create Mesh node Piston • hex socket.008
13:34:14 | INFO: Blender create Mesh node Piston • recess.006
13:34:14 | INFO: Blender create Mesh node Piston • recess.007
13:34:14 | INFO: Blender create Mesh node Piston • recess.008
13:34:14 | INFO: Blender create Mesh node Axle • turning mark RL
13:34:14 | INFO: Blender create Mesh node Axle • turning mark RL.001
13:34:14 | INFO: Blender create Mesh node Axle • turning mark RL.002
13:34:14 | INFO: Blender create Mesh node Bell • vane.024
13:34:14 | INFO: Blender create Mesh node Bell • vane.025
13:34:14 | INFO: Blender create Mesh node Bell • vane.026
13:34:14 | INFO: Blender create Mesh node Bell • vane.027
13:34:14 | INFO: Blender create Mesh node Bell • vane.028
13:34:14 | INFO: Blender create Mesh node Bell • vane.029
13:34:14 | INFO: Blender create Mesh node Bell • vane.030
13:34:14 | INFO: Blender create Mesh node Bell • vane.031
13:34:14 | INFO: Blender create Mesh node Bell • vane.032
13:34:14 | INFO: Blender create Mesh node Bell • vane.033
13:34:14 | INFO: Blender create Mesh node Bell • vane.034
13:34:14 | INFO: Blender create Mesh node Bell • vane.035
13:34:14 | INFO: Blender create Mesh node 089 | 封闭式外罩
13:34:14 | INFO: Blender create Mesh node Bead seat • oxide RL
13:34:14 | INFO: Blender create Mesh node Bond line RL
13:34:14 | INFO: Blender create Mesh node Captive nut • witness ring RL
13:34:14 | INFO: Blender create Mesh node Carrier • reverse web RL
13:34:14 | INFO: Blender create Mesh node Centre lock • shoulder RL
13:34:14 | INFO: Blender create Mesh node Centre lock • undercut RL
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.016
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.017
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.018
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.019
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.020
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.021
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.022
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • bevel.023
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.016
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.017
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.018
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.019
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.020
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.021
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.022
13:34:14 | INFO: Blender create Mesh node Cover • captive screw • hex socket.023
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.016
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.017
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.018
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.019
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.020
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.021
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.022
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.023
13:34:15 | INFO: Blender create Mesh node Disc cover • perimeter RL
13:34:15 | INFO: Blender create Mesh node Disc seal • inboard RL
13:34:15 | INFO: Blender create Mesh node Drop centre RL
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.024
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.025
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.026
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.027
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.028
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.029
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.030
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.031
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.032
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.033
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.034
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.035
13:34:15 | INFO: Blender create Mesh node Lock • locating dowel.006
13:34:15 | INFO: Blender create Mesh node Lock • locating dowel.007
13:34:15 | INFO: Blender create Mesh node Lock • locating dowel.008
13:34:15 | INFO: Blender create Mesh node Lock • locating socket.006
13:34:15 | INFO: Blender create Mesh node Lock • locating socket.007
13:34:15 | INFO: Blender create Mesh node Lock • locating socket.008
13:34:15 | INFO: Blender create Mesh node Lock • relief.024
13:34:15 | INFO: Blender create Mesh node Lock • relief.025
13:34:15 | INFO: Blender create Mesh node Lock • relief.026
13:34:15 | INFO: Blender create Mesh node Lock • relief.027
13:34:15 | INFO: Blender create Mesh node Lock • relief.028
13:34:15 | INFO: Blender create Mesh node Lock • relief.029
13:34:15 | INFO: Blender create Mesh node Lock • relief.030
13:34:15 | INFO: Blender create Mesh node Lock • relief.031
13:34:15 | INFO: Blender create Mesh node Lock • relief.032
13:34:15 | INFO: Blender create Mesh node Lock • relief.033
13:34:15 | INFO: Blender create Mesh node Lock • relief.034
13:34:15 | INFO: Blender create Mesh node Lock • relief.035
13:34:15 | INFO: Blender create Mesh node Lock • torque witness.004
13:34:15 | INFO: Blender create Mesh node Lock • torque witness.005
13:34:15 | INFO: Blender create Mesh node Machined lip RL
13:34:15 | INFO: Blender create Mesh node P Zero • tread RL
13:34:15 | INFO: Blender create Mesh node Retaining bead RL
13:34:15 | INFO: Blender create Mesh node Retention • spring clip.004
13:34:15 | INFO: Blender create Mesh node Retention • spring clip.005
13:34:15 | INFO: Blender create Mesh node Twelve point • collar RL
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RL
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RL.001
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RL.002
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RL.003
13:34:15 | INFO: Blender create Mesh node Tyre • sidewall inner RL
13:34:15 | INFO: Blender create Mesh node Tyre • sidewall outer RL
13:34:15 | INFO: Blender create Mesh node Valve • ferrule.006
13:34:15 | INFO: Blender create Mesh node Valve • ferrule.007
13:34:15 | INFO: Blender create Mesh node Valve • ferrule.008
13:34:15 | INFO: Blender create Mesh node Valve • grommet.002
13:34:15 | INFO: Blender create Mesh node Valve • hex cap.002
13:34:15 | INFO: Blender create Mesh node Valve • stem.002
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.024
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.025
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.026
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.027
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.028
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.029
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.030
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.031
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.032
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.033
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.034
13:34:15 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.035
13:34:15 | INFO: Blender create Mesh node Drive stud • foot.012
13:34:15 | INFO: Blender create Mesh node Drive stud • foot.013
13:34:15 | INFO: Blender create Mesh node Drive stud • foot.014
13:34:15 | INFO: Blender create Mesh node Drive stud • foot.015
13:34:15 | INFO: Blender create Mesh node Drive stud • foot.016
13:34:15 | INFO: Blender create Mesh node Drive stud • foot.017
13:34:15 | INFO: Blender create Mesh node Drive stud • pin.012
13:34:15 | INFO: Blender create Mesh node Drive stud • pin.013
13:34:15 | INFO: Blender create Mesh node Drive stud • pin.014
13:34:15 | INFO: Blender create Mesh node Drive stud • pin.015
13:34:15 | INFO: Blender create Mesh node Drive stud • pin.016
13:34:15 | INFO: Blender create Mesh node Drive stud • pin.017
13:34:15 | INFO: Blender create Mesh node Drive stud • socket.012
13:34:15 | INFO: Blender create Mesh node Drive stud • socket.013
13:34:15 | INFO: Blender create Mesh node Drive stud • socket.014
13:34:15 | INFO: Blender create Mesh node Drive stud • socket.015
13:34:15 | INFO: Blender create Mesh node Drive stud • socket.016
13:34:15 | INFO: Blender create Mesh node Drive stud • socket.017
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.024
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.025
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.026
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.027
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.028
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.029
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.030
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.031
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.032
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.033
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.034
13:34:15 | INFO: Blender create Mesh node Hat • drive bush.035
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.024
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.025
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.026
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.027
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.028
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.029
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.030
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.031
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.032
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.033
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.034
13:34:15 | INFO: Blender create Mesh node Hat • drive tab.035
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.024
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.025
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.026
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.027
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.028
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.029
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.030
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.031
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.032
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.033
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.034
13:34:15 | INFO: Blender create Mesh node Hat • heat shield.035
13:34:15 | INFO: Blender create Mesh node Hat • step RL
13:34:15 | INFO: Blender create Mesh node Hat • step RL.001
13:34:15 | INFO: Blender create Mesh node Hat • step RL.002
13:34:15 | INFO: Blender create Mesh node Hat • step RL.003
13:34:15 | INFO: Blender create Mesh node Hat • torx.024
13:34:15 | INFO: Blender create Mesh node Hat • torx.025
13:34:15 | INFO: Blender create Mesh node Hat • torx.026
13:34:15 | INFO: Blender create Mesh node Hat • torx.027
13:34:15 | INFO: Blender create Mesh node Hat • torx.028
13:34:15 | INFO: Blender create Mesh node Hat • torx.029
13:34:15 | INFO: Blender create Mesh node Hat • torx.030
13:34:15 | INFO: Blender create Mesh node Hat • torx.031
13:34:15 | INFO: Blender create Mesh node Hat • torx.032
13:34:15 | INFO: Blender create Mesh node Hat • torx.033
13:34:15 | INFO: Blender create Mesh node Hat • torx.034
13:34:15 | INFO: Blender create Mesh node Hat • torx.035
13:34:15 | INFO: Blender create Mesh node Hub • helical thread RL
13:34:15 | INFO: Blender create Mesh node Hub • serration.032
13:34:15 | INFO: Blender create Mesh node Hub • serration.033
13:34:15 | INFO: Blender create Mesh node Hub • serration.034
13:34:15 | INFO: Blender create Mesh node Hub • serration.035
13:34:15 | INFO: Blender create Mesh node Hub • serration.036
13:34:15 | INFO: Blender create Mesh node Hub • serration.037
13:34:15 | INFO: Blender create Mesh node Hub • serration.038
13:34:15 | INFO: Blender create Mesh node Hub • serration.039
13:34:15 | INFO: Blender create Mesh node Hub • serration.040
13:34:15 | INFO: Blender create Mesh node Hub • serration.041
13:34:15 | INFO: Blender create Mesh node Hub • serration.042
13:34:15 | INFO: Blender create Mesh node Hub • serration.043
13:34:15 | INFO: Blender create Mesh node Hub • serration.044
13:34:15 | INFO: Blender create Mesh node Hub • serration.045
13:34:15 | INFO: Blender create Mesh node Hub • serration.046
13:34:15 | INFO: Blender create Mesh node Hub • serration.047
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.024
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.025
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.026
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.027
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.028
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.029
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.030
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.031
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.032
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.033
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.034
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • bevel.035
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.024
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.025
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.026
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.027
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.028
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.029
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.030
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.031
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.032
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.033
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.034
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • hex socket.035
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.024
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.025
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.026
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.027
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.028
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.029
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.030
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.031
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.032
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.033
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.034
13:34:15 | INFO: Blender create Mesh node Rotor bobbin • recess.035
13:34:15 | INFO: Blender create Mesh node Rotor • bell RL
13:34:15 | INFO: Blender create Mesh node Rotor • curved cooling vanes RL
13:34:15 | INFO: Blender create Mesh node Rotor • friction ring RL
13:34:15 | INFO: Blender create Mesh node Rotor • friction ring RL.001
13:34:15 | INFO: Blender create Mesh node Rotor • swept edge RL
13:34:15 | INFO: Blender create Mesh node Rotor • swept edge RL.001
13:34:15 | INFO: Blender create Mesh node Rotor • swept edge RL.002
13:34:15 | INFO: Blender create Mesh node Rotor • swept edge RL.003
13:34:15 | INFO: Blender create Mesh node Rotor • swept edge RL.004
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.001
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.002
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.003
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.004
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.005
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.006
13:34:15 | INFO: Blender create Mesh node Rotor • swept groove RL.007
13:34:15 | INFO: Blender create Mesh node Spindle • recess.002
13:34:15 | INFO: Blender create Mesh node Splined tube RL
13:34:15 | INFO: Blender create Mesh node Spring • retainer.006
13:34:15 | INFO: Blender create Mesh node Spring • retainer.007
13:34:15 | INFO: Blender create Mesh node Spring • retainer.008
13:34:15 | INFO: Blender create Mesh node Upright • bearing carrier RL
13:34:15 | INFO: Blender create Mesh node Upright • socket • bevel.004
13:34:15 | INFO: Blender create Mesh node Upright • socket • bevel.005
13:34:15 | INFO: Blender create Mesh node Upright • socket • hex socket.004
13:34:15 | INFO: Blender create Mesh node Upright • socket • hex socket.005
13:34:15 | INFO: Blender create Mesh node Upright • socket • recess.004
13:34:15 | INFO: Blender create Mesh node Upright • socket • recess.005
13:34:15 | INFO: Blender create Mesh node Upright • web.016
13:34:15 | INFO: Blender create Mesh node Upright • web.017
13:34:15 | INFO: Blender create Mesh node Upright • web.018
13:34:15 | INFO: Blender create Mesh node Upright • web.019
13:34:15 | INFO: Blender create Mesh node Upright • web.020
13:34:15 | INFO: Blender create Mesh node Upright • web.021
13:34:15 | INFO: Blender create Mesh node Upright • web.022
13:34:15 | INFO: Blender create Mesh node Upright • web.023
13:34:15 | INFO: Blender create Mesh node 068 | 转向节、轮上导流与标识
13:34:15 | INFO: Blender create Mesh node Bearing • end cover RR
13:34:15 | INFO: Blender create Mesh node Bearing • seal RR
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.024
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.025
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.026
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.027
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.028
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.029
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.030
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • bevel.031
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.024
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.025
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.026
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.027
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.028
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.029
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.030
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.031
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.024
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.025
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.026
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.027
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.028
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.029
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.030
13:34:15 | INFO: Blender create Mesh node Bearing • shoulder • recess.031
13:34:15 | INFO: Blender create Mesh node Bearing • spindle.003
13:34:15 | INFO: Blender create Mesh node Bleed • banjo.006
13:34:15 | INFO: Blender create Mesh node Bleed • banjo.007
13:34:15 | INFO: Blender create Mesh node Brake • cooling slot RR
13:34:15 | INFO: Blender create Mesh node Brake • cooling slot RR.001
13:34:15 | INFO: Blender create Mesh node Brake • cooling slot RR.002
13:34:15 | INFO: Blender create Mesh node Brake • crossover.006
13:34:15 | INFO: Blender create Mesh node Brake • crossover.007
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • bevel.018
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • bevel.019
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • bevel.020
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • bevel.021
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • bevel.022
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • bevel.023
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.018
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.019
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.020
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.021
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.022
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.023
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • recess.018
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • recess.019
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • recess.020
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • recess.021
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • recess.022
13:34:15 | INFO: Blender create Mesh node Caliper • bleed port • recess.023
13:34:15 | INFO: Blender create Mesh node Caliper • bleed.006
13:34:15 | INFO: Blender create Mesh node Caliper • bleed.007
13:34:15 | INFO: Blender create Mesh node Caliper • brake line.003
13:34:15 | INFO: Blender create Mesh node Caliper • bridge.009
13:34:15 | INFO: Blender create Mesh node Caliper • bridge.010
13:34:15 | INFO: Blender create Mesh node Caliper • bridge.011
13:34:15 | INFO: Blender create Mesh node Caliper • cap.006
13:34:15 | INFO: Blender create Mesh node Caliper • cap.007
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.024
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.025
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.026
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.027
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.028
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.029
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.030
13:34:15 | INFO: Blender create Mesh node Caliper • cooling fin.031
13:34:15 | INFO: Blender create Mesh node Caliper • ferrule.006
13:34:15 | INFO: Blender create Mesh node Caliper • ferrule.007
13:34:15 | INFO: Blender create Mesh node Caliper • machined bridge RR
13:34:15 | INFO: Blender create Mesh node Caliper • shoulder.006
13:34:15 | INFO: Blender create Mesh node Caliper • shoulder.007
13:34:15 | INFO: Blender create Mesh node Caliper • tie.006
13:34:15 | INFO: Blender create Mesh node Caliper • tie.007
13:34:15 | INFO: Blender create Mesh node Carrier • caliper lug.006
13:34:15 | INFO: Blender create Mesh node Carrier • caliper lug.007
13:34:15 | INFO: Blender create Mesh node Carrier • cross pin.006
13:34:15 | INFO: Blender create Mesh node Carrier • cross pin.007
13:34:15 | INFO: Blender create Mesh node Drum • collar lug.018
13:34:15 | INFO: Blender create Mesh node Drum • collar lug.019
13:34:15 | INFO: Blender create Mesh node Drum • collar lug.020
13:34:15 | INFO: Blender create Mesh node Drum • collar lug.021
13:34:15 | INFO: Blender create Mesh node Drum • collar lug.022
13:34:15 | INFO: Blender create Mesh node Drum • collar lug.023
13:34:15 | INFO: Blender create Mesh node Drum • return inner RR
13:34:15 | INFO: Blender create Mesh node Drum • shroud RR
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.024
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.025
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.026
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.027
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.028
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.029
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.030
13:34:15 | INFO: Blender create Mesh node Duct • backplate mounting.031
13:34:15 | INFO: Blender create Mesh node Duct • bell register RR
13:34:15 | INFO: Blender create Mesh node Duct • clamping band RR
13:34:15 | INFO: Blender create Mesh node Duct • collar • bevel.018
13:34:15 | INFO: Blender create Mesh node Duct • collar • bevel.019
13:34:15 | INFO: Blender create Mesh node Duct • collar • bevel.020
13:34:15 | INFO: Blender create Mesh node Duct • collar • bevel.021
13:34:15 | INFO: Blender create Mesh node Duct • collar • bevel.022
13:34:15 | INFO: Blender create Mesh node Duct • collar • bevel.023
13:34:15 | INFO: Blender create Mesh node Duct • collar • hex socket.018
13:34:15 | INFO: Blender create Mesh node Duct • collar • hex socket.019
13:34:15 | INFO: Blender create Mesh node Duct • collar • hex socket.020
13:34:15 | INFO: Blender create Mesh node Duct • collar • hex socket.021
13:34:15 | INFO: Blender create Mesh node Duct • collar • hex socket.022
13:34:15 | INFO: Blender create Mesh node Duct • collar • hex socket.023
13:34:15 | INFO: Blender create Mesh node Duct • collar • recess.018
13:34:15 | INFO: Blender create Mesh node Duct • collar • recess.019
13:34:15 | INFO: Blender create Mesh node Duct • collar • recess.020
13:34:15 | INFO: Blender create Mesh node Duct • collar • recess.021
13:34:15 | INFO: Blender create Mesh node Duct • collar • recess.022
13:34:15 | INFO: Blender create Mesh node Duct • collar • recess.023
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.036
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.037
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.038
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.039
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.040
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.041
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.042
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.043
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.044
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.045
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.046
13:34:15 | INFO: Blender create Mesh node Duct • latch • bevel.047
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.036
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.037
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.038
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.039
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.040
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.041
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.042
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.043
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.044
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.045
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.046
13:34:15 | INFO: Blender create Mesh node Duct • latch • hex socket.047
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.036
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.037
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.038
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.039
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.040
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.041
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.042
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.043
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.044
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.045
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.046
13:34:15 | INFO: Blender create Mesh node Duct • latch • recess.047
13:34:15 | INFO: Blender create Mesh node Friction pad.006
13:34:15 | INFO: Blender create Mesh node Friction pad.007
13:34:15 | INFO: Blender create Mesh node Piston • bevel.009
13:34:15 | INFO: Blender create Mesh node Piston • bevel.010
13:34:15 | INFO: Blender create Mesh node Piston • bevel.011
13:34:15 | INFO: Blender create Mesh node Piston • bore.036
13:34:15 | INFO: Blender create Mesh node Piston • bore.037
13:34:15 | INFO: Blender create Mesh node Piston • bore.038
13:34:15 | INFO: Blender create Mesh node Piston • bore.039
13:34:15 | INFO: Blender create Mesh node Piston • bore.040
13:34:15 | INFO: Blender create Mesh node Piston • bore.041
13:34:15 | INFO: Blender create Mesh node Piston • bore.042
13:34:15 | INFO: Blender create Mesh node Piston • bore.043
13:34:15 | INFO: Blender create Mesh node Piston • bore.044
13:34:15 | INFO: Blender create Mesh node Piston • bore.045
13:34:15 | INFO: Blender create Mesh node Piston • bore.046
13:34:15 | INFO: Blender create Mesh node Piston • bore.047
13:34:15 | INFO: Blender create Mesh node Piston • hex socket.009
13:34:15 | INFO: Blender create Mesh node Piston • hex socket.010
13:34:15 | INFO: Blender create Mesh node Piston • hex socket.011
13:34:15 | INFO: Blender create Mesh node Piston • recess.009
13:34:15 | INFO: Blender create Mesh node Piston • recess.010
13:34:15 | INFO: Blender create Mesh node Piston • recess.011
13:34:15 | INFO: Blender create Mesh node Axle • turning mark RR
13:34:15 | INFO: Blender create Mesh node Axle • turning mark RR.001
13:34:15 | INFO: Blender create Mesh node Axle • turning mark RR.002
13:34:15 | INFO: Blender create Mesh node Bell • vane.036
13:34:15 | INFO: Blender create Mesh node Bell • vane.037
13:34:15 | INFO: Blender create Mesh node Bell • vane.038
13:34:15 | INFO: Blender create Mesh node Bell • vane.039
13:34:15 | INFO: Blender create Mesh node Bell • vane.040
13:34:15 | INFO: Blender create Mesh node Bell • vane.041
13:34:15 | INFO: Blender create Mesh node Bell • vane.042
13:34:15 | INFO: Blender create Mesh node Bell • vane.043
13:34:15 | INFO: Blender create Mesh node Bell • vane.044
13:34:15 | INFO: Blender create Mesh node Bell • vane.045
13:34:15 | INFO: Blender create Mesh node Bell • vane.046
13:34:15 | INFO: Blender create Mesh node Bell • vane.047
13:34:15 | INFO: Blender create Mesh node 070 | 封闭式外罩
13:34:15 | INFO: Blender create Mesh node Bead seat • oxide RR
13:34:15 | INFO: Blender create Mesh node Bond line RR
13:34:15 | INFO: Blender create Mesh node Captive nut • witness ring RR
13:34:15 | INFO: Blender create Mesh node Carrier • reverse web RR
13:34:15 | INFO: Blender create Mesh node Centre lock • shoulder RR
13:34:15 | INFO: Blender create Mesh node Centre lock • undercut RR
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.024
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.025
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.026
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.027
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.028
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.029
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.030
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • bevel.031
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.024
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.025
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.026
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.027
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.028
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.029
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.030
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • hex socket.031
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.024
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.025
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.026
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.027
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.028
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.029
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.030
13:34:15 | INFO: Blender create Mesh node Cover • captive screw • recess.031
13:34:15 | INFO: Blender create Mesh node Disc cover • perimeter RR
13:34:15 | INFO: Blender create Mesh node Disc seal • inboard RR
13:34:15 | INFO: Blender create Mesh node Drop centre RR
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.036
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.037
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.038
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.039
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.040
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.041
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.042
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.043
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.044
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.045
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.046
13:34:15 | INFO: Blender create Mesh node Lock • drive tooth.047
13:34:15 | INFO: Blender create Mesh node Lock • locating dowel.009
13:34:15 | INFO: Blender create Mesh node Lock • locating dowel.010
13:34:15 | INFO: Blender create Mesh node Lock • locating dowel.011
13:34:15 | INFO: Blender create Mesh node Lock • locating socket.009
13:34:15 | INFO: Blender create Mesh node Lock • locating socket.010
13:34:15 | INFO: Blender create Mesh node Lock • locating socket.011
13:34:15 | INFO: Blender create Mesh node Lock • relief.036
13:34:15 | INFO: Blender create Mesh node Lock • relief.037
13:34:15 | INFO: Blender create Mesh node Lock • relief.038
13:34:15 | INFO: Blender create Mesh node Lock • relief.039
13:34:15 | INFO: Blender create Mesh node Lock • relief.040
13:34:15 | INFO: Blender create Mesh node Lock • relief.041
13:34:15 | INFO: Blender create Mesh node Lock • relief.042
13:34:15 | INFO: Blender create Mesh node Lock • relief.043
13:34:15 | INFO: Blender create Mesh node Lock • relief.044
13:34:15 | INFO: Blender create Mesh node Lock • relief.045
13:34:15 | INFO: Blender create Mesh node Lock • relief.046
13:34:15 | INFO: Blender create Mesh node Lock • relief.047
13:34:15 | INFO: Blender create Mesh node Lock • torque witness.006
13:34:15 | INFO: Blender create Mesh node Lock • torque witness.007
13:34:15 | INFO: Blender create Mesh node Machined lip RR
13:34:15 | INFO: Blender create Mesh node P Zero • tread RR
13:34:15 | INFO: Blender create Mesh node Retaining bead RR
13:34:15 | INFO: Blender create Mesh node Retention • spring clip.006
13:34:15 | INFO: Blender create Mesh node Retention • spring clip.007
13:34:15 | INFO: Blender create Mesh node Twelve point • collar RR
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RR
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RR.001
13:34:15 | INFO: Blender create Mesh node Tyre • mould rib RR.002
13:34:16 | INFO: Blender create Mesh node Tyre • mould rib RR.003
13:34:16 | INFO: Blender create Mesh node Tyre • sidewall inner RR
13:34:16 | INFO: Blender create Mesh node Tyre • sidewall outer RR
13:34:16 | INFO: Blender create Mesh node Valve • ferrule.009
13:34:16 | INFO: Blender create Mesh node Valve • ferrule.010
13:34:16 | INFO: Blender create Mesh node Valve • ferrule.011
13:34:16 | INFO: Blender create Mesh node Valve • grommet.003
13:34:16 | INFO: Blender create Mesh node Valve • hex cap.003
13:34:16 | INFO: Blender create Mesh node Valve • stem.003
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.036
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.037
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.038
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.039
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.040
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.041
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.042
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.043
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.044
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.045
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.046
13:34:16 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.047
13:34:16 | INFO: Blender create Mesh node Drive stud • foot.018
13:34:16 | INFO: Blender create Mesh node Drive stud • foot.019
13:34:16 | INFO: Blender create Mesh node Drive stud • foot.020
13:34:16 | INFO: Blender create Mesh node Drive stud • foot.021
13:34:16 | INFO: Blender create Mesh node Drive stud • foot.022
13:34:16 | INFO: Blender create Mesh node Drive stud • foot.023
13:34:16 | INFO: Blender create Mesh node Drive stud • pin.018
13:34:16 | INFO: Blender create Mesh node Drive stud • pin.019
13:34:16 | INFO: Blender create Mesh node Drive stud • pin.020
13:34:16 | INFO: Blender create Mesh node Drive stud • pin.021
13:34:16 | INFO: Blender create Mesh node Drive stud • pin.022
13:34:16 | INFO: Blender create Mesh node Drive stud • pin.023
13:34:16 | INFO: Blender create Mesh node Drive stud • socket.018
13:34:16 | INFO: Blender create Mesh node Drive stud • socket.019
13:34:16 | INFO: Blender create Mesh node Drive stud • socket.020
13:34:16 | INFO: Blender create Mesh node Drive stud • socket.021
13:34:16 | INFO: Blender create Mesh node Drive stud • socket.022
13:34:16 | INFO: Blender create Mesh node Drive stud • socket.023
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.036
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.037
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.038
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.039
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.040
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.041
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.042
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.043
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.044
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.045
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.046
13:34:16 | INFO: Blender create Mesh node Hat • drive bush.047
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.036
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.037
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.038
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.039
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.040
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.041
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.042
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.043
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.044
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.045
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.046
13:34:16 | INFO: Blender create Mesh node Hat • drive tab.047
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.036
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.037
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.038
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.039
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.040
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.041
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.042
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.043
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.044
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.045
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.046
13:34:16 | INFO: Blender create Mesh node Hat • heat shield.047
13:34:16 | INFO: Blender create Mesh node Hat • step RR
13:34:16 | INFO: Blender create Mesh node Hat • step RR.001
13:34:16 | INFO: Blender create Mesh node Hat • step RR.002
13:34:16 | INFO: Blender create Mesh node Hat • step RR.003
13:34:16 | INFO: Blender create Mesh node Hat • torx.036
13:34:16 | INFO: Blender create Mesh node Hat • torx.037
13:34:16 | INFO: Blender create Mesh node Hat • torx.038
13:34:16 | INFO: Blender create Mesh node Hat • torx.039
13:34:16 | INFO: Blender create Mesh node Hat • torx.040
13:34:16 | INFO: Blender create Mesh node Hat • torx.041
13:34:16 | INFO: Blender create Mesh node Hat • torx.042
13:34:16 | INFO: Blender create Mesh node Hat • torx.043
13:34:16 | INFO: Blender create Mesh node Hat • torx.044
13:34:16 | INFO: Blender create Mesh node Hat • torx.045
13:34:16 | INFO: Blender create Mesh node Hat • torx.046
13:34:16 | INFO: Blender create Mesh node Hat • torx.047
13:34:16 | INFO: Blender create Mesh node Hub • helical thread RR
13:34:16 | INFO: Blender create Mesh node Hub • serration.048
13:34:16 | INFO: Blender create Mesh node Hub • serration.049
13:34:16 | INFO: Blender create Mesh node Hub • serration.050
13:34:16 | INFO: Blender create Mesh node Hub • serration.051
13:34:16 | INFO: Blender create Mesh node Hub • serration.052
13:34:16 | INFO: Blender create Mesh node Hub • serration.053
13:34:16 | INFO: Blender create Mesh node Hub • serration.054
13:34:16 | INFO: Blender create Mesh node Hub • serration.055
13:34:16 | INFO: Blender create Mesh node Hub • serration.056
13:34:16 | INFO: Blender create Mesh node Hub • serration.057
13:34:16 | INFO: Blender create Mesh node Hub • serration.058
13:34:16 | INFO: Blender create Mesh node Hub • serration.059
13:34:16 | INFO: Blender create Mesh node Hub • serration.060
13:34:16 | INFO: Blender create Mesh node Hub • serration.061
13:34:16 | INFO: Blender create Mesh node Hub • serration.062
13:34:16 | INFO: Blender create Mesh node Hub • serration.063
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.036
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.037
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.038
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.039
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.040
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.041
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.042
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.043
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.044
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.045
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.046
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • bevel.047
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.036
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.037
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.038
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.039
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.040
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.041
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.042
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.043
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.044
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.045
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.046
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • hex socket.047
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.036
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.037
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.038
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.039
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.040
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.041
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.042
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.043
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.044
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.045
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.046
13:34:16 | INFO: Blender create Mesh node Rotor bobbin • recess.047
13:34:16 | INFO: Blender create Mesh node Rotor • bell RR
13:34:16 | INFO: Blender create Mesh node Rotor • curved cooling vanes RR
13:34:16 | INFO: Blender create Mesh node Rotor • friction ring RR
13:34:16 | INFO: Blender create Mesh node Rotor • friction ring RR.001
13:34:16 | INFO: Blender create Mesh node Rotor • swept edge RR
13:34:16 | INFO: Blender create Mesh node Rotor • swept edge RR.001
13:34:16 | INFO: Blender create Mesh node Rotor • swept edge RR.002
13:34:16 | INFO: Blender create Mesh node Rotor • swept edge RR.003
13:34:16 | INFO: Blender create Mesh node Rotor • swept edge RR.004
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.001
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.002
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.003
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.004
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.005
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.006
13:34:16 | INFO: Blender create Mesh node Rotor • swept groove RR.007
13:34:16 | INFO: Blender create Mesh node Spindle • recess.003
13:34:16 | INFO: Blender create Mesh node Splined tube RR
13:34:16 | INFO: Blender create Mesh node Spring • retainer.009
13:34:16 | INFO: Blender create Mesh node Spring • retainer.010
13:34:16 | INFO: Blender create Mesh node Spring • retainer.011
13:34:16 | INFO: Blender create Mesh node Upright • bearing carrier RR
13:34:16 | INFO: Blender create Mesh node Upright • socket • bevel.006
13:34:16 | INFO: Blender create Mesh node Upright • socket • bevel.007
13:34:16 | INFO: Blender create Mesh node Upright • socket • hex socket.006
13:34:16 | INFO: Blender create Mesh node Upright • socket • hex socket.007
13:34:16 | INFO: Blender create Mesh node Upright • socket • recess.006
13:34:16 | INFO: Blender create Mesh node Upright • socket • recess.007
13:34:16 | INFO: Blender create Mesh node Upright • web.024
13:34:16 | INFO: Blender create Mesh node Upright • web.025
13:34:16 | INFO: Blender create Mesh node Upright • web.026
13:34:16 | INFO: Blender create Mesh node Upright • web.027
13:34:16 | INFO: Blender create Mesh node Upright • web.028
13:34:16 | INFO: Blender create Mesh node Upright • web.029
13:34:16 | INFO: Blender create Mesh node Upright • web.030
13:34:16 | INFO: Blender create Mesh node Upright • web.031
13:34:16 | INFO: Blender create Mesh node 051 | 转向节、轮上导流与标识
13:34:16 | INFO: Blender create Mesh node 052 | 转向节、轮上导流与标识
13:34:16 | INFO: Blender create Mesh node 053 | 转向节、轮上导流与标识
13:34:16 | INFO: Blender create Mesh node Bearing • end cover FL
13:34:16 | INFO: Blender create Mesh node Bearing • seal FL
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.001
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.002
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.003
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.004
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.005
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.006
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • bevel.007
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.001
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.002
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.003
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.004
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.005
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.006
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.007
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.001
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.002
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.003
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.004
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.005
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.006
13:34:16 | INFO: Blender create Mesh node Bearing • shoulder • recess.007
13:34:16 | INFO: Blender create Mesh node Bearing • spindle
13:34:16 | INFO: Blender create Mesh node Bleed • banjo
13:34:16 | INFO: Blender create Mesh node Bleed • banjo.001
13:34:16 | INFO: Blender create Mesh node Brake • cooling slot FL
13:34:16 | INFO: Blender create Mesh node Brake • cooling slot FL.001
13:34:16 | INFO: Blender create Mesh node Brake • cooling slot FL.002
13:34:16 | INFO: Blender create Mesh node Brake • crossover
13:34:16 | INFO: Blender create Mesh node Brake • crossover.001
13:34:16 | INFO: Blender create Mesh node Caliper • bleed
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • bevel
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • bevel.001
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • bevel.002
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • bevel.003
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • bevel.004
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • bevel.005
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • hex socket
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.001
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.002
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.003
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.004
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.005
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • recess
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • recess.001
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • recess.002
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • recess.003
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • recess.004
13:34:16 | INFO: Blender create Mesh node Caliper • bleed port • recess.005
13:34:16 | INFO: Blender create Mesh node Caliper • bleed.001
13:34:16 | INFO: Blender create Mesh node Caliper • brake line
13:34:16 | INFO: Blender create Mesh node Caliper • bridge
13:34:16 | INFO: Blender create Mesh node Caliper • bridge.001
13:34:16 | INFO: Blender create Mesh node Caliper • bridge.002
13:34:16 | INFO: Blender create Mesh node Caliper • cap
13:34:16 | INFO: Blender create Mesh node Caliper • cap.001
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.001
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.002
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.003
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.004
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.005
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.006
13:34:16 | INFO: Blender create Mesh node Caliper • cooling fin.007
13:34:16 | INFO: Blender create Mesh node Caliper • ferrule
13:34:16 | INFO: Blender create Mesh node Caliper • ferrule.001
13:34:16 | INFO: Blender create Mesh node Caliper • machined bridge FL
13:34:16 | INFO: Blender create Mesh node Caliper • shoulder
13:34:16 | INFO: Blender create Mesh node Caliper • shoulder.001
13:34:16 | INFO: Blender create Mesh node Caliper • tie
13:34:16 | INFO: Blender create Mesh node Caliper • tie.001
13:34:16 | INFO: Blender create Mesh node Carrier • caliper lug
13:34:16 | INFO: Blender create Mesh node Carrier • caliper lug.001
13:34:16 | INFO: Blender create Mesh node Carrier • cross pin
13:34:16 | INFO: Blender create Mesh node Carrier • cross pin.001
13:34:16 | INFO: Blender create Mesh node Drum • collar lug
13:34:16 | INFO: Blender create Mesh node Drum • collar lug.001
13:34:16 | INFO: Blender create Mesh node Drum • collar lug.002
13:34:16 | INFO: Blender create Mesh node Drum • collar lug.003
13:34:16 | INFO: Blender create Mesh node Drum • collar lug.004
13:34:16 | INFO: Blender create Mesh node Drum • collar lug.005
13:34:16 | INFO: Blender create Mesh node Drum • return inner FL
13:34:16 | INFO: Blender create Mesh node Drum • shroud FL
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.001
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.002
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.003
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.004
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.005
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.006
13:34:16 | INFO: Blender create Mesh node Duct • backplate mounting.007
13:34:16 | INFO: Blender create Mesh node Duct • bell register FL
13:34:16 | INFO: Blender create Mesh node Duct • clamping band FL
13:34:16 | INFO: Blender create Mesh node Duct • collar • bevel
13:34:16 | INFO: Blender create Mesh node Duct • collar • bevel.001
13:34:16 | INFO: Blender create Mesh node Duct • collar • bevel.002
13:34:16 | INFO: Blender create Mesh node Duct • collar • bevel.003
13:34:16 | INFO: Blender create Mesh node Duct • collar • bevel.004
13:34:16 | INFO: Blender create Mesh node Duct • collar • bevel.005
13:34:16 | INFO: Blender create Mesh node Duct • collar • hex socket
13:34:16 | INFO: Blender create Mesh node Duct • collar • hex socket.001
13:34:16 | INFO: Blender create Mesh node Duct • collar • hex socket.002
13:34:16 | INFO: Blender create Mesh node Duct • collar • hex socket.003
13:34:16 | INFO: Blender create Mesh node Duct • collar • hex socket.004
13:34:16 | INFO: Blender create Mesh node Duct • collar • hex socket.005
13:34:16 | INFO: Blender create Mesh node Duct • collar • recess
13:34:16 | INFO: Blender create Mesh node Duct • collar • recess.001
13:34:16 | INFO: Blender create Mesh node Duct • collar • recess.002
13:34:16 | INFO: Blender create Mesh node Duct • collar • recess.003
13:34:16 | INFO: Blender create Mesh node Duct • collar • recess.004
13:34:16 | INFO: Blender create Mesh node Duct • collar • recess.005
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.001
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.002
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.003
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.004
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.005
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.006
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.007
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.008
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.009
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.010
13:34:16 | INFO: Blender create Mesh node Duct • latch • bevel.011
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.001
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.002
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.003
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.004
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.005
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.006
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.007
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.008
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.009
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.010
13:34:16 | INFO: Blender create Mesh node Duct • latch • hex socket.011
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.001
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.002
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.003
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.004
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.005
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.006
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.007
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.008
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.009
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.010
13:34:16 | INFO: Blender create Mesh node Duct • latch • recess.011
13:34:16 | INFO: Blender create Mesh node Friction pad
13:34:16 | INFO: Blender create Mesh node Friction pad.001
13:34:16 | INFO: Blender create Mesh node Piston • bevel
13:34:16 | INFO: Blender create Mesh node Piston • bevel.001
13:34:16 | INFO: Blender create Mesh node Piston • bevel.002
13:34:16 | INFO: Blender create Mesh node Piston • bore
13:34:16 | INFO: Blender create Mesh node Piston • bore.001
13:34:16 | INFO: Blender create Mesh node Piston • bore.002
13:34:16 | INFO: Blender create Mesh node Piston • bore.003
13:34:16 | INFO: Blender create Mesh node Piston • bore.004
13:34:16 | INFO: Blender create Mesh node Piston • bore.005
13:34:16 | INFO: Blender create Mesh node Piston • bore.006
13:34:16 | INFO: Blender create Mesh node Piston • bore.007
13:34:16 | INFO: Blender create Mesh node Piston • bore.008
13:34:16 | INFO: Blender create Mesh node Piston • bore.009
13:34:16 | INFO: Blender create Mesh node Piston • bore.010
13:34:16 | INFO: Blender create Mesh node Piston • bore.011
13:34:16 | INFO: Blender create Mesh node Piston • hex socket
13:34:16 | INFO: Blender create Mesh node Piston • hex socket.001
13:34:16 | INFO: Blender create Mesh node Piston • hex socket.002
13:34:16 | INFO: Blender create Mesh node Piston • recess
13:34:16 | INFO: Blender create Mesh node Piston • recess.001
13:34:16 | INFO: Blender create Mesh node Piston • recess.002
13:34:16 | INFO: Blender create Mesh node Axle • turning mark FL
13:34:16 | INFO: Blender create Mesh node Axle • turning mark FL.001
13:34:16 | INFO: Blender create Mesh node Axle • turning mark FL.002
13:34:16 | INFO: Blender create Mesh node Bell • vane
13:34:16 | INFO: Blender create Mesh node Bell • vane.001
13:34:16 | INFO: Blender create Mesh node Bell • vane.002
13:34:16 | INFO: Blender create Mesh node Bell • vane.003
13:34:16 | INFO: Blender create Mesh node Bell • vane.004
13:34:16 | INFO: Blender create Mesh node Bell • vane.005
13:34:16 | INFO: Blender create Mesh node Bell • vane.006
13:34:16 | INFO: Blender create Mesh node Bell • vane.007
13:34:16 | INFO: Blender create Mesh node Bell • vane.008
13:34:16 | INFO: Blender create Mesh node Bell • vane.009
13:34:16 | INFO: Blender create Mesh node Bell • vane.010
13:34:16 | INFO: Blender create Mesh node Bell • vane.011
13:34:16 | INFO: Blender create Mesh node 055 | 封闭式外罩
13:34:16 | INFO: Blender create Mesh node Bead seat • oxide FL
13:34:16 | INFO: Blender create Mesh node Bond line FL
13:34:16 | INFO: Blender create Mesh node Captive nut • witness ring FL
13:34:16 | INFO: Blender create Mesh node Carrier • reverse web FL
13:34:16 | INFO: Blender create Mesh node Centre lock • shoulder FL
13:34:16 | INFO: Blender create Mesh node Centre lock • undercut FL
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.001
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.002
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.003
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.004
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.005
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.006
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • bevel.007
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.001
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.002
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.003
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.004
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.005
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.006
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • hex socket.007
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.001
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.002
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.003
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.004
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.005
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.006
13:34:16 | INFO: Blender create Mesh node Cover • captive screw • recess.007
13:34:16 | INFO: Blender create Mesh node Disc cover • perimeter FL
13:34:16 | INFO: Blender create Mesh node Disc seal • inboard FL
13:34:16 | INFO: Blender create Mesh node Drop centre FL
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.001
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.002
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.003
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.004
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.005
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.006
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.007
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.008
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.009
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.010
13:34:16 | INFO: Blender create Mesh node Lock • drive tooth.011
13:34:16 | INFO: Blender create Mesh node Lock • locating dowel
13:34:16 | INFO: Blender create Mesh node Lock • locating dowel.001
13:34:16 | INFO: Blender create Mesh node Lock • locating dowel.002
13:34:16 | INFO: Blender create Mesh node Lock • locating socket
13:34:16 | INFO: Blender create Mesh node Lock • locating socket.001
13:34:16 | INFO: Blender create Mesh node Lock • locating socket.002
13:34:16 | INFO: Blender create Mesh node Lock • relief
13:34:16 | INFO: Blender create Mesh node Lock • relief.001
13:34:16 | INFO: Blender create Mesh node Lock • relief.002
13:34:16 | INFO: Blender create Mesh node Lock • relief.003
13:34:16 | INFO: Blender create Mesh node Lock • relief.004
13:34:16 | INFO: Blender create Mesh node Lock • relief.005
13:34:16 | INFO: Blender create Mesh node Lock • relief.006
13:34:16 | INFO: Blender create Mesh node Lock • relief.007
13:34:16 | INFO: Blender create Mesh node Lock • relief.008
13:34:16 | INFO: Blender create Mesh node Lock • relief.009
13:34:16 | INFO: Blender create Mesh node Lock • relief.010
13:34:16 | INFO: Blender create Mesh node Lock • relief.011
13:34:16 | INFO: Blender create Mesh node Lock • torque witness
13:34:16 | INFO: Blender create Mesh node Lock • torque witness.001
13:34:16 | INFO: Blender create Mesh node Machined lip FL
13:34:16 | INFO: Blender create Mesh node P Zero • tread FL
13:34:16 | INFO: Blender create Mesh node Retaining bead FL
13:34:16 | INFO: Blender create Mesh node Retention • spring clip
13:34:16 | INFO: Blender create Mesh node Retention • spring clip.001
13:34:16 | INFO: Blender create Mesh node Twelve point • collar FL
13:34:16 | INFO: Blender create Mesh node Tyre • mould rib FL
13:34:16 | INFO: Blender create Mesh node Tyre • mould rib FL.001
13:34:16 | INFO: Blender create Mesh node Tyre • mould rib FL.002
13:34:16 | INFO: Blender create Mesh node Tyre • mould rib FL.003
13:34:16 | INFO: Blender create Mesh node Tyre • sidewall inner FL
13:34:16 | INFO: Blender create Mesh node Tyre • sidewall outer FL
13:34:17 | INFO: Blender create Mesh node Valve • ferrule
13:34:17 | INFO: Blender create Mesh node Valve • ferrule.001
13:34:17 | INFO: Blender create Mesh node Valve • ferrule.002
13:34:17 | INFO: Blender create Mesh node Valve • grommet
13:34:17 | INFO: Blender create Mesh node Valve • hex cap
13:34:17 | INFO: Blender create Mesh node Valve • stem
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.001
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.002
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.003
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.004
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.005
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.006
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.007
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.008
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.009
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.010
13:34:17 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.011
13:34:17 | INFO: Blender create Mesh node Drive stud • foot
13:34:17 | INFO: Blender create Mesh node Drive stud • foot.001
13:34:17 | INFO: Blender create Mesh node Drive stud • foot.002
13:34:17 | INFO: Blender create Mesh node Drive stud • foot.003
13:34:17 | INFO: Blender create Mesh node Drive stud • foot.004
13:34:17 | INFO: Blender create Mesh node Drive stud • foot.005
13:34:17 | INFO: Blender create Mesh node Drive stud • pin
13:34:17 | INFO: Blender create Mesh node Drive stud • pin.001
13:34:17 | INFO: Blender create Mesh node Drive stud • pin.002
13:34:17 | INFO: Blender create Mesh node Drive stud • pin.003
13:34:17 | INFO: Blender create Mesh node Drive stud • pin.004
13:34:17 | INFO: Blender create Mesh node Drive stud • pin.005
13:34:17 | INFO: Blender create Mesh node Drive stud • socket
13:34:17 | INFO: Blender create Mesh node Drive stud • socket.001
13:34:17 | INFO: Blender create Mesh node Drive stud • socket.002
13:34:17 | INFO: Blender create Mesh node Drive stud • socket.003
13:34:17 | INFO: Blender create Mesh node Drive stud • socket.004
13:34:17 | INFO: Blender create Mesh node Drive stud • socket.005
13:34:17 | INFO: Blender create Mesh node Hat • drive bush
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.001
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.002
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.003
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.004
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.005
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.006
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.007
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.008
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.009
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.010
13:34:17 | INFO: Blender create Mesh node Hat • drive bush.011
13:34:17 | INFO: Blender create Mesh node Hat • drive tab
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.001
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.002
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.003
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.004
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.005
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.006
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.007
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.008
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.009
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.010
13:34:17 | INFO: Blender create Mesh node Hat • drive tab.011
13:34:17 | INFO: Blender create Mesh node Hat • heat shield
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.001
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.002
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.003
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.004
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.005
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.006
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.007
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.008
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.009
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.010
13:34:17 | INFO: Blender create Mesh node Hat • heat shield.011
13:34:17 | INFO: Blender create Mesh node Hat • step FL
13:34:17 | INFO: Blender create Mesh node Hat • step FL.001
13:34:17 | INFO: Blender create Mesh node Hat • step FL.002
13:34:17 | INFO: Blender create Mesh node Hat • step FL.003
13:34:17 | INFO: Blender create Mesh node Hat • torx
13:34:17 | INFO: Blender create Mesh node Hat • torx.001
13:34:17 | INFO: Blender create Mesh node Hat • torx.002
13:34:17 | INFO: Blender create Mesh node Hat • torx.003
13:34:17 | INFO: Blender create Mesh node Hat • torx.004
13:34:17 | INFO: Blender create Mesh node Hat • torx.005
13:34:17 | INFO: Blender create Mesh node Hat • torx.006
13:34:17 | INFO: Blender create Mesh node Hat • torx.007
13:34:17 | INFO: Blender create Mesh node Hat • torx.008
13:34:17 | INFO: Blender create Mesh node Hat • torx.009
13:34:17 | INFO: Blender create Mesh node Hat • torx.010
13:34:17 | INFO: Blender create Mesh node Hat • torx.011
13:34:17 | INFO: Blender create Mesh node Hub • helical thread FL
13:34:17 | INFO: Blender create Mesh node Hub • serration
13:34:17 | INFO: Blender create Mesh node Hub • serration.001
13:34:17 | INFO: Blender create Mesh node Hub • serration.002
13:34:17 | INFO: Blender create Mesh node Hub • serration.003
13:34:17 | INFO: Blender create Mesh node Hub • serration.004
13:34:17 | INFO: Blender create Mesh node Hub • serration.005
13:34:17 | INFO: Blender create Mesh node Hub • serration.006
13:34:17 | INFO: Blender create Mesh node Hub • serration.007
13:34:17 | INFO: Blender create Mesh node Hub • serration.008
13:34:17 | INFO: Blender create Mesh node Hub • serration.009
13:34:17 | INFO: Blender create Mesh node Hub • serration.010
13:34:17 | INFO: Blender create Mesh node Hub • serration.011
13:34:17 | INFO: Blender create Mesh node Hub • serration.012
13:34:17 | INFO: Blender create Mesh node Hub • serration.013
13:34:17 | INFO: Blender create Mesh node Hub • serration.014
13:34:17 | INFO: Blender create Mesh node Hub • serration.015
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.001
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.002
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.003
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.004
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.005
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.006
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.007
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.008
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.009
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.010
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • bevel.011
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.001
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.002
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.003
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.004
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.005
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.006
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.007
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.008
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.009
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.010
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • hex socket.011
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.001
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.002
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.003
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.004
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.005
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.006
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.007
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.008
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.009
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.010
13:34:17 | INFO: Blender create Mesh node Rotor bobbin • recess.011
13:34:17 | INFO: Blender create Mesh node Rotor • bell FL
13:34:17 | INFO: Blender create Mesh node Rotor • curved cooling vanes FL
13:34:17 | INFO: Blender create Mesh node Rotor • friction ring FL
13:34:17 | INFO: Blender create Mesh node Rotor • friction ring FL.001
13:34:17 | INFO: Blender create Mesh node Rotor • swept edge FL
13:34:17 | INFO: Blender create Mesh node Rotor • swept edge FL.001
13:34:17 | INFO: Blender create Mesh node Rotor • swept edge FL.002
13:34:17 | INFO: Blender create Mesh node Rotor • swept edge FL.003
13:34:17 | INFO: Blender create Mesh node Rotor • swept edge FL.004
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.001
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.002
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.003
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.004
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.005
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.006
13:34:17 | INFO: Blender create Mesh node Rotor • swept groove FL.007
13:34:17 | INFO: Blender create Mesh node Spindle • recess
13:34:17 | INFO: Blender create Mesh node Splined tube FL
13:34:17 | INFO: Blender create Mesh node Spring • retainer
13:34:17 | INFO: Blender create Mesh node Spring • retainer.001
13:34:17 | INFO: Blender create Mesh node Spring • retainer.002
13:34:17 | INFO: Blender create Mesh node Upright • bearing carrier FL
13:34:17 | INFO: Blender create Mesh node Upright • socket • bevel
13:34:17 | INFO: Blender create Mesh node Upright • socket • bevel.001
13:34:17 | INFO: Blender create Mesh node Upright • socket • hex socket
13:34:17 | INFO: Blender create Mesh node Upright • socket • hex socket.001
13:34:17 | INFO: Blender create Mesh node Upright • socket • recess
13:34:17 | INFO: Blender create Mesh node Upright • socket • recess.001
13:34:17 | INFO: Blender create Mesh node Upright • web
13:34:17 | INFO: Blender create Mesh node Upright • web.001
13:34:17 | INFO: Blender create Mesh node Upright • web.002
13:34:17 | INFO: Blender create Mesh node Upright • web.003
13:34:17 | INFO: Blender create Mesh node Upright • web.004
13:34:17 | INFO: Blender create Mesh node Upright • web.005
13:34:17 | INFO: Blender create Mesh node Upright • web.006
13:34:17 | INFO: Blender create Mesh node Upright • web.007
13:34:17 | INFO: Blender create Mesh node Fence • anchor • bevel
13:34:17 | INFO: Blender create Mesh node Fence • anchor • bevel.001
13:34:17 | INFO: Blender create Mesh node Fence • anchor • bevel.002
13:34:17 | INFO: Blender create Mesh node Fence • anchor • bevel.003
13:34:17 | INFO: Blender create Mesh node Fence • anchor • bevel.004
13:34:17 | INFO: Blender create Mesh node Fence • anchor • hex socket
13:34:17 | INFO: Blender create Mesh node Fence • anchor • hex socket.001
13:34:17 | INFO: Blender create Mesh node Fence • anchor • hex socket.002
13:34:17 | INFO: Blender create Mesh node Fence • anchor • hex socket.003
13:34:17 | INFO: Blender create Mesh node Fence • anchor • hex socket.004
13:34:17 | INFO: Blender create Mesh node Fence • anchor • recess
13:34:17 | INFO: Blender create Mesh node Fence • anchor • recess.001
13:34:17 | INFO: Blender create Mesh node Fence • anchor • recess.002
13:34:17 | INFO: Blender create Mesh node Fence • anchor • recess.003
13:34:17 | INFO: Blender create Mesh node Fence • anchor • recess.004
13:34:17 | INFO: Blender create Mesh node 060 | 转向节、轮上导流与标识
13:34:17 | INFO: Blender create Mesh node 061 | 转向节、轮上导流与标识
13:34:17 | INFO: Blender create Mesh node 062 | 转向节、轮上导流与标识
13:34:17 | INFO: Blender create Mesh node Bearing • end cover FR
13:34:17 | INFO: Blender create Mesh node Bearing • seal FR
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.008
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.009
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.010
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.011
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.012
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.013
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.014
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • bevel.015
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.008
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.009
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.010
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.011
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.012
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.013
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.014
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • hex socket.015
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.008
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.009
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.010
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.011
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.012
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.013
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.014
13:34:17 | INFO: Blender create Mesh node Bearing • shoulder • recess.015
13:34:17 | INFO: Blender create Mesh node Bearing • spindle.001
13:34:17 | INFO: Blender create Mesh node Bleed • banjo.002
13:34:17 | INFO: Blender create Mesh node Bleed • banjo.003
13:34:17 | INFO: Blender create Mesh node Brake • cooling slot FR
13:34:17 | INFO: Blender create Mesh node Brake • cooling slot FR.001
13:34:17 | INFO: Blender create Mesh node Brake • cooling slot FR.002
13:34:17 | INFO: Blender create Mesh node Brake • crossover.002
13:34:17 | INFO: Blender create Mesh node Brake • crossover.003
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • bevel.006
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • bevel.007
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • bevel.008
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • bevel.009
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • bevel.010
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • bevel.011
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.006
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.007
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.008
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.009
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.010
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • hex socket.011
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • recess.006
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • recess.007
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • recess.008
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • recess.009
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • recess.010
13:34:17 | INFO: Blender create Mesh node Caliper • bleed port • recess.011
13:34:17 | INFO: Blender create Mesh node Caliper • bleed.002
13:34:17 | INFO: Blender create Mesh node Caliper • bleed.003
13:34:17 | INFO: Blender create Mesh node Caliper • brake line.001
13:34:17 | INFO: Blender create Mesh node Caliper • bridge.003
13:34:17 | INFO: Blender create Mesh node Caliper • bridge.004
13:34:17 | INFO: Blender create Mesh node Caliper • bridge.005
13:34:17 | INFO: Blender create Mesh node Caliper • cap.002
13:34:17 | INFO: Blender create Mesh node Caliper • cap.003
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.008
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.009
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.010
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.011
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.012
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.013
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.014
13:34:17 | INFO: Blender create Mesh node Caliper • cooling fin.015
13:34:17 | INFO: Blender create Mesh node Caliper • ferrule.002
13:34:17 | INFO: Blender create Mesh node Caliper • ferrule.003
13:34:17 | INFO: Blender create Mesh node Caliper • machined bridge FR
13:34:17 | INFO: Blender create Mesh node Caliper • shoulder.002
13:34:17 | INFO: Blender create Mesh node Caliper • shoulder.003
13:34:17 | INFO: Blender create Mesh node Caliper • tie.002
13:34:17 | INFO: Blender create Mesh node Caliper • tie.003
13:34:17 | INFO: Blender create Mesh node Carrier • caliper lug.002
13:34:17 | INFO: Blender create Mesh node Carrier • caliper lug.003
13:34:17 | INFO: Blender create Mesh node Carrier • cross pin.002
13:34:17 | INFO: Blender create Mesh node Carrier • cross pin.003
13:34:17 | INFO: Blender create Mesh node Drum • collar lug.006
13:34:17 | INFO: Blender create Mesh node Drum • collar lug.007
13:34:17 | INFO: Blender create Mesh node Drum • collar lug.008
13:34:17 | INFO: Blender create Mesh node Drum • collar lug.009
13:34:17 | INFO: Blender create Mesh node Drum • collar lug.010
13:34:17 | INFO: Blender create Mesh node Drum • collar lug.011
13:34:17 | INFO: Blender create Mesh node Drum • return inner FR
13:34:17 | INFO: Blender create Mesh node Drum • shroud FR
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.008
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.009
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.010
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.011
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.012
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.013
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.014
13:34:17 | INFO: Blender create Mesh node Duct • backplate mounting.015
13:34:17 | INFO: Blender create Mesh node Duct • bell register FR
13:34:17 | INFO: Blender create Mesh node Duct • clamping band FR
13:34:17 | INFO: Blender create Mesh node Duct • collar • bevel.006
13:34:17 | INFO: Blender create Mesh node Duct • collar • bevel.007
13:34:17 | INFO: Blender create Mesh node Duct • collar • bevel.008
13:34:17 | INFO: Blender create Mesh node Duct • collar • bevel.009
13:34:17 | INFO: Blender create Mesh node Duct • collar • bevel.010
13:34:17 | INFO: Blender create Mesh node Duct • collar • bevel.011
13:34:17 | INFO: Blender create Mesh node Duct • collar • hex socket.006
13:34:17 | INFO: Blender create Mesh node Duct • collar • hex socket.007
13:34:17 | INFO: Blender create Mesh node Duct • collar • hex socket.008
13:34:17 | INFO: Blender create Mesh node Duct • collar • hex socket.009
13:34:17 | INFO: Blender create Mesh node Duct • collar • hex socket.010
13:34:17 | INFO: Blender create Mesh node Duct • collar • hex socket.011
13:34:17 | INFO: Blender create Mesh node Duct • collar • recess.006
13:34:17 | INFO: Blender create Mesh node Duct • collar • recess.007
13:34:17 | INFO: Blender create Mesh node Duct • collar • recess.008
13:34:17 | INFO: Blender create Mesh node Duct • collar • recess.009
13:34:17 | INFO: Blender create Mesh node Duct • collar • recess.010
13:34:17 | INFO: Blender create Mesh node Duct • collar • recess.011
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.012
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.013
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.014
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.015
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.016
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.017
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.018
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.019
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.020
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.021
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.022
13:34:17 | INFO: Blender create Mesh node Duct • latch • bevel.023
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.012
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.013
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.014
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.015
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.016
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.017
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.018
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.019
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.020
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.021
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.022
13:34:17 | INFO: Blender create Mesh node Duct • latch • hex socket.023
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.012
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.013
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.014
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.015
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.016
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.017
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.018
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.019
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.020
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.021
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.022
13:34:17 | INFO: Blender create Mesh node Duct • latch • recess.023
13:34:17 | INFO: Blender create Mesh node Friction pad.002
13:34:17 | INFO: Blender create Mesh node Friction pad.003
13:34:17 | INFO: Blender create Mesh node Piston • bevel.003
13:34:17 | INFO: Blender create Mesh node Piston • bevel.004
13:34:17 | INFO: Blender create Mesh node Piston • bevel.005
13:34:17 | INFO: Blender create Mesh node Piston • bore.012
13:34:17 | INFO: Blender create Mesh node Piston • bore.013
13:34:17 | INFO: Blender create Mesh node Piston • bore.014
13:34:17 | INFO: Blender create Mesh node Piston • bore.015
13:34:17 | INFO: Blender create Mesh node Piston • bore.016
13:34:17 | INFO: Blender create Mesh node Piston • bore.017
13:34:17 | INFO: Blender create Mesh node Piston • bore.018
13:34:17 | INFO: Blender create Mesh node Piston • bore.019
13:34:17 | INFO: Blender create Mesh node Piston • bore.020
13:34:17 | INFO: Blender create Mesh node Piston • bore.021
13:34:17 | INFO: Blender create Mesh node Piston • bore.022
13:34:17 | INFO: Blender create Mesh node Piston • bore.023
13:34:17 | INFO: Blender create Mesh node Piston • hex socket.003
13:34:17 | INFO: Blender create Mesh node Piston • hex socket.004
13:34:17 | INFO: Blender create Mesh node Piston • hex socket.005
13:34:17 | INFO: Blender create Mesh node Piston • recess.003
13:34:17 | INFO: Blender create Mesh node Piston • recess.004
13:34:17 | INFO: Blender create Mesh node Piston • recess.005
13:34:17 | INFO: Blender create Mesh node Axle • turning mark FR
13:34:17 | INFO: Blender create Mesh node Axle • turning mark FR.001
13:34:17 | INFO: Blender create Mesh node Axle • turning mark FR.002
13:34:17 | INFO: Blender create Mesh node Bell • vane.012
13:34:17 | INFO: Blender create Mesh node Bell • vane.013
13:34:17 | INFO: Blender create Mesh node Bell • vane.014
13:34:17 | INFO: Blender create Mesh node Bell • vane.015
13:34:17 | INFO: Blender create Mesh node Bell • vane.016
13:34:17 | INFO: Blender create Mesh node Bell • vane.017
13:34:17 | INFO: Blender create Mesh node Bell • vane.018
13:34:17 | INFO: Blender create Mesh node Bell • vane.019
13:34:17 | INFO: Blender create Mesh node Bell • vane.020
13:34:17 | INFO: Blender create Mesh node Bell • vane.021
13:34:17 | INFO: Blender create Mesh node Bell • vane.022
13:34:17 | INFO: Blender create Mesh node Bell • vane.023
13:34:17 | INFO: Blender create Mesh node 064 | 封闭式外罩
13:34:17 | INFO: Blender create Mesh node Bead seat • oxide FR
13:34:17 | INFO: Blender create Mesh node Bond line FR
13:34:17 | INFO: Blender create Mesh node Captive nut • witness ring FR
13:34:17 | INFO: Blender create Mesh node Carrier • reverse web FR
13:34:17 | INFO: Blender create Mesh node Centre lock • shoulder FR
13:34:17 | INFO: Blender create Mesh node Centre lock • undercut FR
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.008
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.009
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.010
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.011
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.012
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.013
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.014
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • bevel.015
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.008
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.009
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.010
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.011
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.012
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.013
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.014
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • hex socket.015
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.008
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.009
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.010
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.011
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.012
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.013
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.014
13:34:17 | INFO: Blender create Mesh node Cover • captive screw • recess.015
13:34:17 | INFO: Blender create Mesh node Disc cover • perimeter FR
13:34:17 | INFO: Blender create Mesh node Disc seal • inboard FR
13:34:17 | INFO: Blender create Mesh node Drop centre FR
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.012
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.013
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.014
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.015
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.016
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.017
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.018
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.019
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.020
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.021
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.022
13:34:18 | INFO: Blender create Mesh node Lock • drive tooth.023
13:34:18 | INFO: Blender create Mesh node Lock • locating dowel.003
13:34:18 | INFO: Blender create Mesh node Lock • locating dowel.004
13:34:18 | INFO: Blender create Mesh node Lock • locating dowel.005
13:34:18 | INFO: Blender create Mesh node Lock • locating socket.003
13:34:18 | INFO: Blender create Mesh node Lock • locating socket.004
13:34:18 | INFO: Blender create Mesh node Lock • locating socket.005
13:34:18 | INFO: Blender create Mesh node Lock • relief.012
13:34:18 | INFO: Blender create Mesh node Lock • relief.013
13:34:18 | INFO: Blender create Mesh node Lock • relief.014
13:34:18 | INFO: Blender create Mesh node Lock • relief.015
13:34:18 | INFO: Blender create Mesh node Lock • relief.016
13:34:18 | INFO: Blender create Mesh node Lock • relief.017
13:34:18 | INFO: Blender create Mesh node Lock • relief.018
13:34:18 | INFO: Blender create Mesh node Lock • relief.019
13:34:18 | INFO: Blender create Mesh node Lock • relief.020
13:34:18 | INFO: Blender create Mesh node Lock • relief.021
13:34:18 | INFO: Blender create Mesh node Lock • relief.022
13:34:18 | INFO: Blender create Mesh node Lock • relief.023
13:34:18 | INFO: Blender create Mesh node Lock • torque witness.002
13:34:18 | INFO: Blender create Mesh node Lock • torque witness.003
13:34:18 | INFO: Blender create Mesh node Machined lip FR
13:34:18 | INFO: Blender create Mesh node P Zero • tread FR
13:34:18 | INFO: Blender create Mesh node Retaining bead FR
13:34:18 | INFO: Blender create Mesh node Retention • spring clip.002
13:34:18 | INFO: Blender create Mesh node Retention • spring clip.003
13:34:18 | INFO: Blender create Mesh node Twelve point • collar FR
13:34:18 | INFO: Blender create Mesh node Tyre • mould rib FR
13:34:18 | INFO: Blender create Mesh node Tyre • mould rib FR.001
13:34:18 | INFO: Blender create Mesh node Tyre • mould rib FR.002
13:34:18 | INFO: Blender create Mesh node Tyre • mould rib FR.003
13:34:18 | INFO: Blender create Mesh node Tyre • sidewall inner FR
13:34:18 | INFO: Blender create Mesh node Tyre • sidewall outer FR
13:34:18 | INFO: Blender create Mesh node Valve • ferrule.003
13:34:18 | INFO: Blender create Mesh node Valve • ferrule.004
13:34:18 | INFO: Blender create Mesh node Valve • ferrule.005
13:34:18 | INFO: Blender create Mesh node Valve • grommet.001
13:34:18 | INFO: Blender create Mesh node Valve • hex cap.001
13:34:18 | INFO: Blender create Mesh node Valve • stem.001
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.012
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.013
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.014
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.015
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.016
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.017
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.018
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.019
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.020
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.021
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.022
13:34:18 | INFO: Blender create Mesh node Wheel • inner reinforcing rib.023
13:34:18 | INFO: Blender create Mesh node Drive stud • foot.006
13:34:18 | INFO: Blender create Mesh node Drive stud • foot.007
13:34:18 | INFO: Blender create Mesh node Drive stud • foot.008
13:34:18 | INFO: Blender create Mesh node Drive stud • foot.009
13:34:18 | INFO: Blender create Mesh node Drive stud • foot.010
13:34:18 | INFO: Blender create Mesh node Drive stud • foot.011
13:34:18 | INFO: Blender create Mesh node Drive stud • pin.006
13:34:18 | INFO: Blender create Mesh node Drive stud • pin.007
13:34:18 | INFO: Blender create Mesh node Drive stud • pin.008
13:34:18 | INFO: Blender create Mesh node Drive stud • pin.009
13:34:18 | INFO: Blender create Mesh node Drive stud • pin.010
13:34:18 | INFO: Blender create Mesh node Drive stud • pin.011
13:34:18 | INFO: Blender create Mesh node Drive stud • socket.006
13:34:18 | INFO: Blender create Mesh node Drive stud • socket.007
13:34:18 | INFO: Blender create Mesh node Drive stud • socket.008
13:34:18 | INFO: Blender create Mesh node Drive stud • socket.009
13:34:18 | INFO: Blender create Mesh node Drive stud • socket.010
13:34:18 | INFO: Blender create Mesh node Drive stud • socket.011
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.012
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.013
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.014
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.015
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.016
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.017
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.018
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.019
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.020
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.021
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.022
13:34:18 | INFO: Blender create Mesh node Hat • drive bush.023
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.012
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.013
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.014
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.015
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.016
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.017
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.018
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.019
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.020
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.021
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.022
13:34:18 | INFO: Blender create Mesh node Hat • drive tab.023
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.012
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.013
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.014
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.015
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.016
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.017
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.018
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.019
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.020
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.021
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.022
13:34:18 | INFO: Blender create Mesh node Hat • heat shield.023
13:34:18 | INFO: Blender create Mesh node Hat • step FR
13:34:18 | INFO: Blender create Mesh node Hat • step FR.001
13:34:18 | INFO: Blender create Mesh node Hat • step FR.002
13:34:18 | INFO: Blender create Mesh node Hat • step FR.003
13:34:18 | INFO: Blender create Mesh node Hat • torx.012
13:34:18 | INFO: Blender create Mesh node Hat • torx.013
13:34:18 | INFO: Blender create Mesh node Hat • torx.014
13:34:18 | INFO: Blender create Mesh node Hat • torx.015
13:34:18 | INFO: Blender create Mesh node Hat • torx.016
13:34:18 | INFO: Blender create Mesh node Hat • torx.017
13:34:18 | INFO: Blender create Mesh node Hat • torx.018
13:34:18 | INFO: Blender create Mesh node Hat • torx.019
13:34:18 | INFO: Blender create Mesh node Hat • torx.020
13:34:18 | INFO: Blender create Mesh node Hat • torx.021
13:34:18 | INFO: Blender create Mesh node Hat • torx.022
13:34:18 | INFO: Blender create Mesh node Hat • torx.023
13:34:18 | INFO: Blender create Mesh node Hub • helical thread FR
13:34:18 | INFO: Blender create Mesh node Hub • serration.016
13:34:18 | INFO: Blender create Mesh node Hub • serration.017
13:34:18 | INFO: Blender create Mesh node Hub • serration.018
13:34:18 | INFO: Blender create Mesh node Hub • serration.019
13:34:18 | INFO: Blender create Mesh node Hub • serration.020
13:34:18 | INFO: Blender create Mesh node Hub • serration.021
13:34:18 | INFO: Blender create Mesh node Hub • serration.022
13:34:18 | INFO: Blender create Mesh node Hub • serration.023
13:34:18 | INFO: Blender create Mesh node Hub • serration.024
13:34:18 | INFO: Blender create Mesh node Hub • serration.025
13:34:18 | INFO: Blender create Mesh node Hub • serration.026
13:34:18 | INFO: Blender create Mesh node Hub • serration.027
13:34:18 | INFO: Blender create Mesh node Hub • serration.028
13:34:18 | INFO: Blender create Mesh node Hub • serration.029
13:34:18 | INFO: Blender create Mesh node Hub • serration.030
13:34:18 | INFO: Blender create Mesh node Hub • serration.031
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.012
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.013
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.014
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.015
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.016
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.017
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.018
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.019
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.020
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.021
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.022
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • bevel.023
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.012
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.013
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.014
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.015
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.016
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.017
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.018
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.019
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.020
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.021
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.022
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • hex socket.023
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.012
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.013
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.014
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.015
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.016
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.017
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.018
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.019
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.020
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.021
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.022
13:34:18 | INFO: Blender create Mesh node Rotor bobbin • recess.023
13:34:18 | INFO: Blender create Mesh node Rotor • bell FR
13:34:18 | INFO: Blender create Mesh node Rotor • curved cooling vanes FR
13:34:18 | INFO: Blender create Mesh node Rotor • friction ring FR
13:34:18 | INFO: Blender create Mesh node Rotor • friction ring FR.001
13:34:18 | INFO: Blender create Mesh node Rotor • swept edge FR
13:34:18 | INFO: Blender create Mesh node Rotor • swept edge FR.001
13:34:18 | INFO: Blender create Mesh node Rotor • swept edge FR.002
13:34:18 | INFO: Blender create Mesh node Rotor • swept edge FR.003
13:34:18 | INFO: Blender create Mesh node Rotor • swept edge FR.004
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.001
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.002
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.003
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.004
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.005
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.006
13:34:18 | INFO: Blender create Mesh node Rotor • swept groove FR.007
13:34:18 | INFO: Blender create Mesh node Spindle • recess.001
13:34:18 | INFO: Blender create Mesh node Splined tube FR
13:34:18 | INFO: Blender create Mesh node Spring • retainer.003
13:34:18 | INFO: Blender create Mesh node Spring • retainer.004
13:34:18 | INFO: Blender create Mesh node Spring • retainer.005
13:34:18 | INFO: Blender create Mesh node Upright • bearing carrier FR
13:34:18 | INFO: Blender create Mesh node Upright • socket • bevel.002
13:34:18 | INFO: Blender create Mesh node Upright • socket • bevel.003
13:34:18 | INFO: Blender create Mesh node Upright • socket • hex socket.002
13:34:18 | INFO: Blender create Mesh node Upright • socket • hex socket.003
13:34:18 | INFO: Blender create Mesh node Upright • socket • recess.002
13:34:18 | INFO: Blender create Mesh node Upright • socket • recess.003
13:34:18 | INFO: Blender create Mesh node Upright • web.008
13:34:18 | INFO: Blender create Mesh node Upright • web.009
13:34:18 | INFO: Blender create Mesh node Upright • web.010
13:34:18 | INFO: Blender create Mesh node Upright • web.011
13:34:18 | INFO: Blender create Mesh node Upright • web.012
13:34:18 | INFO: Blender create Mesh node Upright • web.013
13:34:18 | INFO: Blender create Mesh node Upright • web.014
13:34:18 | INFO: Blender create Mesh node Upright • web.015
13:34:18 | INFO: Blender create Mesh node Fence • anchor • bevel.005
13:34:18 | INFO: Blender create Mesh node Fence • anchor • bevel.006
13:34:18 | INFO: Blender create Mesh node Fence • anchor • bevel.007
13:34:18 | INFO: Blender create Mesh node Fence • anchor • bevel.008
13:34:18 | INFO: Blender create Mesh node Fence • anchor • bevel.009
13:34:18 | INFO: Blender create Mesh node Fence • anchor • hex socket.005
13:34:18 | INFO: Blender create Mesh node Fence • anchor • hex socket.006
13:34:18 | INFO: Blender create Mesh node Fence • anchor • hex socket.007
13:34:18 | INFO: Blender create Mesh node Fence • anchor • hex socket.008
13:34:18 | INFO: Blender create Mesh node Fence • anchor • hex socket.009
13:34:18 | INFO: Blender create Mesh node Fence • anchor • recess.005
13:34:18 | INFO: Blender create Mesh node Fence • anchor • recess.006
13:34:18 | INFO: Blender create Mesh node Fence • anchor • recess.007
13:34:18 | INFO: Blender create Mesh node Fence • anchor • recess.008
13:34:18 | INFO: Blender create Mesh node Fence • anchor • recess.009
13:34:18 | INFO: glTF import finished in 6.51s
GLB Blender 3185 meshes 1167312 triangles 69 packed images
GLB IMPORT OK
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
````

### packed-launch.log

````text
ALL GARAGE PREVIEWS [
  1440, 2304, 2048,
   960,  960, 1800,
  1280, 1280
]
GARAGE [ 2048, 1024 ] [
  '../index.html#w14-inspect',
  '../W14/index.html',
  '../index.html#w14-inspect',
  '../index.html#w14'
]
DEFAULT LAUNCH OK / 18 view cycle / G Shift / P L / W14 to E20 / file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Garage/data/mercedes_w14_detail.js
UI OK / 0 errors
````

### packed-entry.log

````text
open file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Play/W14.html#studio
ready {"title":"VALE DOURADO — 1997","hash":"#w14-studio","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Play/W14.html#cockpit
ready {"title":"VALE DOURADO — 1997","hash":"#w14-cockpit","canvas":true,"w14":"LAP\n01\nLAP TIME\n0:00.000\nBEST\n–:––.–––\n–.–––\nK\nAUTO\n30 FPS\nVALE DOURADO\n1997\nERS 100%\nSHIFT · DRS\nJ\n正赛\nO\n▶ WATCH PRO\nB\nPIT PRACTICE\nN\nFOREST\nY\nTY"}
open file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Play/W14.html#service
ready {"title":"VALE DOURADO — 1997","hash":"#w14-service","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Play/W14.html#original
ready {"title":"VALE DOURADO — 1997","hash":"#w14-original","canvas":true,"w14":""}
[
  'file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Garage/data/mercedes_w14.js'
] []
````

### packed-road.log

````text
Start {"model":"MERCEDES • W14 44","power":"2023 / V6 HYBRID / 8 SPEED","hybridReadout":"ERS 100%","flap":"SHIFT · DRS","clock":"0:00.000","pitBoard":""}
Power {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 98%","flap":"DRS OPEN / X","clock":"0:02.668","pitBoard":""}
Brake {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 99%","flap":"DRS —","clock":"0:03.160","pitBoard":""}
PIT IN {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:00.000","pitBoard":"PIT IN 115 m\nASSIST · 60 km/h at the line"}
BOX {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:00.000","pitBoard":"BOX 111 m\nASSIST · 60 km/h · A / D to steer"}
Stop {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:06.580","pitBoard":"HOLD 2.3 s\nService in progress"}
GO {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:08.864","pitBoard":"GO · 3.4 s\nW to leave the box"}
MERGE LEFT {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:16.889","pitBoard":"MERGE LEFT\nASSIST · Follow the exit line"}
PIT OUT {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:20.347","pitBoard":"PIT OUT\nBack on circuit"}
W14 LIVE OK
````

### packed-performance.log

````text
Start {"model":"MERCEDES • W14 44","power":"2023 / V6 HYBRID / 8 SPEED","hybridReadout":"ERS 100%","flap":"SHIFT · DRS","clock":"0:00.000","pitBoard":""}
AUTO cockpit 0:01.051 0:07.068 113.0 11.2
AUTO chase 0:08.226 0:14.235 104.3 11.2
FAST chase 0:15.276 0:21.285 135.3 11.2
FINE chase 0:22.360 0:28.376 105.7 11.2
FINE cockpit 0:29.410 0:35.418 101.5 16.6
AUTO cockpit 0:36.485 0:42.501 106.1 16.6
W14 FRAME CHECK OK
````

### packed-browser.log

````text
已载入 mac26
Grid w14 2 0.0 1 0 0.00  0.00
Cockpit w14 2 0.0 1 0 0.00  0.00
Launch w14 2 93.2 1 0 0.00  0.00
Speed w14 2 221.6 5 0 1.00  0.00
Brake w14 2 206.5 5 0 0.00  0.00
Chase w14 1 195.7 5 0 0.00  0.00
TYRE {"min":0.18,"max":1,"wet":{"film":0.9999115730113401,"flat":0.006544444444444445,"blur":0.9208671066787889,"level":0},"dry":{"film":0.0018983786531388163,"flat":0.006544444444444445,"blur":0.9208671066787889,"level":0},"atRest":{"film":0.0018254627467384002,"flat":0.0053,"blur":0,"level":0},"corner":{"film":0.0017553475088966004,"flat":0.009446644444444444,"blur":0.9208671066787889,"level":0}}
PASS road
已载入 w14
Approach w14 1 59.7 1 0 0.00  0.00
Hold w14 2 0.0 1 0 0.00  0.76
Pit w14 1 0.0 1 0 0.00  1.37
Release w14 1 0.0 1 0 0.00  3.40
Merge w14 1 105.4 2 0 0.00  0.00
PASS pit
已载入 w14
RaceGrid w14 2 0.0 1 0 0.00 ready 0.00
Lights w14 2 0.0 1 0 0.00 lights 0.00
Go w14 2 10.8 1 0 0.00 race 0.00
Race w14 1 47.4 1 0 0.00 race 0.00
Battle w14 1 186.6 4 0 0.00 race 0.00
Turn w14 1 237.8 7 0 0.00 race 0.00
Result w14 1 269.6 7 0 0.00 results 0.00
PASS gp
W14 / BROWSER OK
````

### packed-gallery.log

````text
{ width: 1440, overflow: 0, cut: [] }
{ width: 1180, overflow: 0, cut: [] }
{ width: 820, overflow: 0, cut: [] }
{ width: 390, overflow: 0, cut: [] }
{ width: 360, overflow: 0, cut: [] }
{ width: 320, overflow: 0, cut: [] }
整车 9 OK
车体与翼片 9 OK
轮组与制动 5 OK
车手与座舱 7 OK
驾驶 6 OK
查看模型 14 OK
进站 5 OK
双车正赛 7 OK
VIDEO OK 1920 1080 42
GALLERY OK
````

### archive-test.log

````text
W14 / package
ZIP OK 456 1006571095 4c85020af69c720708a8d261b3d7d548dedf47891603097337f316cbd1cfa18a
EXTRACT OK {"time": "2026-12-26T13:34:09.224068+08:00", "author": "Codex", "archive": "W14.zip", "bytes": 1006571095, "sha256": "4c85020af69c720708a8d261b3d7d548dedf47891603097337f316cbd1cfa18a", "files": 456, "verified": 455, "crc_errors": 0, "unpacked_bytes": 1208514293, "unpacked": "work/unpack-c7iuc1bk"}
W14 / packed-blend
00:00.359  blend            | Read blend: "D:\iscas2025\code\Not-F1\W14\work\unpack-c7iuc1bk\W14\W14.blend"
{'version': '5.3.1', 'autoexec': False, 'images': 69, 'missing': [], 'cameras': 30, 'collections': 34, 'drivers': 702, 'invalid': [], 'props': ('Steer', 'Roll', 'Throttle', 'Brake', 'DRS', 'Upshift', 'Downshift', 'Service'), 'brake_closes': True, 'service_m': {'FL': 0.7100000370703103, 'FR': 0.7099999629580209, 'RL': 0.7099999709308312, 'RR': 0.7099999740461709}, 'max_actuator_error_m': 2.384185791015625e-07, 'drs_steps': 31, 'front_wing_static': ['175 | 固定前翼及鼻锥', '176 | 固定前翼及鼻锥', '177 | 固定前翼及鼻锥'], 'steering': True, 'neutral': True}
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
W14 / packed-import
13:34:18 | INFO: glTF import finished in 6.51s
GLB Blender 3185 meshes 1167312 triangles 69 packed images
GLB IMPORT OK
Blender 5.3.1 (hash 6dba84d904e6 built 2026-12-08 02:50:58)

Blender quit
W14 / packed-launch
  '../W14/index.html',
  '../index.html#w14-inspect',
  '../index.html#w14'
]
DEFAULT LAUNCH OK / 18 view cycle / G Shift / P L / W14 to E20 / file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Garage/data/mercedes_w14_detail.js
UI OK / 0 errors
W14 / packed-entry
ready {"title":"VALE DOURADO — 1997","hash":"#w14-service","canvas":true,"w14":""}
open file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Play/W14.html#original
ready {"title":"VALE DOURADO — 1997","hash":"#w14-original","canvas":true,"w14":""}
[
  'file:///D:/iscas2025/code/Not-F1/W14/work/unpack-c7iuc1bk/Garage/data/mercedes_w14.js'
] []
W14 / packed-road
BOX {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:00.000","pitBoard":"BOX 111 m\nASSIST · 60 km/h · A / D to steer"}
Stop {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:06.580","pitBoard":"HOLD 2.3 s\nService in progress"}
GO {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:08.864","pitBoard":"GO · 3.4 s\nW to leave the box"}
MERGE LEFT {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:16.889","pitBoard":"MERGE LEFT\nASSIST · Follow the exit line"}
PIT OUT {"model":"MERCEDES • W14  44","power":"2023  /  V6 HYBRID  /  8 SPEED","hybridReadout":"ERS 100%","flap":"DRS —","clock":"0:20.347","pitBoard":"PIT OUT\nBack on circuit"}
W14 LIVE OK
W14 / packed-performance
AUTO chase 0:08.226 0:14.235 104.3 11.2
FAST chase 0:15.276 0:21.285 135.3 11.2
FINE chase 0:22.360 0:28.376 105.7 11.2
FINE cockpit 0:29.410 0:35.418 101.5 16.6
AUTO cockpit 0:36.485 0:42.501 106.1 16.6
W14 FRAME CHECK OK
W14 / packed-browser
Race w14 1 47.4 1 0 0.00 race 0.00
Battle w14 1 186.6 4 0 0.00 race 0.00
Turn w14 1 237.8 7 0 0.00 race 0.00
Result w14 1 269.6 7 0 0.00 results 0.00
PASS gp
W14 / BROWSER OK
W14 / packed-gallery
驾驶 6 OK
查看模型 14 OK
进站 5 OK
双车正赛 7 OK
VIDEO OK 1920 1080 42
GALLERY OK
W14 package / PASS
````

### offline-rebuild.log

````text
TEMP D:\iscas2025\code\Not-F1\W14\work\交付复查 44 au7nu2yq
EXTRACTED 456
RUN npm.cmd ci --prefix D:\iscas2025\code\Not-F1\W14\work\交付复查 44 au7nu2yq\W14\game --ignore-scripts --no-audit --no-fund --offline

added 3 packages in 585ms
RUN npm.cmd ci --prefix D:\iscas2025\code\Not-F1\W14\work\交付复查 44 au7nu2yq\Hall\src --ignore-scripts --no-audit --no-fund --offline

added 11 packages in 2s
RUN D:\iscas2025\code\Not-F1\.venv\Scripts\python.exe W14/source/rebuild.py inputs
W14 / cache
174 24 NUMBERS 778 3 -0.221 0.722 -2.64 0.221 1.17 1.961
175 2 STICKERS 5480 15 -1.248 0.232 -4.133 1.248 0.736 -2.649
176 1 BODY 44422 29 -1.284 0.209 -4.167 1.284 0.735 -2.642
177 34 CAMERAS 2176 6 -0.363 0.626 -2.913 0.363 0.674 -2.724
178 2 STICKERS 5925 15 -0.831 0.224 -2.264 0.831 1.314 1.425
179 1 BODY 516 2 -0.872 0.631 -0.876 0.872 0.785 -0.7
W14 / calibrate
W14 502 350614 311666 3.5904123 [0.0, 0.5368165345191955, -0.8564938539862633] [[-0.12808655690401793, 0.5573352448344231, -0.8504938539862633], [0.12808655690401793, 0.5573352448344231, -0.8504938539862633]] [0.0, 0.9935179392814637, 2.1252406709194185]
FL {'center': [-0.8367272512427462, 0.3665800424625784, -1.9956338160941285], 'axis': [-0.9978013701690978, 0.06627537769542548, -6.8588614040877025e-09], 'camber_deg': 3.8000848292970275, 'tread_radius': 0.3606677401629767, 'rim_circles': 30, 'rim_camber_deg': 3.8, 'rim_fit_rms_mm': 0.00428674774591027, 'tread_center_offset_mm': [-0.053342674919298894, -0.021189364465490357], 'cover_max': 0.18792973846684569}
FR {'center': [0.8367226877840958, 0.3667123419230462, -1.9956338264034699], 'axis': [0.9978013562612326, 0.06627558708335857, 3.3546012360411055e-08], 'camber_deg': 3.8000968527771395, 'tread_radius': 0.36066761259165425, 'rim_circles': 28, 'rim_camber_deg': 3.8, 'rim_fit_rms_mm': 0.0042916430669405654, 'tread_center_offset_mm': [-0.04455646799000901, -0.021029590470567072], 'cover_max': 0.19383270793420415}
RL {'center': [-0.8129094634375649, 0.36204869096204356, 1.5947785137572992], 'axis': [-0.9996572293146057, 0.02618060119716557, 2.8721293614954695e-08], 'camber_deg': 1.5002093668943035, 'tread_radius': 0.360005946263018, 'rim_circles': 43, 'rim_camber_deg': 2.0, 'rim_fit_rms_mm': 0.012678948680244358, 'tread_center_offset_mm': [-0.02668746794942667, -0.01275280953283442], 'cover_max': 0.2306368192767272}
RR {'center': [0.8129080567768343, 0.3623801657946796, 1.5947785153826488], 'axis': [0.999657225266476, 0.026180755766946322, 3.647502210085856e-08], 'camber_deg': 1.5002182261270842, 'tread_radius': 0.359994653398108, 'rim_circles': 44, 'rim_camber_deg': 1.0, 'rim_fit_rms_mm': 0.012713791206430984, 'tread_center_offset_mm': [-0.05541628901456486, -0.012877839968838956], 'cover_max': 0.232999189312727}
RUN D:\iscas2025\code\Not-F1\.venv\Scripts\python.exe W14/game/install.py
Prepared preview 286799188 bytes, changed []
UNMODIFIED SHARED FILES OK
RUN node W14/game/check_hall.mjs
[ 2.101318359375, 1.1348557639867067, 5.507352352142334 ] [ 2.097992420196533, 1.1350066679380089, 5.511852502822876 ] 956874 HALL OK
RUN node W14/game/physics.cjs index.html --sweep
W14 {
  automatic: 81.93787538449358,
  manual: 119.78329909729825,
  firstDRS: 120.54774573567609,
  regen: 0,
  gears: 5,
  vmax: 0
} 208.88154394395008 5
solo {
  automatic: 81.93787538449358,
  manual: 119.78329909729825,
  firstDRS: 120.54774573567609,
  regen: 138.58623257403644,
  gears: 7,
  vmax: 275.53949627064935,
  brakingGears: [ 5, 5 ]
} 2 62.197395953492006 [ 'vale-dourado.1997.3134.v2.w14' ]
GP results [ 'w14', 'w14' ] [ 65.44188900669549, 77.60128407038297 ] 316
GP results [ 'w14', 'rb20', 'w11', 'rb22', 'w14' ] [
  65.66575174778919,
  77.41254623952744,
  79.29889126213779,
  80.37765656791406,
  82.24140539128827
] 304
PHYSICS OK
w14 assist 59.92 km/h, manual 55.61 km/h, pass 55.61 km/h — stop, timing, reverse, recovery, takeover and walls OK
2482 guided entries clear of barriers and under the speed limit, 1718 deferred without changing driver inputs
{
  tests: 50,
  delays: 32,
  towSeconds: 4767,
  drsSeconds: 1508,
  passes: 50,
  attempts: 571,
  lockSeconds: 3.24
}
W14 EXTENDED OK
physics.json f1f5f146a675bb12c7605d582ea3dbb3d258315b0a14d631fafcf0ee9c2a6ddc
parts.csv e968d6610824bbe9c22ed86c031addd7be8167af184a642fd1d35cdc322a0e68
calibration.json f308df5178518c053b3c8516d79846da6c56666278e3d736bde18313f50bc1c4
hall.json c9e0bf83b4785493cc92dcfd9299e8ed3dbb215d60c70e23d7af58735bdc4573
EXTRA OFFLINE PASS
````

### seed-main.log

````text
GP 44 / only temporary test page MAIN
已载入 w14
RaceGrid w14 2 0.0 1 0 0.00 ready 0.00
Lights w14 2 0.0 1 0 0.00 lights 0.00
Go w14 2 10.8 1 0 0.00 race 0.00
Race w14 1 47.4 1 0 0.00 race 0.00
Battle w14 1 186.7 4 0 0.00 race 0.00
Turn w14 1 237.7 7 0 0.00 race 0.00
Result w14 1 268.8 7 0 0.00 results 0.00
PASS gp
W14 / BROWSER OK
````

### seed-zip.log

````text
GP 44 / only temporary test page ZIP
已载入 w14
RaceGrid w14 2 0.0 1 0 0.00 ready 0.00
Lights w14 2 0.0 1 0 0.00 lights 0.00
Go w14 2 10.8 1 0 0.00 race 0.00
Race w14 1 47.4 1 0 0.00 race 0.00
Battle w14 1 186.7 4 0 0.00 race 0.00
Turn w14 1 237.7 7 0 0.00 race 0.00
Result w14 1 268.8 7 0 0.00 results 0.00
PASS gp
W14 / BROWSER OK
````

### integrity.log

````text
SHA256SUMS 454 verified Not-F1
SHA256SUMS 455 verified unpack-c7iuc1bk
ARCHIVE {'time': '2026-12-26T13:34:09.224068+08:00', 'author': 'Codex', 'archive': 'W14.zip', 'bytes': 1006571095, 'sha256': '4c85020af69c720708a8d261b3d7d548dedf47891603097337f316cbd1cfa18a', 'files': 456, 'verified': 455, 'crc_errors': 0, 'unpacked_bytes': 1208514293} portable variations: ['Garage/index.html', 'index.html']
Additional files in test directory 0 []
Shared files 13 unchanged since installation
RAF AUTO cockpit [1600, 900] 112.96 p95 ms 11.2 over 50 ms 0
RAF AUTO chase [1600, 900] 104.33 p95 ms 11.2 over 50 ms 0
RAF FAST chase [1280, 720] 135.33 p95 ms 11.2 over 50 ms 0
RAF FINE chase [1600, 900] 105.73 p95 ms 11.2 over 50 ms 0
RAF FINE cockpit [1600, 900] 101.5 p95 ms 16.6 over 50 ms 0
RAF AUTO cockpit [1600, 900] 106.07 p95 ms 16.6 over 50 ms 0
Fixed seed 44: identical 7 GP snapshots, [[0, 65.98276887306463, 1], [1, 71.83406145693412, 1]]
GAME ['road', 'pit', 'gp'] 20 records, 2 x W14: [[0, 65.80812320963315, 1], [1, 71.74427532693487, 1]]
GALLERY 62 35 VIDEO 2520 42.000000
LIVE ['Start', 'Power', 'Brake', 'PIT IN', 'BOX', 'Stop', 'GO', 'MERGE LEFT', 'PIT OUT']
DELIVERY OK
````
