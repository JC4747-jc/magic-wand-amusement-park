# 湖景与地面魔法的斜视检查

2026-12-21，基于 12f01df9e5089968e3c7c2cddc677cdf0fb23dbf。1858 个生产文件与 Git 原始字节对照，另加 6 个测试输入，angles.cs.txt 为测试专用脚本。使用既有有界启动器、固定 Playroom 双目数据和重复彩色帧、CPU YOLO、模拟头姿和手势。原 BridgeStereoFusion 发送 PICF，328 个回包均识别 chair，始终同一实例。路由测试 5 项，17 次接受动作顺序通过。验证手动墙面定位、天花板确认、重复释放、撤销、断手清除、目标超时与重新选择。糖果在撤销后 24 → 0，再次施法恢复 24。采样最低可用 3.41 GiB，隔离目录还原 1840 项。

[三角度拼图](angles.png) 每行依次为关闭遮罩、正常合成、仅湖景、仅地面。水彩在第 8 阶段，赛博在第 2 阶段。只在附加检查相机隔离这两层，未改墙面和地面姿态。相机围绕两层中心，水平偏角 −24°、0°、+24°。每组四次同帧渲染。已查看该拼图和[主链路画面](room-r1.png)。

[数据](angles.json) 每行按风格、角度、湖景像素、遮罩前后湖内差异、遮罩前后湖外差异排列。风格 1 水彩，2 赛博。以纯湖景 Alpha ≥250 为湖内，RGB 任一通道差值超过 2 计入。六组湖内差异从 332、209、63、256、138、38 降至 0，湖外各保留超过 94%。贴近边缘仍可见留白。compare.py 的回归断言在首次读数后加入。

本次仅验证编辑器。固定输入无法评估真实房间的检测泛化、移动时延或头显双眼表现。baselineApk 指变更前的 Android 参照包。复查使用本机原始日志和截图，执行 verify.py room r1 和 compare.py r1。

## SHA256

- Reports/lake-angles-20261221/angles.cs.txt  eb77443ef419076177f320f6d4cce36bb813d5d1b3d6cbc516237f54b81959d7
- Reports/lake-angles-20261221/angles.json  dc49d448567baebb9bbfd09eb3663e8efb97cd045e326750f0e380c01e35cc64
- Reports/lake-angles-20261221/angles.png  beb604e73c462524796af7d7a348d911bb4adea75af39d2de019a05e6e7ddd55
- Reports/lake-angles-20261221/compare.py  d88b4172e527d446a233d5fadae65ecd925be624fcc38f8c176aaa8f7e242d65
- Reports/lake-angles-20261221/live.py  869704836755bd16b610e71a9778442ed7dfcaddea9298060a99ae12cd9d7deb
- Reports/lake-angles-20261221/room-r1-checks.json  221ff2478d618bbdbf243a55b536e0860268a73b0ea43c6b1c57eea254b11fdd
- Reports/lake-angles-20261221/room-r1-recognized-room-effects.png  13af2440b5e32a15780cbff7ef4d05c8586a68f008173e39e9fb1e53a670d49a
- Reports/lake-angles-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/lake-angles-20261221/room-r1-room-main.png  f3ccf4973b70a743c18c7dd80aa98905e9879307ca55a74abf8803a2ffdab177
- Reports/lake-angles-20261221/room-r1-swan-lake-left.png  a8c01f7cb7790d3d9e65f0c6933c03ea61a0af6285d660c7fa9fa45b409536cf
- Reports/lake-angles-20261221/room-r1-swan-lake-right.png  2553b480374e9dee0a73a434409a20b60f8dcfb5ef0752a8b9c1ff2991f78c15
- Reports/lake-angles-20261221/room-r1-swan-lake-wall.png  240eb3b6d04e781e4ebb661b458f83c42a329a9c29ddb4552938b75e24001e5e
- Reports/lake-angles-20261221/room-r1-trace.txt  300b6abcb12abd8db6f68225c1318d8a6208c7e2851d057f8bc053cbf4dc7e20
- Reports/lake-angles-20261221/room-r1.png  5a52db4cf95237724fd928d73ffe6c7da5985d7bb41e2986768b7ce2776474dc
- Reports/lake-angles-20261221/run.ps1  b6aaf5ba1a301be7638c4a457a6ff6acc9472ae830ceea50aa1ed70df907ac6f
- Reports/lake-angles-20261221/verify.py  1bbaac72a081e6ba6c6cf3ad7cce5120c14a91d2f8560376901b8b1d9507b708
- Reports/lake-angles-20261221/views-r1.png  dafc2b14a41d47d10a67d2f7e32e4b3d57a208b9c4f89ce33445b64aaa2bc830
