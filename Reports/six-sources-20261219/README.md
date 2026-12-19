# 新增 84 条标注的来源核对和候选修订

2026-12-19 16:06 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 4ee5966644a4437074753e08ed4cb8d7b9d727cd。基于[上次分组](../six-split-20261219/README.md)。仅更新开发提案，旧包保留。

## 逐图核对

sources.json 顺序对应本机 .codex-tmp/neg840.jpg 至 neg845.jpg 的 0–83 号叠框，每张最多 268×199。看过全部缩略图，另放大 47 集市暗处狗、82 立柱旁雪坡树、49 窗台两盆和 75 花束后椅背。原尺寸检查 67 花布沙发和 30 蜘蛛补边帧。67 左桌堆放杂物，无清晰餐饮用途，保持原沙发框，仍需复核。未能凭缩略图排除微小漏标。

- 65 商品合成嵌图 8b1cc95385a22519 和 66 活动桌 927e3a1efe86960a 转为整图排除，减少 15 框。未作为负样本。参见[首次标注](../dining-tree-20261219/README.md)。
- 30 蜘蛛 728420970 在初筛中为 hold。已核验[原图复查](../bug-extremities-20261219/README.md)的图像、帧、补边投影与候选标签。保留候选，仍需独立确认上方足端。
- 84 条中有三组家具与盆栽共用照片。81 张图按本地归档的许可字段统计，CC0 43、CC BY 30、CC BY-SA 8。逐项关联署名、来源页、文件地址与摘要，15 张补边图额外核对原图摘要和内容区域。24 张来自 Open Images，其中 validation 17、test 7，均为本项目已曝光开发材料，不能再用这些照片证明独立评估。没有在线复核授权链或批准媒体再发布。图片不随包上传。

## 结果

候选包仅含按套分目录的标签，依据 proposal.json 的 image 摘要配图，类别索引见[清单](../six-inventory-20261219/index.json)。训练 634 条 741 框，原开发验证 96 条 135 框，暂缓 27 条 125 框。未使用隔离盲图，未训练。运行 python Tools/six_sources.py 和 python Tools/test_six_sources.py，需本机缓存。来源分组、12 类双侧覆盖、730 条读回和旧版差异检查通过。作者缺失、伪许可域名、换帧、换原图、越过补边、错标注摘要和错投影七项反例均拒绝。其余历史记录的许可未在本轮复核。

## SHA256

- Tools/six_sources.py  757d2e6c693c95e1418fab5bacfc93fb44bacfb2c559cdcfeff92953d98416fc
- Tools/test_six_sources.py  833f084a323fc4e7d0e8e1b4541322b3fe6c403134dc6c6b7647e4dbcc8211c9
- Reports/six-sources-20261219/sources.json  9995a951154083d1e052c279932559254baf5e40a4a868370a3be65b54eaee6c
- Reports/six-sources-20261219/checks.json  94fa13a2cd1388c1427f8bdd54fc62f24273238acb0b32b237eefc41f14c3280
- Reports/six-sources-20261219/proposal.json  b0a49637f7bc9f41ae29cf7c77c6271f83b31589149841597348b601345aedca
- Reports/six-sources-20261219/candidate-labels.zip  aa0f80a0ea21e8d30490acfb796e30dd471c1ea33f1f583b8c65a7872beba1de
