# 树识别 · 负例对照回放

源 ffde7c92c29cec991114779419bbc8cc77209479，2026-12-21 16:07 +08。对照 [716](../tree-context-20261221/README.md) 和[增加 16 张负例](../tree-contrast-20261221/README.md)。[DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360)，CC BY 4.0，[图像与标注处理](../public-tree-miti360-pilot-20261122/README.md)。均为已观察的开发图。生产 tree.weights 未切换。

|图组与指标|旧版|负例版|
|---|---:|---:|
|其他五场景 640，出框图|11/88|2/88|
|Tree 验证 640，匹配框|6/7|6/7|
|Miti360 640，出框图|3/18|4/18|
|Miti360 640，前景命中|1/18|0/18|
|Miti360 960，前景命中|6/18|0/18|

推理保留阈值 .399，NMS .7，最多八框。统计阈值 .5，按置信度降序与未用标注最大 IoU ≥ .5 一对一匹配。跨场景没有完整 Tree 标注。10 图不再触发，石十字架 122142852 仍触发，新增 18799247 框到石像旁修剪过的树，不能用触发率代替误报率。已看新增图及 pilot 7、confirm 2。pilot 7 新版 640 框宽 411 像素，标注宽 175，覆盖过多背景。confirm 2 的前景树在新版 640 无框。960 新版仅三图出框，旧版命中的 pilot 2、3、7、8 与 confirm 1、2 均未命中。两档均无前景匹配，未推进新版双目定位或上线。下一步先核对训练侧小树、遮挡和背景覆盖，按来源隔离补充正例，保留这些诊断图不训练。

## 复核

仓库根目录使用既有隔离环境运行本目录 verify.py，需要本机权重、数据和历史原始报告。prepare.py 和 scale.py 从哈希固定的 Tools/tree_context.py 及其有界启动器生成专用脚本。两次运行依次使用 Tools/tree_replay_bounded.ps1 -RunId tree-baseline-replay-20261221 和 Tools/tree_replay960_bounded.ps1 -RunId tree-baseline-replay960-20261221。640 为新版 114 次及旧版 8 次，960 为新版 18 次。复用旧版 88 张跨场景和[双批次记录](../tree-miti-scale-20261221/README.md)。采样最低余量 5.772、6.304 GiB RAM。无独立测试、PICO、训练或部署。

## SHA256

- Reports/tree-replay-20261221/checks.json  8f0d919271518751dc6af87609173e92c3d3c804aa5baebfc01d20cf755ba78e
- Reports/tree-replay-20261221/checks960.json  af4fd4962a02088350d9c4f7192325a24a1f7f25209ef3e8d34a3cfb40cd1e86
- Reports/tree-replay-20261221/plan.json  7791e0a80c8632fa37b8e09036606066717d3a8afde1f78cd5724dd7085e2114
- Reports/tree-replay-20261221/prepare.py  6c952892a71acf242038dfdbd08ef03ebbc593e95b09c6a2c97a3cb9e81a49c7
- Reports/tree-replay-20261221/report.json  8d557de26945bfa00b72ba186d5ac221d2193adedd22ef29f349ca0b1dd5c8c8
- Reports/tree-replay-20261221/report960.json  8f44bbb697c5da7243ce381908a2b5e20925ea0da5452074d99d63599e440872
- Reports/tree-replay-20261221/resources.json  6413c7b8bb8ab6b9ab5a863f798ca68f54bba76fc4a5d91650588d2f17942649
- Reports/tree-replay-20261221/resources960.json  9d2e81c6c119a5646778c7e46ebb42d959c7dff90d984dce6a663a3e61762400
- Reports/tree-replay-20261221/scale.py  5efc2bebb21d578276e3623b1d8d0128fce7374619a1a8b361456459e723359c
- Reports/tree-replay-20261221/verify.py  accfe4a8080b5c42a33535fafb8c8e693b614bc84329df7565c49945039c7757
