# 远景整树 · 2026-12-18

基于 mr/jc 39c7c1f57b8856746a2f9e448764133b963dd663 和合并包 59f51ba330ef0d8ead9525b2d43e27a200a6161c799652b86ed6abcdd8ca774a。复核 tree-context-20261217 中暂缓的 Geograph 照片，保留旧清单，以下四项以新清单为准。原 JPEG、来源页已用旧 SHA256 核对。照片及[标框预览](../tree-far-20261218/review.jpg)沿用 [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/)，增量包附署名。

- [Robert Eva](https://www.geograph.org.uk/photo/5292347) 海堤前树及远树，2 框。放大查看后标入右侧 15×14 像素小树，二审重点，后方密集林不拆分。
- [Graham Hogg](https://www.geograph.org.uk/photo/6477524) 公园单株，排除上方未见主干的枝叶。
- [Derek Harper](https://www.geograph.org.uk/photo/4442089) 田野远树，和历史石像 geograph-2281500 同作者，两张仅留训练组。
- [Jim Smillie](https://www.geograph.org.uk/photo/8237866) 农田整树，验证组。与 tree-*-2026121?.json 中可获取坐标的其他 17 条记录最近约 143 km，不保证缺坐标的记录独立。

已看原图与回绘。运行 python Tools/extend_tree_far_20261218.py 校验来源与文件哈希、分组、5 框像素坐标、16 次错误标签拒绝及 1498 项回读，另查 CRC。正向和水平镜像 dHash 最近 15。输出本地 .codex-tmp/yolo-training/seven-tree-far-20261218.zip SHA256 92496673b75d2e9dacd4a214a63ddaf0712009af0c947434da46d2854842b676，远端仅增量、清单、脚本与报告。

七套 726 对（515/108/103），854 框、117 背景，94 张继续隔离。整树训练/验证/测试 36/8/8 张，36/6/6 框。Tools/audit_box_scale_20261218.py 按长边 640 统计面积小于 32² 的整树框仅 1/0/0。未训练，未独立二审，未作 PICO 验收。

## 文件 SHA256

- Reports/seven-tree-far-20261218/scale.csv  bcccf3aeff07ae7535d08e450de2dd3b915534bf4c9e0d9c10f79330dd33889a
- TrainingData/tree-far-20261218.json  4b8fb139b23a0147533150e8bda54aeb79713dab4491904c577db6ff8b859f8c
- Reports/tree-far-20261218/tree-far.zip  b0d5ece0a6164472ac8bf51f2561c93273e7508a82eb8650e1bcfa6de58d89b4
- Reports/tree-far-20261218/review.jpg  f89b2d24d0443a53a227aa122fbb4f8092800e5223441c50a5fdcef6e8c8a8d9
- Tools/extend_tree_far_20261218.py  00965edeb700b3d84d1b495b18bd80bead10f59141a3a762654323f1596ff219
- Reports/seven-tree-far-20261218/index.json  a21eb9290715dc5b245201413a4336f154cc914d310578af62a17781e35dd13d
