# 餐厅遮挡图补标与复核

2026-12-18 09:47 +08，来源 mr/jc e2b417b269d742d65938de1907257bb2b3a2dd63，本地基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。仅使用已参与开发诊断的三张 Commons 照片。未读取独立复核队列照片，未更改训练包、验证集或模型。

|照片|椅子|餐桌|复核重点|
|---|---:|---:|---|
|[Rick Harris](https://commons.wikimedia.org/wiki/File:Dinner_table_and_chairs.jpg)|7|1|两侧重叠椅背，另有靠墙椅。右中排第 6 框回绘后向下补至座面，椅腿归属仍需复核|
|[Huhu Uet](https://commons.wikimedia.org/wiki/File:Bandrei%C3%9Ferkate_Haseldorf_09.jpg)|5|1|左边叠椅、后排露出的椅背及蕾丝桌布下的桌腿|
|[Vaibhavratnaparkhi](https://commons.wikimedia.org/wiki/File:Dining_table_brown.jpg)|6|1|六把椅子，侧边软包未确认类别，禁止当作全图负样本|

每图从两把指定椅子的局部标注开始，保留旧框供比较。净增 12 把椅子和 3 张桌子。候选文本按原图归一化，0 为 chair，3 为 dining table。binding.json 记录来源、各图许可及改前改后像素框。已查看三张原图和回绘，初稿右中排仅圈到椅背，修订版本另存 R1 并看过新回绘。只核实开发侧候选，未收到独立复核结论。

在已有工作站缓存上执行 python -B Tools/review_dining.py，打开 .codex-tmp/yolo-training/six-review-dining-r1.html，默认显示三张餐厅图。可用 --migrate 旧回执 新路径 另存未改动项。用 python -B Tools/check_review_dining.py 检查文本坐标回算、Edge 范围切换、原框模式禁录与候选模式恢复、合成全量旧回执保留 682 条及三项重审后合并至 685 条。旧版直接带入变更项和原地覆盖均被拒绝。checks.json 的模拟结果不计入人工审核。两张树木局部图因树冠交叠和远处树木归属不明，仍仅按原指定目标使用。

## SHA256

- Tools/review_dining.py  5be411ea38d60832d5cb980deb9a6b8992a1267fc9ceeadefd64ab8dc22c022f
- Tools/check_review_dining.py  0e8c38fb955f24e3892e5866e8e77fccf2e2abaf5e2ee610aeb7be1870387b5a
- Reports/review-dining-r1-20261218/binding.json  3a02abfee0dcde1836e2624420fdd0b66dd9c5e1b4434de47fc061cd28a5bb70
- Reports/review-dining-r1-20261218/checks.json  48669231ad3127439f5cb2470d00747bb0e22cd04b710b476d272fd684d5fd01
- Reports/review-dining-r1-20261218/labels/1020914.candidate.txt  b11c3a1ae888860f91c9ad32ecb52eaee54761a59583137a46bbdea18b80945f
- Reports/review-dining-r1-20261218/labels/4784878.candidate.txt  0a8a3a97fd1c106b60cf7cac36d6096d2cd863f00fa51e3132b4cb7bcf80eb35
- Reports/review-dining-r1-20261218/labels/152000275.candidate.txt  ba62d08684a412ffcd488cd71140be11649102073869c4e26e5088c9446fc230
