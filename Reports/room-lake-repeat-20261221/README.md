# 出租屋 · 重复画圈时保留天鹅湖

来源 8b61ba3152750bf3fd5a03d08ffad84f5f075a26。首次画圈仍从掌心粒子展开。再次画圈时保留已展开的湖面，重播掌心到墙面的粒子。关闭与失跟仍走原有清理流程。

已看主相机掌心停留阶段的[修复前](r2-repeat-held.png)和[修复后](r3-repeat-held.png)，黑色是透视区域。r2 编辑器回调在同帧重复采集，按完整记录去重后检查连续帧号。r3 每帧采一次。两轮各 134 帧，r2 有 108 帧窗口未激活，最后一次在 1.486 秒。r3 四个阶段窗口始终激活且展开度大于 0.99。窗口状态逐帧验证，画面只抽查。八个连续施法和撤销检查点同时核对水母可见度与糖果对象数。

BridgeStereoFusion 生产入口，固定图、CPU YOLO、模拟头手，分别 169 和 168 个有效回包。每轮 1864 项输入，恢复隔离项目 1840 项。可用内存采样最低 3.416 和 3.637 GiB。原始证据在本地同名运行目录及隔离工程 .codex-tmp 内，verify.py 依赖这些文件。此前 Android 验证包不含本次修改，PICO 待验。

## SHA256

- Assets/Scripts/MagicMR/RoomMagicVisual.cs  11314d514a36ee9315912008ba9b29a3515a42b6c94feff8f99485c115bf97c7
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  4c380d7d919879249f136a19d0f1cf8b6c87f67c424c858b44c02cc9baec8f6b
- Reports/room-lake-repeat-20261221/run.ps1  084446e65487f2cd542cf1be6a2a9973c1b942348094a2a5575e6e4876b7dfc5
- Reports/room-lake-repeat-20261221/live.py  86e4ed0ed6f8c8806543e7c3adcf1d7b32cfaf223564e38c0dbdaa9828d6f530
- Reports/room-lake-repeat-20261221/verify.py  f79424eb152a8c0af819f613297030ff71ff09b7484b75c5bb9a399ddbb2c1b7
- Reports/room-lake-repeat-20261221/editor-r2.txt  93a323b5e3b5edf55f57b4afb9ed99569468affe8813d85a39b3e8229167cf95
- Reports/room-lake-repeat-20261221/r2-checks.json  9949ab706cf064fbf6e14510bec4b542de7bdf3be752925bc125a4add22bd29a
- Reports/room-lake-repeat-20261221/r2-trace.txt  cd92607e3db17410576897024b848f4f20dafad8dc362de7c63f3081a7178314
- Reports/room-lake-repeat-20261221/r2-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-lake-repeat-20261221/r2-repeat-held.png  ab020adb5f39b508f45fa4dcf59a48f87d733a1e1df8e13a238fed510090f04f
- Reports/room-lake-repeat-20261221/r3-checks.json  3953d685b0d7da528083ebadcb70ed6ffa5a482a45c225421ce9feb1c73bb066
- Reports/room-lake-repeat-20261221/r3-trace.txt  04cc341beba0b7e7397969b3c3f17fd886f87f0b07ecda3b42d45f9c520c6a4e
- Reports/room-lake-repeat-20261221/r3-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/room-lake-repeat-20261221/r3-repeat-held.png  727cb3d5309a2241cb0624e7898c51abcf6f044100b4b518b5e15e1ebf8cc569
