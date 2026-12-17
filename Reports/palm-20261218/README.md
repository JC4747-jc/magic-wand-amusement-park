# 出租屋 · 掌心到湖面

来源 mr/jc c0583049b4b53ae743a53b120f4f19901a6a1b80，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。2026-12-18 +08，Unity 6000.0.33f1。只修改 RoomPhotoTransfer 的湖景分支，保留 1536 点、1.85 秒和真实房间透视。无房间模型，未修改手势识别、UI 或水母灯。

![固定机位取样](flight.apng)

三股蓝金粒子各自按飞行进度转弯，湖景从第 1.49 秒开始出现，原先为 1.18 秒。v1 通过原版回放，v2 固定机位发现接近墙时露出斜网格，v3 仅在展开过程中给每个粒子确定性偏移，抵达时归零。已查看 v3 的 1.65、1.75 秒及全景。全景湖面上沿与菜单分开，部分糖果仍与菜单重叠。

## 验证边界

- BridgeStereoFusion → ParkRoom 原 TCP 接收器，录制的公开双目 PICF 和合成姿态、手势。四效果共存、超时与同实例恢复通过。v3 额外在手势落墙后，用同一组件和合成掌心位置重新采样。clip.patch 相对来源提交的 Assets/Editor/CalibratedRoomMagicChainChecks.cs，仅隔离工程取景，未改工作区已有的独立捏合测试。可在隔离副本套用后执行 CalibratedRoomMagicChainChecks.RunFromBridge，MR_LAKE_CLIP=1。
- APNG 为 0.80 至 2.40 秒的独立特写，隐藏其他图层，透明背景。720×600，20 fps，33 帧逐帧解码与原 RGBA 一致，循环时跳回掌心。无真实房间或头显录制。额外 36 帧湖景各不相同，水面变化与静止天鹅局部检查见 final.json。
- 原始日志 Reports/bridge-room-chain-20261122/bridge-palm-20261218-v3，隔离工程 .codex-tmp/bridge-room-chain-checks-bridge-palm-20261218-v3。1860 项工程输入、147 项回放输入，45 项临时变更已核对复原。38 次采样最低可用内存 4.96 GiB，进程树最大采样约 1763 MiB。未验证 Android 新包、PICO 双眼与实拍交互。

## SHA256

- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  56815aebd051376d07cea009f095390bb17a43018342df74e61aca9b713bec09
- Reports/palm-20261218/clip.patch  942ba1381814193bfbdc653d37ab29129c747f18055ed4fad583071226335d8f
- Reports/palm-20261218/final.json  4e352b88d908a15a617e03dc3be7b05a59e6929f210d2ff2ec67aafcbd113ad4
- Reports/palm-20261218/flight.apng  af80d54c98ef9d7a40b8a23d58457880938bcd7704dc1af16e240f7dd4534954
