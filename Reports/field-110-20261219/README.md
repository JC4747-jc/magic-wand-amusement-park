# 三批现场候选标注对照

2026-12-19 17:58 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 760a8204836eba9e17aeb14bb0dfd28f6bc840db。仅读元数据和标签。未读取隔离图片、推理或变更训练数据，没有真实回执。

92、12、6 张三批共 110 个不同图片摘要。原标注 96 张有框、10 张空标、4 张未标。12 类 248 框，其中沙发 12 张 16 框。逐张核对新增 6 图尺寸、标签摘要、类别及 7 框像素坐标，未命中既有开发来源及队列内精确冲突。移除新增统计后，与旧版 coverage.json（8543f74b84249e25b0d12de5bcb2c1bff44d05c94145a98f084d26b4c9504888）内容一致。元数据查重不能证明拍摄地点独立。

从仓库根运行 python -B Tools/field_coverage.py。实际导出文件 blind-review.json、field-blind-review.json、room-extra-blind-review.json 可任意顺序传入，每批一次。单次报告只包含当次输入，合并时需同时传入对应文件。结果写到本地 .codex-tmp/yolo-training/adjudication-摘要前16位.json。暂缓项保留提交框，原无标签的答复单列，坐标或类别差异进入仲裁。回执结构和内容比对不能证明复核人独立，不自动批准。

python -B Tools/test_field_coverage.py -v 三组测试通过。临时合成答复覆盖三批的八种提交组合、沙发坐标差异、跨类拒绝、重复批次、缺图、重复字段和暂缓保留，不留作验收证据。

## SHA256

- Tools/field_coverage.py  80bb7447c7746129e50aa9155769122fba1eed8adb772df5c20c63619b530324
- Tools/test_field_coverage.py  fa3073b6e8f9bf3377a83b1a16cb79225323863bdb8b320ffc9076afbda02e37
- Reports/field-110-20261219/coverage.json  31590d53a64a0c245fa69b56cac2981a5efee611b5abf496828a2e6f520c5d54
