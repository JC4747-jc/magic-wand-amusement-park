# 非火机六套 YOLO 数据实读

2026-12-19 21:46 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 7980e307a214d81f00335834c25dcdcd1ae2bdbc。[输入清单](../six786-20261219/manifest.json) SHA256 916bb7a1ae44ab7f3f1f6962a43a8be7fa81589f9bad78739c721082bb5ac946。

|开发用途|记录|空标|逐框核对|
|---|---:|---:|---:|
|训练候选|690|121|872|
|验证候选|96|10|135|

Tools/validate_all786.py 按固定摘要派生受限启动脚本，以 -DatasetOnly 执行。Ultralytics 8.4.212 单线程离线读六套数据，关闭缓存和增强。逐条比对图像与标签哈希、类别、原框和 640 像素补边后坐标。Tools/check_all786.py six-win-val-all786-20261219-r1 独立重算各组成员摘要和计数，12 份一致。跑前跑后输入核对通过。

日志提示 EXIF 损坏。逐图重读定位到 statue/met-253573 和 statue/met-255392，方向读取含默认值均为 1，保留原图。启动时空闲内存 7.759 GiB，外层运行 6.94 秒，采样最低空闲 6.977 GiB，未触发停止。采样无法证明连续峰值。

范围限开发集加载。未加载权重、训练、使用盲审图片或验证设备。三批独立复核仍待回执。

## SHA256

- Tools/load_all786.py  66076e26f8409d2a038888bff6d75761fbf85f8e05ee1b55f6bca50fea22a97c
- Tools/validate_all786.py  2d9c61aedf2cf06ccea657178369317bc4a578093f2cd75dd1ecf4ebf83255a6
- Tools/check_all786.py  d3d10a019176ed365f5d5943b3ed3246602a8ad72d6b16f769efe2c1e233d6b4
- Reports/six-win-val-all786-20261219-r1/preflight.json  175ae0a4b48ebdceeae44ec78ba2c4ad63e18fd1e5226236a723497be837b3d9
- Reports/six-win-val-all786-20261219-r1/resources.json  ae25c7a2a1b05514e451e0a996665bfac9d68c05d3df9543d03336d21e47e554
- Reports/six-win-val-all786-20261219-r1/report.json  b9758b6763aeb8ed7dbeb806c3d2e8fa6707d78024aab3de38dd563e4f10fa11
