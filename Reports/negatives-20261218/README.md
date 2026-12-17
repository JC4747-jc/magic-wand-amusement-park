# 花纹餐具、电杆误报与远景柳树补框建议

2026-12-18 +08，来源 mr/jc 8598c2ac98edcc7b2f9f930816f8682d3ed45da6，本机基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。只做开发诊断。未改 624 包、固定标签或生产权重，90 张冻结测试未参与选模。之前 29 张加本次 15 张，共 44 张隔离诊断。

从 Commons 逐图检查 34 张，10 张瓷器无真实盆栽，5 张杆线照片无可独立分辨的整树。其余 19 张不纳入，包含树木、树冠边界不明或与目标干扰物不符的场景。空标签仅对各自配置有效。TrainingData/negatives-20261218.json 保留作者、来源页、许可及哈希，图片和元数据缓存在本机 .codex-tmp/yolo-training/negatives-20261218。Tools/prepare_negatives.py 核对来源、图像及镜像相似度，73083 次比对无冲突，未获独立二审。

Tools/probe_negatives_bounded.ps1 -RunId six-win-compare-negatives-20261218-1 单进程使用 SceneRouter，最低可用 RAM 采样 6.246 GiB。Tools/check_negatives.py 校验与前次验证的模型和配置一致，复算空标签、误报框及过滤结果。输入 640，置信度 0.399，NMS 0.7。误报图数按未过滤结果计。

|配置|误报图数|原始误报框|过滤后误报框|
|---|---:|---:|---:|
|盆栽现用|0/10|0|0|
|盆栽原迁移|3/10|4|4|
|盆栽增样|5/10|9|6|
|树原迁移|1/5|1|1|
|树增样|1/5|1|1|

两套树模型均误报 34693795 带巢电杆。瓷器 152755468、171342727、186138637 对两套盆栽迁移模型均有干扰。抽样针对既知问题，不能推断实际场景发生率。保持原配置，下次训练补不同来源的花纹瓷器与带巢杆线，避免把这批诊断图片用作训练。

## 柳树复核

对照[整树约定](../seven-tree-20261217/README.md)、[远树先例](../seven-tree-far-20261218/README.md)、[垂柳四图](../willow-valid-20261217/review.jpg)、另外三张验证原图及上次查看的 9002176 电杆。34656434 右后方柳树可辨树冠、单独树干和落地点，建议补框 [802,676,957,843]。其余三张垂柳未见同样明确的第二株，3102594 的远林、8237866 顶部枝条不拆，40489878 木杆与 9002176 电杆维持背景。候选文件包含前后两棵树，反算像素框通过。候选在查看预测后提出，不能代替独立二审。原标签的候选对照 TP/FP/FN 为 6/1/0 与 6/2/0，补框假设下为 6/1/1 与 7/1/0。未据此换模型。

## SHA256

- Tools/prepare_negatives.py  36dd393042fbc9f5697b5b5d5ad3c1b350a2e3261b1c8ba730e76b68f5ec55c1
- Tools/probe_negatives.py  3fcba870b7c3c639ba1a31c17316f8f931fc68adc704e130858222856ed0a7f5
- Tools/probe_negatives_bounded.ps1  cee248327b2c756829319eeca4d5a0948ef085cc70c5166639ce0f4ae7f9e7cf
- Tools/check_negatives.py  6f96aa54b5c72c034d34c29432e25f774eee13193b02042bb85ec31f3a140eb4
- TrainingData/negatives-20261218.json  0cc90ffd8e8b3aa6f2680472a25f0c19665dfc94a500a9baef6bc0e26008d21e
- Reports/negatives-20261218/labels.zip  786f403541d1e49dc4f2ef75346391d831eec22e51a874b5b4a423c9a110cb57
- Reports/negatives-20261218/audit.json  6165ada40e844be603c58d8d643a672d45d34b320b0abc97b6d63720f1726604
- Reports/six-win-compare-negatives-20261218-1/resources.json  885977cf53030128adbf61a9c969926b4b1055e89645db60f9fb2ef2ec079031
- Reports/negatives-20261218/comparison.json  16ba4f81ea381c79a9f84048d850cc2a36d7e673407697a9a620df020f4ab6b5
- Reports/negatives-20261218/commons-34656434.proposed.txt  cfb0809b8130b6e45eb493dda1c53f926f6da4d5f73fcdd9d9171c9687365a16
