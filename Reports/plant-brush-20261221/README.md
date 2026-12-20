# 粒子花 · 手势采样与分帧采集

父提交 19b544bfb707e4ded451471597a7b0066a54e00d。只调整 Unity Editor 的采集检查。保留生产识别、手势、粒子效果和超时逻辑。四轮从 BridgeStereoFusion 进入植物场景，CPU YOLO 每轮 175 条回包，两盆身份稳定，模拟手势顺序 A/B/C/D 两套，失跟重获后 B 通过。重复公开标定图，模拟头姿。最低可用内存采样 3.58 GiB。无头显、真实手部或新版 Android 验收。

| 阶段 | 切换花后 ms | 方块复原后 ms | 触碰采集后 ms | 全程最长 ms |
|---|---:|---:|---:|---:|
| r1 加计时 |108.8|97.8|99.6|108.8|
| r2 拆分 |70.6|70.9|73.3|84.8|
| r3 复测 |67.0|108.3|66.4|108.3|
| r4 调整连拍时机 |76.4|61.3|76.9|76.9|

对应事件之后首个 SendHand 间隔，包含上一样本到事件前的时间。r2 将清场截图和粒子花启动分开，36 帧无手对照与 36 帧触碰分两次运行，均从 ResetCloud 开始。r3 方块复原段超 100 ms。r4 在到期的静止手样本后再采集形态复原，659 个间隔。最终版本仅一轮，不能推断设备性能。

![从上至下 r1 到 r4，花形、散开和移动触碰](compare.png)

每轮核验 96 张粒子图和主视角。r4 对 r1 最低轮廓交并比 0.854。查看 compare.png、views.png 及 r2.png，散开与花形可辨，左侧相邻花盆部分入画，主相机中的花较小。全部 2048 点复原。

原始运行位于 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-plant-chain-checks-plant-brush-20261221-plant-r编号。verify.py plant r编号 依赖原工作区和本机报告，compare.py r1 r2 r3 r4 对照。1858 项 android-petal 基线单独替换共享界面至父提交，再加入 6 项 Editor 文件，每轮恢复核对 1840 项。旧包仅作来源核对。run.ps1 在实测后补齐 r2/r3 指向当时的 split.cs.txt，输入哈希另见每轮 checks.json。

## SHA256

- Assets/Editor/CalibratedRoomMagicChainChecks.cs  8ee5a205ab618d7343a9fef8b07afd1c507ded5529f71a3025a99c54916805cd
- Reports/plant-brush-20261221/run.ps1  c187e3bb3b4c53a0aec474e34cd37ca63bcb43f120473d21983110f6aa81dd70
- Reports/plant-brush-20261221/live.py  037fa2476821df0c3ecd5e106183896f3bd2863878e7a80686cc8ea93440805c
- Reports/plant-brush-20261221/verify.py  2b022a325eab869a1054ed4cd1785362e763f0e80ebdfba1a3931c23505926de
- Reports/plant-brush-20261221/compare.py  3c5d16b809c837be979643c076d46dd71f4e0eed1b2ef1a89fe37156e7b15948
- Reports/plant-brush-20261221/control.cs.txt  7fd98935a454d562546de441019548b10e17275bfc2d93f1e67422985dd39365
- Reports/plant-brush-20261221/split.cs.txt  1812a1d1c45c95d86a469b75e941da2ca5df192ccf548c2edf2217bc51368b00
- Reports/plant-brush-20261221/timing.json  63af0760547743990e45cbbd89de3672cc6842c0c7eeffd902165cf8f980d461
- Reports/plant-brush-20261221/compare.png  9e2ca717e6ddb0893cdf3f27c227c2682c3045dd3a3f24b129cb3a41711ad8df
- Reports/plant-brush-20261221/views.png  bf6e010d8ca26366a42282dff52aac312633e7b1aefcd08de9c58541248c935a
- Reports/plant-brush-20261221/r2.png  aa7b9937e03d0c36e366e1acda123f0178fafc7780ff25bfc08d6c17926caa7c
- Reports/plant-brush-20261221/r1-trace.txt  04924286471225835689c232bc82b744c4466a8eec3c77c9727cf584f77cf726
- Reports/plant-brush-20261221/r1-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-brush-20261221/r1-checks.json  ec774cff6d1268e182ed399d7ba8b8890abd8c31e6352a07bf52453dda8a92e9
- Reports/plant-brush-20261221/r2-trace.txt  65a2bc7785e6bfbf4f32e5f12d477818f880bd4ed7ab2e99b2d85b941bddb549
- Reports/plant-brush-20261221/r2-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-brush-20261221/r2-checks.json  9ae78fff01787cd1d25d48ee5d314c5af92259d5d9c7543aa06b7c2524f31fc9
- Reports/plant-brush-20261221/r3-trace.txt  4fe3d7008ea7735a4130e1ad5514a591f6d9e5368a2ebcb05dd87d9557474ac6
- Reports/plant-brush-20261221/r3-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-brush-20261221/r3-checks.json  279f7d399fc4b8c50d1e3ee27178fd15d73946c5198898ae7f9c53bce703010f
- Reports/plant-brush-20261221/r4-trace.txt  514ed5a4dbcc1c3648397055f331be1be06002b9fb376e943de2dd94008ee6a1
- Reports/plant-brush-20261221/r4-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/plant-brush-20261221/r4-checks.json  14370423c0fe74ea54ca3fb96272ee7510b128e6832525a42ff4ca725fcb32dc
