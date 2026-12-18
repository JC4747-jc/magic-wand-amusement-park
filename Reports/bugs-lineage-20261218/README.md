# 虫类开发集逐图来源和坐标复算

2026-12-18 08:55 +08，来源 mr/jc 973af567688758f8a0dda6236719de0ce8bdabd6，本机 HEAD 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。承接 [虫类首轮](../bugs-scope-20261218/README.md) 的 57 张来源核对。现将 198 张与九份清单逐条关联，原图、视频、标注包及模型均未更改或上传。

用工作站训练环境 Python 3.12、OpenCV 5.0.0、Pillow 13.0.0 在根目录运行 `python -B Tools/check_bug_lineage.py`。只检查 R2 包的 bugs/train 和 bugs/valid。输出 .codex-tmp/bugs-lineage/lineage.json。记录中的 manifest 对应 TrainingData/bugs-加清单名及 .json，index 从 0 起。inputs 保存来源摘要。四份本机清单不在父提交中，分别为 inat-context-comparison-split、pet-training-negative-candidates、red-edge-negative-candidates、field-scale-candidates（均 20261122）。复现依赖现有工作站和缓存，单独克隆仓库无法重建。

|处理|图数|校验|
|---|---:|---|
|早期相机画幅|78|从原图重建 JPEG，用原始归一化框和缩放留边位置重算 YOLO 标签，二者逐字节相同|
|灰底 110|69|重建 JPEG、核对标签摘要与像素框|
|灰底 114|6|红色背景负例，核对空标签与重建结果。初用 110 时四张带边图不一致，两张满幅图不受影响|
|深灰底 25|36|Pillow 质量 94 重建，含视频帧|
|原尺寸|9|直接比源图字节、标签摘要与像素框|

共 189 张重编码结果完全匹配，另 9 张直接匹配。194 份不同照片和同一段视频合计 195 个原始文件摘要。第 33、121、213、304 帧用单线程解码比对 BGR 摘要并重建，均为同源训练负例。逐项比对 [674 页清单](../six-review-674-20261218/coverage.json) 以及首轮 audit.json 的分组、图片和标签摘要。训练侧 182 张含蟑螂 63、蜘蛛 77、空标 42，验证侧 16 张含蟑螂 8、蜘蛛 7、空标 1。原文件不同不能证明同一拍摄对象不存在。

另看初审编号 117 的原图和相机图。inat-photo-761659287 的蜘蛛框 [333,151,365,193] 与清单一致，足端与下方阴影模糊，暂不缩框或改为空标，留待独立二审。以上验证只证明来源链和坐标传递一致，未证明生物分类、边界正确性、许可合规或实机效果。

## SHA256

- Tools/check_bug_lineage.py  cf16bc1e6de234cae6622ed6ff7201ddbba34044e58e629a7b5a8097ae4c2e59
- Reports/bugs-lineage-20261218/lineage.json  1a28cc4d1dfd1878788f0c5c566d9c9c528a8dd0c92082269aa4bee5d6f6e5ec
