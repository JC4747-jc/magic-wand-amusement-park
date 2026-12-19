# 出租屋家具开发验证 · 2026-12-19 16:34 +08

工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 86c369bf31a1736344b027e98fd8cadfde656405。沿用父提交有界训练与验证入口，room-716-smoke 1 轮、room-716 20 轮，再以 -Compare716 room 验证。三次依次执行，采样最低可用内存 5.576 GiB。复算用 Tools/check_716_results.py room six-win-val-room716-20261219-1。本机保留训练权重与原始日志。

25 张开发图共 52 框，含两张负例。三组沿用相同训练参数与预训练起点。前两列指标来自离线验证器。后三列由现有 SceneRouter 读临时配置逐图推理，640、置信度 .399、NMS .7、最多 8 框、同类 IoU ≥ .5 匹配。工作区 scene_profiles.json 文件哈希与父提交不同，room 项核对相同。comparison.json 含实际输入摘要及逐图框。已重算全部 75 组输出，R2 与历史 paired.json 逐图哈希及计数一致。

|训练图|mAP50|mAP50–95|命中|误报|漏检|
|---|---:|---:|---:|---:|---:|
|旧 63|.8299|.5875|33|10|19|
|R2 68|.8572|.6112|34|11|18|
|新版 83|.8674|.5710|34|6|18|

新版床 7/8、餐桌 5/7、沙发 7/9、椅子 15/28。相比 R2 床误报从 4 降到 0，椅子多命中 1 个，沙发少命中 1 个。已看本机 .codex-tmp/room716qc.jpg（76be5829a222）及 room716chairs.jpg（8dfc6814bde5）共 10 帧，含所有椅子漏检图。commons-20066529 暗光重叠餐椅漏 6 个，23228287、5563574 各漏 2 个，18028072、458854、79056416 各漏 1 个。建议从新来源补暗光成排餐椅及部分遮挡椅背，保留原验证划分。未访问隔离测试图，未独立二审、未接入生产、未测 PICO 或手势触发。

## SHA256

- Tools/compare_candidates_716.py  7fc24f00a95e206e29843f50e1efd1da6d33a9ec12f13e64084a8600c15a2c20
- Tools/check_716_results.py  2508d25b5e50e4d028293e1842895a72171c99c33e95c00b77b07d9302cd6ae4
- Reports/room-716-results-20261219/smoke.json  8e59b2e7b95446279986bb4cb751271d14b002f25227d88adaf41614708049f2
- Reports/room-716-results-20261219/fit.json  c0d897ebd55fa47739d2ade58ee2304ff66e9499de019864908b93fbd6290466
- Reports/room-716-results-20261219/comparison.json  c9d1bd3be91674052672ccf85b01136d03378d909a3a6135bbd4d2f1cca01bca
- Reports/room-win-716-smoke-20261219/resources.json  d5ece84884e2e4fb7bb68147ebe85160842324d8e9222b31348a0600f95a43ae
- Reports/room-win-716-fit-20261219/resources.json  798db7b2c8f7616a8a38ab92f7aab0c7d1c247564619d9547c57a3b8ec4bb2aa
- Reports/six-win-val-room716-20261219-1/resources.json  a3423b979c2d6552fe3dae0ddcde400d57d1d6a50af820b55fa3215adfa43259
