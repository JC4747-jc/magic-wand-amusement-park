# 新增盆栽来源与近重复筛查

2026-12-18 09:26 +08。来源 mr/jc cbc355a4e63e9d13af48f6d9c711b9fe6a05dfd7，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。

**10191718 暂不用于独立验证。** plant/held-10191718 与训练侧 room/occlusion-10192288 的来源均为 merec0 from Kyoto, Japan。跨场景也按同一来源管理。后续如获复核通过，仅考虑与该训练图同组，避免跨组。其余八张在当前页面未见相同规范化作者字符串，不据此认定来源独立。

本地运行 python -B Tools/check_plant_neighbors.py。校验 685 张照片摘要，仅比较新增 9 图与其之前各图，含 36 对新增图之间的比较。原图或水平翻转的 63 位 DCT 哈希共 6120 对，最近距离 16。盆栽间 ORB 交叉匹配共 558 对，描述子距离小于 40 的最多 8 个。已查看本地 plant-neighbors.png，每行依次为候选、最近两张哈希邻图、最高两张 ORB 邻图，未见明显重复。索引从零开始，绑定 screen.json 内的页面哈希。未访问冻结测试照片。只做筛查，尚无独立二审或正式入组。

## SHA256

- Tools/check_plant_neighbors.py  740d673e2ebf605955a7a2e5caa46e8f99937c3b3b5c2e8c01eb03f119199eb3
- Reports/plant-neighbors-20261218/screen.json  b5c0fe6f08aeea7bf93957a6a04f75281e8607489b4e9aebb4bc895081b81cbe
