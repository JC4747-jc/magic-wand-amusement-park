# 植物场景重入验证

基线 b836b829b35c4b03ffd004b2e69cd139b7e51323。本次只交付验证材料，运行时代码仍为隔离候选。运行 python Reports/plant-reentry-20261222/generate.py 可从基线及 edits.json 还原两份 .cs.txt，并逐一校验哈希。完整 verify.py warm 依赖本机隔离工程、日志和训练环境。

Unity 从 ParkPlant 切到 ParkRoom，再重新进入 ParkPlant。PC CPU YOLO 对重复的双目植物样本实际推理，头部及手部使用模拟输入。首次 175 个响应与 Unity 对齐。再次进入后，旧选择清空，目标从 c8ddecbf8fc9:left:1 变为 6ba93df387e5:left:1。重新计数的前两帧隐藏，第三帧可见，经捏合重新选中右盆。两次退出都释放实例。重入仅核验最初三个响应及重新选择。预建耗时转移到场景启动，尚无头显帧率结论。

检查时间 2026-12-21T17:08:28.9473012Z。warm-checks.json SHA-256 为 36e6993a22795854274faea3feb2a3136801b0b2e6c4cd4f93a96d4c560c6248。baseAndroid 指向此前构建的基线包。此记录不覆盖真机、人工美术验收或独立数据验证。
