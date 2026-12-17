# 服务默认参数下的六套开发集对照

基于 mr/jc f98842598df77d132ef3170caf8a24c83e82aa4e 的 [20 轮候选](../dev-audit-20261218/README.md)。本轮在隔离 CUDA 环境直接调用原 SceneRouter.infer、tcp_server.run_yolo_predict 和 detections_from_result。服务相关六文件与 scene_profiles.json 的原始字节已同父提交比对。没有启动网络服务或加载打火机。候选仅用运行目录临时配置。正式配置不变。

对 96 张开发验证照片以 640、conf 0.399、NMS IoU 0.7、FP32、逐张输入推理，沿用配置的类别过滤和 max_det。原配置有权重的 52 张逐图核对哈希。按类别、置信度降序、IoU ≥0.5 一对一匹配，统计命中 / 误报 / 漏检。框匹配脚本覆盖重复预测、阈值边界、错类和空图。未使用冻结测试，不代表 PICF 传输、跟踪质量或 PICO 验收。

|场景|原配置|训练候选|
|---|---|---|
|家具|33 / 7 / 19|0 / 0 / 52|
|盆栽|8 / 2 / 7|0 / 0 / 15|
|宠物|17 / 1 / 11|0 / 0 / 28|
|虫类|未配置|0 / 0 / 15|
|整树|未配置|4 / 6 / 2|
|雕像|未配置|0 / 0 / 18|

保留原模型，拒绝本轮替换。训练验证曲线的最佳点不能代表固定阈值效果。见 [逐图预测、逐类计数和输入哈希](comparison.json)，耗时含路由与解码，首帧单列。用现有开发包及本地权重运行 Tools/compare_six_bounded.ps1 -RunId six-win-compare-新编号（编号用小写英文数字）。

## SHA256

- Tools/score_six_boxes.py  b401a6471bba4a267f277af4d8178ec9cc75546623a36c20f4830135100af526
- Tools/compare_six_dev.py  e33dc2a865c558b21cfbee5adc6a2b3e27a304e08c5af02645347bbb5f51bf6d
- Tools/compare_six_bounded.ps1  9c1faba8366fb52abcac4dca182ec3dc5779a2058341c86916d67d6450dfbcf5
- Reports/six-win-compare-20261218/comparison.json  d2318e60749af3f413604f14c936a4785692d083b11fa36c43b389545b583122
- Reports/six-win-compare-20261218/resources.json  a98428375cc07a975ddc397ecf84aa1a055e44b5937d9e88156c2d24ef8a8f01
