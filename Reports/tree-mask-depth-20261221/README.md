# 树木双目定位与前景采样

2026-12-21，源 mr/jc 5230a6dd182f0834c442bd5dbcc2a8d1091e772b。仅诊断，未训练、未改生产配置、未读取盲审图。树木正式权重仍为空。

在本地已查看的 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) Phase 1 地面双目子集（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）上，使用既有校正缩放灰度图和左图前景掩膜，不分发原图。在仓库根目录运行 python Reports/tree-mask-depth-20261221/diagnose.py，需要此前 tree-miti-scale 的本地权重、cases.json、两批公开样本缓存及 .NET 11、NumPy。输入报告及源码哈希见 evidence.json。两个未入库的公开样本索引按本地 SHA256 固定。

- 18 对中，原标注框中心直接送入双目采样，5 对通过，6 对视差分歧，6 对一致点不足，1 对估距 3.02 米越界。
- 5 组模型各 6 种尺寸共 175 个采样框，逐框复现既有双目判定。71 个 IoU ≥ 0.5，覆盖 9 对。其中 24 个通过定位，仅覆盖 5 对，均有过半内点中心落在前景。其余 7 个通过定位的低重合框不作误检结论。重复检测不算独立样本。中心命中无法证明整个匹配块或深度正确。
- 优先对照 pilot-000006（原框通过，4 个匹配框全失败）与 pilot-000008（13 个匹配框全失败，原框一致点不足），采集不同距离和背景的实机双目数据。另 9 对无匹配且原框也失败，需同时核对检测与深度。保持现有门槛，独立复核与 PICO 未验。

## SHA256

- Reports/tree-mask-depth-20261221/diagnose.py  c242b649831c9e60992270b25407602b997874e8309b9c155bb5d642f12f77d9
- Reports/tree-mask-depth-20261221/evidence.json  659fa14f96fd44ac576b55a2663bc49f7b825a417e81e4900ddd0ac169cb4aa6
