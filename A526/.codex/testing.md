# 制作期测试记录

2026-12-26 · Codex · A526-PG10

11:55 UTC 收到停止测试的指示。记录仅依据之前运行的本机输出，工作目录为 A526。所有数据留在本地，没有远程流水线。正式打包版本不作复测。

| 类别 | 已运行的工具和对象 | 输出与结果 |
| --- | --- | --- |
| 资料 | Python `source/survey.py --compare` | 同坐标系几何对比，175 个网格，见 `checks/parts.csv` |
| 机位 | Python `source/calibrate.py` 和 Blender `source/render.py` 试片 | `checks/calibration.json`、`work/v5.log`，比较 13 个轮廓与局部机位 |
| 轮组 | Blender 后台与 Python GLB 读回 | `work/wheels/log.md`，轮鼓与轮辋干涉修正后复核 |
| 座舱 | Blender `work/cockpit/test.py`，Python `work/cockpit/align.py` | `work/cockpit/review.txt`、`work/cockpit/gaps-review.json`、`work/cockpit/fasteners.json` |
| 悬挂 | Blender `work/suspension/test.py`，Python `work/suspension/verify_glb.py locked` | `work/suspension/verification.md` 及 `gaps-locked.json` |
| 原生重开 | Blender 后台不开自动执行，载入 `work/release/A526.blend`，执行 `source/inspect_scene.py` | `work/release/checks/blender.log` 与 `blender.json`，贴图、驱动、运动位置及机构间隙记录见 `verification.md` |
| 二进制几何 | Python `source/verify.py work/release` | `work/release/checks/geometry.log`、`geometry.json`，通过，另记录带扣方向异常 |
| 格式 | Node `source/check-glb.cjs work/release` | `work/release/checks/validator.log`、`validator.json`，0 错误、0 警告，212 条信息 |
| 浏览器 | 本地 Chrome 与 Playwright，`work/proof` 开发包 | 断网加载、机位、输入、机械、宿主和对照通信，当前版适用范围见 `game/README.md` |

## 制作中出现的问题

- 第一轮图集查表和法线方向影响部分贴花，随后修正查表、字向和肩部参数。轮胎字色残留、轮鼓和风道相交通过轮组局部工序调整。
- 原生场景初期存在三个裸碳部件缺少 UV。补表面坐标后，制作版无带贴图的缺 UV 网格。原生圆角修改器导出时在窄盖面产生共线三角形，`source/glb_finish.py` 处理切线与零面积端盖。
- 早期实时包用局部 16 位坐标压缩时，细小构件出现退化。制作中改用原始 Float32 坐标与 UV 字节平面压缩。正式包按该方式制备。
- 制作期检查提示带扣小面法线反向，调整 `source/assembly.py` 的源件 0 和 5 后重新导出。此处没有进行后续复测。
- 旧 UI 开发缓存的批量清理在自动审批环节被拦截。缓存保留在 `work/viewer`，不进入交付压缩包。

完整制作期证据见本机相应文件和 [主要数据副本](../checks/development)。最终渲染日志只记录制作过程，不作视觉验收。

## 2026-12-27　追加摄影与影片 · Codex

按后续指示恢复拍摄。原模型、GLB、实时游戏、展厅和对照网页未恢复回归测试。以下为新素材的制作检查。

- 13 个官方机位逐张实拍对照，首轮和重拍记录在 `work/film/logs/studio-final-photos.log` 与 `studio-take2.log`。首轮结论和调整依据见 [工作记录](operations-log.md)。重拍版和 45 幅专题照共 58 张，含 4 张两组每组固定机位的翼片状态。照片目录及预览由 `source/film_catalog.py` 根据实际文件更新。
- `floor-plates.log` 与 `cinema-photo.log` 分别记录车底 2 帧和余下 20 幅追加定帧，后者正常退出。与首次输出的 23 幅中性背景构图合计为 45 幅专题照。45 个原生场景在重开后提取相机表。解决了首版场景因无用户而在存盘时被丢弃的问题。
- `wide-uhd.log` 显示多队列共享显存时全图渲染的单帧时间升至 165 秒。切换原生分区并重拍，见 `wide-bands.log`。长边中央重叠区为 120 像素，合成只使用同一坐标的 RGB 采样。用于重启判断的正式帧仅在完整写盘后才出现。
- `orbit-frames.log`、`Orbit-edit.log` 记录 576 帧单圈环绕。以 575→0 及其前后两帧观察循环，再抽看 MP4 八个方向。
- `phone-full.log`、`Vertical-edit.log` 记录 528 帧 9 个镜头。各镜头首、中、尾及仪表升挡前后已查看。成片取 12 个时刻预览并全长监听 AAC，22 秒，9 个章节。成片集见 [影集](../media/index.html)。
- `film-full.log` 记录主片 1531 帧，其余 5 帧为 `wide-bands.log` 同设置的 Reveal 段。重看相邻接点，22 个镜头画面和 4 次换挡的前后帧，保留 `work/film/review` 的本机抽帧供制作使用。
