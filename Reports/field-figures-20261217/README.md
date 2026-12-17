# 第二十一批 · 人物雕像

基于 mr/jc 76d1d7f2a431c17ce66c2ba28a227af0bdda7f7f。Commons 160 条元数据，45 张候选，4,238,121 字节。筛选 11 张不同来源，34 张保留 HOLD，包括浮雕、石兽、摄影归属不清和密集群像。已看候选缩略图、入选原图和[回绘](../statue-figure-20261217/review.jpg)。[清单](../../TrainingData/statue-figure-20261217.json) 记录每图来源与像素框。[增量](../statue-figure-20261217/statue-figure.zip) 含逐图署名和许可。材质依据来源分类，照片许可不代表雕塑权利已独立核清。

|Statue|新增图|新增框|累计图|累计框|来源组|
|---|---:|---:|---:|---:|---:|
|训练|7|8|11|12|10|
|验证|2|2|4|4|4|
|测试|2|2|4|4|4|

排除独立底座，计入人物手持物和连体雕刻。Villa Emo 两个实例，远处目标仅 14 × 43 像素，建议独立复审。对照本机 .codex-tmp/yolo-training/statue-places-20261217/old.jpg 的 76 张旧图和[第十四批](../statue-places-20261217/review.jpg) 4 张，未发现明显同像异角。5 张无 GPS，来源组和肉眼比对不能证明实物唯一性。新增照片以海外馆藏、宗教和户外雕像为主，仍缺 PICO 近距双目。

累计 722 候选，508 HOLD，214 已标。延续隔离 geo-6153245，联合包 213 对（训练 101、验证 52、测试 60），212 来源组，248 框，38 背景。第二十批 202 对未改。638 条历史记录比对未见新增重复、近似或已知作者交叉。11 张各做空标签、重复整份标签、非法首类三种错误输入，共 33 次均拒绝。

运行 Tools/prepare_field_labels_20261217.py --figures --portable 新文件.zip 和 Tools/audit_field_profiles_20261217.py --figures。见 [coverage.json](coverage.json)。未训练、未通过部署验收。

本机 .codex-tmp/yolo-training/field-figures-20261217.zip 回读 456 文件，SHA256 8816a63f08388633177ee3674ec198ab77ad4fdcb7723d2b84d0bdf4f07b483d。远端提供增量与索引。

- TrainingData/statue-figure-20261217.json  0cf5eb4cf7e681c8be35e8299cd0167c30fd94f025707af630b95e396c241da6
- Reports/statue-figure-20261217/statue-figure.zip  be215f31f416ccd4ec3b4a59fe8363a0e302892d31405771c186b1ecaa264080
- Reports/statue-figure-20261217/review.jpg  11945b1d8d292e5e9a2d274e507b94ac8c08674ed4c8b5cbd64eb371a911d49a
- Tools/prepare_field_labels_20261217.py  656e3e651ed27b362e35d4f2b29a4dfa9394ae09e851a816635cdf08908fb5d5
- Tools/audit_field_profiles_20261217.py  aa33f55d46b54da216e9058596cd4334b65310eeeeeb45a65a589ccdb88486a8
- Reports/field-figures-20261217/index.json  f051db6c9d28784a6f189ee137d8667a03466615923fcea3ba2d0be39a039241
- Reports/field-figures-20261217/history.json  d1f3d2894d9368c55c3a92b8d40b16b6f8540fe8cbce4c27f3ebf50073c6c8f2
- Reports/field-figures-20261217/coverage.json  ab2f6ade7e6ae3d26c4d33ff5376d27f12de5fabb0d9f3e3fa04f0efb3e3b7bd
