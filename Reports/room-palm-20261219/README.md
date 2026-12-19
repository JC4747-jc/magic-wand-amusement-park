# 出租屋透视 · 移动掌心与离手轨迹

2026-12-19，工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 323671c92c41ce81f5c4fe379f3c844a49165841。

[固定机位慢放](flight.gif) 单独显示卡片、粒子和湖面，背景透明处显示为黑色。保存的 BridgeStereoFusion 通过原 TCP 链路接收录制 PICF 并进入 ParkRoom。手势与头位为模拟输入。原始四效果检查中加做照片转移回放，在同一目标调用 BeginPhotoScene，随后将动态手部数据送入 ProcessHandSample。没有新建生产识别入口。

保留原手势输入，粒子位置单独做随距离变化的指数平滑，每秒最多移动 1.5 米，在原有 1.02 秒释放节点锁定。每 12.5 毫秒步进，四步取一帧，共 38 帧。模拟向左 14 厘米并上移 6.5 厘米，横向交替偏移 4 毫米，连续 6 步跳过样本时锚点静止。稳定持握第 70 至 80 步中相对无抖动轨迹的最大误差为 1.1525 毫米以内。第 80 步净位移 15.39 厘米，确认 1536 个粒子的中心距目标小于 5 厘米。释放后手掌右移 28 厘米未改变锚点。

r1 显式传入无效手势导致取消，同时观察到退出时墙面引用已销毁，增加清理保护。r2 分开停采和失效测试，但提前失效清除了糖果雨。r3 将主动中断移到四效果共存、目标超时和重获验证之后，检查新一轮转移被中断且无残留粒子。保留原始共存断言。定步检查没有模拟真实跟踪超时或设备帧率。

run.ps1 调用有界回放，verify.py 对照上一版 room-flight r2 和本机原始输出。1860 项输入中 3 项变化，47 项临时差异还原。检查了 12 帧拼图。最低采样可用内存 5.35 GiB。未执行 Android 或 PICO 双眼验收。

## SHA256

- Assets/Scripts/MagicMR/RoomMagicVisual.cs  ce732b511cbb13eddb176c2ec3664e11eb9dfc5089152b2ac2dc1a719e9ac702
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  7a20f04fa7d6004985a27515a34d130b7bc0838820705b3bc4b2359e67a2bf36
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  633868bf7c4f742a5be904d04944c42be9d5e0afdf9e7fe2958b6595424d7c50
- Reports/room-palm-20261219/verify.py  d78edca2d4c5b789a604776edd87558015c1e2eaa6fe89f6c3e46fc5e3a79345
- Reports/room-palm-20261219/run.ps1  a3d7bde1b2e472ce7fbdd3290194c16c54f90d4acf3413b2930c0a76787741b0
- Reports/room-palm-20261219/flight.gif  cad2fe3198dfc3961618a0bb9618237351e7858cd4b5388fdbf559afe8e8bc5e
- Reports/room-palm-20261219/room-main.png  d36224e3d2d74f25f03cb260791a474da86969a895eb566944ce9e0871679020
- Reports/room-palm-20261219/recognized-room-effects.png  6883c9d76bbd998978bb66763838d67ad7cc2ce04b55e1e1c129d58b37c340b4
- Reports/room-palm-20261219/trace.txt  6b70436cf07ae4e39d831255f2226addf1535e63ca4c92bc868c57c9225e6ad4
- Reports/room-palm-20261219/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-palm-20261219/evidence.json  1e540ec2085ec69319ce2e9f6c76cd2b0e83228ee37742ccd28043d2d8329d0d
