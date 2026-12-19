# 出租屋水母灯 · 召唤光纹与透视遮挡检查

2026-12-20 02:07 +08，来源 mr/jc ee2b063b9f7b54b93e4d8884a1fbee1304144e62。以 android-gust-20261220 清单为基线，运行时仅改 NaturalJellyfish.shader。保留用户标定窗宽和实景透视，未加房间模型。C 触发时沿伞缘向顶端扫过双峰光纹，按可见度驱动，关闭时反向。没有添加灯光或新几何。

[入场慢放](entry.gif) 左右分别为 B 窗口和 C 水母的独立渲染近景，各 8 帧，深色背景仅供观察。与 room-current-20261219-r3 同步长上浮帧比较，RGBA 任一通道差值超过 5 的像素最多 19555，最后两帧为零。[同帧三个视角](views.png) 使用主相机 1024 方图，水平偏移 −18、0、+18 厘米。各自关闭水母或湖面与全开图差分，同阈值，三组可见变化区域交集均为零，最左 x=517，菜单在 x=400 左侧。仅此时刻和机位有效。

run.ps1 使用 BridgeRoomChain。r1 同步编码导致长停顿后目标销毁，r2 分帧时效果已停止。r3 同帧读取九张图，推迟 PNG 编码到结束。模拟头手和录制双目 PICF，经 BridgeStereoFusion 的 Room 按钮进入 ParkRoom，四效果共存、丢失清除、重获及旧手势中断检查通过。verify.py 依赖本机新旧回放目录，1864 项输入、56 项还原，最低采样可用内存 5.37 GiB。已抽看两张拼图。未验证实时识别、PICO 双眼或此版 Android。

## SHA256

- Assets/MagicMR/NaturalJellyfish.shader  1c1d09dd20830ad75996b0966e760ee35b8c0318f41fde69fd2d9aeade02e420
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  1a5b410516745ba9e99886ab8c88abc64c04612d70776f09ceb9893b463103e2
- Reports/room-surge-20261220/run.ps1  94ef6db48a8268fac0b184900ac8adc1f68d8279fac66183a20f54fac9e4c26a
- Reports/room-surge-20261220/verify.py  93f65b3aa410bbb260ffd26d8a01eafb091a1b8247155f4c7b74c6997a187892
- Reports/room-surge-20261220/trace.txt  7bade1b0cc3d02d841241361c7f2ab57ddd92415f35def57605b4260b3d077ed
- Reports/room-surge-20261220/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-surge-20261220/views.png  77edbcbc0e920df6e5bae24f4e1469394050714fe87d6ad1f70dfa58b01a7c6e
- Reports/room-surge-20261220/preview.png  11e6899a9355807ac1670c9d7b03ade780043a6ac4c44cbea4f3f258508914ea
- Reports/room-surge-20261220/room-main.png  6dfb6d47b980b05564fcccf1054d5de2f24e9e6669eb76bb7ee1afcfce4fe32c
- Reports/room-surge-20261220/recognized-room-effects.png  ad7ea605bdfee8d1757740e79ba8932afe4252e7ca4903888b633b59e94bc6d1
- Reports/room-surge-20261220/entry.gif  a19ecd5601ae6707c622ef412a5856869baaa1658922e269c1cd445510cbfb61
- Reports/room-surge-20261220/evidence.json  3abca34391453618c625037e8c6ea62719c49045f11e258331265b9ac5de070c
