# 第二十批 · 家具多目标标注与来源分布

来源 mr/jc d0d982b658e5c232e84e8bd86ed6bdfc20b01d43。Commons 174 条元数据，38 张实拍候选，1,967,895 字节。与 room-context 重复的待审图 25722432 在合并时被拒绝，去掉该重复项后新增 37 张。14 张入选，23 张待审。历史陈设、室外家具和酒店卧室与 PICO 近距实拍存在差异。上下铺、遮挡和来源不明确的照片未作负例。

[清单](../../TrainingData/room-more-20261217.json) · [增量及逐图署名](../room-more-20261217/room-more.zip) · [回绘](../room-more-20261217/review.jpg)。已逐张查看入选原图和回绘。椅子绿、沙发黄、床粉、餐桌蓝。仍需独立复审截断和遮挡。

|增量|图|椅子|沙发|床|餐桌|
|---|---:|---:|---:|---:|---:|
|训练|10|10|2|7|2|
|验证|3|2|1|1|1|
|测试|1|1|0|1|0|

累计 677 候选，474 HOLD，203 已标。延续隔离 geo-6153245，联合包 202 对（训练 94、验证 50、测试 58），201 来源组，236 框，38 张背景。第十九批 188 对原样保留。638 条历史记录比对未见新增重复、近似或已知作者交叉。14 张各做空标签、重复整份标签、非法首类三种错误输入，共 42 次均拒绝。

运行 Tools/prepare_field_labels_20261217.py --room-more --portable 新文件.zip，Tools/audit_field_profiles_20261217.py --room-more。见 [coverage.json](coverage.json) 的 class_support，各类分列照片、来源组和框数。训练椅子 24 框来自 7 组，雕像 Statue 仅 3 组，优先补后者。来源组按元数据划分，无法保证不同实物。未训练、未验证部署，PICO 标定双目仍待采。

本机 .codex-tmp/yolo-training/field-twenty-20261217.zip 回读 433 文件，SHA256 fbdec385734aa866a4730daa22a9ca67ca39824b26df69ce127ef748c9f74ec1。远端提供增量与索引。

- TrainingData/room-more-20261217.json  7e4d56791f76e729086260d43d89bcd14f956de0db8c0994c9eeaf1cfc6f17da
- Reports/room-more-20261217/room-more.zip  601ac4575adbe55fbed49e7c6dd4f58c80446aa8ff7296a88c8f72d0e3214248
- Reports/room-more-20261217/review.jpg  9330adc0ffe826c76ddbf9970ee2f7f2ce7de53ae3e419aa64f8d900a6d4a048
- Tools/prepare_field_labels_20261217.py  c6e2f95b0996c6c5756c82a62c3551ecd9ca814c99a6aec319a63fb7e8facd78
- Tools/audit_field_profiles_20261217.py  959b487ec2594865dd5f35c15cde2500e376ada2e253f37e20f88831db18e5b0
- Reports/field-twenty-20261217/index.json  ba6b46c6199d3039592dd1258e0dc88b28fee0880447f30871d023719b2db707
- Reports/field-twenty-20261217/history.json  5a9e34bf169eef71990e741570147faba40a7daf682422083b8b8d337ba7e58b
- Reports/field-twenty-20261217/coverage.json  43ad2d79d36549da474efcc7b4e218142f7259503fe8c83df9bd775d92040de2
