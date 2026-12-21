# 树木点选 · 增加左右图往返检查

源 mr/jc 186a4524c5ecf0c65a15ab32f1c6770105cc2556。2026-12-21。保留已有置信度、裁边、五个一致采样、深度范围与连续确认门槛。仅当树木的原深度估计合格后，才对原来的内点按整数视差逆向匹配。沿用左右图误差各不超过 1 像素的约束，找到两处支持即停止，不改原深度。复用接收器的九个采样槽。其他场景不启用这一步。

## 复现和结果

- [旧版](../tree-picf-scale-20261221/README.md)中第 5 图框选偏右，单向深度 0.9942 米。原来 7 个内点没有一个可以往返匹配。第 3 图橄榄树有 4 个。直接要求中心双向估计也通过五个一致采样，会同时拒绝这两棵。两点门槛是用已见样本选择的保守候选，尚无独立测试证明泛化。
- [Unity 960 实测](picf-960.json)从 BridgeStereoFusion 点选 Tree，候选模型和原发送器经 TCP 返回 20 帧。比对前后每组检测内容，排除会话编号后相同。第 5 图五次均被接收器拒绝，无跟踪或点选。圆柏、橄榄树、边界树各自第 3 帧开始跟踪，末帧通过模拟捏合选中，深度依次保持 1.6454、1.9026、2.9887 米。固定姿态和图片，无真实运动或手势。CPU 同步观测中位数 85.86 ms，可用内存采样最低 3.761 GiB。
- [区域诊断](support.json)和[匹配器对照](comparison.json)复用[18 对图的离线检测](../tree-miti-scale-20261221/README.md)。175 个离线框和 5 个先前选中的在线框，加 37 × 9 组中心与邻近区域双向检查，共 513 次。逐项比对修改前后的原始估计和九点结果，均一致。新增门槛保留原来可定位且 IoU 至少 0.5 的 24 个离线框，8 个未匹配框中拒绝 1 个。多模型和多尺度会重复同一棵树，且标注只覆盖前景，不能据此计算现场误报率。

## 复核

沿用上轮 .NET 11 固定探针和 cases.json，分别执行 probe.py、compare.py。Unity 运行 live.py willow 1 后使用 verify.py 1 核查输入和恢复。需本机原始日志、标定图、候选权重与隔离工程。数据来自 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360)，CC BY 4.0，校正缩放后用于诊断。生产树权重仍空，未改默认推理尺寸。未完成本次 Android 包、PICO、双近树或其他场景完整回归。

## SHA256

- Assets/Scripts/Perception/ParkStereoReceiver.cs  7225f73a143ff82a36452cbd0e20593b73cba9b2778da79e3b5671e590162030
- Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs  520c67bb4b1d4a3e5816dea59ae0df35039b72c8d7c7787c15ef868dac53033f
- Reports/tree-stereo-support-20261221/compare.py  078c01c655dbe4579807604d47888ede679b9191e80474f33ad6507277f81b84
- Reports/tree-stereo-support-20261221/comparison.json  8eb2f3ad06059c64a29d0a32502a615ac31fe21e256a1da6394620afaaadb6bb
- Reports/tree-stereo-support-20261221/live.py  3c53cde941e9f8183b4af7dd4fe5268e330a3c541a87ee00628bb0aa4791ec1e
- Reports/tree-stereo-support-20261221/picf-960.json  20c1eb6d56fc266a08d40c45e42f6fcec37859c03b5d5f78053e6955f7788ce4
- Reports/tree-stereo-support-20261221/probe.py  4ca85825749a2c40850b883755de451b5a01d7879aa3c5eff2eeb9def6d481a0
- Reports/tree-stereo-support-20261221/run.ps1  56be4b29a1ceb86e480fbbcf5cbaea28e587286f981b2cde931a1f1ae20d14d3
- Reports/tree-stereo-support-20261221/support.json  7830e4415609a3aaecf67fc84557fd9e6a33111b6573713abacc00fd5f8a19fd
- Reports/tree-stereo-support-20261221/TreeLive.cs.txt  13db0c13aa959ccdee3a0a318da5003d4fc1970fd275d4c5a70b87f00c540237
- Reports/tree-stereo-support-20261221/verify.py  ae7f43cb14df7d7da2c0855ad75985cc14f45c8d4de3ffd1e7643fd83b2163eb
- Reports/tree-stereo-support-20261221/willow.cs.txt  5811c88cc2811d319555297c7cb39b0905c36328da93ebede06021aec810c1a5
