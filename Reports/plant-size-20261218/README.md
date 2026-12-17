# 盆栽输入分辨率对照

2026-12-18 06:28 +08。工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 842a45409d36c484ffdae11e2543ab0558945cd6。仅发布开发实验和检查结果。保留 baseline 640，未改生产配置或权重。

固定 11 张开发验证图（15 框）、3 张单列正样本（10 框）、10 张陶瓷负样本。SceneRouter 在 cuda:0 使用置信度 0.399、NMS IoU 0.7、每图最多 8 框。模型前向钩子核对张量长边。每版每尺寸先预热 24 张，再按 ABBA BAAB 交替，每尺寸共 96 次。同步 GPU 计时仅含路由推理，不含读盘。各轮预测一致，640 与前次逐框核对通过。

|模型|长边|验证 TP/FP/FN|小目标命中 / 6|单列正样本 TP/FP/FN|负样本 FP|中位 / P95 ms|
|---|---:|---|---:|---|---:|---|
|baseline|640|8/2/7|2|6/3/4|0|8.68 / 10.63|
|baseline|960|7/2/8|2|8/0/2|0|9.56 / 11.89|
|confusers|640|7/4/8|0|9/0/1|0|7.86 / 10.32|
|confusers|960|8/6/7|3|7/1/3|1|9.35 / 10.91|
|interior|640|7/4/8|0|9/0/1|0|7.93 / 10.65|
|interior|960|8/5/7|2|6/0/4|1|9.35 / 12.45|

小目标按长边 640 下框短边不足 48 像素固定分组。表中采用路由直接输出。沿用前次额外重叠过滤时，baseline 640 单列正样本 FP 降至 2，confusers 与 interior 960 验证 FP 分别降至 5 和 3。

已查看六图叠框。两版候选在 960 找回部分柜上盆栽，同时漏掉玉树并误报装饰盘 17659012。基线在 960 漏掉 11018859 左侧盆栽。样本有限，独立二审、冻结测试及 PICO 真机仍待完成。

## 本地证据

运行编号 six-win-compare-plantsize-20261218-1。采样可用 RAM 最低 5.54 GiB。

- .codex-tmp/yolo-training/artifacts/运行编号/report.json  839375c27c999a27523e8857f0a66872d6c8244580af15bded094645707de6b7
- Reports/运行编号/resources.json  ec6059c7f16c1880c11972e09830954e6fa3f1033e1d0ae56fe65d38d02169a0
- .codex-tmp/plant-resolution.png  d06986abffae250ca9715a24a9af22e2533b517383927ef5c9fefa797e81b683

## SHA256

- Tools/probe_plantsize.py  82d6d7bd9733a4e9b470ed8672a65fbb403882e5c0c96b313f8eea7d2a3514a8
- Tools/probe_plantsize_bounded.ps1  c2065f8eb2bcf847f2966e068449fc7d10ff2fd5babff8eede647f3d9152216c
- Tools/check_plantsize.py  96367da90f96ab5f2a08debc412e01fed2690fd2aa6042d52dec5734d646d945
- Reports/plant-size-20261218/comparison.json  6533fcc0f0d1e75d831eda0be96b9a4b074746ebe92eb7e73f37dd48e8202149
- Reports/plant-size-20261218/render.py  797654ec0570819e24194973e50f556757a68ae32b99b18b0b6aeebcfce01b3f
