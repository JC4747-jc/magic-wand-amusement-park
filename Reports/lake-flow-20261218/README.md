# 雪山天鹅湖 · 近水倒影

来源 mr/jc e0d6aff70ca042c97b8ccc1c0ca3c7d036712c0e，本地 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，2026-12-18 07:48 +08。原湖面网格波形及尾流驱动贴图采样偏移，近岸较强，保留原始开窗裁切 UV、天鹅和山脊遮罩。不增加贴图读取、房间模型或灯光。天鹅仍为原图的一部分。

![三秒回放](wave.apng)

[正面](result.png) · [左侧](ripple-left-2.png) · [右侧](ripple-right-2.png)

Unity 6000.0.33f1 隔离副本，clip.patch 相对来源提交的 Assets/Editor/CalibratedRoomMagicChainChecks.cs，仅用于测试。设置 MR_LAKE_CLIP=1 执行 CalibratedRoomMagicChainChecks.RunFromBridge。已保存 BridgeStereoFusion → ParkRoom 原 TCP，公开录制 PICF 与双目、合成姿态手势。59 次有效响应刷新单个目标，四效果共存、失联清除与恢复后要求重新放墙通过。抓图期间记录到 1.06 秒手部采样间隔，不能推断实时帧率。39 次采样最低可用内存 5.13 GiB，46 项隔离文件恢复。

用 python check.py 本次抓图目录 上轮水母抓图目录 复核。近景测试手动设相位，三机位在 0、0.18、0.36、2π 取样。首尾 RGBA 通道最大差 1/255，三视角上方选区首秒不变，水面选区发生变化。正面四帧分别与上版相同相位比，整帧透明度、天鹅颈部、翅膀和远鸟选区逐像素一致，倒影选区有变化。36 帧 APNG 逐帧回读与 Unity 输出一致。已看正面和左右斜视。未验证 Android 包、头显双眼、真实手势和在线推理。

## SHA256

- Assets/Resources/MagicMR/SwanLakeWindow.shader  8c2b1b4ed711dec88d27e91774043d85bff6a814a40538ce9ff0ae863e677922
- Reports/lake-flow-20261218/clip.patch  355b042fdb20c22a0a75278c953290b8e76f4791396916a6563082968c9b42fd
- Reports/lake-flow-20261218/wave.apng  093bf1fbae5160f3a5f5da031a0e0be8532f3cefc5519c173211f50d4c628bec
- Reports/lake-flow-20261218/result.png  1b94c06dbcb6501c89b3e7d0a0f44a03ed7c8fae80fec8d21c2d404b659e6068
- Reports/lake-flow-20261218/ripple-left-2.png  d3cafe2486fc79b485e61b88f8eb3abc9ad2ce21cc32e4e43531de3d13c63043
- Reports/lake-flow-20261218/ripple-right-2.png  2e3ddf2957f63d4d7ae76d9b91c46a484e080ad9c47d6daaa2ef96313d879330
- Reports/lake-flow-20261218/check.py  153c34abc93467197c8e56b95d4b42f5c6263b692407aa451e434c111ecc2cef
- Reports/lake-flow-20261218/evidence.json  adba66f7d0f7a1a2caddbcec0725082d0a81e4417a90e0304a05d0f34e0fef91
