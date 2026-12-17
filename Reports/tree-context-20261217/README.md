# 整株树木实拍数据增量

2026-12-17。对照现有 Tree 整株范围补采室外场景。以实拍全树为目标，标注覆盖可辨识的完整树冠和树干至地面。

- iNaturalist 获得 22 张 CC0 候选，主要是叶、枝、树干局部或多树遮挡，逐张审核后保留为 HOLD。
- Geograph 通过已明确描述的孤立树照片页取得 22 张 CC BY-SA 2.0 实拍图，1 条来源照片 URL 未通过既有格式核对，已停止该条下载。7 张通过视觉范围审核，剩余 15 张 HOLD。
- 7 张原图及其 YOLO 标签，4 张 train、1 张 valid、2 张 test。7 个来源作者与已有树木审核记录及当前样本不重复，检查原始 SHA256、像素近似哈希、标注范围以及 ZIP 回读。保留原有 102 个树木审核视图和旧实验划分。
- 所有 37 张 HOLD 均保留来源和审核原因，避免把不完整的树木照片作为背景负例。新测试照片按独立来源隔离，尚未运行模型。

## 产物

- [独立增量数据包](reviewed-tree-increment.zip)，SHA256 `b7354a7ce2631f60e2133350d8e6d9ba87b181b0af3adbbd39ca47ab2bd05266`。包含 7 份未经修改的源 JPEG、对应 YOLO 标签、来源归属、授权及审核记录。
- [数据清单](../../TrainingData/tree-context-20261217.json)，SHA256 `dbd826d0559f22d9064e2eb4f4d72fb3777500de18c6b9a177f860c1ca72f155`。
- [标注审核 1](review-1.jpg)、[标注审核 2](review-2.jpg)。图片来源、原作者与 CC BY-SA 2.0 授权详见清单和 ZIP 内 `ATTRIBUTION.txt`；审核图亦按该授权共享。
- 本机入口 `.codex-tmp/yolo-training/tree-geograph-20261217/dataset/data.yaml`。新数据按室外整株场景保留独立数据集，不改变旧实验。44 张原始候选及审核前联系表存于对应 `.codex-tmp/yolo-training/tree-context-20261217`、`tree-geograph-20261217` 和 `tree-geograph-20261217-b`。

现有树木模型的历史试验只有 8 张图、9 框，新增整株室外数据仍不足以验收实际 HCI 选择距离。尤其是垂柳近距全树、实际相机双目及独立实拍组仍需补采。今天未启动训练或 Android 构建。
