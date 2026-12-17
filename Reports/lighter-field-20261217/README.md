# 便携火机实拍标注 · 2026-12-17

基于 mr/jc 895e0b8a6e9396fa39f4ab85fb7f005f25478a68。对 48 张 Commons 候选逐图查看，取 20 个来源账号的 20 张，共 32 个检测框。训练 11 图 23 框，验证 4 图 4 框，测试 5 图 5 框。其余 28 张待定，不作负例。

[增量 ZIP](lighter-field.zip) 内含 JPEG、类别 0 lighter 的 YOLO 检测标签和 ATTRIBUTION.txt。[逐图清单](../../TrainingData/lighter-field-20261217.json)列出来源页、许可、作者、账号、图签哈希和可见像素框。[预览](review.jpg)各照片仅作缩放、加框和编号，分别沿用原许可。

按可见机身、开合盖和点火组件标框，不延伸至火焰、握持手、反光或包装。三张手持点燃照片分别入训练、验证和测试。89840612 含 13 只便携火机（含一只短延长嘴），已放大逐框检查，单图占训练框 13/23。细长工具型点火器、部件、密集货架与拼图留出。未引入旧 PICO 导出中的多边形标签。

## 重复检查

[历史对照](../field-twelve-20261217/history.json)覆盖 638 条历史记录。另对 Find lighter 下 detect、detect_merged_v2、detect_merged_v3_quad、quad_lighter_v1_yolo26 四个目录的 1244 个图片路径、554 个不同文件哈希进行比对，范围有交集，不累加。查看每张初选图最接近的两张旧图。

- 3181322 与 detect_merged_v2 的验证图为同一绿色火机照片，dHash 距离 0。已移出训练，重建并校验。
- 138240465 与两张旧训练图距离均为 4。实看为不同颜色、不同机头的火机，保留。最终未查到相同文件或相同解码像素。
- 对照依赖本地缓存。缺少完整历史 v6 输入、原拍摄会话与预训练清单，测试分组仍需独立性复核。

## 十二批联合包

在仓库根目录使用安装 Pillow 的 Python 和新输出路径。

```sh
python Tools/prepare_field_labels_20261217.py --lighter --portable field-twelve.zip --out field-twelve
```

[索引](../field-twelve-20261217/index.json)覆盖 386 张去重候选，279 张待定，107 对已标。沿用跨任务隔离 geo-6153245，最终 106 对（54/23/29）、129 框、5 背景、105 来源组。五个任务各自使用独立 data.yaml，火机入口为 lighter/data.yaml。回读 229 个文件，前版 86 对记录及原 ZIP 除索引外的所有文件字节未变。未训练、未部署，未进行 PICO 实机验证。
