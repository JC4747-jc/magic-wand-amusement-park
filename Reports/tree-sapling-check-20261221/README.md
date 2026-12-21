# 近景幼树单目诊断

源 5fbfd834bcced1b574c98ba47deae105af3e340a，2026-12-21 16:28 +08。固定 7 组权重、4 张[已标开发图](../tree-saplings-20261221/README.md)和 640、960 两档模型输入。按 Tree 类预测，保留阈值 0.399、NMS 0.7、上限 8 框。报告命中要求置信度 ≥ 0.5、IoU ≥ 0.5。原图与等比补灰边至 640×480 各 56 次。后者是离线输入敏感性检查，未模拟真实视角、双目或 PICF 压缩。原图的四像素边距只是参考。

|权重|原图 640 / 960 命中|补边 640 / 960 命中|补边后满足边距与尺寸 640 / 960|
|---|---|---|---|
|candidate|1 / 1|1 / 1|1 / 1|
|confusers|1 / 1|1 / 2|0 / 2|
|prior|1 / 2|1 / 1|1 / 1|
|r2|1 / 1|1 / 2|1 / 1|
|oiv7|1 / 1|0 / 0|0 / 0|
|contrast|0 / 0|0 / 0|0 / 0|
|coverage|1 / 0|1 / 1|1 / 1|

每格分母均为 4。命中按图计，允许同图多框。末列仅参照 [ParkStereoReceiver.cs](../../Assets/Scripts/Perception/ParkStereoReceiver.cs) 的四像素边界和最小框条件，没有运行 Unity。所有补边输出框都满足尺寸下限。各图详情见 [原图](checks.json) 和 [补边](frame-checks.json)。

- 雪地裸枝 180772202 仅 oiv7 在原图两档命中，补边后均未命中。
- 草地松树 203400277 最容易检出。补边后 candidate 960 出两个重叠框，不能算两棵树。confusers 640 框下缘约 476.1，越过 476 的上限。
- 林下长叶松 7439457 原图 prior 960 的 IoU 仅 0.506，贴边。补边后仅 r2 960 匹配，IoU 0.560，框顶为 0，仍被边界过滤。原标注下缘需复核。
- 蕨丛幼树 12287197 仅 confusers 960 在两种输入均命中，IoU 0.552 和 0.538。prior 640 原图有 0.805 置信度的大框，仍未命中。

暂不部署。下一步对照已有 Miti360 的 confusers 960 前景命中与深度结果，确认是否值得进入真实收发回放。四张为已观察候选，不作独立测试，不代表稳定识别或真实手势。

## 复核

从仓库根目录使用现有隔离环境运行本目录 verify.py，然后加 --frame 复核补边版。需要本地权重、图像、原始报告。prepare.py 与 frame.py 从固定版本派生两个有界入口，运行标识 tree-baseline-sapling-20261221 和 tree-baseline-sapling-frame-20261221。采样最低可用 RAM 分别为 5.727、5.752 GiB，显存均为 4836 MiB。未训练或修改生产配置。

## SHA256

- Reports/tree-sapling-check-20261221/checks.json  8cf10d9a515ee2a96f092c54bb33bc1581806b9faa1d2ce84fd03bfba76a8242
- Reports/tree-sapling-check-20261221/frame-checks.json  b3ab367fc6d5f77e6fd5afc48d1d6a3410d81f1deefe553274b4208adbfb29be
- Reports/tree-sapling-check-20261221/frame-report.json  944e4535df19ccfd24ee7f0c3e050b841383ecab1114e979a13d03358cdc73d3
- Reports/tree-sapling-check-20261221/frame-resources.json  095ad4cf73581c89c3123f61842409abf230e97f3b4db3dff1f50bf055a34f8b
- Reports/tree-sapling-check-20261221/frame.py  42785ad5ee6d2664201bc25956ab7d7c7a70f157ae746c1974c68cd85a7c410a
- Reports/tree-sapling-check-20261221/plan.json  013b2fc15ecd6c38b64dec821a8cf47d879b9740d6663f1e5b84909555bfd90f
- Reports/tree-sapling-check-20261221/prepare.py  9a8ed9a103a07553f6b38543f3497d356caad59b2dc748d30689b7c87ec90a53
- Reports/tree-sapling-check-20261221/report.json  7f5eef6099239d0e7fa33e8bc05007e5b456303488d09e3bb645b90b5c9dc0fe
- Reports/tree-sapling-check-20261221/resources.json  3f60a0a4ac1879219f6028198f0bddf3c9d4f7de0f426273862935baeca811e9
- Reports/tree-sapling-check-20261221/verify.py  94419402433ce3e251ad71ad1bd2b63464792f3a3bea6227f7f65d912d93b364
