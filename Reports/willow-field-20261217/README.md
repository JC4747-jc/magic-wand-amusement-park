# 垂柳整株标注增量 · 2026-12-17

36 张 Geograph 照片逐张看图筛选。保留 2 张可辨认树冠及树干落地点的实拍，按 0 Tree 框整株。34 张因树冠截断、树基不清、树木重叠、石刻或倒木等留出，不作负例。每张来源页、作者、授权、哈希和审核结果见[清单](../../TrainingData/willow-field-20261217.json)。

- 训练候选 [Haddon · Jonathan Thacker](https://www.geograph.org.uk/photo/7459383)，有电杆穿过树冠。该作者的旧图 commons-157351839 和 geo-4502636 均为 HOLD，未出现在旧 v1 划分的 records 中。该作者仅用于训练候选。
- 测试留出 [Stonehouse · Jaggery](https://www.geograph.org.uk/photo/6708593)，落叶期浅色天空下的细枝。作者与旧审核及当日整株组无重叠。单张照片不能证明跨场景泛化。

[增量包](willow-field.zip)仅含新增原图、YOLO 标签及 ATTRIBUTION.txt。与[前七张](../tree-context-20261217/README.md)合用时按目录合并 train、test 的 images 和 labels，保留原 valid 及两份独立署名。合计 5 train、1 valid、3 test，本批没有新增验证样本。原图及[加框缩略图](review.jpg)按 [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) 共享。

已回读 9 对图签并检查 SHA256 和归一化边界。新增两框回算至原像素坐标并查看叠图。对照 v4、前七张和本批已收图的 dHash 距离均大于 5，未排除所有同树异角度。未训练、未做真机验证，单目照片无法证明 3 米内双目定位。

- 父提交 6dc7e6a709630f8fa377ac049a43a9536e5af1b9
- 清单 SHA256 b8451f8d8bcfd23d28f1b1b9b3d01ea1aeb81bdf951a8f76a4a9890fd3943cf8
- 增量包 SHA256 9eee0998032fc7a0a701f2c3ac9cf35a7e2d709b92e2cb9b14d3860e37c33543
