# 出租屋 · 湖面起伏和掌心释放

父提交 mr/jc 30aeadfab38a491e58607cac90dcf232cbef9649。Unity 6000.0.33f1，BridgeStereoFusion → ParkRoom，原 TCP 接收器回放已录公开双目 PICF，姿态和手势为合成测试。v3 通过四效果共存、超时和同实例恢复，未在 PICO 和 Android 核验。未改变生产识别、交互时序或房间透视模式。

[湖景动画](lake.apng) 是 3 秒片段，12 帧/秒，固定镜头按实际相位速度取样，36 帧各不相同。WebP 转码未通过像素检查，改用 APNG 逐帧解码与原始 RGBA 核对通过。片段循环播放会从第 3 秒回到起点，完整波动周期约 34.91 秒。完整周期首尾另测。

![相位和释放](result.png)

- 48 列、65 行面片，共 3234 顶点、6240 三角面。双向波叠加两只天鹅附近的涟漪，改变几何深度与反光，保留原图 UV。测试上排按 0、0.18、0.36、2π 弧度取样。960×800 图像以左上为原点，水面 [330,490,630,625) 与首帧的平均绝对 RGB 差为 7.17、8.30、0.00003（0–255）。远景 [350,150,620,340) 和天鹅局部 [505,416,577,450) 差值为零。只代表上述区域。设置 MR_LAKE_CLIP=1 后运行 CalibratedRoomMagicChainChecks.RunFromBridge 可额外取样动画。
- 下排已目检掌心、释放、落墙及全景。v1 隔离测试镜头图层，避免 UI 进入特写。v2 发现照片网格提前铺开，v3 分三股错开释放，在接近墙面时展开。复用本地 2320c961 的变换缓存思路，原代码等价性测试不覆盖新轨迹。保留 1536 点、1.85 秒。未改全景 UI。编辑器文件只提交相对上版的取景与相位测试，保留本地独立捏合改动。
- v3 核对 1860 项工程与 147 项回放输入，45 项临时改动已恢复。37 次采样最低可用内存 5.05 GiB，进程树采样最大 1723 MiB。日志在 Reports/bridge-room-chain-20261122/bridge-lake-20261218-v3，图像在隔离工程 .codex-tmp/bridge-room-chain-checks-bridge-lake-20261218-v3。evidence.json 含原始哈希。尚未测试头显性能。

## SHA256

- Assets/Scripts/MagicMR/RoomWindowLandscape.cs  76d041473a30be423d0de57383b0de07052c8248fcf1b087ad7b689d92b76533
- Assets/Resources/MagicMR/SwanLakeWindow.shader  d4ab7b1d66d3a57307d03f26a2b7eabde86b6d9ff46962695e88022e0cc00b76
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  4c33dd2fdd08769ea1f9dfc26b81e5b75db24652053de8c8ad0a695f136910a7
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  1bb3532e4c6c38fbf1efca557d663336b2ee06491ae7bba4ed1ce64d14555668
- Reports/lake-20261218/evidence.json  d54768e3bcb1f12ec3f08d49824221ea6306db6595512718bfd7aba570ba99a4
- Reports/lake-20261218/result.png  619e1fceb9b37f6717b83f414d6848d11781eeeef70227444f00f9cf52387491
- Reports/lake-20261218/lake.apng  fcb993f305f5074a0983b2a00618fa1a5fb38d5a4d505a390aa1778896c85757
