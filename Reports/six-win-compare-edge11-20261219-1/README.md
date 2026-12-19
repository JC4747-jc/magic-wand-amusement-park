# 贴边椅子与 53 张家具开发图

2026-12-19 19:32 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 d43b6818ae9347dc64bb009e4616e18c00b610bf。8 个检测和计分输入与父提交的 Git 原文 SHA256 逐一匹配。来源见[贴边椅子标注](../edge-chair-20261219/README.md)。

Tools/compare_six_bounded.ps1 -Edge11 以新 RunId 单并发启动 Windows CUDA。SceneRouter 640 像素、置信度 0.399、NMS IoU 0.7、上限 8。11 图各 4 次共 44 次推理。退出 0，最低可用内存采样约 6.14 GiB，进程树最高采样 1246.70 MiB。Tools/check_room53.py 复核原图、真值、权重和逐类计分，沿用同类 IoU ≥ 0.5 一对一匹配。复用前 42 张结果，逐条验证此前 49 个椅子框的分组及漏检状态未变。已看本地 review.png 中 26 组误差，哈希见 audit.json。

|配置|新11图 命中/误报/漏检|新图贴边命中|新图非贴边命中|53图 命中/误报/漏检|合并贴边命中|合并非贴边命中|
|---|---|---|---|---|---|---|
|原配置|6/4/7|4/7|2/5|56/13/34|16/19|14/23|
|716|7/4/6|5/7|2/5|50/29/40|12/19|13/23|
|indoor|7/7/6|4/7|3/5|51/34/39|11/19|13/23|
|dining|7/2/6|3/7|4/5|51/23/39|10/19|14/23|

总数含全部 90 框及 3 张空对照。贴边分组只看面积至少占图 4% 的椅框，剔除 78836084 密集候客区，至任一边不超过 2 像素算贴边。新增 12 个椅框和 1 个沙发框，含人物遮挡、折叠椅重叠及舞台场景。选图受既有误差引导，不能把差异归因于贴边，也不作为独立验收。

新样本中 716 贴边命中略高于原配置，未复现旧组的全面落后。ee47 单人扶手椅被原配置判为床、三候选判为沙发。450e 两把折叠椅均只检出一把。2ddc 访谈图左侧双人沙发均漏检。整体保留原配置，暂停同类补拍循环。下一步清点六套开发资料与新增 63 张的类别、分组及复核资格，定位尚缺的项目实拍与标注。未访问盲审照片，未训练、部署或做 PICO 验收。

## SHA256

- Tools/detail_probe.py  89aa57d82c3f7d68abf005df160076acb0b136a4a36ef44417216847124ccd3d
- Tools/compare_six_bounded.ps1  adc7f0d542f56cc10c3652fa5526e7f2d1a6a94646ea62f0225a8418fdebaed0
- Tools/check_seats17.py  c9def238643db8adfd0b3d5baf6fdffc8925fa67a3cfaf9d2cb9f772d39f02cd
- Tools/check_room42.py  8a1a2151fba682fa736e2c89786fe107b75657a69d19f0812fc286f08011d53b
- Tools/check_room53.py  c2f5d4bd245ed87ac0f81a714667ea8b578d1489b79e47340b65197f5e44e5df
- Reports/six-win-compare-edge11-20261219-1/comparison.json  2b6e6782df3cdc22257b41dd42ec33ae3bc49d8cb57d04f22a891c637321ca8e
- Reports/six-win-compare-edge11-20261219-1/resources.json  4ffd7ad892ed92fc46e8241c4222ac27d282347368195bdaf66d13f21b17b22a
- Reports/six-win-compare-edge11-20261219-1/preflight.json  3816a344e104c63f4bc956fd8e58541aeb2099b746a72cb96b53cccbc4418b07
- Reports/six-win-compare-edge11-20261219-1/audit.json  13f556d5dbf1cfa8867722af39b960b4c2841ebe48aff85552f395f4df1689c8
- Reports/six-win-compare-edge11-20261219-1/pooled.json  3d2b1596b77e881bcbeb0e052f084775c0da99a7a704dabd4b787b1e04d9e7ea
- Reports/six-win-compare-edge11-20261219-1/tables.json  e81e3bd2f94215cf73fb3c65df3daa9e88cd06fd8a13dfeba10d9f09b691e2e0
- Reports/six-win-compare-edge11-20261219-1/chairs.json  82c98f1b0c8ab5045674f88c4e678f7788111b9cb6535a3d9abc47a72cd938b2
- Reports/six-win-compare-edge11-20261219-1/edge.json  eb79295e51f1611db35f3e90a48159aa038fdcaffa5b73eb404c35557786c698
