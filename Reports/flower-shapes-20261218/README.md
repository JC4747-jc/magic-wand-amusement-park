# 粒子花形态与撤销

2026-12-18 08:18 +08，来源 mr/jc 343fb075bf1a5b38260bf956aab0395fefd74124。方块倾斜 18°，环形倾斜 52°，以每秒 80° 过渡，重置清零。主相机 60°、1024 方图、深度 2.203 米。已看[方块](cube-rest.png)、[圆环](ring-rest.png)、[圆环散开](ring-burst.png)、[撤销](ring-undo.png)和[恢复花形](flower-undo.png)。

Unity BridgeStereoFusion → ParkPlant，沿用 android-flow-20261218 清单叠加预览 UI、盆栽表情、粒子花。核对 1858 生产输入、6 Editor 输入及原文件恢复。PC 重复同一公开双目图，CPU YOLO 158 回包含冷启动，157 个热回包。合成头手完成两组四效及球形自然聚合。新增阶段在同一选中实例上通过 ParkController.Dispatch 切换、触发及撤销，沿用距离和冷却检查，追加阶段总超时上限 40 秒。方块、环、花各有 2009、2048、1938 点局部位移超过 0.04。三次撤销后各 2048 点位置误差低于 0.0001，颜色和大小相同，调色与呼吸状态保留。随后失跟恢复通过。最低采样可用内存 4.25 GiB。

新增命令未测试手势识别。三种形态覆盖中途撤销，未检查各自自然聚合。未重建 Android，泛化、PICO 和真实手势待验。

## SHA256

- Assets/Scripts/MagicMR/PointFlowerMorph.cs  a23852e73cd82d7bbc168e1bb6e10565990360125123fcf47618db3496225f85
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  a81c1634f5309379d27b5b6ddd1835086b0a43e4719f7ae05b5494e557859614
- Reports/flower-shapes-20261218/cube-rest.png  860329b41a86e899b99d27b71c39013033c7475f8cdc466486af99a7206e38b6
- Reports/flower-shapes-20261218/ring-rest.png  835d11b1b5aff4963939596b43287f2a4393c08611dc5104e5915df3936206a6
- Reports/flower-shapes-20261218/ring-burst.png  cc195748424f6e4d189ff60b8a3e52ddd934c7625156714da2601174d2401d11
- Reports/flower-shapes-20261218/ring-undo.png  d00e733b6244763db776c5e124044d25244e0a60b766dc6b28eee2d1fca8e249
- Reports/flower-shapes-20261218/flower-undo.png  7bcb2615f66c093f12fc66a0b846df6330b66fe752c9024eb15cea8a292f0d41
- Reports/flower-shapes-20261218/trace.txt  df0923a06314cd8fa5eebe88009173ca708fc49004a84b56abde00f6eff7aa00
- Reports/flower-shapes-20261218/checks.json  b0e8813c6705d088e1c6b7722d7e07395f15851d862f75e3a3bd04aa7b122bda
