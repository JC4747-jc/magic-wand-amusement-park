# 出租屋水彩、湖景、水母与糖果雨

2026-12-21，mr/jc f1ba733afc56041c9898529bae652d6f80f57256。Unity Editor 的 BridgeStereoFusion 使用现有 TCP 发送与定位链路，重复发送同一张 Playroom 左图，沿用固定双目标定材料。YOLOv8n 在本地 CPU 实际推理，手势、头姿和墙角确认均为模拟。无现场视频、Android 或 PICO 验收。

[场景拼图](room-r1.png)已查看。掌心聚拢、释放、三个方向的天鹅湖和[四效果组合](room-r1-recognized-room-effects.png)可辨。湖景与水彩边缘有交叠。对照[原主视角](before.png)与[新主视角](room-r1-room-main.png)，1024 方图中 x [690,850)、y [560,710) 区域 Alpha 32–190 像素从 1308 增至 8131，可能含定位标记边缘。旧图按已发布的 park-tap-20261221/room-r1-checks.json 核对。仅比较两帧，无法代表真实背景下的清晰度。

329 条连续回包均为同一 chair 实例，共 17 次接受施法。两次在 1536 个粒子聚拢或释放时中断手部输入，清除后重新施法恢复。停止回包导致目标超时和四效果、标定清除，三次确认后恢复同一目标，展开湖景仍须确认墙面。路由测试 5 项通过。服务和 Unity 合并采样最低空闲内存 3.46 GiB。核对 1864 个输入与 1840 个还原文件。

本机根目录使用 live.py room r1 生成，verify.py room r1 核查，coverage.py 比对。复测需使用未用编号和既有本机标定素材。服务证据在本目录 room-pigment-live-20261221-room-r1，Unity 日志位于 Reports/bridge-room-chain-20261122/room-pigment-live-20261221-room-r1。原始哈希见 room-r1-checks.json。

## SHA256

- Reports/room-pigment-live-20261221/live.py  9235c6fbc7b0d10440313eaefc8fd897ac37c0dc73fb8d72ecbaeeaa7dbeaedf
- Reports/room-pigment-live-20261221/run.ps1  b86f0311f1205b57d3dbd9640ec6b8dd564b800d1182d03cca9a5d9b5a3fda61
- Reports/room-pigment-live-20261221/verify.py  872975e46e4b42c9add96a9ca0f9d79cb144a8f0e564a046c8f8e894c4c642a2
- Reports/room-pigment-live-20261221/coverage.py  201576214b505fd29dc6e715b98c316484b09f7b74bd3f3ebc2bcb394d8d3a59
- Reports/room-pigment-live-20261221/coverage.json  b966ae7dec303f43b9d63b896c2650a12feec5dd9f5ff8ad3f5da94281a86a99
- Reports/room-pigment-live-20261221/before.png  44acc8d4d86cf6d69a82439968f524cdc34c28ca0b7e16f69d33677b91188d25
- Reports/room-pigment-live-20261221/room-r1-checks.json  5330e87b46308e3b169a99fd22fe8ff702daad3d8b1f85a81dbfdf4531618647
- Reports/room-pigment-live-20261221/room-r1-trace.txt  c0b7d21114fb6986fabc7511d43d7980389f5bebb678a7bf69b166c2b96e5d91
- Reports/room-pigment-live-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-pigment-live-20261221/room-r1.png  720e066e273411eac0b2c6f1f2b8cb719a52ec43781277f044970f23fd74f580
- Reports/room-pigment-live-20261221/room-r1-room-main.png  515e619b9a2c474bfdb978d8ca607e2b5226c6fae3d65fdc936f6840169e4ac2
- Reports/room-pigment-live-20261221/room-r1-recognized-room-effects.png  fc1e80da9109563abf2c50b548c9d46e8119d7d6b2c9da772f1cfa7b4b0d8e7c
