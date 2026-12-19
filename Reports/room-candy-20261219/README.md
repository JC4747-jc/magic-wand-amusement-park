# 出租屋透视 · 天花板糖果雨

2026-12-19，工作区 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 e6405825a234ab9a607862b55c06356d43e9136f。

[糖果与水母同框](candy.gif) 由 48 张 Unity 近景帧组成，间隔 50 毫秒。每次动图循环会从触发时重新开始。黑色为透明区域。另见[主相机](room-main.png)与[四效果近景](recognized-room-effects.png)。

D 沿用手势与天花板确认条件。32 个已有对象中复用 24 个，最初逐个出现，以不同周期加速下落和翻滚，回到顶部时改变轨迹。以确认点为中心向两侧散开，水平方向留出中央通道。按父级比例补偿糖果尺寸。

run.ps1 执行 BridgeRoomChain 有界回放，沿用 BridgeStereoFusion 原 TCP 组件和录制双目、PICF 数据，模拟手势和头位。四效果共存、目标超时清理、重获通过。单独定步调用同一糖果与水母动画函数，测试后恢复姿态。2.4 秒内最大同时显示数 24，观测到 23 次回到顶部，检查中心距天花板、横向间距、回收尺寸。只验证本次机位与确认点。回放中出现 0.745 秒采样间隔，不能用定步帧判断实时性能。

r1 近景裁掉触须，r2 改为 576 × 600 并下移机位，已查看 9 帧拼图。verify.py 核对 48 帧有效像素边界、前版 room-palm r3 清单及本机原始输出。1860 项输入中 2 项变化，47 项临时差异还原。最低采样可用内存 5.26 GiB。未验 Android、PICO 双眼或真实房间遮挡。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  39fdeb618d9011a84841cb78e0f374b172064588f383d21dc90e4e49212ed220
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  5db39a806e7aeefc457531fd47dc56e0e394ccd5f02ca7052de9636a5b7e3338
- Reports/room-candy-20261219/verify.py  6ae5888f2df74a64739e6c41d59dfb420def2224a6c6ea1635be4ef67aa3ee76
- Reports/room-candy-20261219/run.ps1  80dd9dd7d6b3aeed8b30ff6a11f752f9db8d48068f082aed277729c6dd67b57c
- Reports/room-candy-20261219/candy.gif  1c20ba2dd6adb0d3c188e3b0e1c68d6a315be5ad649b9a5502069aa00102b826
- Reports/room-candy-20261219/room-main.png  cf6890571bee2fc49720e6b76505c772f8616f87a868456d0a943e12aeb0338f
- Reports/room-candy-20261219/recognized-room-effects.png  280004962ea60fadcde6d8fe4a74593b5d67508b948d73e4b795b888a1205e9b
- Reports/room-candy-20261219/trace.txt  6e082c90092eb72c416cf67b183d55c1f778fd20f4227d755a005e6dfe9fde41
- Reports/room-candy-20261219/result.txt  7959ec1cfc6fec0f682c8703fce3bc34e5104aab09077f25c10eb3b568201f0c
- Reports/room-candy-20261219/evidence.json  64e05085e2ce3cead65d400d8ceb75685947762a2865775f219a978934bab2ff
