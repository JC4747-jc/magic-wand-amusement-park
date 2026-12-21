# BridgeStereoFusion 出租屋四效回归

基线 4d5c4cbe2bd2bb7c6ddaf1040441917b51f2d444。2026-12-21 15:22 +08，r1 编辑器回归通过。Unity 编辑器模拟头位姿与手势，重复公开 Playroom 图像配双目测试数据，经 AcceptPair 和原订阅收发 CPU YOLO，未注入等待状态。328 条椅子回包逐条对齐帧号、时间戳及接收耗时，中位 76.6 ms，P95 159.9 ms。仅平移定位。四效共存，失追清除效果和标定，三次确认后恢复，B 仍需重新放置。服务结束时出现连接重置，未见 Unity 读错或缺帧。

截图沿用历史文件名，画面为无天鹅的极光雪山湖，未生成房间模型。近景展示掌心、释放、墙面和四效，主相机仍含调试菜单。掌心粒子较粗，待细化。仅检查截帧，透明区域未合成真实透视。未验证共享 Plant 改动、Android、PICO、真实动作或模型泛化。

本机保留 r1 子目录输入和服务日志、Reports/bridge-room-chain-20261122 同名运行目录、候选工程 .codex-tmp 下同次输出。verify.py 依赖这些原始文件。launcher.ps1.txt 为此次使用的 Tools/run_room_magic_review_bounded.ps1 快照。1866 项输入与基线及本次两份 C# 对照，候选恢复 1840 项。采样最低可用内存约 4.13 GiB。

## SHA256

- Assets/Scripts/Perception/ParkStereoReceiver.cs  fe0f7899b2710675d786c641c569fd119e81518d38deb2c7c9a31f449b320195
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  34c354f2959de629d384d67b405aa2fd20fc6b5342128a4f892e37ee6ea69fbf
- Reports/room-pair-live-20261221/live.py  b45069ba4564aa4821c228cb4deff6b3440e0044f0191d90dbbef43613068874
- Reports/room-pair-live-20261221/run.ps1  7e6e97ae3e622b1dd6bb2ba900596b8d8b4d7f351544d9026af6e37dbad8b6b9
- Reports/room-pair-live-20261221/verify.py  4cc94d2894c92b57d8622a0f4592e8008050502a7eb92c7a0a32cc91e5e1c419
- Reports/room-pair-live-20261221/checks.json  830f6dacbe5fa24d7949c0f33f9d1190685c38b0527a1339a73604570cb29dcd
- Reports/room-pair-live-20261221/trace.txt  9515182a6fc2813cdedacadda5a7ac478fc8730d853d8da97686b30620a8b0f7
- Reports/room-pair-live-20261221/result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-pair-live-20261221/room-main.png  3647f009f7177aeb16d33c259f0b11219986424a7b0677327265a87b8c027366
- Reports/room-pair-live-20261221/recognized-room-effects.png  ddd05b59b4d5677f768d3af535c4a4050054a465d02978629979115373ef4723
- Reports/room-pair-live-20261221/swan-lake-palm.png  211430e14753518f38d355b378a93b41337cb61e0ae999173d1638921859fd66
- Reports/room-pair-live-20261221/swan-lake-release.png  006c9153a425ca66629bc73ebf2a9503ad9698ccf67a8e58efe801f7f011d508
- Reports/room-pair-live-20261221/swan-lake-wall.png  283147b9bf9a28156e835d33b3e18d1535d1cf659a9a63175fd0d5d6ba07a0dc
- Reports/room-pair-live-20261221/passthrough-idle.png  a144b07c0ed4cbcc9d60fd63a14d99283d2cd143f9d5398dc427599110421659
- Reports/room-pair-live-20261221/launcher.ps1.txt  d9fded80531acffb2193c3245b0de4774b66b6f134b74ae21b673d3da6c135fb
