# 整树与盆栽开发集对照 · 2026-12-19 16:39 +08

基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 18a783f2193a0f1dc5ba3900a2915da6acefd243。沿用有界 train_six_transfer_bounded 和 validate_six_bounded，分别执行 tree、plant 的 -716-smoke、-716 及 -Compare716。每套冒烟 1 轮、正式开发训练 20 轮。采样最低可用内存 5.718 GiB。权重留本机，生产配置不变。

|类别与训练图数|mAP50|mAP50–95|路由命中 / 误报 / 漏检|
|---|---:|---:|---|
|树 prior 36|.9950|.8085|6 / 1 / 1|
|树 confusers 49|.9775|.8569|6 / 0 / 1|
|树 R2 47|.8900|.7755|6 / 2 / 1|
|树 candidate 51|.9304|.7604|6 / 1 / 1|
|盆栽 prior 22|.4319|.2478|6 / 2 / 9|
|盆栽 confusers 39|.5201|.2350|7 / 4 / 8|
|盆栽 interior 47|.5874|.3116|7 / 4 / 8|
|盆栽 candidate 60|.6943|.3740|8 / 3 / 7|

AP 来自验证器。路由使用临时配置及原 SceneRouter 离线推理，640、置信度 .399、NMS .7、上限 8，同类 IoU ≥ .5。check_716_results.py 重算 76 组结果，四组有历史 R2 配对记录的权重逐图哈希与计数复现。每套内训练起点与参数一致，样本顺序和步数不同。仅开发验证，未独立二审、未读冻结测试、未接入设备。

已查看本机 .codex-tmp/tree716qc.jpg（59c221c69ecb）及 plant716qc.jpg（b2c0b7c83293）全部 19 帧。树 8 图统一用 7 框，原 6 框版缺 commons-34656434 右侧小树，四版均漏；新版 geo-3102594 单树重复框，保留 confusers 作对照。盆栽 11 图 15 框，四版共同漏掉 404484、30320997、58925193、9737865 上的 7 个目标。新版仍误判 16521592 花瓶插花、58925193 路边树，30320997 的框偏大。优先独立来源的远处小盆栽、暗光室内和相似负例。

## SHA256

- Tools/compare_candidates_716.py  70d4eb7b81cedc57563c901a6e56e6f0a605a238943d54e62b5f6e26b369378b
- Tools/check_716_results.py  b1920b49eed0bb5f74a479ca6a0b68f81a66b48c4fcd815cd53bad01915745d5
- Reports/tree-716-results-20261219/smoke.json  4ee502eef33193e0c5b207000696f51da0fd3d12971188c319eee6fd72efa3a2
- Reports/tree-716-results-20261219/fit.json  e6d9b2995bfa1a3c77e932cabba44d875c1769c410ced0b3ab4b2425d1e6b568
- Reports/tree-716-results-20261219/comparison.json  012754fe957967af77673a51a4bfce61402673760dc94cb3ce51eab1daabb170
- Reports/tree-win-716-smoke-20261219/resources.json  954bccdc1f77db038a22a320b299458c7741311f7284a380fca875359ae2fa85
- Reports/tree-win-716-fit-20261219/resources.json  22690859e76a673ecd8ea0990bc4d487945cbae2997de617af54afa5943aeca6
- Reports/six-win-val-tree716-20261219-1/resources.json  69ee9f1d043fbdb62c429c3b3c4b4e40657e0a07adcfd69051485e6ee0af27a2
- Reports/plant-716-results-20261219/smoke.json  2d45f0a65d51367dccb2247f0ff3ab81b339e8b802ae37a9c9878b597e724814
- Reports/plant-716-results-20261219/fit.json  1b8a7fa7599d9a1b106a477ffb50d3b185e7d2ec7e743139e1bca338b550dcce
- Reports/plant-716-results-20261219/comparison.json  2ed01f966f1fe77f13fbe6aaef59866ffbf7383cafc44b81943ecdd099a8ddd0
- Reports/plant-win-716-smoke-20261219/resources.json  46f0c6c5c5cab20a53c222938d04fb37ec8f96af8b59e80fe99969fbccdc0296
- Reports/plant-win-716-fit-20261219/resources.json  8a6c72dbf2e1afb302ad04edee3dea1c1fdb3d55d2881f35aa044c926074c484
- Reports/six-win-val-plant716-20261219-1/resources.json  93b7fc756981dd184fc40470029cae82b85cdc4a0487ab5900ab4483d3b60cbe
