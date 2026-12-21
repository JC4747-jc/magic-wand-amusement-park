# 虫类正例增补对照

2026-12-21 19:27 +08，来源 c8151dc0830384184b7413fb81723ec7988e85d9，本地基线 8359a0cb。继承衣鱼实验 217 张训练图，复用未加入前两次训练的 bugs261 中 32 张非空图，新增 bugs-contrast 中 5 张训练正例。看过透明罩 694201844 及容器内 61812931。254 张训练图共 90 个蟑螂框和 118 个蜘蛛框。原验证 16 张不变，8 张新增开发评估不进入训练或选权。核对实际加载路径、逐图摘要、框值、来源分组及开发评估隔离。

1 轮试跑 64 步，20 轮正式实验 1280 步，正式耗时 167.91 秒，采样最低可用 RAM 4.855 GiB、显存 4248 MiB。原验证最高 mAP50–95 为 0.65113（第 16 轮），仅作开发记录。最佳权重 863d2a49d253afa1eaff4bfa756f6fdf9e680b3e7ef0311c0092066d4e495d19 留本地。

## 三版对照

复用上两轮逐图输出，新权重离线运行相同 SceneRouter。核对服务源码摘要、图像、标注、类别和框匹配。35 张中排除 11 张训练侧图，剩 24 张开发图（含选权集）共 20 个目标，按同类 IoU ≥ 0.5 一对一匹配。表内为命中、误报框、漏检数。

|候选|服务输出 0.399|过滤至 0.5|
|---|---|---|
|原始 005097ff|18 / 3 / 2|16 / 2 / 4|
|衣鱼 185c2958|16 / 1 / 4|13 / 1 / 7|
|增补 863d2a49|17 / 5 / 3|17 / 4 / 3|

新增两张容器蟑螂 640964060、647738957 正确识别（0.766、0.627），原深色蟑螂 665739413 恢复。原 710617067 再次误报两类，398995277 和 768534151 误报蟑螂，123049918 重复框。漏检 766251363 和蜘蛛 625863741、735968772。单种子、训练步数有变，不能把差异归结到某一张图。保留默认配置，未通过独立复核、设备或生产验收。下一步检查实际 JPEG 传输和连续定位中的误触与漏检，优先以原有识别入口和固定输入对照，避免按开发图调整阈值。

根目录运行 Tools/positive_fit.py 生成 .codex-tmp/fit-positive-20261221.ps1 及同名工作脚本。实验 bugs-positive-smoke、bugs-positive。Tools/positive_compare.py 生成本目录 paired.ps1 和 paired.py，守护器沿用旧版完成提示。Tools/check_positive_fit.py positive-paired-20261221-r1 和 Tools/positive_summary.py 核对结果。运行名与 SHA256 见 evidence.json，原始 report.json 在 .codex-tmp/yolo-training/artifacts/运行名，resources.json 在 Reports/运行名。保留所有原始权重和日志。

## SHA256

- Tools/positive_fit.py  a97f3cab4a190ef0e61ed636eb2853310cd33dcd7e3d31b849f451d0339db4b2
- Tools/positive_compare.py  eaac4842946db8effdafab88227c48a438b133218e2d855ca76e57e19901a293
- Tools/check_positive_fit.py  98906b22022d1728e73ca4a7824a2619dde2ff6d417d5f9c8d556278e223bf36
- Tools/positive_summary.py  68524d16110e113832542354f5b369f2c01e2dc138bbafc2ba6af08decc03ca1
- Reports/bugs-positive-fit-20261221/candidate.json  99294441554020dda5d38cd22cfb20ff231a451544ca5e685526c8f5d4b0ea75
- Reports/bugs-positive-fit-20261221/evidence.json  8053790d378dcbff6354ec5df97224e1a48165c5e40d276cffa15b72dd2ced87
- Reports/bugs-positive-fit-20261221/development.json  247deae7d6b3645e05626b540f2bcfcfbec3ba830c71495afe5e04bc9b08002a
- Reports/bugs-positive-fit-20261221/paired.py  fed0240163dbf23f87af299e188995b4d4c3ba23fea1b52a035d2f2a9c2a39d3
- Reports/bugs-positive-fit-20261221/paired.ps1  e689fb381d628a4e5ed4eab44a54d104b053f2ff9b9d21f90d6a26a80aaa8804
