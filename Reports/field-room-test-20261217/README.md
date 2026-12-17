# 第二十三批 · 沙发和餐桌测试组
基于 mr/jc 72e288551778e37d33be64ee157d43b97728ad97。2026-12-17 23:18 +08。

Wikimedia Commons 46 张中选 9 张独立来源照片，按可见范围标注沙发 5、餐桌 5、椅子 17。已查看入选原图及[回绘](../room-test-20261217/review.jpg)。[增量包](../room-test-20261217/room-test.zip) 内 ATTRIBUTION.txt 逐图给出作者、出处和许可。其余 37 张的保留原因在 [清单](../../TrainingData/room-test-20261217.json)，不作为负样本。6 张缺 GPS，作者分组不能完全排除同地点。

仅加入 test。沙发测试来源由 2 增至 6，餐桌由 2 增至 7。家具组现有 19/11/17 张。对比 638 条历史记录，未发现新增重复或已知作者跨组。空标、重复框、非法类别共 27 次均被拒绝。[上批](../field-beasts-20261217/README.md) 索引可复现，旧包 229 对逐文件一致。

Tools/prepare_field_labels_20261217.py 和 Tools/audit_field_profiles_20261217.py 使用 --room-test。累计 806 候选，567 待审，239 对已标，继续隔离 geo-6153245。合并后 238 对（110/56/72），237 来源组，293 框，38 张背景。七套配置详见 [coverage.json](coverage.json)。本地 .codex-tmp/yolo-training/field-room-test-20261217.zip 回读 508 文件，SHA256 f6194f78875af79ac0460cf726d66ff800071e986dd7d9c27db627e064554010。未训练、未做 PICO 真机验证。

## SHA256

- TrainingData/room-test-20261217.json  08199798503d30cf15913879cf690ebe58ca71353696328b2311d23405dce1b1
- Reports/room-test-20261217/room-test.zip  5be3de2594c03daca986602fc411108c3ee2274752859b6fe2924bf0c2ec8d97
- Reports/room-test-20261217/review.jpg  68704f842c9193f8337b9387eac85330b40fe6bc9464cd9ca4080c99437b0816
- Tools/prepare_field_labels_20261217.py  23c1b83a5274b2ae501078bc4424250bd53827d72884983e445d1e0825361d2a
- Tools/audit_field_profiles_20261217.py  58d2d7ed3e9ef62c13ae0e05276e8a591735f4936d95e229626e855139aad2c4
- Reports/field-room-test-20261217/index.json  d19a3bb4dc3ecf7bee5be4a971718df95658e2efa95ef301bd171a4f2643b8ef
- Reports/field-room-test-20261217/history.json  97c5615b3c5072271aab4daad5cb0450588bb265be983cfddadb6630a472626c
- Reports/field-room-test-20261217/coverage.json  14bc1fafec1490b8bcd4ad387548394ea263c324ccd48a1190e883b34babda8a
