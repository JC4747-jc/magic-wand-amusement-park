# 出租屋透视 · 天鹅湖与水母入场

2026-12-19，基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 7df05cdcbb1f1cc51bde9a72baff603402dbf99b。

[并排慢放](entry.gif) 使用两组各 8 张 Unity 单独渲染的近景帧。左侧按材质展开参数采样，右侧按 0.04375 秒步进、从零可见度触发上浮。两组独立采样，背景和慢放间隔仅用于展示。实际合成见 [主相机](room-main.png) 和 [近景](recognized-room-effects.png)。

湖面从天鹅附近向外展开，增加随入场衰减的蓝色边光。水母沿弧线上升 14.5 厘米局部距离并轻微侧倾，随后回到原来游动轨迹。保持原手势、透明背景和四效果生命周期，无房间模型。

使用 run.ps1 的 BridgeRoomChain 有界回放，独立检查目录 D:/MagicMRSourceCandidate/20261120。基于 20261218 v5 的 1860 项输入，差异见 evidence.json。首次编译缺少 PointFlowerMorph.BurstRemaining，改用父提交已有源文件。r2 通过后发现水母近景下缘截断，r3 调整测试机位和湖面展开中心并重测。verify.py 核对本机清单、恢复与采样画幅，最低采样可用内存 5.23 GiB。检查了分阶段拼图。使用录制双目与 PICF、模拟头手，未验证实时设备、APK 或 PICO 双眼。

## SHA256

- Assets/Resources/MagicMR/SwanLakeWindow.shader  ee806cfb7081233d9f4a7b8a38850d371abbf2d35f018fe0fa54e36428397d0e
- Assets/Scripts/MagicMR/ParkActor.NaturalRoomEffects.cs  a9385c827c48a99e3aeb45ef7ff596b0cf48c0483a4e59af71605f961ff57e58
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  8fc6a93e7cec40f6e809d7c5284a33b9849e9a6b22926e37c309ac420ec353a4
- Reports/room-current-20261219/verify.py  4e71c4947dba91bc77a772196b646f4bb8731ef3940355ac3cffb0859cf3a1de
- Reports/room-current-20261219/run.ps1  9036d5dd88a0b342169476ed43dedd2516f1c32eee043f7b07ebf7c5e164d142
- Reports/room-current-20261219/entry.gif  b5098c50745012a27fc36f021db1cc583bb2ca1e6f0666ad48402abd838e05c3
- Reports/room-current-20261219/preview.png  57e9b6c7777601643b02e4f5100fa3c0a885b2ecd7f0a12ed5410d18e8e9d6df
- Reports/room-current-20261219/room-main.png  3c1445979880f7f60bfb153a49b798c85477826337f06d124eefe06e6850ecca
- Reports/room-current-20261219/recognized-room-effects.png  fb5ff30013e4cac2ffc3bcb193d3dae80e3bee0e1c0d56bc94b8cbeb6c45d407
- Reports/room-current-20261219/trace.txt  97b0cc2ae9e62e15dd5fade0a3bba6d18978f2e21844468b40279c44526b60e6
- Reports/room-current-20261219/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-current-20261219/evidence.json  2cbe0325c4d6ab0281ebcb8364a42be2e069907669f260dca7c539e527f4bd77
