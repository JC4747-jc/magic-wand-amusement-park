# 六套 640 输入迁移训练与服务路由对照

父提交 mr/jc d7f041dedfd38da92f28c498080e6f5b2906e3bc。沿用[固定阈值对照](../six-win-compare-20261218/README.md)的同一 480 张训练图和 96 张开发验证图。关闭打火机任务，未动 90 张冻结测试照片、生产配置和服务代码。全部权重为开发候选，未上传或上线。

## 复核过程

- 通用 COCO yolov8n.pt 独立初始化，冻结前 10 层，输入 640，batch 和 nbs 为 4，AdamW 初始学习率 0.0005，预热 1 轮，种子 42。虫类短训确认更新后，每套各训练 20 轮。多项参数同时改变，不能归因于其中单项。
- 用同一生产 SceneRouter.infer 和服务器原有推理及解码函数逐图复测，FP32、640、置信度 0.399、NMS IoU 0.7。仅在运行目录映射候选。以类别一致且 IoU ≥0.5 为命中，置信度降序一对一配对。原配置为空的任务验证了未配置状态。原配置有模型的 52 张重新推理并对照上次计数。未运行网络、双眼、设备或用户交互验收。
- 最后一列对已返回的框按置信度降序，去除与同类保留框 IoU >0.5 的框，再重新计数。属于离线诊断，未修改服务端 NMS，也不能补回受 max_det 限制的框。
- 对开发包内所有图检查像素读取与方向。雕像训练图 met-255392、met-253573 的 EXIF 元数据读取有警告，默认方向 1，像素完整解码，训练扫描报告 79/20 张、0 损坏。保留原始字节。

## 各类命中 / 误报 / 漏检

|类别|现有配置|640 候选|候选离线去重|
|---|---|---|---|
|Cockroach|未配置|8 / 1 / 0|8 / 0 / 0|
|Spider|未配置|5 / 1 / 2|5 / 0 / 2|
|PottedPlant|8 / 2 / 7|6 / 2 / 9|6 / 2 / 9|
|Tree|未配置|6 / 1 / 0|6 / 1 / 0|
|chair|16 / 2 / 12|13 / 5 / 15|13 / 4 / 15|
|couch|4 / 1 / 5|8 / 2 / 1|8 / 1 / 1|
|bed|7 / 2 / 1|8 / 3 / 0|8 / 0 / 0|
|dining table|6 / 2 / 1|4 / 0 / 3|4 / 0 / 3|
|Cat|9 / 1 / 6|8 / 9 / 7|7 / 7 / 8|
|Dog|8 / 0 / 5|8 / 5 / 5|7 / 3 / 6|
|Statue|未配置|10 / 9 / 2|10 / 2 / 2|
|BronzeBeast|未配置|5 / 1 / 1|5 / 1 / 1|

## 结论

- 虫类 13/15 命中。实看 commons-123049918 和 inat-photo-767115733，确认是同一只虫被重复框选。两次漏检 commons-15772326 和 commons-63872375 都是浅色背景蜘蛛。离线去重消除两次重复。整树仅 6 个验证框，仍有一次误报。
- 雕像和铜兽 15/18 命中。离线去重后误报 10 降至 3，仍需解决 commons-38053624 错类、commons-18799247 框偏移等问题。应优先验证仅在特定场景启用去重后对多目标追踪的影响。
- 家具去重后总命中与现有基线同为 33，但椅子和餐桌有退步。宠物去重还会增加漏检，盆栽召回也弱于现有配置。保留原三套基线，暂不采用通用去重。后续需补真实样本、独立标注复核与冻结评估。
- 六次正式训练，空闲内存最低采样 5.196 GiB，任务进程树 RSS 最高采样 1924.34 MiB，非连续峰值。

## 证据位置

[实验与逐图对照](evidence.json)含参数、版本、模型 SHA256、资源采样摘要与每次运行日志哈希。本机 Reports/<run_id>/ 存放 preflight.json、resources.json、stdout.txt、stderr.txt，.codex-tmp/yolo-training/artifacts/<run_id>/ 存放 report.json 和训练 best.pt。依赖父提交已验证的 train_six_dev.prepare、windows_statue_training_policy、compare_six_bounded、score_six_boxes 与原始数据。Windows 单任务限制与上次一致。

依次用 Tools/train_six_transfer_bounded.ps1 -RunId <profile>-win-transfer-20261218 -Experiment <profile> 训练，再运行 Tools/compare_six_bounded.ps1 -RunId six-win-compare-transfer-<profile>-20261218。已有目录禁止覆盖。隔离 Python 执行 Tools/check_transfer_six.py 可离线重算原图哈希与匹配结果。

## SHA256

- Tools/train_six_transfer.py  f1884a5e359212672c3dae25b4e2cec434a268b33c43b8a39c398da7853cc5c5
- Tools/train_six_transfer_bounded.ps1  7af4a316e3e50912c5917989e68893f370bc40411fdd7ad4c0dcafb51b719f30
- Tools/compare_six_dev.py  8d823fe1d4322ad5a5b375583a98b7d9a66f032e25e3a8d09aba3316f0ee102b
- Tools/check_transfer_six.py  8411f623f9fe6613ed76738836c54c75cd5d7dfe93fb6fb4cf37e9f7367804df
- Reports/transfer-six-20261218/evidence.json  5c86ab99a4d68ad4fbe7a45de7e21d4094e6bacb253aea69ff6ec23496ce9ae4
