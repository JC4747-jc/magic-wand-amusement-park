# 宠物与雕像开发集回放 · 2026-12-19 16:42 +08

基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 f6536cb93cf0b396b470074cfc2f8535a446426f。沿用有界训练与验证入口，pet-716-smoke 1 轮、pet-716 20 轮，分别执行 -Compare716 pet 和 statue。四次采样最低可用内存 5.817 GiB。宠物首次报告复核清单缺 occlusion，补齐后用同一份输出重验。雕像复用 [pose](../statue-pose-20261218/README.md)，verify_pose 比对归档 SHA256、训练 106 张及验证 20 张的相对路径、文件哈希、框数、类别、坐标（容差 1e-6），未重复训练。

|权重与训练图数|mAP50|mAP50–95|命中 / 误报 / 漏检|
|---|---:|---:|---|
|宠物 prior 98|.6360|.4224|16 / 14 / 12|
|宠物 occlusion 104|.7304|.5332|19 / 8 / 9|
|宠物 candidate 108|.7569|.4297|20 / 8 / 8|
|雕像 prior 79|.8952|.5869|15 / 10 / 3|
|雕像 rider 89|.8728|.6058|14 / 2 / 4|
|雕像 pack 95|.8744|.6240|15 / 2 / 3|
|雕像 pose 106|.9479|.6612|15 / 4 / 3|

每套内同一起点及训练参数。AP 使用验证器，计数取 SceneRouter 离线真实模型推理，临时配置，640、置信度 .399、NMS .7、同类 IoU ≥ .5，宠物上限 8，雕像 32。check_716_results.py 复算 16×3 和 20×4 逐图输出。与此前雕像 38 张子集范围不同。仅开发集，无独立二审、冻结集或 PICO 验收，未替换生产权重。

已看本机 .codex-tmp/pet716qc.jpg（46ee57740400）及 statue716qc.jpg（f518281890a9）全部 15 张候选出错图。宠物猫 10/15、狗 10/13，兔子 113518510 误报猫、玩具 106512385 误报狗，30978667 两只被遮挡的小猫漏检。雕像人像 9/12、兽像 6/6，38053624 人像误报兽像，33248743 熊像重复框。与 pack 相同命中但多两次误报。保留对照，后续应在新来源复核遮挡、相似负例与重复框。

## SHA256

- Tools/compare_candidates_716.py  7f92963d39a74a27f85bf95b6cb1a800155074fc6539b8c40f0c9c5f4a83ba9e
- Tools/check_716_results.py  430b8c3e2375cf3e764e151458a7d55a7630eb33b22ea4ac5f36a20ba8bbd84e
- Reports/pet-716-results-20261219/smoke.json  a6de135058f0f3649eed9d17fddaff4970bca431a3f3ae223952c7da927880a5
- Reports/pet-716-results-20261219/fit.json  d5694c7473cc4ca663ab94241aed1fc935badea7002b5fccd5f4140e1c895f73
- Reports/pet-716-results-20261219/comparison.json  e96732aa2712a738af8f16f726c733a0cd6b7ad2237b9052dd14e01e63aa0e51
- Reports/pet-win-716-smoke-20261219/resources.json  17918b194ce66e53855046dc7113ede22845336c18e946adc2f54bd027ca9d1b
- Reports/pet-win-716-fit-20261219/resources.json  0e409090eced6e364dbcd703fad1d173c6e1e19d5c0507761bae5c5be619c04e
- Reports/six-win-val-pet716-20261219-1/resources.json  438efe31ce9cbd81accf49bc6654554840ba033c6fa1e938439f4f66521f0d64
- Reports/statue-716-results-20261219/comparison.json  0585df50315fc1345e1c173be9fef25a166145055972eb2f3de0f3c4cc7b6c46
- Reports/six-win-val-statue716-20261219-1/resources.json  fe212cfc2084ecd924d2a0124e32cba8316caa43ad361205c45869016af0c78c
