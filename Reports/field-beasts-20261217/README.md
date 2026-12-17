# 第二十二批 · 青铜兽

基于 mr/jc a9645fc31ef35ba26d3c177961416a920af35f00。Commons 117 条元数据，38 张候选，3,003,511 字节。16 张入选，22 张 HOLD。核对缩略图、入选原图和[回绘](../statue-beast-20261217/review.jpg)。[清单](../../TrainingData/statue-beast-20261217.json) 记录来源、像素框与分类。[增量](../statue-beast-20261217/statue-beast.zip) 含逐图署名及许可。逐图核对来源分类成员 ID，青铜材质依据 Commons 分类，未经实物鉴定。照片许可不代表雕塑权利已独立核清。

|BronzeBeast|新增图|新增框|累计图|累计框|来源组|
|---|---:|---:|---:|---:|---:|
|训练|9|10|15|16|15|
|验证|4|4|6|6|6|
|测试|3|4|6|7|6|

双狮两张均分开标出可见部分。动物不含底座和人物。排除马德里同地双狮 118178881、161962057，鹿像 3195523、28489301 和 Arlington 局部 3892389。两处造型相近的卧鹿均在训练组。与[旧户外标注](../statue-outdoor-20261217/review.jpg)及历史记录对照，10 张缺 GPS，跨站同物和翻铸件仍需人工确认。建议复审远处遮挡、抽象造型与混合材质。

累计 760 候选，530 HOLD，230 已标。延续隔离 geo-6153245，联合包 229 对（训练 110、验证 56、测试 63），228 来源组，266 框，38 背景。第二十一批 213 对未改。638 条历史记录比对未见新增重复、近似或已知作者交叉。16 张各做空标签、重复整份标签、首类改为 Statue 三种错误输入，共 48 次均拒绝。

运行 Tools/prepare_field_labels_20261217.py --beasts --portable 新文件.zip 和 Tools/audit_field_profiles_20261217.py --beasts。见 [coverage.json](coverage.json)。ADB 设备列表为空。未采集新 PICO 双目数据、未训练或部署。

本机 .codex-tmp/yolo-training/field-beasts-20261217.zip 回读 489 文件，SHA256 528881684241340bfd143af82eceabb1b80d4d7ccd786782816cef9a8ba14106。远端提供增量与索引。

- TrainingData/statue-beast-20261217.json  d4b5a2cdde6753bdd5ea6ef19281264164e3ef9207a1802a9239185fa25eeef6
- Reports/statue-beast-20261217/statue-beast.zip  3bda7c471f5fd3c8924a32d6a4a86668d95d30953e66e3d1d66a39697243d4fc
- Reports/statue-beast-20261217/review.jpg  7ce46ac7f11ad2fa7c0653111153670c3402d97bade2ac7bd45f31ab94250c22
- Tools/prepare_field_labels_20261217.py  b64b027afd92330c2328d7b8733c8c1f0ee3314509ad1c5c6bdb46a4a973ef09
- Tools/audit_field_profiles_20261217.py  f3261877bcfed76aed72de601915ee72d09841f671ab5a8bfabf7b863fca94e0
- Reports/field-beasts-20261217/index.json  b391bab249c55663afeecdebdb6137fb979b87300ca4ca9cdbef644d6c0c8a32
- Reports/field-beasts-20261217/history.json  c719291e05cbd0f8b1c089cfa0e5b59d255910fed765c2f1427c111d79b5d41a
- Reports/field-beasts-20261217/coverage.json  5ce723a4f24232abe763de09846638bf313216dafe2d41754cc4ebcb83616019
