# 第十八批 · 户外背景与生产类别对照

来源 mr/jc 0c77a924f68197dfc77f17b69e5400b8dd1b60f1。Commons 168 条元数据，44 张候选实拍。逐图筛查后选 13 张，余下 31 张 HOLD。空标签仅对应指定检测任务。已检查原图及回读预览，各图保留原许可，增量包内附 ATTRIBUTION.txt。

|任务|训练 / 验证 / 测试新增背景|容易混淆的对象|
|---|---|---|
|[树木清单](../../TrainingData/tree-negative-20261217.json) · [预览](../tree-negative-20261217/review.jpg) · [增量](../tree-negative-20261217/tree-negative.zip)|3 / 2 / 2|电线杆、木桩、木材、路牌、低矮花篱|
|[雕塑清单](../../TrainingData/statue-negative-20261217.json) · [预览](../statue-negative-20261217/review.jpg) · [增量](../statue-negative-20261217/statue-negative.zip)|2 / 2 / 2|立石、无人物的十字架、方尖碑、岩石|

雕塑背景可能含树，不可直接当作树木负例。树木背景也未按其他类别审核。两组共 39 次错误缺席类别测试均拒绝。与 [638 条历史记录](history.json) 对照，新图未发现作者、像素或文件重复及 dHash 距离 ≤5 的命中，保留既有作者命中。不能据此排除异名或同址来源。

## 八案例与七套配置

运行 `python Tools/audit_field_profiles_20261217.py` 复查 [结果](coverage.json)。案例名称按 HCI 审计人工对照，ParkActor.cs 第 398、409 行将季节树和打人柳放在同一 Tree 场景。脚本调用来源版本 scene_protocol 的 native_class_filter 和 load_profile，核对默认配置、标签顺序、别名与各组正例，记录已配置权重的 Git 内容哈希。13 个标签在训练、验证、测试均有正例，盆栽测试仍缺背景。没有运行权重推理、Unity 或 PICO。

- 火机 lighter 映射 Lighter，使用既有主线权重。
- 房间、盆栽、宠物配置指向通用 yolov8n.pt，仍需真机验证。
- 树木、虫类、雕塑的默认权重为空，load_profile 实测返回 SCENE_NOT_CONFIGURED。不能据此推断其他候选权重的质量。

## 联合回读

运行 `python Tools/prepare_field_labels_20261217.py --outdoor --portable .codex-tmp/yolo-training/field-eighteen-20261217.zip --out .codex-tmp/yolo-training/field-eighteen-20261217`，复现请用未占用路径。[索引](index.json) 共 634 张候选，448 HOLD，186 已标。隔离 geo-6153245 后 185 对（84/47/54），208 框、35 背景、184 来源组。原 172 对和其余非索引文件逐字节一致，--pet 索引未变。回读 397 文件，联合 ZIP SHA256 2fa3fd3b46ea8bb02ddcd65e1b367379f215928129e42062fa63ad14a477e086。

## 输入与产物 SHA256

- TrainingData/tree-negative-20261217.json  339ebf9cce2b58ef5775c69f9b49172da03e1054e7b21d54c319aeab6bc24194
- Reports/tree-negative-20261217/tree-negative.zip  091d4f8a55c001531a4eba44e59204104a78409bb04ffa273a55e9590105b3c5
- Reports/tree-negative-20261217/review.jpg  054442762cdfb70da06632ba071672a641af7de414e39d53b02756b47b0d2acb
- TrainingData/statue-negative-20261217.json  fa161120b6a47ab4edc27180a72480c51e637981c82da46f9fe69b97c35ad9d4
- Reports/statue-negative-20261217/statue-negative.zip  c2528f77af2ff48000bc9c4e21909401bc29625a633d1382d304bbbb26f1cf84
- Reports/statue-negative-20261217/review.jpg  8e7a941ff4331108642e396e5511a5996f374de7109437f6d2165fab4f2df459
- Tools/prepare_field_labels_20261217.py  4cb090a33ca49a38aebca4b37ca660f1d3225b2b797f27912c65b1ac0edadb39
- Tools/audit_field_profiles_20261217.py  d6f7ba73ae28588298fe85a6494c520958e7653fce645585c9b2dc64d66c0402
- Reports/field-eighteen-20261217/index.json  9ccaba3ba1027f503c5f533035539b45d919f135646e0059a2e1d2923911ef5e
- Reports/field-eighteen-20261217/history.json  415927b7d5675982d55b0adefc5bf19a05b566e53628c945c189780c2addffba
- Reports/field-eighteen-20261217/coverage.json  eb3545d5ad6e1e0a8856aa5d267692e01e05ecae10bfacd0ada6fd5c9001941c
