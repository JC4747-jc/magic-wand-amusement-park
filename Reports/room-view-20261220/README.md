# 出租屋主相机 · 掌心双螺旋

2026-12-20，来源 mr/jc 9c4261a6e241130967ffbb68e20386ac40908f8a。B 从 1536 颗粒子中借用 220 颗，0.54–0.84 秒形成金蓝螺旋，1.02–1.33 秒并回飞行轨迹，1.85 秒落定。未改 C 水母、手势或透视。

[主相机局部慢放](main.gif) 和 [12 帧](main.png) 来自 r3 Camera.main 640×640 裁切。黑色表示透视背景。B 和 C 分段定速展示，省略等待。BridgeStereoFusion 进入 ParkRoom，147 个录制输入文件，模拟头姿及手势。三次各取 40 帧，湖面展开与水母可见度各自单调增加，C 期间湖面保持 1。未验 PICO 或新 APK。

![原版、稀疏版、最终版](comparison.png)

按相近动画时间选帧。掌心区 (430,342) 到 (483,380) 内最大 RGB 通道 >80 且极差 >30 的像素，两个 held 样本分别为 35/44、88/93、162/159。只描述局部显色面积。固定检查机位第 27–33 帧三版哈希一致。第 27–38 帧全等检查未通过，末四帧差超过 10 的像素有 7、17、8、8。第 31–37 帧减同帧隐藏粒子图后，版本间残差各通道不超过 10。第 38 帧无隐藏参照。

本机使用 android-stars-20261220 清单指定检出，run.ps1 -Checkout 检出路径 -Run。r1 上版，r2 每 11 颗取一，r3 每 7 颗取一并增大亮点。重跑另设编号。verify.py 核对本地三组输出、暂存还原及轨迹，1864 项输入仅 RoomPhotoTransfer.cs 有差异。最低采样可用 5.389 GiB。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  bb87104a5d73f4b4722210c87f78b44bfe10a42bdc925309615ba818c177a54c
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  72ef020e1aa838aa2d4ffdc6fecc63cd0fc489570e3ee0264ea1d3a52fb8fb64
- Reports/room-view-20261220/run.ps1  5d9709ab63561a31efb8dd93962dcfed802b3e964564eea8dbc481a870858e53
- Reports/room-view-20261220/verify.py  10685df46c01402309aa775bd558d25e20b9a103f33fe6760f95a682f55a64c2
- Reports/room-view-20261220/comparison.png  36bc793e9aeab710d829ed0bf968db7fb53b71e4fb09435b931e994b6499e40e
- Reports/room-view-20261220/main.png  44d53a400bae31859af1e0269d0f20f54a3787394d8a72e142ae17df0d524a42
- Reports/room-view-20261220/main.gif  bb4b8e4660a8508cd2382f6e13553722c5a409d24502248b737073c41202b324
- Reports/room-view-20261220/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-view-20261220/trace.txt  1f1a43977c29b647c4db1f52c09d57990047570130d94fe6a0b960cc1e1aa951
- Reports/room-view-20261220/evidence.json  1924f10113032c1b9b36347554b997c5bb3934e68bb329db9ce53871e3d95bba
