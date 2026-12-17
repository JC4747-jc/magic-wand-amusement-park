# 第十九批 · 盆栽测试背景

来源 mr/jc 2bcff24fcb2540b63109ba842bfd2cdc7d0e3e76。Commons Flowers in vases 取 6 张实拍，逐图检查，3 张剪枝插花只作 PottedPlant 测试负例，3 张有容器遮挡或可能含盆花的继续 HOLD。增量含 ATTRIBUTION.txt，许可逐图见清单。[回读图](../plant-negative-20261217/review.jpg)

累计 640 候选，451 HOLD，189 已标。延续隔离 geo-6153245，联合包 188 对（训练 84、验证 47、测试 57），187 来源组，208 框，38 张背景。第十八批 185 对原样保留。638 条历史记录比对未见新增重复、近似或已知作者交叉。9 次错误背景类别范围均拒绝。

运行 Tools/prepare_field_labels_20261217.py --plant-background --portable 新文件.zip，Tools/audit_field_profiles_20261217.py --plant-background。七套配置对应八案例，13 类每组均有正例，每套每组至少一张背景图。仅核验标注及配置覆盖。样本量有限，树木、虫类、雕塑默认权重空缺，火机 v6 原始资料仍缺，PICO 标定双目待采。未训练或通过部署验收。

本机 .codex-tmp/yolo-training/field-nineteen-20261217.zip 回读 404 文件，SHA256 828e7aceb508e145d31deaad97193b2a6389424da77dc7bc6df46b256fa4045c。远端提供增量与索引。

- TrainingData/plant-negative-20261217.json  f54257affb8a7b74d1f194e97f919c90df759ba3ec9d1f010b315ab2388dd75a
- Reports/plant-negative-20261217/plant-negative.zip  d5382c98fdd49a7412203076c16f3346293038d1b0268c115782d64678c8f57b
- Reports/plant-negative-20261217/review.jpg  9796df48fd63fe2dec7de5f470aed07a6e8e349e154cf7fb15c8905f67d582e5
- Tools/prepare_field_labels_20261217.py  9e5adfc609c77857ae9ffdbc290d78f692f014f3285598e0f7b8e0455a0e6f87
- Tools/audit_field_profiles_20261217.py  cd6a1d56cce3aa4497ee4e232717661cef5e587f712f6abf79e0ee6a367d39c0
- Reports/field-nineteen-20261217/index.json  5e1faf537bcfad5fb3869c8ca4160e5815734e5824db9000ecdf9add44480c05
- Reports/field-nineteen-20261217/history.json  92133892e6d6645b764b441963c3760e8dbe09c641fdec3b602e07b31ab3fd47
- Reports/field-nineteen-20261217/coverage.json  cb8e38c80b0f7fcc08e003ce4c0fcdeb13d65cb166c7a26d8c0f67f1dd16e04b
