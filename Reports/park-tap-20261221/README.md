# 乐园 A 快速捏合与选中、标定的分工

2026-12-21，来源 mr/jc 97898754fca1760977c28de3cdc5c46be4d55d0f。参照 pico-hci-yolo-vfx 的 eae26868f857a7607a9fa2973fe9bc88c0260740，PinchGestureDetector 180、230–235 行与 StudySpec，见[来源哈希](../park-circle-20261221/sources.json)。

- 乐园 A 在指尖距离 ≤55 毫米时开始计时，首次超过 55 毫米且时长大于 0、小于 0.5 秒时才触发。拒绝零时长，持续捏合遇到采样中断或者在冷却期开始时先要求释放。握拳判断优先。点选、墙面确认仍使用 ParkController 的 35/60 毫米滞回，UI、标定和目标变更后的张掌门控保留。默认构造的旧识别路径不变。
- 在修改前运行 test.ps1 -ExpectBaselineFailure，修改后运行 test.ps1。旧版 30 项与预期不符，当前 138/138 通过。使用生产规则和 Unity 数学，枚举与有限值检查单独提取。包括 78 条既有轨迹和 60 项快速捏合、距离、时长、采样间断、冷却及握拳优先检查。并非 138 次真机操作。
- live.py room r1 后 verify.py room r1。首次比对误将旧 APK 的输入视为 B 调整后源码，已分别核对 ed348332 与 97898754 并复用原始回放。Unity Editor 的 BridgeStereoFusion 在固定双目图实时 CPU YOLO 下回包 329 次，手和头姿模拟。两次墙角确认、UI 占用、失跟与重选通过。TapProbe 27 个样本中，20 毫米保持约 0.750 秒后放开无动作，45 毫米保持约 0.208 秒后松至 56 毫米，仅最后一次触发 A，目标未切换。共 17 次动作，最低可用内存采样 3.625 GiB，隔离工程 1840 项恢复。已看[八帧拼图](room-r1.png)。旧 Android 包未含 A、B 调整，其他场景和 PICO 真实手势仍待验证。

## SHA256

- Assets/Scripts/MagicMR/TabletopGestureRules.cs  236e2c2b6ceac8f9c2d8cd5a54902ed5900b1b5c88fe485fab5b4cfc6c6df263
- Assets/Editor/CalibratedRoomMagicChainChecks.cs  61cc17361bac8e2293c26454b86d9514c088684af07e98f3f89f8b3ba749f72d
- Reports/park-tap-20261221/baseline.json  9870fdce5c83ecf8adb1457f3b686adcca327e318bf40027686e73532a6d9f90
- Reports/park-tap-20261221/standalone.json  58447c572ad4ed031f394d3cdc39fcf1b6fd583ffaec71d8e9661a22ae386ae0
- Reports/park-tap-20261221/test.ps1  d850db4821790d9964e4bddf4f55e9dfe30c5b2ebc419055d12cedc842d8a6a3
- Reports/park-tap-20261221/live.py  33155a06ab9b4ab043efa45ccc3adb04913f4ee7d34d4f2792530b519febe7e3
- Reports/park-tap-20261221/run.ps1  af32176e8c1e382ec47d4b421be1e7501950989b44e11dfd8d5f3b4bee50c127
- Reports/park-tap-20261221/verify.py  87a7ff7899cd2b0d1d958fae3998a4415d558122aea280f164975ce0b042b0fd
- Reports/park-tap-20261221/room-r1-checks.json  442c7c4c85a5be7203b0f6aa1faca443221c40c6944fd63b20149ba87f3f2c88
- Reports/park-tap-20261221/room-r1-trace.txt  d1e8267480e73a06a088101dbec88e91e714c37316d680e667c5f5e72d839f5f
- Reports/park-tap-20261221/room-r1-result.txt  4cd31a4df89e3f8aa13a739a29918d6569f9bcd8ec7e69c3fb817a97d673148a
- Reports/park-tap-20261221/room-r1.png  287b35ac16f2a2148266aef9487c4dfab799d3ec1ff1e924f99f1b9bdc9caef5
