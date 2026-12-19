# 六帧虫类开发回放

2026-12-19 20:27 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 96c2212cbd642dd3b802b0a10f8224da88338532。

使用 insect-detail-20261219/binding.json（2985cbd7f8c86441a50f090cada4057e6fca3a145fd256d891c7d19f67e67022）中的六帧待复核样本。三套权重沿用 six-win-val-sourcebugs-20261219-r1/report.json（975405c7a9afc6edec67e2eee21101fb7ed8c61c6f7124fa3fbdcb51c7b1edb0）。未训练、未修改生产配置，未使用盲审图。

SceneRouter 在 CUDA FP32 上执行 90 次推理，每次 max_det=8。raw 为 640 输入，置信度 0.399，probe 降至 0.05，up960 放大已缩帧，original 两列直接读取原图。filtered 为 raw 离线同类去重。下表每格依次为同类 IoU ≥ 0.5 一对一命中、误检、漏检。

|模型|raw|filtered|probe|up960|original640|original960|
|---|---|---|---|---|---|---|
|prior|2/0/6|2/0/6|2/3/6|2/2/6|2/1/6|2/1/6|
|candidate716|2/3/6|2/2/6|2/6/6|2/1/6|2/1/6|2/1/6|
|isolated|2/1/6|2/0/6|2/2/6|2/2/6|2/1/6|2/2/6|

单蛛 2/2，多蛛 0/6。716 默认把一只衣鱼和花上一只蜘蛛误判为蟑螂。去重能清除石面重复框，多蛛没有命中，无法证明去重对相邻目标安全。isolated 原图 960 在 732160620 右侧有一处额外预测，待人工核对。场景和物种有差异，不能据此归因于密度或改标。

运行 Tools/check_insect_replay.py 校验，带 --viewer 需本地照片与权重。Edge 通过 Tools/test_insect_replay.cjs 的 108 个视图、209 个框和 12 次图片解码检查，人工查看四蛛截图。工作进程耗时 6.87 秒，采样剩余内存最低 6.16 GiB。仅作开发诊断，未完成独立验证或头显验收。

## SHA256

- Tools/replay_insect_detail.py  65f7a063377de2243d3f483cb12c571e1ff7c93ba30325a0b1ed00e03e2cafbc
- Tools/launch_insect_detail.py  03643da34c1e02bd6632a881004208d94bc43003b784c6a6d973d8096a9e65ec
- Tools/check_insect_replay.py  a4cf8dd7717535ac54ab8dc8b94dc87ad315e02ff70f16eb211271d109f6f0da
- Tools/insect_replay.html  ae7004f2037db17c53e8102b4b246b220b6a20d497f3d27c93c17f0c46022a1d
- Tools/test_insect_replay.cjs  bdb7286a7a33776d3bfb855d38ed30751e1f3203f1f029102b33517deb84615a
- Reports/six-win-val-insect-20261219-r2/report.json  176e927dc7a048d42197f8bc4019c30b6cdcbaad704326a62973a8aa49493009
- Reports/six-win-val-insect-20261219-r2/scores.json  410f7d1cae14c6b5e9d3ad5b2ef3bdc7483312b253346b9e1d294acdd877a128
- Reports/six-win-val-insect-20261219-r2/resources.json  d60ba776de5431bae30dc8cd10a620dddf7b6ddd20910205c714aa18190e889e
- Reports/six-win-val-insect-20261219-r2/preflight.json  7c9580adf51fa01dbcac280efb869e36a1342daf98c393c4cf8ec53149508d80
