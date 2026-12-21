# 树木易混淆负例候选

2026-12-21，源 d0f000a65393adb389ec3528dee42b461558ab08。沿用 [716 清单](../six-ready-20261219/manifest.json) 的训练分组及[上次诊断](../tree-context-20261221/README.md)的 candidate 与 confusers 权重。原 60 盆栽、83 家具、106 雕像训练条目按图像摘要去重后 246 张。首轮清单检查发现 statue/geograph-2281500 与 tree/geo-4442089 同组，排除后 245 张。未读取验证图、隔离测试图或盲审图片。摘要和已有分组不能保证采集地点独立。

运行 prepare.py，然后用 Tools/tree_context_bounded.ps1 -RunId tree-baseline-negatives-20261221 进行单工 CUDA 推理。640 输入、置信度 .399、NMS .7、每图至多 8 框。只筛选 Tree。采样可用内存最低 5.622 GiB。无新训练。

|至少一框 ≥ .5 的图数|盆栽 60|家具 80|雕像 105|合计|
|---|---:|---:|---:|---:|
|candidate|14|3|16|33|
|confusers|7|5|5|17|

两版重叠 8 张，合计 42 张。逐一查看原图，见 review.json。19 张无树，其中 4 张同一馆藏分组，仅留一张。16 张候选来自 16 个既有组（7 盆栽、4 家具、5 雕像）。26 张暂缓，含盆景、林木、画中树、难判植物及同组样本。未独立复核，不作为性能测评。未取得明确石十字架负例。

本机运行 verify.py --stage 生成独立目录 D:/MagicMRTraining/yolo-cuda-20261118/datasets/tree-negatives-6466bb7c12f7/train，已复查 16 个图片哈希和 16 份空标签。无参数可复核来源和已有目录。未改原标注，未合入训练。仅上传记录及代码，图像和模型保留本机。

## SHA256

- Tools/tree_context.py  f96fca56bcd79c22a4572a18be24425796a9499adfdd89011a2b88dca245375e
- Reports/tree-negatives-20261221/prepare.py  be7ea1279653ea4244366d49b1fa7271412256fe50c0aec832952ff0c3a2c8da
- Reports/tree-negatives-20261221/plan.json  56045de1fc91a88e9c45c22000b7ed6d166bb78b50fa7ae4a7ed4675ca57152e
- Reports/tree-negatives-20261221/report.json  e3ba6c10fe3d557b3ae357c0eb60c08c3b22383f72025a7016ec3502ed0276ce
- Reports/tree-negatives-20261221/resources.json  e9686c9736137281474ce24498e790acb05379e87db1dba06abeadc726ef4b29
- Reports/tree-negatives-20261221/verify.py  5cdd2cd86e0b37faa4840bb3e236f1259191864f7cefa3ffb4508987b2c5c0e5
- Reports/tree-negatives-20261221/review.json  6466bb7c12f7f88146cd040eef8bd724e20f02bcbd021e255320ae92f3308232
