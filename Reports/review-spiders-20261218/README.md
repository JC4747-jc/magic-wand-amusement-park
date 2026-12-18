# 蜘蛛足端与小目标复核

2026-12-18 10:09 +08，来源 mr/jc 32a7f2be7fd923323829c87ea3494f75a235b682，本机 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。沿用[餐厅页](../review-dining-r1-20261218/README.md)、[两框提案与历史核查](../bugs-pair-20261218/README.md)和[来源复算](../bugs-lineage-20261218/README.md)。只变更开发复核入口，没有对独立盲审图进行查看或推理。

- 747009561 在旧 653 页有记录，餐厅版缺失。按相机帧和提案摘要恢复两框，已查看帧和放大截图。上下两只足部交叠，仍能分辨各自躯干，保持未分组。未复用旧独立性结论作为新增来源的审批。
- 初审 117 按照片号 761659287 定位。已看拍摄原图、640×480 相机帧和放大截图，右下灰色投影与足端不清晰。保留原框 [333,151,365,193]，要求重新核对。开发页的 10 个短边小于 48 像素的训练目标及双蜘蛛支持局部放大，切图恢复全图。

在本机已有缓存运行 python -B Tools/review_spiders.py，打开 .codex-tmp/yolo-training/six-review-spiders.html。--migrate 旧文件 新路径 可另存上一版未受影响条目，普通参数可传复核 JSON 校验。保留旧页和原件。新增项没有真实回执。

依次运行 node Tools/test_spider_review.cjs（Edge、Playwright）及 python -B Tools/check_review_spiders.py。检查 12 次放大、筛选、原图链接显示及本地解码，截图在同目录 spider-review-0.png 和 spider-review-1.png。685 张历史标注和分组未变。合成回执保留 684 项，重新核对两项后能合并 686 项，拒绝三种旧版或标签错配。binding.json 和 checks.json 仅用于开发审查，不授权训练或发布模型。

## SHA256

- Tools/review_spiders.py  92db7acbeac888486b56c1a030ebf29b268aea7967b7c22e34e936e041e003e7
- Tools/check_review_spiders.py  695b5d983728c2b5bf75bd27f0675dd6ce8e4d68d358bbc0d4520fe92f5a83bf
- Tools/test_spider_review.cjs  02d3a681e58c11744e9f60ff4a9e467b77cedaca5e3b158be4ca4a2d01d2cb14
- Reports/review-spiders-20261218/binding.json  5fefb20ee0c714c86be6ffcf11c7832ccb1f80236849017aad42423e419b23b3
- Reports/review-spiders-20261218/checks.json  1cda5d8f4f217c50fddb86ea216cc173016e4b10fd2316a7a140b09efbe1f39f
