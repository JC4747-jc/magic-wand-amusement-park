# 精灵虫 B · 六拍音符间距

父提交 94fe894b38abf5a1d6c9173d2c3d39b11820528d。同侧音符按出场顺序从高到低错开，每拍上升，尾粒跟随。主音符尺寸从 0.082 缩到 0.076。保留六拍、节拍时长、对象池、颜色和手势。

![舞动旧、新及归中旧、新。上蟑螂下蜘蛛](preview.png)

在 BridgeStereoFusion 手动点 Bugs，使用同一组两张开发图的 YOLO 候选检测记录，保留 UNVALIDATED。单帧重复，模拟双目、头姿与手势。验证 A/B/C/D、重复奖励拒绝、撤销和清理。以网格顶点投影的轴对齐矩形测量，至少两枚音符局部缩放大于 0.02 时统计，按帧号去重且取最小间距。两种虫在固定斜侧相机和主相机各 59 帧，存在相交的帧数分别从 42 降到 0。只统计音符之间，部分低位音符仍和腿部重叠。另用虚拟目标测四组外观和六拍复位，已看两张拼图。steps.png 来自 16 张 960×640 图，离边界最近 3 像素，不能保证全时段或任意机位不裁切。

本机有界运行 run.ps1 的 before 与 compact 和 dance.ps1 的 dance6。verify.py 依赖本机隔离环境与原始输出，核对 1858 项输入及 1840 文件还原。采样最低可用内存 4.31 GiB。未选版本 dance3 近景截顶，final 与 wide 斜侧仍有相交，dance5 尾粒触边，evidence.json 保留失败哈希。未更新 Android 包，未验证在线识别或 PICO。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.cs  9822c8f3c81cb611fc65d25d5ffd2b7e10e6225d72976dfbf4b7d0b62600ae87
- Reports/bug-spacing-20261221/preview.png  12291177d23ce3a2931ffafc4814472824370c991a16a7703492c27d818b3484
- Reports/bug-spacing-20261221/steps.png  8f3370d026a621dc8eaa33ae4ec665e53a094a55531b5efded17416c9922a0fd
- Reports/bug-spacing-20261221/run.ps1  e3f6332c8349ac9ff3dda5457ca8699ff77d057f680d54074d2603a4020509be
- Reports/bug-spacing-20261221/dance.ps1  ec2d303a754c92f1adb0e0463b1d575b9b85b6401bdc2e3f83ad8f00ab93b489
- Reports/bug-spacing-20261221/Replay.cs.txt  ba565d965c11fc871d05d42ffca5f013ae51a823481013d19a5521bd96c9123b
- Reports/bug-spacing-20261221/verify.py  8f0c36dcfaef63f554ad6dbf74b73902cc654d3be8e4c467c26b5ba3f7fc9b0a
- Reports/bug-spacing-20261221/evidence.json  ee4d51e403de088fea6680410cea3ecf207b4d18023fd904b22a180a8896b177
