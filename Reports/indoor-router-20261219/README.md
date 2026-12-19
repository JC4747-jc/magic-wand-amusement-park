# 室内难例复核与路由回放 · 2026-12-19 16:58 +08

工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 d137fad654fe192434dae44603bc82a8f4fe4b9c。原图、作者、许可和原版 49 框见[来源清单](../indoor-hard-20261219/binding.json)。保留旧版与 716 条开发集。本版 8 图 9 条共 50 框，仍为待复核候选。104812612 家具与盆栽同组。未训练、未读隔离图片、未改生产或验证头显。

Tools/local_seat_replay.ps1 -BugAudit -RunId six-win-compare-seat-indoor-20261219-1 使用既有有界启动器，开关沿用历史名称，实际仅处理家具和盆栽。耗时 9.11 秒，采样最低可用内存 6.545 GiB。SceneRouter 走实际权重，当前配置使用本机通用 yolov8n.pt，其余为临时开发配置。640、置信度 .399、NMS .7，每场景上限 8，家具另测 32。共 66 次离线回放，replies.json 保留原标签计分和逐图输出。Tools/check_indoor_router.py 验证来源与权重摘要，按同类 IoU ≥ .5 复算两版计数。

看过模型输出和原图放大区域后，补标 41713321 后方窄木椅，104812612 小盆栽框下缘从 309 扩至 344 覆盖方盆。results.json 保存修订和分项计数，labels.zip 为完整修订包。仅供诊断，不能作独立评测。

|修订版，命中 / 误报 / 漏检|家具 7 图，上限 8|家具上限 32|盆栽 2 图，上限 8|
|---|---|---|---|
|当前配置|22 / 4 / 24|22 / 4 / 24|3 / 1 / 1|
|旧迁移|20 / 8 / 26|21 / 11 / 25|3 / 2 / 1|
|R2|23 / 5 / 23|23 / 5 / 23|—|
|confusers|—|—|2 / 0 / 2|
|interior|—|—|4 / 0 / 0|
|716 候选|30 / 6 / 16|31 / 7 / 15|3 / 0 / 1|

716 候选上限 8 漏掉 13 把椅子、2 张餐桌、1 个沙发。放宽后只找回 81976269 一把远椅，并在 41713321 多出跨两椅的误框。112895722 的椅背被遮挡，5 把椅子均未达匹配阈值。104812612 前景台面两次被误判餐桌。保持配置。

本机 .codex-tmp/yolo-training/indoor-revised-review.html（60efa9990d3e）先记录判断再选回放，导出后用 Tools/check_indoor_router.py 加文件路径验收记录。旧版回执与本版隔离。Tools/test_indoor_router.cjs 在 Edge 临时会话核对 9 条、50 框、25 层回放、导入导出和拒绝旧版。已查看本机 revised-room.png、revised-plant.png、revised-cap.png。未收到真实独立复核回执。

## SHA256

- Tools/local_seat_replay.ps1  ac6ef120d8dee1f9c478adb4ecd62c553d1f0f3f601e13b643bbfab568142aa1
- Tools/local_seat_replay.py  6ee7e56159bf01b74e9bf3cf1e97a3f39ebb655973752b1d9f688f170df92f3e
- Tools/indoor_router.py  6f04723b3f82363461998647b4142c7466ade5a5eeb46f53dba0464c637f5e7e
- Tools/check_indoor_router.py  52e9b1123ff980c81f0580dcd836ac9c3f35149b17229eed47b691f7938503e6
- Tools/test_indoor_router.cjs  c59dc94648fba5373e85aca0602234df514868979ba809ebda25e44c9536f194
- Reports/indoor-router-20261219/replies.json  c41e2e58f7e702e99296f0842493dbec0cc1b37bf65e4f77b9be9f412a9f4a90
- Reports/indoor-router-20261219/labels.zip  61b8e9fa31b635e42506561eb7bc457b9068d820550841fc6d46ae33f619d7c9
- Reports/indoor-router-20261219/results.json  81bd0738cbe7aaa51efd54d8a733997fbaefce900e148652746e572de7546071
- Reports/six-win-compare-seat-indoor-20261219-1/resources.json  8919385477b29bd83ee92de9bf754b8598081b767d184374ae8cb80078a80ace
