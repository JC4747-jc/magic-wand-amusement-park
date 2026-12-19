# 天鹅湖 B · 粒子落点与湖景展开

2026-12-20 02:12 +08，来自 mr/jc 3bce8046c5ed2ab244daa974992b81eb64fe5b1a。仅改湖景粒子的落点、大小及透明度和编辑器对照采样。保持 1536 个粒子、1.85 秒、原墙面定位、掌心追踪及手势规则。窗面展开后中央粒子缩小，余光沿局部椭圆散开，再淡出归位。

[慢放](release.gif) 为固定机位第 18–38 帧局部，黑色表示透明背景。[对照](comparison.png) 从上到下为原视角旧、新，另一侧旧、新。列为第 32–35 帧。run.ps1 以 android-gust-20261220 清单叠加水母和当前脚本。r1 原效果，r2 矩形散开使第 32 帧遮挡加重，r3 弧形且提前收小。三个版本同一测试，1864 项输入之间只有 RoomPhotoTransfer.cs 变化。verify.py 使用本机三次采样和日志，核对临时文件恢复，最低采样可用 5.09 GiB。

每 50 ms 采样，前 30 帧 PNG 哈希一致。第 31–37 帧各机位同帧隐藏粒子取参考，640×480 图中天鹅头颈矩形左上分别 (276,168)、(247,175)，宽 26 高 55。参考非黑且任一 RGB 通道差值 >10 的累计像素从 3236 降至 966，另一侧 570 降至 109。单帧仍可能增加，如另一侧第 33 帧 13→68。第 37 帧两机位均无粒子差异。此为特定构图的遮挡指标。

BridgeStereoFusion 经 Room 按钮、原 ParkRoom TCP 组件回放双目和录制 PICF，模拟手和头姿，四效果共存、超时、恢复及手势失效清理通过。双机位为额外独立透视相机，非头显双眼。未验现场识别、此版 APK 或 PICO。

## SHA256

- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  725f2d350ffaa8be3f0a84850524322354887c7122734ad683ef28fcd762948c
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  29f960c57aab49c9d34c4be7aa7254bd0fb27e72a50fb8d1e8d792daf6a77c33
- Reports/lake-arrival-20261220/run.ps1  dc6ac69bc6f7f6fae6ff08ffa2afef6dd168e8243ade96e7f7975e02e6ecaa6a
- Reports/lake-arrival-20261220/verify.py  64a14ad93b652d88f806563428fccffa95b25a91fe8bb4fa4ae4af02509b42ad
- Reports/lake-arrival-20261220/trace.txt  17c4d487cef7bb31c386d6ae03f9098b146970874f4dc61a684b35bfc3530dff
- Reports/lake-arrival-20261220/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/lake-arrival-20261220/comparison.png  1a351f76c684e01afce6db2357900ad1c0556bb7c1320616d5668ecd60cf6934
- Reports/lake-arrival-20261220/release.gif  b0ae7067cbc31678984b596e2d1677aaa769ef207f0cebc4ab2d78bc730d8208
- Reports/lake-arrival-20261220/evidence.json  b261687d500e4ccdb625bafb1de0091c70181ab95d93ff2fa9f3fa094f2d0593
