# 虫类同框与误报对照

来源 61e9ec6eb65e28d4d881c89a02fe0f5c94c675dc。2026-12-21 19:47 +08。离线 CUDA 单图 SceneRouter，增补权重 863d2a49。临时配置只在第二次对 bugs 合并 bugs-overlay.json。工作区与分支的 bugs 配置相同，完整配置文件字节不同。生产权重仍为空。开发集含选权图，另列 6 张训练图，后者仅测同类多目标回归。无独立验收。

同类一对一 IoU ≥ 0.5，原方向分数 ≥ 0.5。镜像方案要求原框与同类反射框一对一 IoU ≥ 0.5，反射端使用路由返回框。去重方案直接使用协议中同类 IoU > 0.5 保留高分框。两次有界任务各 30 张正向及 30 张镜像。第二次 30 张正向输出逐框与第一次离线去重一致。

|样本|方案|命中|误报|漏检|
|---|---|---:|---:|---:|
|开发 24 张|当前|17|2|3|
|开发 24 张|镜像一致|15|1|5|
|开发 24 张|同类去重|17|1|3|
|训练侧同框 6 张|三种各自|11|0|3|

已看 commons-123049918，单只蟑螂及投影产生两框，去重留下正确高分框。已看 516418164，两只相邻蜘蛛保留，移除 0.489 的第三框。已看 732160620，蛛网大小个体差异明显，仍漏 3 个标注。镜像会挡住衣鱼 398995277，也损失 640964060 与 123049918 的正确框，不采用。推荐下轮 Bridge 测试加载同类去重候选，仍需补真实异类遮挡、衣鱼负例和小蜘蛛。未改生产、未验证 Unity、Android 或 PICO。

任务 positive-neighbors-20261221-r1 和 positive-neighbors-20261221-dedup。原始报告在 .codex-tmp/yolo-training/artifacts/相应任务/report.json 及 Reports/相应任务/resources.json。采样最低可用 RAM 5.57 GiB、GPU 4.88 GiB。首轮无 overlay 分支，verify.py 按原字节核对两轮脚本。未上传照片或权重。

## SHA256

- Reports/bugs-neighbors-20261221/paired.ps1  aa6f08ff0c9ecde9cbbc9f4bd0e88f8d305e8d61b6941ff8bcd64b050b50c13d
- Reports/bugs-neighbors-20261221/paired.py  7649944c8982107d5a5ad431f8f7638a0bff75f49dc94dd90ddad86366264234
- Reports/bugs-neighbors-20261221/neighbors.py  6ee0ea636a0b64cb15a8f4f59bc495bb1076a0a53684907c7b6f45479cd05ad5
- Reports/bugs-neighbors-20261221/bugs-overlay.json  68c1e258ecd281c5c58cf5abf5caa1ca39a3f6a5d5af2db9b5e1d8f71e51528b
- Reports/bugs-neighbors-20261221/candidate.json  ea231a5d2ab30de9e9c13f28ed7487e52fe2086b5a742024aea014a017fdac66
- Reports/bugs-neighbors-20261221/verify.py  2a530dcc9bcdad0beb6dd2a38d0b8529fb76e1e2e8d6a5293610f7238be50b62
- Reports/bugs-neighbors-20261221/evidence.json  6eff8ea8c0f88d268df07d9efe3787905021c77da67c20fe1eb3753229a1d91b
