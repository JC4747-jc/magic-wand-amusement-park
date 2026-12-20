# 出租屋与植物连续施法回放

2026-12-21，基于 mr/jc d0b96f04fcf7491f8a8efe10f84028960af0b890。采用 Android 候选 81e82c4f9853484d54c46bc161a925d43b1935ea 的源码清单，APK SHA256 b0879f175a4e9a6e795e3740bc6b949d186911e653810e22a80d443c1743eb89。核验 1858 个来源文件及 6 个回放测试文件。两次单独运行 Unity Editor 的 BridgeStereoFusion，固定双目图像经本机 CPU YOLO 实时推理，手势和头姿模拟。每次结束后分别运行 verify.py room r1 和 verify.py plant r1，见各自 checks.json。原始日志、模型与构建留本机。

- [出租屋六帧](room-r1.png) 324 次回包，17 次动作，8 个重施检查点。聚集与释放期间中断手部输入，目标超时再选后要求重新锚定。已查看拼图，湖景特写有裁切。
- [植物十二帧](plant-r1.png) 174 次回包，双盆稳定分离，选中右盆。两轮 A/B/C/D 加恢复后 B 共 9 次。拨动接触 31 粒，2048 粒归位。661 次间隔记录最大 75.67 毫秒，低于 150 毫秒判据。已查看拼图，主视角对话偏小，指尖拨动不明显。
- 可用内存采样最低分别为 3.526 和 3.951 GiB。采样间隔不能代表持续帧率。本次未训练，未使用实时相机，未在 APK 或 PICO 上运行，不作最终画面或独立识别验收。

## SHA256

- Reports/bridge-cooldown-20261221/live.py  b8824a8cc9b7cd17dab7f2cf2cf77b558c7bb5aaf45443c235c358eab6ae60a4
- Reports/bridge-cooldown-20261221/run.ps1  ca0d6653e7d8f9986ca3a511d7193b55685a4ad8bac3ff4128b34a1294267136
- Reports/bridge-cooldown-20261221/verify.py  fd77b6685ef385660cd2ce2d132dd3e2284aa41d7b11c0e74eca3cb2db899343
- Reports/bridge-cooldown-20261221/room-r1-checks.json  eeed21dc11d64d618e66c3141e8b38e76fa74a334e3e10e465cfa702d4b12259
- Reports/bridge-cooldown-20261221/room-r1-trace.txt  d37f32c2a558e1b855f8f9b3086149cb4d3683630d1637ae74c7a75b098bf322
- Reports/bridge-cooldown-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/bridge-cooldown-20261221/room-r1.png  684db7e342cb723412e5abcdd4d598ca972cdcd96baff44f96854fcb85d3a646
- Reports/bridge-cooldown-20261221/plant-r1-checks.json  c28744686de5b6306d50cc879d6eeaf30a3b2664401e59e2840f9f5895954b7c
- Reports/bridge-cooldown-20261221/plant-r1-trace.txt  de699a7e70f3ec8bce88f2106c12cc7c1d8ba78447df2ecb25e1f099a2d8676d
- Reports/bridge-cooldown-20261221/plant-r1-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/bridge-cooldown-20261221/plant-r1.png  4a77c69047e396be136833285516e8a7fb7234f7879ada5b3b4537e78817b827
- Reports/bridge-cooldown-20261221/room-r1-recognized-room-effects.png  29922d2a4089f8fe7f41120932b3cc600a61b7bc17d093e61a61a4875dc4f2f8
- Reports/bridge-cooldown-20261221/plant-r1-point-flower-brush-active.png  bff4ce7538fe5259febf00701bf79be4b510ee47683f3b336504e7e6806e8b93
- Reports/bridge-cooldown-20261221/plant-r1-main-plant-0.png  4a6d6296b8ecb59e86d41d75226007b0825eed8dfbaa86044c28ece9464d23b3
- Reports/bridge-cooldown-20261221/room-r1-room-main.png  f4c0987d0f20b9f19649a39bf955794df7882ef78ede650e6448b25df82e4a6c
