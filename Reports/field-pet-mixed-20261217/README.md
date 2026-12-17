# 第二十四批 · 猫狗同框与室内遮挡

基于 mr/jc 1e06e81c368d6615053df66063c6f084350c4fe5。2026-12-17 23:24 +08。

从 Wikimedia Commons 的 Cats and dogs、Cats on beds 选取 26 张，查看原图并给 25 张标注 29 个猫框和 13 个狗框。其中 13 张猫狗同框，包含隔窗、低照度和互相遮挡。家庭合影留在待审区，未收录该图。[增量包](../pet-mixed-20261217/pet-mixed.zip) 含图、标签及 ATTRIBUTION.txt。各原图及[加框缩略图](../pet-mixed-20261217/review.jpg)分别沿用[清单](../../TrainingData/pet-mixed-20261217.json)中的来源许可。绿框猫、黄框狗。13 个个体标记粉色鼻尖和青色双眼，顺序按屏幕左右，其他个体留空。仅作单目像素参考。

仅增加训练图。宠物训练集现有 35 张，猫 34 框、狗 17 框。验证与测试各 8 张未变。新增 25 个来源组中 23 张缺 GPS，无法证明地点完全独立。638 条历史记录未发现新增重复或已知作者交叉。

## 核查

- 查看全部入选图及回绘，25 张逐一拒绝空标、重复标签和越界类别共 75 次。13 组参考点逐一拒绝缺点、左右颠倒、鼻尖越界共 39 次。
- Tools/prepare_field_labels_20261217.py 和 Tools/audit_field_profiles_20261217.py 增加 --pet-mixed。合并 pet/sources/face-points.json，读回验证与新旧清单并集一致。上批 --room-test 索引可复现，238 对图和标签字节一致。
- 累计 832 候选、568 待审、264 对已标，保持隔离 geo-6153245，纳入 263 对（135/56/72），262 来源组，335 框，38 背景。详见 [覆盖统计](coverage.json) 和 [历史核对](history.json)。本机 .codex-tmp/yolo-training/field-pet-mixed-20261217.zip 回读 559 文件，SHA256 a3daaa936279091546865f0c9112f60078868961b893f9f9d3a0f5ed4308d593。未训练，未做 PICO 真机验证。

## SHA256

- TrainingData/pet-mixed-20261217.json  f486d05aa47ddc3cfb534847da95fb02ea20b3a577840d830a79680fa7772a9f
- Reports/pet-mixed-20261217/pet-mixed.zip  57ef8aa6aeb20b5be801c5aa89567313c8e09e48cc134d040b7498e32c9f9d7e
- Reports/pet-mixed-20261217/review.jpg  06129fe509314c1283fe584edf5ca6b77562f4f3af8372cd1c57b03ba9658150
- Tools/prepare_field_labels_20261217.py  5498a625d2261b600987ca7fbe49b952966ab440087e2a8563f76343706deb28
- Tools/audit_field_profiles_20261217.py  11e736487b1e89dfe5777754e7889da1afd4878d1f47e26af94e25fb9338a411
- Reports/field-pet-mixed-20261217/index.json  ad4da628d49cf0f2c8b44553faac50f9d5ff2b9aac1198b0c43e196ebf8d692f
- Reports/field-pet-mixed-20261217/history.json  d6ec9bcc2bf55179f34a778eecb0de18dd7fc84ab0041e01d26b67c7b0f2e8ce
- Reports/field-pet-mixed-20261217/coverage.json  c921e29311c29025e46e2375f09f77e268bc202d950bdbbbb9ac80996c0ff701
