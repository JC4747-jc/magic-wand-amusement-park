# 四场景训练图漏框核查

2026-12-18 09:05 +08，来源 mr/jc 1aa00ffd9a8f0b3908ceea8bba0ef8433e61b9f4，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。开发候选与本地数据包、输入文件哈希详见 comparison.json。仅回放训练侧 277 图，含出租屋新增候选。没有使用独立测试集、修改生产权重、改标或完成设备验收。

|场景|图|命中/误报/漏检|小目标漏检/总数|多目标图漏检/目标数|离线去重后误报|
|---|---:|---|---|---|---:|
|盆栽|47|62/0/4|1/9|4/48|0|
|整树|47|35/1/1|1/3|0/4|0|
|石像|106|116/6/3|2/11|3/64|1|
|出租屋|77|177/12/12|4/19|12/151|7|

按置信度降序，同类 IoU ≥ 0.5 一对一匹配。以原图框坐标取整后按长边 640 折算，短边不足 48 算小目标。53 张空标图无误报。同类 IoU > 0.5 离线去重后误报 19 → 8，逐框核对没有丢失已匹配目标。不能外推至未见数据。

已查看 23 张差异图的标框缩略图。以下编号为 674 图清单零基索引，recount.json 的框编号同样从零开始。

- 51 阶梯上 12 盆花只返回 8 框。65、69 各有 9 个桌椅目标，各输出 8 框。SceneRouter 按场景覆盖基础 max_det，植物和出租屋上限各为 8，三图合计至少漏 6 个。需单独提高候选上限对照才能确认模型能否检出余下目标。22、50 也触顶。保留完整标注。
- 29 是地平线的小树。9 远处雕像漏检，25、108 匹配坐骑却漏了骑手，应分别评估两类。425 双床只匹配一床，651 餐桌周围椅子重叠。保留独立二审，不能按预测反改原标注。

复现使用 pwsh -NoProfile -File Tools/compare_six_bounded.ps1 -RunId six-win-compare-trainaudit-20261218-2 -TrainAudit（新目录）。首次运行因默认 JPG 无法处理 PNG，已改为核对归档实际文件名和哈希。将产物 report.json 存为本目录 comparison.json 后运行 python -B Tools/check_train_replay.py。需本地原始压缩包。采样最低空闲 RAM 5.683 GiB，任务树最高采样 RSS 1306.18 MiB，未触发资源保护。

## SHA256

- Tools/compare_train_dev.py  94417f1652ad3510e6cade626134a224f9f3a46cbe40a8f8edd9751d9eb71339
- Tools/compare_six_bounded.ps1  44420c1414de5096c03e7f796f3d82d6f62c73f2bf29bde4508ac5158fbdd26d
- Tools/check_train_replay.py  cf3c95a92d3468dfd063c8178797e29a5209df3f410d9ee2e6a1838011ab19e5
- Reports/six-win-compare-trainaudit-20261218-2/comparison.json  a3d48c470a3d123db39201d7d2fe0f16118705cd37ea4011bd56c729276a994e
- Reports/six-win-compare-trainaudit-20261218-2/resources.json  96484c37a9a83ead5274e85b72c10b183bad6a5b5d42c48e604c96c6e1539dcb
- Reports/six-win-compare-trainaudit-20261218-2/preflight.json  9a36a61c075b83500804350e2dfa93ba9373817db1bca99ad761e95545eae356
- Reports/six-win-compare-trainaudit-20261218-2/recount.json  dcdd6251e4ba1069f39df46afd2d1b6949ec1e7c7d0a2439f73772ad78c4ba24
