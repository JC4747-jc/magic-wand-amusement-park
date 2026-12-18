# 密集盆栽指定目标诊断

2026-12-18 09:20 +08。来源 mr/jc 55f3aa3fb558a6c9d5fb91444b4b88244ee48253，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。只复用原有 Commons 暂存图。[来源、许可和标注](../plant-dense-20261218/labels.json)。未修改原包、分组、权重或生产设置。

## 筛选记录

之前筛查本地 299 张缩略图时仅排除了 674 图清单，仍有 26 张测试图（盆栽 6、家具 20）。本轮另看了其中 78768271 的原图。不能再将这些照片表述为从未查看。没有在两次密集场景实验中对这些测试图推理、标注或训练。保留原分组，严格盲测需另采未看过的样本。[查看范围和输入摘要](../plant-dense-20261218/screen.json)。

后续本地选图使用 screen_held_photos.py 生成的 density-held-only.json。按植物和家具清单中的暂存状态、编号、来源页、图片摘要筛选，排除已分组记录和 674 图哈希。原 299 条中保留 273 条仅供查看。此次三图对 58 张开发图做 ORB 交叉匹配，距离小于 40 的最多 4 对，不能单独证明地点独立。

## 结果

手工指定 27 个目标，已查看三张标注回绘和三张预测图。只计同类 IoU ≥ 0.5 一对一命中，未指定区域不算负例，不估算精确率。按置信度排序，前八个预测一致。离线同类 IoU > 0.5 去重没有改变命中集合。

|照片|指定目标|上限 8 命中|上限 16 命中|
|---|---:|---:|---:|
|40962447 露台上排|11|6|7|
|108987691 室内重叠盆栽|8|1|1|
|125417690 窗前盆栽|8|3|3|

仅露台第 8 盆新增命中。室内两图分别只输出 2、3 框，增加输出上限无法解决这些漏检。优先补拍有清楚盆沿、前后遮挡和逆光的室内组合，复核同盆多茎及被遮挡盆体的边界。当前标签仅供指定目标回放，不可当成整图训练标签或独立验收结果。

## 复现

本地原始归档就绪后依次运行 python -B Tools/screen_held_photos.py、python -B Tools/prepare_dense_plant.py、pwsh -NoProfile -File Tools/compare_six_bounded.ps1 -RunId six-win-compare-denseplant-20261218-1 -TrainAudit -DenseAudit -PlantTargets（新目录）、python -B Tools/check_dense_plant.py。原始报告摘要在 delta.json，发布版仅把权重路径相对化。最低采样可用 RAM 6.005 GiB，任务树最大采样 RSS 805.79 MiB。

## SHA256

- Tools/screen_held_photos.py  b3bec15a08601c047a4bfe32e8c956f549c5510c89adbfbf4bf0a4fc37a2488e
- Tools/prepare_dense_plant.py  6d1a35efcbafb20fe3995fd291f95e6b2705a311eea7f806a8f7d9ce0b8dc7a1
- Tools/check_dense_plant.py  1b62eada928f72ae2826fcba2ca2aeda946089def86bfad864a67100b39e387f
- Tools/compare_train_dev.py  c5f27a679207e55bdbf889832fcf4315bb12e26d6eb3fe297997809f9293bf07
- Tools/compare_six_bounded.ps1  82c3db4552141c22aeb6602ab8bc1f461652097d444bf46a3c5a057c38c8babb
- Reports/plant-dense-20261218/labels.json  03096b819237da583733aea5ece81e9969b0d46af502652bc63e6295dd8232a1
- Reports/plant-dense-20261218/screen.json  d142a1f7f569d78cdf1383eb92d2cd743f65e6a7f37ed4f61312738baca68d65
- Reports/six-win-compare-denseplant-20261218-1/comparison.json  4dce73928fbea86cfa352432962fc67eb22bc0f8cf04fdbffa38971c9694f0df
- Reports/six-win-compare-denseplant-20261218-1/resources.json  1610c08dc25e2d7180fe374a75a48253d445eaf6f6b37f91ed15e340c54940f6
- Reports/six-win-compare-denseplant-20261218-1/preflight.json  50a14d0d6a0f9a34958ec28e0c11a8b8519bef6a6234b4f4fd58082c7ba06e23
- Reports/six-win-compare-denseplant-20261218-1/delta.json  f71e9174de0212ad2b62483f9e1a657dfe2d317a28a8490b7779c8396ec621a4
