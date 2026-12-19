# 整树和雕像开发候选加载检查

2026-12-19 21:38 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 4f5714394e7a737a0ad1751a17be3b318b70bc88。以 [原清单](../six-ready-20261219/manifest.json) 287c8aa77798cd06fea0233c560ed9235346205f5d7466e160918f691270c318、[整树](../tree-meadow-20261219/binding.json) 和 [雕像](../statue-garden-20261219/binding.json) 为输入。完整哈希与逐图划分见[合并清单](../garden207-20261219/candidate.json)。

|开发用途|照片|空标|整树框|普通雕像框|青铜兽框|
|---|---:|---:|---:|---:|---:|
|整树训练候选|60|13|49|—|—|
|整树验证|8|2|7|—|—|
|雕像训练候选|119|21|—|63|70|
|雕像验证|20|2|—|12|6|

核对 185 条原记录的标签、图像、分组和划分，保留 28 张开发验证图。新增 22 张仅放训练候选，4 张暂缓均排除。初版总数误写为 205 触发断言，按原始清单确认 207，核对 44 份新增文件后复用。公牛 35617038 与 geo-3084637 同组。将新图移至验证、解除关联、两图同移验证、去掉原图四种错误均被拒绝。

有界单任务，Ultralytics 离线重读四份列表，校验实际读取的图像、标签、类别和 640 方形缩放补边后全部 207 个框的坐标。无模型推理、训练、独立验收或部署。外部采样最低剩余 RAM 6.75 GiB，任务进程树最高采样 RSS 643.11 MiB，采样间隔不代表连续峰值。

[警告](stderr.txt) 由 PIL 读取两张历史训练图的 EXIF 引发。逐图重新验证解码，met-253573 和 met-255392 方向读取默认值或值 1，已看两图回绘，无明显旋转偏差。TrainingData/statue-profile-split-v4.json 的 provenance 显示 [山羊](https://www.metmuseum.org/art/collection/search/253573) 是镀金陶器，保留原空标，[马](https://www.metmuseum.org/art/collection/search/255392) 是青铜，原框包住目标。未修改源图或元数据。

在已有本地素材和 Windows 训练环境下用 python -B Tools/garden_candidate.py 复建，python -B Tools/check_garden.py six-win-val-garden-20261219-r1 检查本次回执。两套独立 data.yaml 位于 D:/MagicMRTraining/yolo-cuda-20261118/datasets/garden207-98de7553f484 下的 tree 和 statue 文件夹。需要重新加载时用 python -B Tools/validate_garden.py 输出的启动器，指定新的 six-win-val-garden- 前缀 RunId 和 -DatasetOnly，再将本次 artifacts 中的 report.json 原样保存到相应 Reports 运行目录复查。

## SHA256

- Tools/garden_candidate.py  612ebc411c0cf927b0f99730d4a66c7d477fd220b677925b9a18a6bb5cd5747b
- Tools/load_garden.py  1f68e61aca4daf3744af168cfd1807b816cfa4f45fc67ffc5e93affcfb5e0b2d
- Tools/check_garden.py  5747997585d87018e9355fa2c684446bce7de916fb0b43aa67620b8c5be4ec03
- Tools/validate_garden.py  2be47bed63b57b288b55d79b78efb2befcd5b8f3d474f562c08b5ab22efb26b7
- Reports/garden207-20261219/candidate.json  8b45735230b937b7eb23754cda6990c5947f66e7f6369e792b3be9dbc3f19ef8
- Reports/six-win-val-garden-20261219-r1/preflight.json  02968b8078867ec3175198b9cd2421c791b8bd229f6c162e6286802d209adafe
- Reports/six-win-val-garden-20261219-r1/report.json  33bc8c4c9ba7f8c18d111c6534e58f8f4475c45a5af585ce683cb2154e3485e9
- Reports/six-win-val-garden-20261219-r1/resources.json  0877e87c89a2ec01b33d9a8509445aaada8f4165738b9bec7a6b99e9c54c455b
- Reports/six-win-val-garden-20261219-r1/stderr.txt  a17620a2f0549498d639dd763ea16349e7eec09af1e1fa5735d70f7821028243
