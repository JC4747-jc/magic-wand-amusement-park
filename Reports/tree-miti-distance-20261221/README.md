# 小树识别复查 · 9 张双目左图

基线 mr/jc ecdd626f0dfb305b9f3136d9b6ff7d801f54d206。2026-12-21，复用 [DeKUT DSAIL Miti360](https://huggingface.co/datasets/DeKUT-DSAIL/miti360) 地面阶段一已看过的图，CC BY 4.0。校正、缩放和框标见[来源记录](../public-tree-miti360-pilot-20261122/README.md)，模型见[开发对照](../tree-plant-716-20261219/README.md)。只作诊断。无训练、未部署、未读取项目独立测试。生产 tree.weights 仍为空。

各模型 CUDA 逐图 640 输入，置信度 0.399、NMS 0.7、最多 8 框。命中指任一框与前景标注 IoU 至少 0.5。末列额外要求置信度至少 0.5 的框恰有一个且命中前景，仅诊断单目标歧义，未经过 Unity、实例稳定或空间点选。

|模型|无框|出框未命中|命中|单框命中|
|---|---:|---:|---:|---:|
|candidate|7|2|0|0|
|confusers|8|0|1|0|
|prior|0|8|1|0|
|r2|6|3|0|0|
|oiv7|6|1|2|1|

已看下图，绿为作者前景框，红为预测。第 3 图有橄榄树标注，不能把 OIV7 的空回包作为负例识别正确的证据。prior 在该图有框但范围过大。第 8 图 candidate 框到左树，OIV7 同时框到左树和中间标注树。其他树未穷尽标注，未匹配框不能全算误报。下一批优先补草丛遮挡、相邻树分开标注和小树完整边界。

![模型和标注对照](review.jpg)

复核 45 组结果见 results.json，最小可用内存采样 4.699 GiB。运行号 tree-baseline-miti-distance-20261221，原始 report.json 在本机 .codex-tmp/yolo-training/artifacts 同名目录。

## SHA256

- Tools/compare_tree_miti_distance.py  02287b030c4226ded395fa4ff2f96d41418af79c786014f935d2581d3c3b1ee7
- Tools/compare_tree_miti_distance_bounded.ps1  7eb17342c766dea7a7ef25434fc1fb7e7e97b8886d864da23ab85aab64d540cb
- Reports/tree-baseline-miti-distance-20261221/resources.json  3bbac9f1937df1c7a3df54e3ed29e68cb9d7bc2e8a49e6509b216f3fd3923018
- Reports/tree-miti-distance-20261221/verify.py  e092f2496a0b640e6fe01ce32f0b4af5907b8101c1c0761eb8938ab21c21821d
- Reports/tree-miti-distance-20261221/plan.json  0e6cacd8ba1206ae406554e1e994a25ee7000da0dbb664fc6c533e3779be5a74
- Reports/tree-miti-distance-20261221/results.json  bc3be01fe5b1c09acedae6443368d96770649f29563dba75b1da0027e1572d60
- Reports/tree-miti-distance-20261221/review.jpg  b326d92b8a6c10cdce63b1c1b31718286c4c6c684205887a8d42cfb0f64fa89b
