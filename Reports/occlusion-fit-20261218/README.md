# 宠物和家具遮挡增样实验

来源 mr/jc 8a570a4113022f70f7002d6896383d87b51cd3e1。开发候选，不替换现用权重。两次训练均从同一 yolov8n.pt 出发，旧迁移版与增样版的参数、类别顺序、框架版本和验证集核对一致。固定种子 42，冻结前 10 层，640、AdamW、20 轮、batch 4、单进程。宠物 98→104 图共 520 批，家具 63→68 图共 340 批。数据量不同使优化步数和样本顺序改变，不能把全部差异归因于 11 张照片。原始运行报告的 train.alias_count 沿用旧值，仅指旧集，在 comparison 中改名 prior_alias_count。增样查重见 pet-room-occlusion-20261218/audit.json。

运行 train_occlusion_bounded.ps1，分别指定 -Experiment pet 和 room，-RunId 分别为 pet-win-occlusion-20261218-1、room-win-occlusion-20261218-1。两次训练采样最低空闲内存 5.027、5.102 GiB。随后 replay_occlusion_bounded.ps1 -RunId six-win-compare-replay-20261218-1，check_occlusion_fit.py 校验运行收据、权重和逐图分数。运行目录不可重复使用。权重仅在本地 .codex-tmp/yolo-training/artifacts/各训练运行名/best.pt，宠物 1d46bd0234f6e8394934c111da0d683296fceade8a66b38ac39bfd4264267fa0，家具 bccb477bf61c46d4f3f2ee82df3bf546316dee5285a8643dcddbcfa2510ea490。

## 固定开发验证集

各栏按命中 / 误报 / 漏检排列。现用、旧迁移预测来自 occlusion-check-20261218/evidence.json，核对相同服务源码、推理配置、逐帧哈希后复用。新增版经过 SceneRouter 再推理。末列为离线调用 suppress_overlaps 对全部允许类别去重，未修改生产配置。

|场景|现用|旧迁移|增样|增样并离线去重|
|---|---|---|---|---|
|宠物 16 图|17 / 1 / 11|16 / 14 / 12|19 / 8 / 9|18 / 5 / 10|
|家具 25 图|33 / 7 / 19|33 / 10 / 19|37 / 10 / 15|37 / 6 / 15|

宠物 106512385 单猫出现多框，99894702 去重丢失命中。家具去重影响 23228287、5563574、8783028，主要消除重复椅框。家具总分改善主要来自沙发和床，椅子仍由现用 16 命中 2 误报变为去重版 15 命中 4 误报。需要在独立新照片上复核相邻椅子、幼猫及背景误触。新增的 6 张宠物、5 张家具只作训练回放，单列 training_replay。未访问封存测试图，未做独立二审、设备验收或发布模型。

## SHA256

- Tools/train_occlusion.py  176e0f2788bf9894262d90be90c0827d18a6428becb14f63855994081c6bbabd
- Tools/train_occlusion_bounded.ps1  fcdeff13df650c968e8a5bb8cd5bd24ce9ee7eb842a15efbfffeed1260fb3fe0
- Tools/replay_occlusion.py  21d648bcdc2f9d1ebd1f5ae95a3013fc1147dea8e88bc02ec9d9b153f79dd869
- Tools/replay_occlusion_bounded.ps1  0e0a8f64daf147a8d3f1826c066f843a4138ecfd90d0e257cc8c6e597b3b2904
- Tools/check_occlusion_fit.py  1d587b20a41744292e7cc21be69c8b00b679a87d566c7f39e5c0dccd586a14f3
- Reports/pet-win-occlusion-20261218-1/resources.json  374efe5f3659a35c60a32148e76cd2cb5eeea56021124727908135d12f088a5b
- Reports/room-win-occlusion-20261218-1/resources.json  dbbb493db8bc0b5338f2641cc1d6c3a1a8eb8e4986fcde29f6b85776d402623b
- Reports/six-win-compare-replay-20261218-1/resources.json  8bc4765a5937d3b7949aecf0fc96d804d971a75494b73a452d6b635cc7086043
- Reports/occlusion-fit-20261218/comparison.json  1e795236eea0cddc2180c992b8725554d1b0110ac32d2f13b9aa5eae70ad3e16
