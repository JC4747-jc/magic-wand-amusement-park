# 虫类失跟后的重新选择

2026-12-21，父提交 8c179dd58211ffb5cfa9bf7e955b9ce21395e967。以 android-barkview-20261221 的 1860 项为基础，对照和修复版使用相同的编辑器脚本，唯一生产差异为 ParkController.cs。失跟期间保留原 ID 供恢复，虫类新捏合可通过原 Point 选中仍在追踪的对象，当次输入不施法。保留 UI、握拳、标定与重复按下限制。

- control 用原控制器复现失跟后无法选择仍在追踪的蟑螂，预期失败。r4 修复版通过。两轮均从保存的 BridgeStereoFusion 手动进入 Bugs，使用原 JPEG 发送、TCP 回包和候选 YOLO CPU 服务。旧启动器文案只描述合成测试，服务和逐帧证据见 evidence.json 和 r4-frames.csv。
- r4 共 162 次回包，139 帧定位，定位帧采集至回包中位 118.3 ms，P95 161.28 ms。两种虫均验证四招、重复 D 拒绝及撤销。已看 r4-preview.png。空场后蜘蛛失跟清除拟合和显示，原 ID 回来第三次定位恢复。双目标先选蟑螂再选蜘蛛。移除蜘蛛后，持续捏合和 UI 按压不能切换，重新捏合可选蟑螂并再次触发像素化。
- r1 缩半拼图中蜘蛛置信度约 0.433，低于 0.5，未定位。r2 改用原尺寸中间各 320 列拼接后复现故障。r3 误将动作结束当作材质过渡完成，r4 等待样式达到 1.99 并核对像素网格。负例 710617067 连续六帧误报蜘蛛约 0.737，本次模拟深度不足导致无定位。仍存在误报风险。
- 模型仍为 UNVALIDATED，未写入默认配置。重复开发照片、合成双目标、平移 40 像素模拟右眼、模拟头手和手动拟合。不能证明实测双目、泛化或 PICO。旧 APK 不含修复。隔离工程 1840 项已还原，r4 采样最低可用内存约 4.04 GiB。

本地训练环境从根目录运行 live.py 加独立标签。verify.py r4 依赖本地 control 及 r4 原始目录 D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-bugs-switch-20261221-加对应标签。照片、模型及原始日志留本机。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  b6304b33792d2bf8e603962d4e0a34012c7ce849024397e06e105aeb4f563ea8
- Reports/bugs-switch-20261221/live.py  88a39087d5a4dd21e364a0802c75a6a3d05a4ee943f425c223920cc2cb81e166
- Reports/bugs-switch-20261221/Replay.cs.txt  8e6a202d1cca71018a439356910b60fc66b5daa7bc271bffea6c9ab601977942
- Reports/bugs-switch-20261221/control.cs.txt  c36c6ab81f6af51faa68fe04085e1532cf04467c35408df153d59c5d33de3d77
- Reports/bugs-switch-20261221/run.ps1  b40cfbf015214ceecaca5e366f09b9c41b6fc7ee9f035db31d84309e98edcc16
- Reports/bugs-switch-20261221/verify.py  8854f8bca0c6f4e49586488009227b4e0bc4334317f2bd9abb729041e54f86e3
- Reports/bugs-switch-20261221/r4-preview.png  5e0a13f5def6dc4bad544c688d82bd14bfbacff6707bc5a3fa3f988f4b65a9bc
- Reports/bugs-switch-20261221/r4-frames.csv  5d0f05795f239f931da236206606fc36b6c32d98655b9a9507cf012afa404757
- Reports/bugs-switch-20261221/evidence.json  07175e932532630fc97bf64de053cb791099ffd8835027cab17a4508cde5bb3d
