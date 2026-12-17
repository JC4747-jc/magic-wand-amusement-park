# 出租屋窗角捏合复核

基于 mr/jc 048aca468958044a1261abb5cb58b540379f31b7。合入此前本地 ParkController 捏合边沿候选与对应标定断言。首次捏合距离 ≤35 mm 时响应，收到 UI 未占用的有效 ≥60 mm 样本再允许下一次。原有按住状态在抖动和短时失跟后不会重新触发放置。未改共用识别器。

Unity 保存的 BridgeStereoFusion → ParkRoom TCP，用录制的公开 PICF、合成手势和姿态。验证保持捏合、回弹到 45 mm 后收紧、丢失后仍捏住、UI 内捏住后离开均未放置第二角，释放后继续完成墙面放置、四效果并存和目标恢复。与糖果雨回放相比仅控制器与检查文件不同，1,860 项输入、147 个回放文件，46 项临时改动已还原。

[结果与哈希](evidence.json)。另用 pwsh 运行 Reports/park-pinch-20261214/check.ps1，对照 -Baseline 提取的 aa8cbe11 控制器（与本次父提交相同）。模拟平面、尺寸和选择回调，405 组边界输入错误从 120 降至 0。该检查依赖本机 Unity 6000.0.33f1。尚未验证头显和所有场景。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  ff2824568120c32b713fd0b83cad5c596a5d6242aa180d73dfedb371a67e0496
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  8c8ec91d23698f7c4fd57783c8756417ab504f059d48a45ad79ffa697da90ee3
- Reports/park-pinch-20261214/check.ps1  44b4e16a1b1e8f3e312c8cd1a1acd46af9b200ec548e934154062f42e5e1c363
- Reports/pinch-20261218/evidence.json  20a52df8c8791e500cd60f0751f4c66976984417ea8d534f5e2bc41f6ecbc2ea
