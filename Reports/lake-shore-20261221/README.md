# 透视出租屋 · 湖面下沿

2026-12-21，父提交 75a3ef5d8419ff2af405d13d1ae1bace737b818e。生产改动限 SwanLakeWindow.shader。沿用原图与单个湖景网格，下沿逐渐收起并向下散出蓝色水滴。动画使用 UV 和现有波纹相位，不增加贴图或粒子物体。水滴仍在网格范围内，未模拟独立空间碰撞。首版水滴纵列明显，第二版改为弯曲路径、随机偏移和蓝白反光。未改手势规则及 1.85 秒展开时序。

shore.png 左侧为 scene-map-20261220 旧版，右侧为本轮 b 同机位展开画面。原 960×800 画面上方 520 行的前景轮廓一致。自第 571 行起旧版覆盖 57551 像素，新版 36981。新版间隔约 0.47 秒的两帧在该区有 4086 个前景掩码像素变化。已查看近景与 transfer.png 八帧，固定机位水母位于天鹅右上方。深色背景仅为编辑器预览。

PowerShell 7 沿用基线检出目录，依次执行 run.ps1 和 bridge.ps1，参数 -Checkout、-Run 和 -Tag b。前者 1858 项输入，ParkRoom 模拟四手势与共存、天花板限制、撤销、停止、重置通过。后者 1864 项输入与 147 项回放素材，从保存的 BridgeStereoFusion 进入 ParkRoom，经原 TCP 回环使用公开录制检测和双目图、模拟姿态与手势。B 共 28 帧，聚拢持有释放阶段均采到 1536 粒子，C 共 20 帧湖景保持。画面角落透明，手中断清理通过。verify.py 需本地原始运行目录，已核对输入与恢复。最终两轮最低可用内存采样 4.34 GiB。未验在线识别、Android 新包或 PICO 透视与帧耗。

## SHA256

- Assets/Resources/MagicMR/SwanLakeWindow.shader  f496bb21c8c875c70d8e2d6676c220fe4f964fedea1d83b43b2d0d7f2b09102f
- Reports/lake-shore-20261221/run.ps1  4e5755fb1bf16c5856e2d95085bfc1c2329225a15b9098287e226d217bc121ed
- Reports/lake-shore-20261221/bridge.ps1  52bcc58a26762c091a7e2545391c816558b893696301a71bc6f51be1421ad9b1
- Reports/lake-shore-20261221/verify.py  ceb7b05b05bcd494d9fe6102b436948b8b0605cc550bc1c7fa7e68f92b1559cb
- Reports/lake-shore-20261221/shore.png  93bbbb6941c804ac549310b32cb6d8d9c33a5b88a7699c008cd98e00c4628741
- Reports/lake-shore-20261221/transfer.png  7cc1960282bff3207bdf78346336abb2896af2b2dfedba6921a4bbaf6bd88fa7
- Reports/lake-shore-20261221/trace.txt  2580b2454b212b7b95ccbf722d4eb0373505ea14935827eb94ee4085d86b860a
- Reports/lake-shore-20261221/evidence.json  11d0eaa5ff3e15d92c3704a486659230868d5b75e1bbddc1b5e8847dd32d3d53
