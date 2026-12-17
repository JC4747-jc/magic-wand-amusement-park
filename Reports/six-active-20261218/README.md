# 六套在用数据及花盆边界复核

按用户最新安排，先完成非打火机数据采集、标注与复核，再优化场景动画。火机暂缓，历史数据保留。本次基于 mr/jc 1de3b84583f6ca3bcfbda88f0712f5ecf31304da，旧七套包 SHA256 92496673b75d2e9dacd4a214a63ddaf0712009af0c947434da46d2854842b676。

筛看 81 张历史待审盆栽缩略图。取 plant-solo-20261217 中两张作训练候选，核对原图和[标注预览](../plant-window-20261218/review.jpg)。[Paul Harrison](https://commons.wikimedia.org/wiki/File:Teahouse.jpg) 上方壁盆、下方长花箱各一框，后者按左边界可见部分标注，排除玻璃反射。Williamzu Hanildrum 的香港入口花盆沿底边框到可见底座。两图原链接见清单与增量 ZIP 中 ATTRIBUTION.txt，回绘预览沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。两张都是触边案例，未增加长边 640 面积小于 32² 的盆栽框。未将不确定的窗台花丛和被遮挡的盆体作负例。

|任务|图像|框|
|---|---:|---:|
|虫类|213|170|
|宠物|130|153|
|家具|109|234|
|雕像|118|100|
|植物|44|64|
|树木|52|48|

运行 python Tools/export_six_active_20261218.py。原七套 726 张减去暂缓的 62 张，再加两张为 666 张，训练/验证/测试 480/96/90，769 框，111 张背景，历史 94 张继续隔离。六套独立类别表。新增 3 框坐标回算，8 次损坏标签拒绝，原向及镜像 dHash 最近距离 15。1373 项回读与 CRC 通过，索引与所有图签路径、类别编号比对通过。Tools/audit_box_scale_20261218.py 支持六套与原七套，旧包重算 CSV 字节不变。

本地 .codex-tmp/yolo-training/six-active-20261218.zip SHA256 a4b6d1704b3bf7779f08f54641cd4791a825d7e8d57fb42c59e457e44709dd7e。远端提供增量、清单、脚本和报告。仍缺独立二审和 PICO 现场数据，未训练、未完成验收。

## 文件 SHA256

- Tools/audit_box_scale_20261218.py  39b9d4db6a31114b6ba8db7b53134538005ba5618618f2770d3cbb2cd23968b3
- Reports/six-active-20261218/scale.csv  da56a5ef829e03a668438f46d8b685ae5e143f8343d904e2c7ce55c6cea834e1
- TrainingData/plant-window-20261218.json  94aeb52e07cb2064132bfe9c88ee03d6af4c6575b330c38721b48e3c39a91c75
- Reports/plant-window-20261218/plant-window.zip  2dbc3f0064290f38a7bd080cf443a9a5f5a080693452bb2e15eae0b59bceb9cb
- Reports/plant-window-20261218/review.jpg  9dde40c19049c60e43a6ba4e4b22f99555cd2660947719b5cca3b6fe7df1d5a7
- Tools/export_six_active_20261218.py  1869129669ae7df001f91fe365929189216c1b8b2109042910e1b33732c85eb7
- Reports/six-active-20261218/index.json  de73dd6bc8a9ddba458b0221a1e662bea6ff6792af6331368b66513d54c6f740
