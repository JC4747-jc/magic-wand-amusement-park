# 出租屋透视回放 · 主相机与近景

2026-12-18 +08，基线 mr/jc 3860f49e85602a937e220d6de84f23ea36c6ea65。改动限 Editor。沿 BridgeStereoFusion 的 Room 和 Confirm room 进入 ParkRoom，保留原 TCP 接收器，使用已录制的公开双目样本与 PICF 回包，模拟头手。硬件采集循环关闭。

- [主相机](room-main.png) 为原场景 Camera.main 60° 正方形单目渲染，左侧菜单最小边距 2.28%，右侧四效果共存。画面保留透明通道，黑色衬底来自查看器。[独立近景](recognized-room-effects.png) 用 42° 调试机位，从另一侧观察湖面与水母。已查看两图。未加入房间模型。
- 原回放外参使用单位旋转，按 StereoFusionGeometry.OpticalToHead 的反射计算，v2 模拟头位下中心深度 −2.62 米。采用 StereoIntegrationChecks 中的 X 轴 180° 前向测试约定，v4 发现仅初始化头位会漂移。v5 在每次模拟采样对齐头位，中心投影 (0.71, 0.53, 2.62)。检查相机深度、面板边界、透明背景和菜单外可见像素。未更改生产设备外参。
- [回放轨迹](trace.txt) 记录 59 个有效回包后四效果共存，停发后清除，恢复同一实例，重新触发 A。两次采样间隔约 0.30 和 0.20 秒，不能据此评估帧率。仅覆盖 RunFromBridge，未验证实时推理、其他模式或 PICO 双眼。
- [输入和结果摘要](evidence.json) 对应本机 v5.ps1。1,854 项输入与 android-tree-20261218 清单相同，另有 6 项 Editor 测试输入。46 项临时差异已复原，最低采样可用内存 5.32 GiB。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  1f99e03e2668f4d9b265817ef0d94a3bc831cf75ea6eeba7c4219d47f2983e90
- Reports/room-view-20261218/room-main.png  d32d4baa2190c099d082fb18a99a6bad1624d286de50a1b28e6edcc1bc3c165f
- Reports/room-view-20261218/recognized-room-effects.png  3097fbac0c240b4c8fe1621ca3bd10e9767751690210c26204e2902dd324366e
- Reports/room-view-20261218/trace.txt  e1ce42e0f0fce045ba141265a6cba6c512f4f14f2eb6281a014f50f0f275e693
- Reports/room-view-20261218/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-view-20261218/evidence.json  8fcfbb76b2f7650c84310b7c69240b946375abe4efb3a906ca8c72cba3778281
