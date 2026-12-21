# 衣鱼负例与固定权重检查

2026-12-21 19:06 +08，来源 54a5f440b6453955d90066aa3d63f8510a4be695，本地基线 8359a0cb。iNaturalist 逐照片 CC0，binding.json 和 long-binding.json 保留作者、来源及帧摘要。9 张分属不同观察者，6 张训练候选、3 张开发评估。按每批通过筛选的顺序每三张首张留出，推理前固定。核对历史来源与盲审元数据，比较 262 张开发图的视觉签名。未打开盲审照片。逐帧查看 640×480 补边图，未见蜘蛛或蟑螂。两份标签包只配各自帧，空标签仅适用这两个类别。初标待独立复核。

- 固定 005097ff9b 权重，640 输入，置信度下限 0.399，NMS IoU 0.7。第一批 6 张 Lepisma saccharinum 无框。第二批 3 张长尾衣鱼，训练候选 738851333 白底单只误报两个蟑螂框，0.61347 和 0.60336。其余无框。原 710617067 仍保留开发验证，未纳入训练。开发评估 3 张无框不能证明泛化。
- 根目录依次运行 collect.py、long.py、label.py、label.py --long、verify.py 已通过本地缓存回读。蚰蜒下载失败未入库。长尾衣鱼首次 36 条查询超时，改 10 条与中等图。须使用原始查询缓存，更新查询需要独立目录并重做来源检查。
- run.ps1 改自 Tools/tree_context_bounded.ps1，单进程作业守护。实际运行 silverfish-20261221-r1 和 r2，r2 扩展 probe.py 按后缀选第二批。原脚本与 report.json 位于 .codex-tmp/yolo-training/artifacts/对应运行名，resources.json 位于 Reports/对应运行名。最低采样可用内存分别 6.16、6.098 GiB。未发布照片和模型，未训练或改生产配置。下一步只在训练侧加入纠错负例，对照原正例召回和两组开发误报。

## SHA256

- Reports/silverfish-20261221/collect.py  13581e5734d96457275549891c8326718213fd93e17a3591b6880d5a3304b576
- Reports/silverfish-20261221/long.py  74ce4cd7a4a5ab3147872d83899c2a371786b20e7626dbfaa2edf2225a4c5d0d
- Reports/silverfish-20261221/frames.py  476aa9dd1c79a2a997e12b7280a0362b86145cbc7fe48998aa85700888775cb0
- Reports/silverfish-20261221/label.py  cfa1b8c0dbc8c01d73eca464bd52e2919ef86899e397e8c1ba32deff226d0d27
- Reports/silverfish-20261221/labels.zip  be2248f82c1743648cb141e9aa060efb839c81c1bbb3d2874c0cece404f5af46
- Reports/silverfish-20261221/binding.json  43fc2dbb5a8a0aaeb0b1c8c150865cb1a0080c0e9182f18a03b1e2a04bb2777b
- Reports/silverfish-20261221/long-labels.zip  d0e6079cd3a249a22121880a96a53bd7c6964db0ebbbe4b15b9e600070848dfd
- Reports/silverfish-20261221/long-binding.json  53f971359def59ce8e5eee13797dceb93fd05257b503fa802e930913abacfdc7
- Reports/silverfish-20261221/probe.py  7ee9ab8963842f45f0b970dc043ad1d823f27391adf382cb3fdeabc70b8072fc
- Reports/silverfish-20261221/run.ps1  9c2758977af26632d35124847c414a9f142b4a973b4ff59126f24b5c073e0724
- Reports/silverfish-20261221/verify.py  32394228ab70f007f6b9adaf40778b702a6a4124e3b2201dcd9d946fb69d6f25
- Reports/silverfish-20261221/evidence.json  987612f23cbb2e064c4345114ec7f2bb36043443ba82fe2e078c97841f32fba6
