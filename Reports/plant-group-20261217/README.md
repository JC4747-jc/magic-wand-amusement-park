# 盆栽开发验证组 · 2026-12-17

基于 mr/jc 的 79351b89f568fbbcedcb861a4448c035c7b3a8a5。逐图检查 19 张 iNaturalist 植物照片和 13 张 Open Images validation 照片，后者新增 5 张完整盆栽。27 张局部、遮挡或语义不明的照片只登记 HOLD。原 3 张图的划分与标签哈希已保留。

[合并包](plants.zip) 解压后使用 data.yaml，单类 0 PottedPlant。训练 4 张，开发验证 2 张，测试 2 张。近景多肉的源框仅包围植株，已扩至盆底。另一个验证目标位于室内远处。8 张均为不同 Flickr 作者组，dHash 两两距离大于 5。已回读全部图片及标签，核对 SHA256、归一化框反算及 [叠框图](review.jpg)。8 张图片的 CC BY 2.0 归属和原始页面见包内 ATTRIBUTION.txt，预览经缩放并添加标注。

[清单](../../TrainingData/plant-group-20261217.json) 含采集记录哈希、照片来源和审核划分。ZIP SHA256 为 4f31e8c136f077695ff66c2992b50120d6ff55ee295d014bfe58659492175560。样本仅供开发，尚缺 PICO 实拍和不同距离的覆盖，未训练或部署。
