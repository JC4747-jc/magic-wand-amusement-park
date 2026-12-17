# 六套 624 图开发包与远景增样对照

2026-12-18 +08，来源 mr/jc e02475f6e52b382e4249ffce3247887aefaaf44f，本机 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。开发实验，原始照片、权重仅在本机。独立二审、PICO 实拍和部署未验。保持生产配置。

Tools/assemble_six_624.py 读取原 614 包与两批复核增量、来源清单和本地图片。保留原图、标签及来源索引，新增 7 图 25 框盆栽与 3 图 3 框树。12 类 528 训练候选图 624 框、96 验证图 134 框。原 90 张测试、29 张隔离诊断仅核对身份和来源，未加入包。来源键检查不保证实际拍摄者独立。运行 python Tools/verify_six_624.py --self-test 检查了 1254 项、类别数量、坐标与六项破坏测试。本机 .codex-tmp/yolo-training/six-dev-624-20261218.zip，71274033 字节，SHA256 2fd3d45531f5fcd20c28775108df430568ad46b6865eced296c7f856ca9c7960。

Tools/train_distance_bounded.ps1 按 plant、tree 顺序运行，Experiment 为类别配置名，RunId 分别为 plant-win-distance-20261218-1、tree-win-distance-20261218-1。独立从同一 yolov8n.pt 开始，读取 29、39 张训练图，各 20 轮，160、200 批。最佳权重和原始报告在 .codex-tmp/yolo-training/artifacts/ 对应 RunId 下。Tools/replay_distance_bounded.ps1 -RunId six-win-compare-expanded-20261218-1 使用 SceneRouter 回放，Tools/check_distance_fit.py 校验资源、训练与逐图分数。三次最低可用 RAM 采样 5.194、5.233、6.096 GiB。

|固定开发验证|现用 TP/FP/FN|原迁移候选|增样候选|
|---|---|---|---|
|盆栽 11 图|8/2/7|6/2/9|7/4/8|
|树 8 图|未配置|6/1/0|6/2/0|

640 输入、置信度 0.399、NMS 0.7，匹配 IoU ≥ 0.5，重叠过滤前后相同。验证集也用于开发选模。validation.json 记录输入、训练曲线、权重哈希和逐图结果。

查看五张验证原图。盆栽误报包含 coco-571804 的两个花纹碗、16521592 的瓶插花、30320997 的吊饰，后者另漏两个小盆。树误报含 9002176 的电杆。34656434 右后方有另一棵柳树，需独立复核远景是否纳入。保留原标签 d7bed198aea02d946485816c904b206f8d09aae451357c9b90a390fe5c87bf32。看过预测后按可见轮廓暂加 [802,676,957,843] 仅作敏感性分析，原候选 6/1/1，增样 7/1/0，不能用于定版。下一步查同类漏标与花纹容器、电杆等负例，收集独立设备样本。

## SHA256

- Tools/assemble_six_624.py  23e392f4b1ea48ccca2b9f98ecc4272a26a61e71c3611f7d3dbb5f4cfd550614
- Tools/verify_six_624.py  0868ce8809fb575d912ff246f94b27f6e02dd01b8babbb6aae2cdfa89ce3aa59
- Tools/train_distance.py  7b817639155b102e728e6d945594639f8d7d13b2bc45af20e6d6491a615d1105
- Tools/train_distance_bounded.ps1  be0eaebca7d3fc1e44234bb5e465b157d3d10fdfb576ec88b97c0ee47980a3ae
- Tools/replay_distance.py  62503a5f8413726f583b1774521b880d3d39d31f3c93ceefd6a57a9c4e526896
- Tools/replay_distance_bounded.ps1  de4ca036b6ccb90a292342115b2a0c8acd5a669bd038201d09c1a6d13fc3b8fc
- Tools/check_distance_fit.py  db35dbaba681bc1b6b1d710b8e134f4fc4f90c6bf241814441669f2cefad0ea8
- Reports/six-624-20261218/catalog.json  f360b01b0c346928d43d8be9ff58e01665da4e546ce62d05fe294c72779d3353
- Reports/plant-win-distance-20261218-1/resources.json  3d40afe12c56125fb4f4e5c7946e54f14acefe4d5f013a6c7ce28bcfe8f7d90d
- Reports/tree-win-distance-20261218-1/resources.json  e001cc336979a92679ef067306073a46d739b526b6955d82e707a8c3d52935eb
- Reports/six-win-compare-expanded-20261218-1/resources.json  42c31f08b89332cce5620a9419065e4b61bb57df43a4b830321af32e3571d5a5
- Reports/six-624-20261218/validation.json  9e0349eb27ec7f3c16329d2313033c77adcf59a6f59dc4f85f331b0766773553
