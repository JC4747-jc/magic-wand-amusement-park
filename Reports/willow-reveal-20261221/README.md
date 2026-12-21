# 打人柳 D 宝箱

源 5ce8dc2ff095916ef6baf0bafa2a2d8a9f1b9246。基于 [Android 输入](../android-aurora-20261221/candidate-input.json)，仅替换自然树脚本与隔离工程的 HciSeasonTreeChecks。保留七枚金币、0.65 秒时长和终点。原先按三列重排，升起插值 0.69 时第 3、4 枚中心距约 7.93 mm。改为后排先升、前排过箱沿再展开。

![后排](lift-145.png)
![前排](lift-175.png)
![展示](06-chest-detail.png)

已看以上 Unity 近景。保存的 ParkTree 使用合成手势，A 至 D、前置条件、撤销和重置通过。编辑器按进度采样 201 个姿态，最小中心距 26 mm，超过直径 22 mm 和包围球直径 22.37 mm。逐帧坐标见 lift.csv。采样不衡量实时帧率。运行记录见本地 Reports/tree-effect-review-20261120/willow-reveal-20261221-WillowTree-v1。真实树权重、Android 新包与 PICO 待验。

## SHA256

- Assets/Scripts/MagicMR/ParkActor.NaturalTrees.cs  3ab05b406e48e9f8b2cb6450432557d45586fe5aa37c6473cab9d5a88c48ac6e
- Reports/willow-reveal-20261221/run.ps1  ec89edd63fcbc40bb0781400df28a7605bc84909d79c29fc8ebf4d90e83148cc
- Reports/willow-reveal-20261221/checks.cs.txt  b95d4499e6ba8eae902f1b4591b8b5b6ba2b52e438f657c110cce7d0d07532b3
- Reports/willow-reveal-20261221/evidence.json  ca76b675b0a9bd565ddeaeaee5b84bdb33b7c2ff4fe035fcfe5ad441cfa31423
- Reports/willow-reveal-20261221/lift.csv  bbd1e9f0081b72332dc25dc723f7bb8caea2b31c5d96ff46db3687940b441c44
- Reports/willow-reveal-20261221/result.txt  65665f508ac39accb84d6a76b855ad50a497211a4fe65e486715a520c7ad5aa6
- Reports/willow-reveal-20261221/lift-145.png  cd5d8d72fb97a17b0598ca074f19fadb51a6d6547eea16b49bc4bd828c24806f
- Reports/willow-reveal-20261221/lift-175.png  135861f61782df710d117c6e83aaa331fa165694d12c9eb47b9a2943fd094488
- Reports/willow-reveal-20261221/06-chest-detail.png  dd4405405cadf7d8539fc8062ae09e8ea66408d569aa5b2547c5f1fe93e927b5
- Reports/willow-reveal-20261221/chest-coins.json  9909d942e2bedc575243b6571c7fb77752560f16901aa7651d240d25f64d776b
- Reports/willow-reveal-20261221/gesture-timing.txt  516256d3a1978962f99bd6f9dc1e6f8fe89a5bafa32c4b8aa72471f4b2b18dab
- Reports/willow-reveal-20261221/willow-motion.txt  b7e2981bf6cb62da76d99e2187d9ebd3e6f0070d23b99bed8152189a28c8d018
