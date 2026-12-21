# 小树漏检与双目定位 · 18 对已看过的实拍图

源 mr/jc dc7f7e7180ca519aed5b28f8eef0f8e4982e4159。2026-12-21，在 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 地面阶段一两批各 9 对不同图像上诊断。CC BY 4.0，[校正与缩放](../public-tree-miti360-pilot-20261122/README.md)。每张只标一棵前景树。复用[第一批 640 结果](../tree-miti-distance-20261221/README.md)，新增 495 次 CUDA 推理。5 组权重、6 档输入，共 540 次。未训练，未使用项目独立测试。生产 tree.weights 仍空。

模型只预测 Tree，NMS 0.7，最多 8 框。输入尺寸只改变推理缩放，原始左图仍为 640×480。按接收器置信度 0.5、边界和最小尺寸过滤，175 个框送入源提交的 C# StereoPatchMatcher。按翻转编码时的像素约定、原相机标定和 0.20–3.00 米门槛计算，单帧不代表可持续跟踪。表中每格为与标注 IoU ≥ 0.5 的图数 / 其中至少一个匹配框通过定位的图数，分母均为 18。

|模型|416|512|640|800|960|1280|
|---|---|---|---|---|---|---|
|candidate|1/0|1/0|1/1|3/2|6/3|5/0|
|confusers|0/0|0/0|0/0|2/1|4/1|3/0|
|prior|2/1|2/1|2/1|3/1|6/0|7/3|
|r2|0/0|0/0|0/0|1/0|4/2|4/1|
|oiv7|2/1|4/2|3/1|1/0|0/0|0/0|

## 逐图核查

- 已查看第一批 2、3、5 图。candidate 960 在圆柏和草丛遮挡的橄榄树上分别估计 1.645 和 1.943 米。第 5 图右偏框也通过距离检查，但 IoU 仅 0.166，不能记为命中。其他树未穷尽标注，未匹配不能直接计为误报。第二批仅第 2 图定位命中，估计 2.997 米，接近上限。
- 唯二的双定位框出现在第一批第 2 图的 prior 416 和 640。两框均覆盖同一圆柏，互相 IoU 为 0.663 和 0.646，深度差 1.97 和 2.67 厘米。没有两棵不同近树的点选证据。
- 下一步用实际 PICF 编码复核 candidate 960 在第 3 图的稳定性，并检查第 5 图偏框。不能从本次离线结果推定 Unity 手势或 PICO 通过。

## 证据

[结果](results.json)记录输入来源摘要、逐框输出、门槛和重复定位。第一批使用 pilot.py.txt 所存版本。第二批第一次因工作进程可用内存低于 6 GiB 停止，等待余量回升再运行 confirm-2。新增两次成功运行可用内存最低采样分别 4.900、4.885 GiB。原始回包和权重仅在本机。复查时在 .codex-tmp/tree-miti-scale-20261221 下还原三个 .txt 对应的 .NET 文件，取源提交 Assets/Scripts/Perception/Stereo/StereoPatchMatcher.cs 原文件，使用 .NET 11 Release 编译 Probe，再从项目根执行 verify.py。

## SHA256

- Tools/compare_tree_miti_scale.py  4a4bcd766b58cef0f91ec268ce8143b5c5c8b4976478bb3a7d19d34237d8385a
- Tools/compare_tree_miti_scale_bounded.ps1  e60517ab486adc7d4c5d64a59468f92d5575e0517cb2c24a9007cfad4a07da08
- Reports/tree-miti-scale-20261221/confirm.json  0c1394346089c571db545ad5cfc9f6e5abcab9632fa796d428d702713285b95c
- Reports/tree-miti-scale-20261221/pilot.py.txt  ef2bd11ed00ec0791e0b09187379ebefe326f56e2a5c992e7da1e1f3ee5fcce8
- Reports/tree-miti-scale-20261221/verify.py  891dc126ba8315a5a147d31e892ca85cd941bbdeba8c8816c4c01c08a7e63bb8
- Reports/tree-miti-scale-20261221/Program.cs.txt  af934538400119b647a988244f3e03e1e78b7401db0403cb7b16b02b687c9236
- Reports/tree-miti-scale-20261221/Probe.csproj.txt  e170eb7256039ec6f19fac660a8cd3f30ad430174e6c92e36165ea9efd57e663
- Reports/tree-miti-scale-20261221/NuGet.Config.txt  e497501960554d323eef45860c14474958accd1ae7f3ae6f95b10e4c1d340401
- Reports/tree-miti-scale-20261221/results.json  d5cb4e6555df6009c6f578f44a5045fe24cf7ed84d3c9b5256055ec536426cc3
