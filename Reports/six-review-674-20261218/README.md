# 六组非火机标注复核

2026-12-18 07:42 +08，来源 mr/jc 1032df21bb01a3179debe3031aae3c2358f83b8b。只交付复核工具和覆盖证据。依赖原工作站的本地素材，输入哈希见 coverage.json。运行 python Tools/review_six_674.py 生成 .codex-tmp/yolo-training/six-review-674.html，可在命令后附导出的 JSON 路径核对回执。浏览器本地记录请另行导出。未提供回执时 missing 只代表本次调用未读入记录。

674 张不同文件，827 框。R2 训练侧 554 张（含候选）、开发验证 96 张，另列家具增量 9 张、整图诊断 10 张、局部诊断 5 张。局部只检查指定两目标。原页四张未入包样本不迁入。排除冻结集与打火机。文件去重不能证明拍摄对象独立。

|类别|训练侧框|开发验证框|家具增量框|整图诊断框|局部诊断框|
|---|---:|---:|---:|---:|---:|
|PottedPlant|66|15|0|0|0|
|Cockroach|63|8|0|0|0|
|Spider|77|7|0|0|0|
|chair|88|28|17|1|6|
|couch|24|9|0|0|0|
|bed|24|8|10|20|0|
|dining table|23|7|3|0|0|
|Statue|57|12|0|0|0|
|BronzeBeast|62|6|0|0|0|
|Tree|36|7|0|0|4|
|Cat|66|15|0|0|0|
|Dog|45|13|0|0|0|

复核页 SHA256 4814928bc8c34858aba1e5abb4c0491f55e46c0eefb0da4db81a55891c385682。python Tools/check_six_674.py 校验合成回执、8 项拒绝测试和 Edge 筛选与导航。查看了默认盆栽页及局部树木页截图。测试记录隔离，未取得独立二审证据。未做生产映射验收、模型部署或 PICO 测试。

## SHA256

- Tools/review_six_674.py  c24ea8940c19dc4396ad749a55de77d3f56a2d1166373cbc219add601b9459c4
- Tools/check_six_674.py  f7c2118e1a8dfb2dbad1e2209cd294fb9b9a240a5a215e63b694d342ca9659eb
- Reports/six-review-674-20261218/coverage.json  7608db18c727dceefc23332080d9e48c36ec07034151ca6e74f61e50fad5a257
- Reports/six-review-674-20261218/checks.json  83f876c5f75f69eb88fa3c87eb7dffc8f725f3431c153a78a4bd131d949fa823
