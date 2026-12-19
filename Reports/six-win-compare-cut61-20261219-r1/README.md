# 61 张开发照片的阈值和分辨率对照

2026-12-19 22:12 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，父提交 13aa2df059c7750e3c6c21862dde0bb0a66d14d8。建议保留当前 640 和 0.399，铜兽权重仍为开发候选。

|模型和分辨率|新增图命中 / 误报 / 漏检|原开发验证命中 / 误报 / 漏检|
|---|---|---|
|家具默认 640|10 / 0 / 3|33 / 7 / 19|
|家具默认 960|10 / 0 / 3|30 / 8 / 22|
|雕像 pose 640|6 / 1 / 2|15 / 4 / 3|
|雕像 pose 960|7 / 2 / 1|14 / 6 / 4|

表中阈值为0.399。新增图为训练候选，两类各8张。原开发验证为25张家具和20张雕像，雕像验证含人像与铜兽。保留全15组输出，见本目录和 [960 目录](../six-win-compare-cut960-20261219-r1/scores.json)。逐类 scores.json 按同类 IoU 至少0.5匹配。

- 640 只将椅子阈值降到0.25，新增椅命中从2增至3，误报0增至1。验证椅命中16增至18，误报仍2。降到0.20时新增图再找回前景椅，验证集多报两把。30847754 左下桌角与458854护栏需作为易混淆背景保留。
- pose 在0.10找回37813549的铜龟，另一张49622869铜猴连底座框的 IoU 约0.35。验证集中铜兽命中仍为6，误报从2增到6。需增加底座对照样本。看过8张叠框和458854原图，未改标签。青色初标和橙色预测见本机 .codex-tmp/yolo-training/artifacts/six-win-compare-cut61-20261219-r1/review.png。

Tools/launch_cut61.py 和 Tools/launch_cut960.py 派生固定摘要的受限启动器，分别使用 -Detail18 选择对应诊断脚本。实际 SceneRouter 单模型串行执行。640 下复用上批120次默认推理，另跑345次默认及465次低阈值。960 下两个端点各465次。Tools/check_cut61.py 复核全部930组端点，0.10输出按0.399过滤后逐框一致。0.15、0.20、0.25、0.30为离线重算，未单独运行。采样最低空闲内存均超过6 GiB。没有重新训练、改动生产配置或访问盲审图片。PICO未连接。

## SHA256

- Tools/probe_cut61.py  70a7df5ee773f5f2e47f2b62eae034fd3667654dc1b659bf2e84d8e617cbac7c
- Tools/launch_cut61.py  3972970ca3e131c31c511b7e5906cf3890ece1661b0e584fba911a1fd4eb52b5
- Tools/launch_cut960.py  c21bdfab3b7c5f1cbb00200d2d137d99d85e702876803b10e96483fd0ae76008
- Tools/check_cut61.py  e88be916957d5a4118e1b3cfed4b66a3f1a35547f16199a7f091b72e391549c7
- Reports/six-win-compare-cut61-20261219-r1/preflight.json  e9353b28c3d967e4768dab8d46672346eee61ac08dd42b6fcb428fc85263c156
- Reports/six-win-compare-cut61-20261219-r1/resources.json  075322d3083ebad529172b41d68b05a4ecd5c85d2b7a3093e6e8ffd6c342c9e0
- Reports/six-win-compare-cut61-20261219-r1/comparison.json  1586dda968951d00f94c84a729bfbf56d336f9b368fc97ccfd2bb5b3e47cad36
- Reports/six-win-compare-cut61-20261219-r1/scores.json  13f7b4feb8c451df3db74ddff097c3a627f391c9093ed9a426eac4b37d14321f
- Reports/six-win-compare-cut960-20261219-r1/preflight.json  f129525c9e9156671bab2e251bfdc472d0a379811f8ab0164d08c88a48a836b5
- Reports/six-win-compare-cut960-20261219-r1/resources.json  99c40bbaf0c9fe39d44296005bdc6edb8adae65486900aba52c1df21c9cb6b5d
- Reports/six-win-compare-cut960-20261219-r1/comparison.json  0093cb1d877e2b4244f0c09b86bcfec24a58147133e9204b1a9d9834f2632040
- Reports/six-win-compare-cut960-20261219-r1/scores.json  8fc19506c39fc42bb41aafa980735da732854dba168faa6f9c29fb9e96649e5a
