# 出租屋 · 水母口腕与湖面同框

来源 74510dd5675a622fb0f9d2522bb2afe79a371d8c。沿用真实房间透视，未增加墙面或家具。口腕远端沿原褶皱渐宽，粉青流光随可见度增强。保留伞盖与掌心粒子的原动画。Editor 在本机 YOLO 联调时采集主相机 B/C，最终合拍两张 PNG 延后编码。

[主相机局部慢放](lake-lamp.gif) 取 r3 的 48 张 640 方图，局部放大三倍，段内约半速，略去等待。黑底代表透视区。已解码并查看三个时刻、四效果拼图及末端对比。

![粒子与水母](preview.png)
![从上至下对照与两次新版](tips.png)

## 验证范围

Unity 从 BridgeStereoFusion 进入 ParkRoom，本机 CPU YOLO 对重复的 Playroom 标定图逐帧推理，检测椅子并经模拟手与姿态确认空间。每轮 73 条回包，A/B/C/D 共存，过期清场，重获同一实例，重新触发 A，B 仍要求定位墙面。C 采样期间主相机角落透明、湖面进度保持 1，识别计数从 45 到 51。无移动实拍、真手、PICO 双眼或新版 Android 验收。

r1 对照，r2/r3 同一新版。C 可见度为 1 且至少 0.60 秒后，取 x 428–479、y 275–299 内最大 RGB 大于 135 且 alpha 大于 50 的像素。三轮平均 214.6、297.8、267.8，平均有亮点行数 25、25、24.25。姿态不同，这些数值仅支持末端局部更明显，细线仍有断点。r1 最终合拍后记录 152.47 ms 手采样间隔，r2/r3 未记录超过 100 ms 的间隔。日志最大值 0 表示无超限记录。最低可用内存采样 3.69 GiB。

原始证据在 D:/MagicMRSourceCandidate/20261120/.codex-tmp/bridge-room-chain-checks-room-filament-20261221-room-r编号。verify.py room r编号 核对测试输入和运行结果，measure.py 对比三轮。依赖本地冻结照片、工程及日志。1858 项 android-petal 基线替换共享界面至父提交，r2/r3 再覆盖水母着色器，加 6 项 Editor 文件。每轮核对 1840 项还原。r1 的 Editor 版本为 control.cs.txt，旧包仅作来源核对。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  ac06eba092b611a58946a21f9cfc7e2923f406ffb453089a697249ae4c09d3b1
- Assets/MagicMR/NaturalJellyfish.shader  c90bbaacf5fe496c6cea0cc0b45b18b85563cad8e4a35e25a3363a9e4aa65b3b
- Reports/room-filament-20261221/run.ps1  f9cd9a1b47a0a748333f6932b8db4c28c4ccde4e197f6c134ebe48d555a9b7e3
- Reports/room-filament-20261221/live.py  d9b5f4fe5e66786f56d299aa5381d4f0f64f43aa2398b1d6f2dcd14dc931f433
- Reports/room-filament-20261221/verify.py  2279d3dde3cb719a102d7f0dd9f7bfee8e72f5a06f4ab63b870a3ca46bc5e5f6
- Reports/room-filament-20261221/measure.py  a84b10afe42deeaf9941c9bb5acf234b940686c1d7b1be8d9ccd4f433214f78a
- Reports/room-filament-20261221/control.cs.txt  5cc3971b0ec5b7b710755530232ef48c696774227ceb9e93e1e1261ecbdea2af
- Reports/room-filament-20261221/analysis.json  54f1827afc941380c1a36d49fd3c8cb8341d9485c42853d0e1232b21cc1ce4d8
- Reports/room-filament-20261221/tips.png  94489040bd476111e0fdce48e037d45a9705d4a421b81dbbe35a9eefa4a2fcf1
- Reports/room-filament-20261221/r3.png  417a9407689d51df8b5030a048231894f5440ebd36478f6aba1ae6e875757042
- Reports/room-filament-20261221/lake-lamp.gif  8cb133f6b4bf166ecff891982dfd356a1442ec6f7cd89c3a43881f00e1d9ee10
- Reports/room-filament-20261221/preview.png  c8792ec3db11616f0a4c6db633547f093776afe71f4f9ac47abc77394ec0a69d
- Reports/room-filament-20261221/r1-trace.txt  1c756e5c2a53388c22f50a18a55ac388b214ba3daf541bfbc03b3e664a2e6d48
- Reports/room-filament-20261221/r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-filament-20261221/r1-checks.json  909f1b9490a102c348c8bf52ec8b6934e3bd08fcf6bfe0c4a214c2d0b03d0149
- Reports/room-filament-20261221/r2-trace.txt  59d040d6245f772d44333a1029858119c483cd8407d73852b8543f40067933ad
- Reports/room-filament-20261221/r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-filament-20261221/r2-checks.json  9a63541935681c83dc73b5e31097a23672562b93c3eb943616389b89c019a10c
- Reports/room-filament-20261221/r3-trace.txt  6073865cd10be45ceb7b81a332960a8c58c3c592545fb68dcc188a2699cbd97e
- Reports/room-filament-20261221/r3-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-filament-20261221/r3-checks.json  3f7be752f9be98cd9f10124c9f22b90d747098ee77a41cdf35a2fa759d0750c9
