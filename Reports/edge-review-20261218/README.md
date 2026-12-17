# 触边标注与跨组复核

基于 mr/jc a9b16eeaa96c2fe7aebd98f457be9340102a2d65 的[石像远景增量](../seven-statue-far-20261218/README.md)，本地合并包 .codex-tmp/yolo-training/seven-statue-far-20261218.zip SHA256 daf859588f4fdc0ad4663e8e407a442da07d600e9a5262163ad1e14c450402f1。未改图像、划分与标签，未训练。

## 触边初审

运行 python Tools/review_edges_20261218.py，按每套 data.yaml 核对 719 张、826 框的行数和类别次序，通过。距任一边不超过 0.000001 归一化单位计一次，训练 107、验证 28、测试 33。124 张涉及家具 69、宠物 41、虫 6、盆栽 4、雕像 4。已查看本地生成的 page-1.jpg 至 page-5.jpg，按 boxes.json 的 number 定位，line 从 1 起。图中仅绘触边框，其他标签在原文件中保留。

- 19、21、59、101 等多目标画面另查全标签，未据单一触边框判断漏标。77 原图确认沙发后另有床。
- 65 的 2ccf2343d8d6b899 有四根彩绘图腾柱，沿用 TrainingData/statue-model-scope-v5.json 通用 Statue，不能计为已确认石材。若只取石材，应排除此图及未证明材质的同类。
- 73 的 408bfc9875660552 床框覆盖床垫和床裙，未覆盖与床头柜连成一体的靠板。87 的 coco-367569 仅见沙发局部。两张训练图保留为独立二审重点，未据缩略图改框。触边初审不能替代逐框独立二审。

## 跨组

python Tools/audit_splits_20261218.py 输出对应 [audit.json](../seven-statue-far-20261218/audit.json)。117911 对未发现完全相同或水平镜像像素及已记录分组键交叉，39 对 dHash 距离不超过 5，已看 28 张合图，未见重复。元数据告警 met-255392 和 met-253573 均可解码，回绘中方向正常，后者按 v4 材质记录为镀金陶羊负例。无法据此排除未记录的同场地、同物体或重裁剪。

## SHA256

- Tools/review_edges_20261218.py  ebf4ced42106cdc6c12a256405a1e94b14c70727e2e7175ae136391d1955488d
- Reports/edge-review-20261218/boxes.json  e77e82509cad9ef30b3d78a0db476af07d8f183a8bfa799564e50290bd9fd6b7
- Tools/audit_splits_20261218.py  1d68b10d3a8288a1afdc35364c54a3f3cc99b5b766aa624e23c0e5bd92eca4d7
- Reports/seven-statue-far-20261218/audit.json  1529689d2ddd08e52a7838e7ffbd7d6c69d23dd994851a7be9571510525f05f3
