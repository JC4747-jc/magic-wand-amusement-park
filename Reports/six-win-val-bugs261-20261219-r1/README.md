# 虫类 261 张开发候选的 YOLO 加载检查

2026-12-19 21:22 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc ec1aa35db48f782b072fc27af30c565783e65a3f。沿用 [同源隔离候选](../source-boundary794-20261219/candidate.json) 98c71b9af14ae587d2c768554fafa8fa045fac9aaf9fb3e911307db15242900c，新增 [34 张开发标注](../picf828-20261219/bugs34.zip) 80dbfba2a8aff08f436662a6a29385e6d810ff9bd88ac62d7a5b03a5ae1a7eee。

|开发用途|图像|空标|蟑螂框|蜘蛛框|
|---|---:|---:|---:|---:|
|训练候选|245|50|88|115|
|验证|16|1|8|7|

[候选清单](../bugs261-20261219/candidate.json) 保留原 211 张训练候选和 16 张验证图，排除 oi-41eec28d727a251d，保留验证图 commons-63872375。34 张新增图均已看过，30 个来源组全部放在训练候选侧，原验证列表按字节不变。仅新增 34 份图像及对应标签，旧数据引用绝对路径。机器本地目录 D:/MagicMRTraining/yolo-cuda-20261118/datasets/bugs261-61a2ff63b71e。

Ultralytics 8.4.212 和 Torch 2.14.1+cu126，离线无增强，关闭标签缓存。逐张核对图片和标签哈希、实际读入的归一化框与类别，以及 640×640 输出张量。新增 640×480 帧上下各补 80 像素后，逐框检查中心与宽高，绝对误差容限 0.000001。另核对来源分组、清单成员和启动器、执行器、运行回执。外部采样剩余内存最低约 6.58 GiB，任务进程树 RSS 最高约 647 MiB，采样有间隔。未启动训练或加载模型，未独立验收或部署。三批盲审仍待回执。

## 复查

同一 Windows 环境且具备本地素材时运行 python -B Tools/bugs261_candidate.py 复建清单，再运行 python -B Tools/check_bugs261.py six-win-val-bugs261-20261219-r1 复核已保存回执。需要重新验证加载时，运行 python -B Tools/validate_bugs261.py 得到有界启动器路径，用新的 six-win-val-bugs261- 前缀 RunId 和 -DatasetOnly 运行该脚本。将对应 .codex-tmp/yolo-training/artifacts 下的 report.json 原样存入本次 Reports 运行目录再检查。

## SHA256

- Tools/bugs261_candidate.py  8472c89ec2409e3e2c38c97b4541019bdf349ed4c648e070fb330a018b998038
- Tools/load_bugs261.py  e27edaac5ed6d7a9d68a32e7160036f9e8fbaf805a8b8547af807cf8806c92c3
- Tools/check_bugs261.py  a34204e73a911e78b2cf3a026c1586b9e7176e7a4403d09e33cc3dade4379cb8
- Tools/validate_bugs261.py  d11fdcd188b6078b3ada6676ead125ebc29c784cecbef4e85c25668ca81ffe4d
- Reports/bugs261-20261219/candidate.json  43b3a5cc85506949e3e6217f1ff3c1f3725f7c1a809e5286e30ca1bda96e9367
- Reports/six-win-val-bugs261-20261219-r1/preflight.json  f49d02478f5214ae0b4c889810258a15f57ab8fc0577677ab4297a2564922760
- Reports/six-win-val-bugs261-20261219-r1/report.json  4db3bcd0bc5d7711699f79327e6c9836b53e4f916650f425a6c90cd6458537ac
- Reports/six-win-val-bugs261-20261219-r1/resources.json  1d2098fe5fcf890552d8fae7fa3c8a4412aa4e57a8d2acc160ebfcae8daad7b2
