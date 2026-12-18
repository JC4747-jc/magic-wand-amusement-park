# 室内盆栽遮挡与逆光复核

2026-12-18 09:24 +08。来源 mr/jc 4be7136c1f0c260ef746f7111902257cd230cf3e，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。

本轮只从 density-held-only.json 中选图。六张暂存实拍首次标 12 框，另接入上批三张 27 框。九张合计 39 框，作者、许可、照片链接、原图摘要、坐标和范围见 binding.json。五张整图候选 11 框，覆盖逆光、多茎共盆、盆沿及叶尖截断、相邻容器。四张指定目标 28 框，其中 97433742 仅核对右侧方盆。未指定区域不可作负例。未入训练或冻结测试，未改生产配置。

本地依赖历史 676 页、原照片和上轮标签。运行 python -B Tools/review_plant_edges.py 并打开 .codex-tmp/yolo-training/six-review-plants.html。默认展示九张盆栽，重点复核共十五张，全部照片共 685 张。点击右侧框号可单独查看。上版导出的记录可直接导入。用 python -B Tools/review_plant_edges.py 回执文件 校验导出。

python -B Tools/check_review_plant_edges.py 使用临时 Edge 配置和模拟回执。已验证原 676 条可导入，28 组冲突和错配被拦截，新增页 39 框、范围提示、单独计数和记录绑定正确。已查看 plants-review-grid.png 和 plant-edges-partial.png、plant-edges-window.png。测试不代表独立二审。尚需确认边界、来源分组和与既有图的相似性。

## SHA256

- Tools/review_plant_edges.py  ea18ba0b15bfc35e78a4f97131257b118415ac1dd79f7c59bb17045f9b521143
- Tools/check_review_plant_edges.py  274b2c17c9a4e4f07120926615c4bd6760c8d539f7e636750a22823e1157779d
- Reports/review-plant-edges-20261218/binding.json  c303b2626a6fbc90dfc7c0d9f027a4d7b30d8fbaf6be716a13d0ade11487b75b
- Reports/review-plant-edges-20261218/checks.json  b0ed1b1e50de34e62e6040ae8b3e454d0174889d54e465e172cbf92d6344f51e
- Reports/review-plant-edges-20261218/labels/10191718.edge.txt  3812f8ae67c1e471d7d1d75250e0dc63f0412799f3ee1f511ddf3fc8858e024f
- Reports/review-plant-edges-20261218/labels/51376951.edge.txt  ebeabde3033cb25ad62a9769265759a518b3bd072bfa87129f84a56359bb6622
- Reports/review-plant-edges-20261218/labels/55021393.edge.txt  6ef3f9440b80582de123a198492560a5c2ec35bf15512cc0cbb6acf862fc4b3d
- Reports/review-plant-edges-20261218/labels/138142501.edge.txt  fc333410d113eba5fa1f66e1292f3662c51e50915a689251e41f87e4433aa82f
- Reports/review-plant-edges-20261218/labels/113061897.edge.txt  c040744d00aa7e38f730923e0d1e93b307cd4b4cf800788743e79c947694a946
- Reports/review-plant-edges-20261218/labels/97433742.target.txt  2e958c5f99f2342b9ca14cd767c95399fadd7145600502115010e2f90950ed04
