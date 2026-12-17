# 盆栽训练集增量与七套检测数据复核

2026-12-17 23:50 +08，基于 mr/jc 312e6cbef0c883d31d6e56b0cda2ffff6db9886b 的[七套数据](../seven-profiles-20261217/README.md)。[逐图索引](index.json)按各目录自己的 data.yaml 解释，保留历史隔离项 94 张。

新采 Commons 34 张，选入 5 张正例和 2 张地栽背景，余下 27 张记录在 [held](../../TrainingData/plant-near-20261217.json)，未作负例。另从旧家具待审照片选茶几盆栽 41981804，玻璃倒影不标，材质未确认，家具状态不变。[8 张增量包](../plant-near-20261217/plant-near.zip)含来源和许可，已看[回绘](../plant-near-20261217/review.jpg)。窗台按每盆一框，共七盆。另复核本地 Open Images 3f26f78e96430d20 和 133667cd04b760e7 两张旧标注和回绘，均只供本项目训练，来源原划分为 Open Images validation，不能再当作独立评测。满幅草叶 326c062e0b66f5af 暂不纳入。

盆栽共 20/5/11 张，28/5/18 框。七套共 601 对，训练 457、验证 64、测试 80，654 框，116 张背景。10 张增量与导出图比对 SHA256、解码像素和 dHash（汉明距离 ≤5 无命中），与原索引及隔离条目比对 ID、文件哈希及已记录来源组。不同账户别名仍可能漏检。8 个故意改错的标签均被拒绝。

在仓库根目录用含 Pillow 的 Python 运行 Tools/extend_plant_near_20261217.py，需要索引 extension_inputs 对应的本地材料和原图。完整本机包 .codex-tmp/yolo-training/seven-plant-20261217.zip 的 SHA256 为 dfa6fa00e2df9a24cb2c18c042d4f98bfd7bd563484bb8e781ef39a0242db124。回读 1237 项，旧包除索引外 1215 项逐字节相同。只交付增量包、清单、回绘、工具、索引和本说明。未训练，未验证 PICO，未补齐火机 v6 原图。

## 文件 SHA256

- TrainingData/plant-near-20261217.json  d78a14eb68d1e1e99e638c58addf3d9a41668b034caf4d4e02365211e4b6f3e3
- Reports/plant-near-20261217/plant-near.zip  e5fdf6d4d46d2ff578fbc6a9d574a125fb5ebe7c3daed757daffe8d173ed7e50
- Reports/plant-near-20261217/review.jpg  21f5c5b41d1e1edb0b72158557396ce0397d9d0b0cc977340c44a932fd792d2f
- Tools/extend_plant_near_20261217.py  e28bdad37b4b038166e748ffe1af8f7c1d1aaed3433f673897ee14aa3c14b4e4
- Reports/seven-plant-20261217/index.json  0203bc8a8181eb7dc57b7d1ea15245dfa049ed92f05b1b407526dff44d640e4d
