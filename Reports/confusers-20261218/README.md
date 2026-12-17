# 瓷器和杆线负例增量

来源 mr/jc 1c43bc9d5b2cb01e8890f8630b7d8f7ffefff613，本机基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。2026-12-18 +08。开发实验，未获独立二审，未换生产权重。ADB 设备列表为空。

看过 35 张 Commons 照片。入选 10 张陶瓷器皿、5 张杆线和 5 张杆上鸟巢，按目标类别提供空标签。排除真实树木、难辨背景、重复作者和干扰物不明确等情况。许可、作者、来源及哈希见 TrainingData/confusers-20261218.json。未发布原照片，保存在本机 .codex-tmp/yolo-training/confusers-20261218。Tools/prepare_confusers.py 共 88633 次比对无冲突。保持原 624 包不变，另读 20 张，训练候选 548 图、验证 96 图。44 张诊断和 90 张冻结测试均未加入。此次对照不读取冻结测试作模型评估。

Tools/train_confusers_bounded.ps1 依次使用 plant、tree 作为 Experiment，RunId 为 plant-win-confusers-20261218-1 和 tree-win-confusers-20261218-1。沿用同一初始权重和超参数，每套 20 轮，39、49 张训练图，批次数随图量增加。权重和原始报告位于 .codex-tmp/yolo-training/artifacts/ 对应 RunId 下。Tools/probe_confusers_bounded.ps1 -RunId six-win-compare-confusers-20261218-1 对照两版候选。Tools/check_confusers.py 核对输入和模型来源，旧权重对原验证及隔离负例逐框复现，逐图复算两版输出。最低采样可用 RAM 依次 4.904、5.121、6.196 GiB。

|组别|图数|624 版 TP/FP/FN|负例增样版 TP/FP/FN|
|---|---:|---|---|
|盆栽固定验证|11|7/4/8|7/4/8|
|盆栽隔离正例|3|8/2/2|9/0/1|
|瓷器隔离负例|10|0/6/0|0/0/0|
|整树固定验证|8|6/2/0|6/0/0|
|整树隔离正例|6|6/1/0|6/1/0|
|杆线隔离负例|5|0/1/0|0/0/0|

按 640 输入、置信度 0.399、NMS 0.7、IoU ≥ 0.5 匹配。表中为重叠过滤后结果，过滤前旧版瓷器误报 9 个，新版树隔离正例误报 2 个。按 34656434 待议补框重算，树验证从 7/1/0 变为 6/0/1，新版丢掉远树。盆栽现用基线固定验证为 8/2/7，优于两版候选。诊断照片虽未入训，前次结果影响了本轮采样方向，不能视为盲测。

Tools/review_confusers.py 读取旧 624 复核页，生成 .codex-tmp/yolo-training/six-review-644.html，SHA256 2b9bbcb570dd562ee2a23661f6e8d5d5f98e7e5e95f365eba03cff722127191b。Node + Playwright 运行 Tools/test_review_confusers.cjs，Edge 检查 644 张图尺寸和解码、新增空框、筛选、624 记录导入、冲突拒绝、重载与导出。历史验证预测沿用原页面，本次对照以 comparison.json 为准。

## SHA256

- Tools/prepare_confusers.py  89d68714c3ec5487fdfb8724727b765d73822d5c6f098b28352e65462fee3d17
- Tools/train_confusers.py  1f0f26bda2532536afd6f0141e73e7bb495b58d8ab4233bebbe8c75cf0c6abf2
- Tools/train_confusers_bounded.ps1  97ddcf213e452761f18a6d00ac565e5f25764fc0e530c8e6ed030eaf9d387ace
- Tools/probe_confusers.py  4955142027b07d44897be0670827e765bcc3b70c9f09550476dde6e110ce387b
- Tools/probe_confusers_bounded.ps1  dccc3a6f8ba6a6621e09b86ac0f4a515effa809f5fdcf4db3237dcd7ea252618
- Tools/check_confusers.py  da7720341f6d0a72034c36843043a0104dc94a216ce062bd70a92a27e8aa9cf9
- Tools/review_confusers.py  aefdce0437103ab61ca241e2a052dc93978724477ddd9e000f1e2210f159f5fe
- Tools/test_review_confusers.cjs  f7b9de740dd02591aa143806043faa3e3465da15c68a5df54d57146da83bc2ca
- TrainingData/confusers-20261218.json  23fc88d95297e4692c326017d7664c351152c79f50cbbcebf0aa7a47978ea8f3
- Reports/confusers-20261218/labels.zip  ee59518475c83c0fe9868b20a48e647493cc536b58d5d5d9f36df760646738b3
- Reports/confusers-20261218/audit.json  7f27f1d896e7e329c6569a69e468ccacc8544d876253f01638b9ccc56abf40fd
- Reports/plant-win-confusers-20261218-1/resources.json  fe2c656106cd2c3ccbfafb49b786fad274f47d0ad86c40538628026f08267275
- Reports/tree-win-confusers-20261218-1/resources.json  3e191b52cda60df66a7d6f2f54080ccd0e24039753a7c7e7b44aae70897993e4
- Reports/six-win-compare-confusers-20261218-1/resources.json  3a63ff98d6e7ab8ef45c88410dcf19eafd9f91e6d3685dc7322cf1b935589883
- Reports/confusers-20261218/comparison.json  d0f2fbae30293e281023348ebbca505aaeef43c3407da827e8df13e9354983f4
- Reports/confusers-20261218/delta.json  548e00de2d384508e8cc54fb931100efe554a199eb7e9477bef906b7cf8f6734
