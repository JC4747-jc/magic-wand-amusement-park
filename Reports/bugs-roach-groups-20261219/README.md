# 蟑螂同框及小目标开发诊断

2026-12-19 20:57 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 69f1bf349c752acec40ec7d1c63e53de6f13b3d9。

## 采集和初标

公开来源 13 帧、11 组。已看全部 13 帧和 10 帧回绘，10 帧 8 组共 11 框待复核。酒店、水杯下各有两张同一观察的照片，后续必须同组分配。透明管、树皮密集群体、重叠个体 3 帧保留待核，不写空标。iNaturalist 的授权、署名、查询摘要和链接见 binding.json。查询 0、7、10 超时，若需再取先检查网络或缩小分页。照片在本机 .codex-tmp/yolo-training/bugs-roach-groups-20261219/，未发布。检查历史来源、作者、预留身份摘要及开发图近似度，未查看盲审照片。

双目标取自 [NY State IPM Program at Cornell University 的原照片](https://commons.wikimedia.org/wiki/File:American_cockroachs_(Periplaneta_americana).jpg)，按 [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) 署名。原始 931 × 1200，仅取左闭右开区域 [0,568,931,1200] 缩放补边，保留下方两只。上方白色个体和深色部分关系难辨，整图不分配标签。右上个体足端触及裁边，交叉处待复核。拍摄地点未证实，仍需真实室内多蟑螂同框。所有推理模式对该样本均使用同一裁切范围，原分辨率模式在裁切后映射回补边帧。

## 结果

[运行报告](../six-win-val-insect-20261219-r4/report.json) 和 [分组统计](../six-win-val-insect-20261219-r4/scores.json)。沿用 six-win-val-sourcebugs-20261219-r1 的三套冻结权重和真实 SceneRouter，CUDA FP32，10 帧 × 3 版 × 5 模式共 150 次，另离线同类去重。默认置信度 0.399，探测 0.05，同类 IoU ≥ 0.5 一对一匹配。每格为命中、误检、漏检。

|模型|默认640|离线去重|低阈640|补边960|原图640|原图960|
|---|---|---|---|---|---|---|
|早期|5/2/6|5/1/6|7/10/4|7/4/4|4/1/7|6/1/5|
|716|7/1/4|7/0/4|10/9/1|7/3/4|8/2/3|8/3/3|
|隔离|5/1/6|5/0/6|6/9/5|5/4/6|4/0/7|6/3/5|

默认均只命中双目标右上个体，酒店两帧均漏。716 低阈在左下个体上出现 0.077 的预测，同时该图多出 2 个误检。716 和隔离版在原图 960 对酒店两帧均命中，整批误检各 3 个。暂不调生产阈值。未分集、训练、独立复核或头显验证。守护器耗时 11.38 秒，工作进程采样最低剩余 RAM 5.86 GiB。

运行 python -B Tools/check_roach_groups.py --local 和 python -B Tools/check_roach_replay.py --viewer 校验来源、哈希、坐标和推理结果，并生成本地 replay.html。复用父提交 Tools/insect_replay.html。node Tools/test_roach_replay.cjs 经 Edge 验证 180 个视图、364 个框、显隐、类别、计数及放大，已查看双蟑螂对照截图。

## SHA256

- Tools/roach_group_sources.py  77a017c707493f118e8c6598dbf82266cf5fa9c963e0c831d24c407885396281
- Tools/roach_group_frames.py  ac44a4a773755fbfa5498546bc08b74edfec037a5614e67c24c3805dd75bbd6e
- Tools/label_roach_groups.py  1483f60b8fe3135fda4ea7cef735469c350dba6192a76ebbf2075399b72542f2
- Tools/check_roach_groups.py  7e5121c6717722809c283e24fac43c1198c81bf70d3337bd2aec1588ee12befc
- Tools/replay_roach_groups.py  19d7371b0459c5db5820d32c26dc90b3fbc5a86c5ce8f8e6a37e4b40e19b3155
- Tools/launch_roach_groups.py  faee0fc562cb6dc10b0cd8af5263ed081fa904d4390d94f126d2418c9434a619
- Tools/check_roach_replay.py  574e19751fd39682a93d6948632b90664443c4f1d4f68f92c4adbe92c5e820cf
- Tools/test_roach_replay.cjs  66ad2f079a8228f72deaefd16b3e2e277aee3da3e01bd70a980d120cce9f7d5c
- Reports/bugs-roach-groups-20261219/binding.json  79e4d3e38193f5c4c57ce9b64190f7168e38b35291dddd7741c4c233a2427598
- Reports/bugs-roach-groups-20261219/labels.zip  1b5ec2d7c218438284890bf00e585d1a63e4a627afc86808fd441e3a299f42cf
- Reports/six-win-val-insect-20261219-r4/report.json  09b10c3d615c494b2408bbc5fe310bc13d121bc88a63c23ebe8a8a1263a7b325
- Reports/six-win-val-insect-20261219-r4/scores.json  847d19bf418491572e747171957af9ac148a59eda0d6deb1d15e2606098e7281
- Reports/six-win-val-insect-20261219-r4/resources.json  cfc4d710d71558124ed8fa4f89ba9516b97e1ea177350af9887a29c9271b2231
- Reports/six-win-val-insect-20261219-r4/preflight.json  5eb6290ddef2290e9fee619a43c67288f40bbc8e71efbf0ea84609ba12e3c3dd
