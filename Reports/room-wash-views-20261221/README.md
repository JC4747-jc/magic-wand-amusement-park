# 出租屋失跟恢复与水彩观察角度

2026-12-21，来源 mr/jc 4bd856ca68a5bd0b3bfc89ad6989faa4fb7b3e18。只改编辑器验证。1858 项输入与 android-pigment-20261221 构建清单一致。另有 6 项编辑器测试输入。BridgeStereoFusion 使用既有 TCP 与定位链路，CPU YOLO 重复推理固定 Playroom 图像，手势、头姿与墙面确认均模拟。328 条连续回包保持同一椅子实例，接受 17 次施法。中断回包后水彩隐藏，重新取得目标时确认旧效果和标定清空，重新捏合开启水彩。

[八视角拼图](views-r1.png)已查看。按行从左至右，前四格为恢复后斜视、左转 45°、右转 45°、移至正上方。后四格为平视重启、再转动观察、仰视重启、正上方重启。相机距离 0.75 米，448×336，半透明边缘未裁切。左右 Alpha 至少 32 的像素为 20963 与 20557。移动观察期间中心位移小于 0.1 毫米、旋转变化小于 0.05°。俯视重启后法线与视线平行。

八视角为手势流程结束后同一帧内的独立光学检查。只渲染水彩层，使用模拟相机姿态与固定步长，三次重启直接调用视觉组件。未测连续运动跟踪、动态家具、遮挡、实际双眼和 PICO 性能。最低采样空闲内存 3.37 GiB。已核对还原 1840 项隔离文件。

本机 live.py room r1 生成，verify.py room r1 核对。复测用新编号。服务证据在本目录 room-wash-views-20261221-room-r1，Unity 日志在 Reports/bridge-room-chain-20261122/room-wash-views-20261221-room-r1。原图及输入哈希见 room-r1-checks.json。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  2a4ae1695acbe608c0c98b230ab1d351451fdaa2d86d67658e09017e8401f45c
- Reports/room-wash-views-20261221/live.py  8f6841a8bb5392fe3ff48fb4726e420995f67a1bd061d9e709163559864512a3
- Reports/room-wash-views-20261221/run.ps1  334633d70000b14ff27485ac918228d7a4ec314abf4796d1340c44107ffe848d
- Reports/room-wash-views-20261221/verify.py  fb2b33d94f0fe55d230fcc07047301ed337442f8e0f5f803f30f14faa451c4cc
- Reports/room-wash-views-20261221/room-r1-checks.json  7169848007d1c4fbfcf9af157c1f5a3acba63c8d81547d26dc26589dc0775725
- Reports/room-wash-views-20261221/room-r1-trace.txt  9ad9853544b1bfd6631c5c10f5da7167f4c9cd7ee11a0d18830b27b483a2df07
- Reports/room-wash-views-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-wash-views-20261221/views-r1.png  66ce4607cb5b12e8855d318fdad98abde3ab40eb1e6720125c8882d104b046f3
- Reports/room-wash-views-20261221/room-r1.png  42a6154578a0c4c7f0166856893cbc32497535e905b46072ce1a5fdfe5481531
