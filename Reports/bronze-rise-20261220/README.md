# 青铜兽 B · 背部双弧星光

2026-12-20，父提交 8b7990c1937de9bb699898b848f976fd7d49d23c。复用六颗池内星光，按 5.4 秒骨骼动作的进度从后背向肩上方升起，回位时缩小，94% 时关闭。保留原有抬头、屈腿和落脚动作。

![上排原版，下排新版，分别约在 23%、47%、63%、79%](comparison.png)

[12 帧等间隔动作预览](stretch.gif) 取自 Unity 检查相机。此视角下未见星光遮住脸或脚。r1 采样变量重名编译失败，改名后 r2 采用原运行时代码，r3 采用新轨迹。两轮使用同一份新增采样检查。左上 620×300 范围的金、绿像素计数仅验证此机位的显色与消退，阈值见 verify.py。r3 在约 47% 处分别为 662 和 767，95% 时均为零。

ParkStatue 虚拟青铜兽、模拟 A/B/D 关节输入，观察 1323 帧，四足最大偏移 0.000000146 米。撤销、中断、重置、丢失、恢复和切换角色通过。未验证在线 YOLO、真人手势、声音、Android 或 PICO。

本地 run.ps1 需要既有 D 盘测试工程和指定 checkout。不同轮次保留各自的 runId 与输出，当前脚本为 r3。verify.py 依赖原始本地两轮输出与资源日志，逐轮比对 1858 项输入和父提交或显式修改，复核工程恢复的 1840 项。最低采样可用内存 5.33 GiB。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  e182adf247dc8f05250b7b7a4fe8e6f22ef55e480410b930a290ac55c1165b6e
- Assets/Editor/HciBronzePlaybackChecks.cs  d2e352c889f6d950de90542e3cb34561718b3bd4c0d80e3f8367dc51643252f2
- Reports/bronze-rise-20261220/run.ps1  d9ff29fb50c0ee7c248d27c3235b3b5bf48a911cce63d853569ebc9bf23a969c
- Reports/bronze-rise-20261220/verify.py  51197d82c916e0b3d552d70002f44d337ab1319298e17c8d1e3f6e8956e2b8b6
- Reports/bronze-rise-20261220/comparison.png  299ef142b5fd118c31d95bf2248ed12a293061cb1e3ca74dd65be2af29b5c27e
- Reports/bronze-rise-20261220/stretch.gif  3bc82fc02886133e23fb555863ba8ba2b7fd3f53e614a0c9d491b01904a5a014
- Reports/bronze-rise-20261220/result.txt  2c60eb26982e76a10ed0c707355be2a2aee351701922ab0655f4f58e8481c089
- Reports/bronze-rise-20261220/verification.json  83a3871bad323b4a28198e445cb0a191aef93b253ede8e67d90e3f6a0fb0d487
