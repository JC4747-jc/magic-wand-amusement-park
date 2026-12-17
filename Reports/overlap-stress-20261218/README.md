# 相邻床、遮挡椅与树冠重叠的开发检查

2026-12-18 07:17 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 f64166519bde1f178ebd417aa6f30e8c6d371954。只提交开发标注、工具与检查证据，不改生产设置、权重和任何数据分集。

从本地 Commons 缓存 217 张候选中选 7 张。来源、署名、许可、像素大小和摘要见 TrainingData 清单，原图留在本地。已逐张看原图和 .codex-tmp/stress-r2/pair0.jpg 至 pair6.jpg。两张床按整组上下铺标出四框，check.json 含归一化往返检查后的 YOLO 行。其余五张只圈指定对，椅腿和树冠交界有估计成分，禁止当作全图训练、负样本或精度评估。尚无独立复核。

Tools/audit_six_r2_groups.py 原报告复算摘要 1a56d23e25893ae60306dc62742da7fbee2dbc5b74f87a929172bbdf64200366。Tools/check_overlap_stress.py 按现有来源键比对，无冲突，冻结 90 与旧 94 只查元数据。与 R2 的 650 张和本批内部合计 4571 对，含镜像的最小感知哈希距离 14，未触发 ≤7 的复查线。不能排除未知别名或同一地点。

用 Tools/replay_r2_pairs_bounded.ps1 单进程运行 six-win-compare-replay-pairs-r2-20261218-1，走本地 SceneRouter，640、置信度 0.399、NMS IoU 0.7。replay.json 保留输入和权重摘要、逐图预测及资源采样，采样最低可用 RAM 5.53 GiB。19 次图像推理均按类别和 IoU ≥0.5 一对一复算一致。只统计指定目标匹配。

|目标|公开模型|前版候选|R2|
|---|---|---|---|
|床架|1/4|1/4|1/4|
|椅子|2/6|3/6|3/6|
|树|未测|2/4|3/4|

前版分别为 room occlusion 与 tree confusers。R2 在 33304121 上两个框偏向同一张床，在 59273565 上把右床识别成椅子。152000275 两把近椅均漏，162862068 后方树未匹配。下一批优先找来源独立的木床、金属床及桌下遮挡椅，逐图全类别补框。此批留作诊断，不回流训练。未做 Unity 或 PICO 验收。

## SHA256

- Tools/audit_six_r2_groups.py  50f6e6d8cefeee1cbfd019d17c74eba30064198246959a4d1bc7d626dd606f22
- Tools/check_overlap_stress.py  c6e28dae42c5ec75ca7eab29fa5828df4f85a95e36188388f11e3f758648be83
- TrainingData/overlap-stress-20261218.json  7486f34d9a743dc4869c5c73dd925b37e8756a16f423a59e37f23fde27112445
- Reports/overlap-stress-20261218/check.json  0c9459bf0fee0d8110a593df17eee681728e470dae08493a109a16522ef28428
- Tools/replay_r2_pairs.py  5c4c2a6c9ce122e5d7ed09338e04451715e4c021abd66133377b8cee2ebeda6c
- Tools/replay_r2_pairs_bounded.ps1  fdd4749ee7e57641944623f9c677c75746d6989587fc15adc50ff7652d5382e1
- Reports/overlap-stress-20261218/replay.json  ef348c7e1330caab358e31c6f442dbdf21a96960907a68af8fa79c1f2f001a6a
