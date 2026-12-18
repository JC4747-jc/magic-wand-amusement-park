# 拥挤场景输出上限对照

2026-12-18 09:08 +08。来源 mr/jc ad2f587b703ef3f693d6bfa981bd0e96531a40e6，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。训练图开发诊断，未改变生产配置、权重或原标注。历史 8 框结果与检查器使用来源提交版本。

盆栽 47 张、出租屋 77 张逐图对照，仅在临时场景配置把 max_det 从 8 改为 16。服务源码、开发模型、数据包、图片、标注、推理配置和环境字段核对一致。前 8 框含置信度和坐标逐项相同。119 图无变化。表内为增量，编号从零开始。

|图号|新增命中|新增未匹配|同类去重后新增未匹配|
|---|---:|---:|---:|
|51|4|1|1|
|22|1|2|2|
|50|0|1|0|
|65|1|2|0|
|69|1|0|0|

按同类 IoU ≥ 0.5 一对一匹配，两场景合计 255 个标注，命中从 239 增至 246，未匹配预测从 12 增至 18。同类 IoU > 0.5 离线去重后未匹配预测从 7 增至 10，匹配目标集合在各自去重前后保持一致。delta.json 记录每一新增框的排名、匹配编号及去重结果。

已查看五张标框图。51 新增四盆，另有一个局部花冠框。50、65 额外椅框与已有检测重合。69 找回左侧椅子。22 找回一张桌子，左边缘被截断的椅子与现有标注交并比仅 0.394，右侧高脚桌与餐桌标注无交集，需二审确认类别边界。保留这些目标的完整标注。优先在非训练图核查高密度场景和高脚桌范围，不能据此认定泛化改善。

运行 pwsh -NoProfile -File Tools/compare_six_bounded.ps1 -RunId six-win-compare-limitaudit-20261218-1 -TrainAudit -LimitAudit（新目录），产物 report.json 对应 comparison.json。python -B Tools/check_limit_audit.py 需要本地开发包和基准报告，生成 delta.json 以及本地 limit-编号.png。采样最低空闲 RAM 5.601 GiB，任务树最高采样 RSS 1295.09 MiB。未触发资源保护。

## SHA256

- Tools/compare_train_dev.py  d95a13e516bb64c073af2ac60018180b78f1fd4520382b661c1b742200ba720a
- Tools/compare_six_bounded.ps1  5ad74a834b3a93c70f5134e218f5f66020d2e4617014f8fbb004c0a55dc8e04d
- Tools/check_limit_audit.py  6a87cb61054f444c6ce17fb03df1dbd5d101733bf16d58e2a1e81cdba7421a2f
- Reports/six-win-compare-limitaudit-20261218-1/comparison.json  1be5d9f8ea71f38b751868e3c5bc32c33d68a2064c0a13984c361e75056166ba
- Reports/six-win-compare-limitaudit-20261218-1/resources.json  3ed267b07ae7525329366242ff7bacf73fa10700f093a4d5803ba4ed37a176e9
- Reports/six-win-compare-limitaudit-20261218-1/preflight.json  e9d14e0bcd2ddccab926d0d11e2aeae01be7339473bbb9d4473c0c78f078b101
- Reports/six-win-compare-limitaudit-20261218-1/delta.json  96a199c7fe5304d3e1e549ddf8d050ff17e82ddfefcf48d94292ba29e88ee741
