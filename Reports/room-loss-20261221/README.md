# 出租屋失追和重施法

源 bf3109c46d70e065b5f7bd661284091e463419f2，2026-12-21。BridgeStereoFusion 进入出租屋，固定教室照片经 PICF、TCP 和 CPU YOLO 返回 89 条连续回复，椅子实例一致。硬件采集循环关闭，使用固定双目数据、模拟头姿和手势。在 A/B/C/D 同时可见后、下一条有效检测进入 Receive 前，调用接收器实际失追方法，再模拟恢复追踪。仅在隔离测试中注入，生产代码未改。

![从左至右为四效果并存、失追清除、重新施放 A](room-r2.png)

已查看主相机对照图。中间仅保留调试界面，黑色为透视区。失追时取消手势归属、抑制捏合松开，清除墙面放置、平面、粒子和四效果。第 76 条预热后回复只进入识别。新观测第 1、2 次仍未追踪，第 3 次恢复同一目标。未重新标墙时 B 被拒，重新做 A 仅恢复配色。未验证真实追踪器事件、动态双目时序、头显透视、APK 或 PICO。

首次 r1 可用内存 3.141 GiB 触发服务保护，后续断流，恢复检查失败。r2 减少无关机位、糖果连续读回和重复日志，保持保护线，最低可用内存采样 3.419 GiB。核对 1858 项生产输入、6 项测试输入、147 项回放文件和 1840 项隔离工程原始文件还原。CPU 服务和 Unity 单次运行，日志、照片及清单保留本机。使用本机现有隔离工程与启动器运行 live.py room r2 和 verify.py room r2。重跑须使用未占用的标签，避免覆盖证据。

## SHA256

- Reports/room-loss-20261221/evidence.json  e89dfcc6e9bc23e25af4115bc10d17cf271b447550169441da6cb826aa3d4342
- Reports/room-loss-20261221/live.py  3703d8fe382a9f873053b5e947fe19a0ab3520435622833f65a05063e2c9ed7f
- Reports/room-loss-20261221/run.ps1  f0a7916e65e8c4ad55551f24b2d25c6947da8b8a0fd6b44fadd3990a4d3a132e
- Reports/room-loss-20261221/Side.cs.txt  dd79ef8d872f6640281d4b0dc64375a4aab4ea2e2d1008398005b023c3ff0bca
- Reports/room-loss-20261221/verify.py  0f9c5ac3b87a648ad4695ee46ffb93eb50b8493bb4069040b99e14b7dfb557e0
- Reports/room-loss-20261221/loss-active.png  46c79eda06604fd4c6fcd9e2f21db6ff78d34ad7f63a52ce19a4fed0049f460b
- Reports/room-loss-20261221/loss-cleared.png  ecbed3451ab2f45494cafbfaf704dcd46a29ffc99f36953c6ec33c8a4952a511
- Reports/room-loss-20261221/loss-recast.png  a47f8fbf7e147b09ad283f9223c5925184ddfdadda18b8b26f06e881a2939273
- Reports/room-loss-20261221/room-r2.png  aacc22ff6b915b2354bff07cf8d5766cde9085d8215d3569d01514e3341e8a01
- Reports/room-loss-20261221/result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-loss-20261221/trace.txt  239a58bbef0027f66451573a37d36db8a98a063a71b04227610928ee53aedea6
