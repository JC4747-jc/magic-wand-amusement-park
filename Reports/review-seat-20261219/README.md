# 遮挡椅与盆栽联合复核

2026-12-19 14:55 +08。父提交 09ae7c367e247a4949d2082a4083c38ae6374041，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。承接 [713 条复核记录](../review-linked-20261219/README.md) 与 [遮挡椅补标](../occluded-seat-20261219/README.md)。

本机打开 .codex-tmp/yolo-training/six-review-seat-721.html。旧页面的本地判断可导出 JSON 后在新版导入。默认筛选新增 8 条，家具 3 条、盆栽 5 条，来自 6 张照片共 18 框。全页 718 张照片 721 条记录。厨房和办公室可点击“同图”分别判断家具与盆栽。新增全部 held，另 8 张隔离，不生成空标签。groups.json 覆盖最近三批 39 图，其中 22 张隔离，17 图对应 20 条候选。reserved_sources() 比对 832 张来源图，独立盲审 92 图只用于程序排重。

依赖已核对的本机图片、Python 和旧页。运行 python Tools/review_seat.py 生成页面，附加导出文件路径可检查回传。用项目 Playwright 和 Edge 运行 node Tools/test_review_seat.cjs，再运行 python Tools/check_review_seat.py。页面 SHA256 为 290acd60a3669bbe31f0eaeb19d70e04f6f9ce350922f0657e132dbe0c46e20f。

已验证原有行保持一致、新增图像尺寸和 SVG 框、筛选数量、同图切换、判断与备注隔离、旧页导入、新页导出和刷新。已查看厨房两幅本地截图。模拟回传合并 713 加 8 条，拒绝旧版伪增记录、交换标签、两组同图拆分和缺项。模拟结果不计入独立复核。无原图、用户记录或权重上传。本次未训练、未进行设备测试。

## SHA256

- Tools/review_seat.py  acf397d2e872a9b9013834bf7e7c4f3d9edc22120b2dfafea71f26cca6d10542
- Tools/check_review_seat.py  620e315261203d0faf1f89b1c5ed1a546237b03497b229ecc03141e37d3af7ca
- Tools/test_review_seat.cjs  0729fa4c6f9f0d941fb4666a6e98e2b4f703b7d53bd782031c2f693527a70c56
- Reports/review-seat-20261219/groups.json  5c6f8fc895ab087fe63eb4f2387f699fdfb3da597dce7e7926ce62eae90ec09b
- Reports/review-seat-20261219/checks.json  7975ea2c62ced22c76a1cedeac6f32f131306f4472502f703f340e2d4a41a961
