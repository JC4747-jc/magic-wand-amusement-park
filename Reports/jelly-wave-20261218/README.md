# 透视出租屋 · 水母口腕

来源 mr/jc 3f30caf27fe2357346e89fcc764cd7930f59f5da，本地 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，2026-12-18 07:46 +08。只改 NaturalJellyfish.shader。四条口腕保持根部连接，去掉伞盖呼吸对整段长度的缩放，径向波和侧向弯曲由根向末端传播。按已有网格 UV 增加褶皱与边缘透光。未加灯、模型、绘制通道或新手势。

![一次呼吸](wave.apng)

![四效果同屏](result.png)

Unity 6000.0.33f1 隔离副本，clip.patch 相对来源提交的 Assets/Editor/CalibratedRoomMagicChainChecks.cs，仅供测试。CalibratedRoomMagicChainChecks.RunFromBridge 走已保存 BridgeStereoFusion → ParkRoom 原 TCP 接收器，录制公开 PICF、双目和合成姿态手势。59 次有效响应对应单个目标，四效果共存、停止回复后超时清空、恢复后重新放墙约束通过。近景由测试反射调用实际动作，0 至 2.7 秒间隔 0.1 秒，28 帧互异，透明边界未裁切，APNG 逐帧回读一致。因整体漂移周期较长，预览只播放一次。核对旧版四张对应帧哈希，查看新旧收缩近景、新版舒展与同屏。黑色区域为透明背景。旧糖果专用留白断言不适用于水母特写，改查完整轮廓。42 次资源采样最低可用内存 5.14 GiB，隔离工程 46 项已恢复并核对。未验 Android、真实 YOLO、手势连续性和 PICO 可读性。

## SHA256

- Assets/MagicMR/NaturalJellyfish.shader  2b5bcd3a1ae9093f5014ec8dcfd46e320fb33e1481731c05822ccc9eee0d0a56
- Reports/jelly-wave-20261218/clip.patch  7d93f0fe9573caf8191ebf17d99e480d1a1fafb95bf25a1576b64fa872450460
- Reports/jelly-wave-20261218/wave.apng  82019bf9fb370bf8cb2cbe5bc6882e1c31181e5b301bf70ca55913d62d6ab013
- Reports/jelly-wave-20261218/result.png  242a4b629a4d6cf32d886a4354c4851fb333ddd24978abcbe9a7c258da656dc1
- Reports/jelly-wave-20261218/evidence.json  f1b1d7916f76e7dbd20cc3212d30405946f2866423c3e1992c0ae44d6c0d8214
