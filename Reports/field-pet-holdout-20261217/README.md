# 第二十五批 · 猫狗同框验证与测试

基于 mr/jc 37fab0a8ac180d0737697b1181e940b9abeb3031。2026-12-17 23:29 +08。

Wikimedia Commons 的 Cats and dogs 分类排除上批已查询编号后核查 44 条元数据，下载 19 张共 1,215,345 字节。逐一查看原图，3 张动物过小或遮挡后数量不清的照片待审。16 张入选照片各有独立来源账号，按入选顺序交替放入 valid、test。15 张缺 GPS，不能确认地点独立。

|划分|新增图片|猫框|狗框|合并后宠物图|
|---|---:|---:|---:|---:|
|训练|0|0|0|35|
|验证|8|12|10|16|
|测试|8|11|9|16|

[增量 ZIP](../pet-holdout-20261217/pet-holdout.zip) 包含图片、检测标签和 ATTRIBUTION.txt。[清单](../../TrainingData/pet-holdout-20261217.json) 保存许可、作者、审核理由、像素框和可辨认的 12 组单目参考点。已查看[回绘](../pet-holdout-20261217/review.jpg)，绿框猫、黄框狗、粉点鼻尖、青点双眼。各加框缩略图沿用对应来源许可。对围墙后、窗外及阳台遮挡的个体只框可见部分。测试集留给最终评价，调参只使用验证集。

## 复核范围

- Tools/prepare_field_labels_20261217.py 和 Tools/audit_field_profiles_20261217.py 使用 --pet-holdout。要求新增每图含 Cat 与 Dog 两类且不能进入 train。--pet-mixed 的[上批索引](../field-pet-mixed-20261217/index.json)可复现，原有 263 对图和标签逐字节一致，参考点合并结果与两版并集一致。
- 16 张逐一拒绝空标、重复框与非法类别共 48 次。12 组三点拒绝缺点、左右互换和越界共 36 次。[638 条历史记录](history.json)核对未发现新增重复或已知作者交叉。
- [覆盖统计](coverage.json)共 851 候选、571 待审、280 对已标。保持隔离 geo-6153245，纳入 279 对（135/64/80），278 来源组，377 框，38 背景。本机 .codex-tmp/yolo-training/field-pet-holdout-20261217.zip 回读 592 文件，SHA256 b52ae17ea32cbef7a907840ef677a8449b34654f290bc3f417eb52fd1af33ea4。未训练，未验证模型或 PICO。

## SHA256

- TrainingData/pet-holdout-20261217.json  8c51505929d06e7184afa59c899ecc5af81c0106a7e5bc8fc612e479ab628822
- Reports/pet-holdout-20261217/pet-holdout.zip  81121731fe7e1724d2c98d6e32c4fec17e89d9ed8b9b50da80cbed201fa56c21
- Reports/pet-holdout-20261217/review.jpg  fbd05cb924f3cc874102692982e98c44635a5717edf34e7f02dd288cb5981517
- Tools/prepare_field_labels_20261217.py  9ad7c5d37d46e1bf0ac26fd18f1a3972bf9d8d1a284d25c412760cfa4d1f64f8
- Tools/audit_field_profiles_20261217.py  4ee3f6b4c9b022fd78cfa9f3f6fb72029e7bc6119f81827717cfaaf97ea3f6ab
- Reports/field-pet-holdout-20261217/index.json  cd3f504d9c2cc6c3a29acde542a41b3a32febf2a403ddf3be199283df8bfaa08
- Reports/field-pet-holdout-20261217/history.json  2b6defd8008bdb988659513ebc9a8d559d94b7c3f39e6b0f2a6fa9d3c2bef788
- Reports/field-pet-holdout-20261217/coverage.json  f406f80fd1412bc7badda4ce0f4f6c3dd0d2341a13023587f0ad4d6747695bd0
