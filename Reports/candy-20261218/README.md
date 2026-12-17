# 出租屋 D · 透视糖果雨

基于 mr/jc 619fcf1efe2eb5a692193e24d1d2c356af3656e4。保留天花板确认、32 个池对象和 24 颗活动糖。共用一个带褶皱的封闭糖纸网格，按目标水平朝向分两侧错峰加速下落，出入时缩放，中央留给水母与菜单。未调整 UI 或观察机位，未新增房间模型。

[循环预览](rain.apng) · [主线原帧](result.png) · [证据](evidence.json)

Unity Editor BridgeStereoFusion → ParkRoom TCP，公开 PICF 双目回放，模拟姿态和手势。CalibratedRoomMagicChainChecks.RunFromBridge 通过。clip.patch 仅给父提交的 Assets/Editor/CalibratedRoomMagicChainChecks.cs 添加检查。四效果共存后，按 1.6 秒周期对生产 PoseCandy 定时采样并还原变换。检查 25 个时刻的横向距离、垂直范围和避开循环交界的下降方向。APNG 封装前 24 帧，回读 RGBA 与原帧一致。960×800 固定机位上每帧 y=0..204 的 x=418..429、530..539 均透明。抽看主线帧与第 13 帧。不能据此推断头部移动、任意视角无遮挡或头显文字可读性。

本机 Reports/candy-20261218/run.ps1 与 remote-test.cs，原始日志 Reports/bridge-room-chain-20261122/bridge-candy-20261218-v1。核对 1860 项输入、147 个回放文件并复原 46 项。38 次采样最低可用 RAM 5.09 GiB，最大进程树 RSS 1675 MiB。未执行 Android、新模型训练或 PICO 实机验收。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  1efe680111088faec35b6baa1a6f981523429fa5c348552379c9b5f9d69adefe
- Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs  635dbdb739701a8f9b5c878dc390751b9f3d0d45cedceb23aff76766b34a1c37
- Reports/candy-20261218/clip.patch  88db37fb72e07854a6b5925d061793f07d204c7679dd302b95330385e5fe75f8
- Reports/candy-20261218/rain.apng  1c6463606ddf727463275c244da1fb41e3fc602ead33b1dd3c6ad30d631ce05c
- Reports/candy-20261218/result.png  bf00585e96ecdddd9dbe5e4734446e8256d1d2796169e94aa0859e1d3d322e2f
- Reports/candy-20261218/evidence.json  bc0ee46a0543ca328280f7a83ac9ec576260db932f058c65a45e2822e120d4ac
