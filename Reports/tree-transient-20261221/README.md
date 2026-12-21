# 已锁定树木的短时定位偏移

2026-12-21 16:43 +08，源 mr/jc 8c6146279a943cbfa009aee13ce2e884f5bb50c9。只改 ParkController 的树木跟踪。已跟踪目标偏移超过 12 厘米且不超过 45 厘米时，按实例等待第二次相距不超过 12 厘米的观测。第一帧不续期。正常观测、失追或清场清除记录。确认后仍走原有平滑。连续同方向的错误定位仍可能通过，真实快速移动也会延后一帧。

## 编辑器实测

BridgeStereoFusion 重复公开 Miti360 000002 双目图，CPU 实时 YOLO 使用隔离研究权重，另测 000008。头手模拟。位置探针在接收端改采集位姿，每次模拟上次有效观测距今 240 毫秒，检测框保持相同。未模拟真实换树或测量真实延迟。

- r1 编辑器就绪时可用内存 4.988 GiB，服务未启动。随后将等待窗口从 14 秒改到 22 秒，保持 5 GiB 门槛。
- r2 基线见 before.tsv。首次 28 厘米偏移带动目标 26.61 厘米。正负交替导致第 4 次观测失选，后续大跳变测试因缺少初始选中而中止。
- r3 见 after.tsv。相同前九次输入，孤立和交替偏移均未移动，重复同向第 2 次移动 26.61 厘米。末尾多一次回零以稳定后续测试。after-jump.tsv 显示 60 厘米跳变解除选择，重新跟踪后需主动捏合。模拟邻树再回选通过。
- verify.py 3 2 核对 1862 项测试输入、1840 项还原、147 条主链回复及额外探针。r3 最低采样 3.824 GiB。已看 sequence.png，失追隐藏与恢复、树皮印记和七枚金币可见。编辑器调试画面不代表最终美术。原始日志保留在本机同名 willow-r2、r3 子目录及隔离工程 .codex-tmp。未验生产树权重、实际手势、Android、PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkController.cs  9e8c0bd537439ee82eed6c2fc85d36fe528b35e7dcba39c3ce8e3fd479bcfe57
- Reports/tree-transient-20261221/live.py  4d11fea8791ae3822c8825edda36ee4415557c7f6d7b0875486fdbef1b4910dc
- Reports/tree-transient-20261221/run.ps1  afc7fa294e1f90a7904092a34683a6e3da9c9b183764ee5c91df21292f9c6bb7
- Reports/tree-transient-20261221/verify.py  5abdee4d7e1616766b33e3ce88cddf85099a0cba80ec76a8231d449e0669aa85
- Reports/tree-transient-20261221/TreeLive.cs.txt  0166d2349d9bfb8c0e18ef6b8e4e3d65a91d09117a2bddbe48d8fc9dcd15f01e
- Reports/tree-transient-20261221/willow.cs.txt  090bc573ec3c07086f9904a4d17db9d42f7fa8fed72e01d58c415d36151df0bb
- Reports/tree-transient-20261221/evidence.json  149c192dd97474a185b258b4c88cd779c6e8242ea24627f4e34e09af718ec654
- Reports/tree-transient-20261221/before.tsv  ae6acac02285d8d080f4e093879f68a60c326db6ad2b89588ee755f15fe2024f
- Reports/tree-transient-20261221/after.tsv  7a58ecf586fcdb6370e8c2386d63b9e70b3110db110e9f423e0553af21debe8b
- Reports/tree-transient-20261221/after-jump.tsv  3f033c05056d4c79d60f153baf79127855b51c4be9e7add5f67147bfb2e2a592
- Reports/tree-transient-20261221/pairs.tsv  bb0c9cb5c6c60b03bd574c39c3a611406b1d697dde1baed29a944bec3bc4bf46
- Reports/tree-transient-20261221/pairs.json  e3e6c484588776e66ab8f29f12525caed86c4bb226121d5d97200915dfba3c75
- Reports/tree-transient-20261221/result.txt  246bf7135aa5f0cc4257d412d7177535cbac8d39cc501f4d60ee495b4af8cada
- Reports/tree-transient-20261221/loss.tsv  e7201682bcc88bf03babdee9a8bfc6aa614d3bdb79c9d77e9357117746113442
- Reports/tree-transient-20261221/sequence.png  53b332044f6f3f9dd67c5983ed511bdfd9b3bdb1be550efa292eb72ad0802401
- Reports/tree-transient-20261221/willow-motion.txt  0dfaaeff1e556c04aa111e644be7caf256f396ec23324236e151f10f03ca647f
