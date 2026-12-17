# 第十七批 · 真实猫狗与易混背景

基于 mr/jc b9e5ff0ff6cebe4a27375772bcad3e124ce878c6。Commons 三轮查询 185 条页面记录，46 张可读照片逐张筛查。另有 204891522 未通过 JPEG 格式或方向检查，未计入候选。选入 26 张，20 张 HOLD，不作负例。选样先于推理，未运行检测器。

[标注包](pet-context.zip) 含图片、YOLO 标签和 ATTRIBUTION.txt。各照片沿用来源许可。[清单](../../TrainingData/pet-context-20261217.json) 含作者、原页、许可、审核记录、像素框及参考点。[回绘](review.jpg) 为加框缩略副本，绿框猫、黄框狗、粉色鼻、青色双眼。已逐图检查入选原图与回绘。双猫和双狗各一张，106512385 只框玩偶间的真猫。背景为四张兔子和两张玩偶照片，仅说明不含真实猫狗。

|划分|图片|0 Cat 框|1 Dog 框|背景|
|---|---:|---:|---:|---:|
|train|10|5|4|2|
|valid|8|3|3|2|
|test|8|3|4|2|

## 定位边界

来源提交的 object-detection-demo/scene_profiles.json 与本机文件整体不同，pet 配置相同，使用 yolov8n.pt 及 Cat/Dog 映射。Assets/Scripts/Perception/ParkStereoReceiver.cs 第 161–175 行将检测框送入后续头部处理，需恰好一个符合条件的目标且帧号、时间戳等匹配。框覆盖可见动物，标签索引为本数据集局部编号。未改运行时权重。

12 个个体手标单目参考点，按框顺序写入 face_points，坐标从左上起，依次为鼻、画面左眼、画面右眼。其余 10 个留空，不能据此认定脸不可见。联合包 pet/sources/face-points.json 单独保存，未写入 YOLO 检测行。需要第二人检查精度，不能当作双目深度、姿态或 PICO 验收证据。

本机 TrainingData/pet-training-preset-v2.json 未包含在上述来源提交。其冻结清单 2b9c4b29cfc2edaf4a983339a5c73085c82c8bc9ebf4d354fbf0405338041dee 共 77 图、77 来源组，63/8/6。已核对哈希与旧框对照图 .codex-tmp/yolo-training/pet-context-20261217/old.jpg，保持独立，旧测试仅供回归。与 [638 条历史记录](../field-seventeen-20261217/history.json) 比对未发现新增文件或像素相同、dHash 距离 ≤5 或已知作者交叉。不能排除同一动物换账号或换角度拍摄。保留历史作者命中。

## 复核

在仓库根目录运行 `python Tools/prepare_field_labels_20261217.py --pet --portable .codex-tmp/yolo-training/field-seventeen-20261217.zip --out .codex-tmp/yolo-training/field-seventeen-20261217`，复现请改用不存在的输出路径。[联合索引](../field-seventeen-20261217/index.json) 共 590 候选、417 HOLD、173 对已标，保持 geo-6153245 隔离后 172 对（79/43/50），208 框，22 背景，171 来源组。ZIP SHA256 abf1f002a49f8a7b9a8b0e29d684621e7c493a252d91fb95c77db2e9883bd49f。回读 369 文件，点位与清单一致，18 次背景范围错误均被拒绝。旧 146 对及其他非索引文件逐字节一致，--context 索引未变。未训练或部署。

按清单、增量、预览、工具、联合索引、历史报告顺序列出 SHA256

- 2e9f2d8c1cf583f503165b4c5a61b1e26ba3a227e08a6004b17a548c3bfd6839
- 5dc7598676069424d1a61272c4b648a62a4b3f5756aeb6fb7d1697fc7d411207
- 5d4ad421470c7a049abc36cb1fec74b0b6b6593263dd70c8f493def51803cabb
- dd607237f9beecaf90d2a98149cd60c45f84da841d68e8f8f01ae3777a4ec8bf
- ab0c34173320096dbb0507ad6b46be201e608219161e8d0b054bb455ada2509d
- 2149a8c5ab0e71dc6ee8c613f01a360765708931c91460deb80c553b9e710504
