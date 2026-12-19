# 出租屋透视 · 从掌心到湖面

2026-12-19，工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 9e02e367cc7c530116bae32001e3b903fee925d6。

[固定机位慢放](flight.gif) 取自 Unity 38 次定步渲染。先从保存的 Bridge 场景通过 TCP 回放进入 ParkRoom 并检查四效果，再在同一实例上用记录的掌心落点重播照片转移。仅显示卡片、粒子和湖面，黑色区域在原始帧中透明。每步 50 毫秒，动图每帧 90 毫秒，结尾延时。固定检查机位与[主相机](room-main.png)不同。未复现移动手掌或设备实时帧率。

照片的 32 × 48 个单元和粒子使用相同起飞延迟，沿掌心与墙面之间的轴旋转，按湖面展开进度散开。保持 1536 个粒子、原手势与 1.85 秒时长。r1 整张照片突然切成点阵，r2 增加逐格剥离并把卡片纳入检查机位。

使用 run.ps1 调用有界 BridgeRoomChain 检查，verify.py 对照上一版 r3 清单和本机输出。1860 项输入中 3 项改变，47 项临时差异已还原。38 帧非空且未碰边，检查了 12 帧拼图。最低采样可用内存 5.04 GiB。记录双目与 PICF、模拟头手，超时清理与恢复通过。无 Android 或 PICO 真机验收。

## SHA256

- Assets/Resources/MagicMR/PhotoCard.shader  949af83ca9958e485bfb9950cb54746c3a5dbde62543c0588c178aad566de3ec
- Assets/Scripts/MagicMR/RoomPhotoTransfer.cs  36019cbcb5af9dedd130bd95477038cfbfc0e749e9cdf37a166f69cc086cf874
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  3647b48b88acf694c115cc037dd47ac97e5b632e6c1a63686409253b2bc7a106
- Reports/room-flight-20261219/verify.py  56d0d0e741868561ce9773e812b6d614c3aa8bda027321b8ff8f20b2beddfd33
- Reports/room-flight-20261219/run.ps1  10182676df0486a6f1b62b53fa3a659b65f7e5299d2fce090a4ca90ea9cfb60a
- Reports/room-flight-20261219/flight.gif  955731d07c72d407f3007ca6adc4a9a183594e52c3970dfb8b6c103dc995f584
- Reports/room-flight-20261219/room-main.png  6206fbe50f0f0b568ce5baebe0c6520c8c4de3f2d762237e410dc1030f330a5a
- Reports/room-flight-20261219/recognized-room-effects.png  369914d1374c14c313e34f5db78bcc41b9497ce52ae5c1cb99d9744ccc5ea3d7
- Reports/room-flight-20261219/trace.txt  fb20318b82020c20df3245f6d8bbb841b4fcbb821ed2e451ee2231ecb6f4e7cf
- Reports/room-flight-20261219/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-flight-20261219/evidence.json  14193b1bc067dfacc58bc471738ad4cddd9ce9163026482cbda1249b7c0761b1
