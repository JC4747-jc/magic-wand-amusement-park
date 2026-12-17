# 新场地动物群诊断 · 2026-12-18

依据 9bd99d7c92f82426e0ab44b532025420566b145c。Wikimedia Commons 新采 8 张马群候选，采用 4 张。另从本地 statue-beast 保留集复看并采用 3 张。作者、许可、原页、照片哈希及排除理由见清单。仅发标签和检查证据，不发照片或权重。素材搜索限流后未重试，使用已取得的元数据。独立二审未完成。

5 组动物 12 框，单体 2 图 2 框（逆光马和马身局部雕塑）。视觉类别 BronzeBeast 不保证材质。排除 The Furlong 同景、两处作者冲突、作者不清和高度遮挡。另以规范化作者名查到 Cvmontuy 对应 commons-79032088，已排除 79640447。原有 22 张加本批 7 张，共 19720 对比较，另核 94 条历史元数据；无新增冲突。全部 14 框像素往返通过，与此前 120 图哈希不交叉。仅诊断，未加入训练、正式库或盲测。

## 两套模型的离线 SceneRouter 回放

按类别和 IoU ≥ 0.5 匹配，表内为既有去重后命中 / 误报 / 漏检。候选重排在全部 56 次回放中均未改变既有结果。

|尺寸 / 阈值|原迁移|骑乘增样|
|---|---|---|
|640 / 0.399|4 / 1 / 10|7 / 1 / 7|
|640 / 0.15|5 / 2 / 9|7 / 1 / 7|
|640 / 0.01|7 / 16 / 7|7 / 2 / 7|
|960 / 0.399|3 / 4 / 11|8 / 3 / 6|

默认设置两模型在服务去重前后计数一致，增样版每图仅命中一个动物。原版 59182309 错报人物。低阈值下原版 48307920、增样版 128079375 存在去重损失。优先补新的多动物训练图，保留此批隔离；不改生产阈值。未验真机。

本地 .codex-tmp/yolo-training/herd-20261218/ 存新素材，artifacts 下 six-win-scale-herd-base-20261218 与 six-win-scale-herd-rider-20261218 存推理报告，Reports 同名目录记录资源，内存采样最低 6.459 / 6.465 GiB。复核依赖本地原始数据、训练权重和历史报告。

## SHA256

- TrainingData/statue-herd-20261218.json  8c278a1adee788c2d1fc1b3e60445c0243ca656f4b2a9d1d57a8a7224798378e
- Tools/statue_herd.py  2b73a3869ad9efa49db1a6f18c27ea222982ad8fbf946246e92591f1545c2d8e
- Tools/probe_statue_herd.py  e62fab86ccf5f473f85820ae7ddf31fe9d6a43d5851c1744c8b98047ab0051d0
- Tools/probe_statue_herd_bounded.ps1  a325bc57ec4a19a97264359a6bd6ee5ce91fd83e620adbdd5498bfb6b192c7b7
- Tools/check_statue_herd.py  8db51e122edc1412569d6ed11af9400b2ec2343eafabd3c2c9239be10bcbd490
- Reports/statue-herd-20261218/audit.json  b743272a5e88d1200b404354fa8e1a0fcf2a39b582eb714764b775e82e94b174
- Reports/statue-herd-20261218/labels.zip  152ee769e266296ced9e9b2a56ef81026f238d241c5101880e5b123b99eaeb1c
- Reports/statue-herd-20261218/comparison.json  6b499d215d26d6a258c4fd4244fa64b27d6f702a3907c60c0ebd05699962a7f1
