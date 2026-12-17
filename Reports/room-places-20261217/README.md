# 第十五批 · 出租屋四类家具实景

基于 mr/jc 8d591d575a1fbcfca67d7f8325f43e06a45a9f64。Commons 接口限流后复用 135 条缓存，后续单次补查 48 条客厅记录。两轮取得 30 + 16 张候选，逐图筛看后保留 9 张不同来源的真实室内照片，37 张待审，不作背景。室内陈设符合任务，无法确认房屋租赁性质。未采集用户房间或 PICO 双目数据。

[标注包](room-places.zip) 内含逐图 ATTRIBUTION.txt，照片沿用各自许可。[清单](../../TrainingData/room-places-20261217.json) 包括作者、出处、许可、SHA256、像素框和取舍记录。[叠框预览](review.jpg) 为缩放标注副本。按可见家具外缘框选，含床上铺盖，排除倒影、脚凳、茶几和电视柜。遮挡时不推断不可见边缘。行李箱遮椅、餐椅只露靠背、运动模糊保留作困难样本，仍需第二人复核。

|划分|图片|0 椅子·绿|1 沙发·黄|2 床·粉|3 餐桌·蓝|
|---|---:|---:|---:|---:|---:|
|train|3|7|1|1|1|
|valid|3|2|1|1|1|
|test|3|7|1|1|1|

核对 [旧四类划分](../../TrainingData/room-furniture-coco-development-split-20261122.json) 的 49 张图、49 个来源组（28/9/12），类别顺序相同。对照本机 .codex-tmp/yolo-training/room-places-20261217/old.jpg 未看到明显重复房间。来源组不能证明地点独立。旧集仍独立保存。新增图与 [638 条历史记录](../field-fifteen-20261217/history.json) 未检出文件或像素重复、dHash 距离 ≤5 或已知作者交叉，保留旧作者命中记录。

从仓库根目录运行 `python Tools/prepare_field_labels_20261217.py --room --portable .codex-tmp/yolo-training/field-fifteen-20261217.zip --out .codex-tmp/yolo-training/field-fifteen-20261217`，复现请使用不存在的输出路径。[联合索引](../field-fifteen-20261217/index.json) 共 496 候选，364 HOLD，132 对已标，继续隔离 geo-6153245，可用 131 对（63/30/38），164 框，11 背景。ZIP SHA256 5e7c8ceda027acc56fe0084ac9dedd5f195c095b24cfd264e496510cc3232042。回读 283 文件，原 122 对及其他非索引文件逐字节一致，--places 索引不变。对七框样本分别篡改首类、仅留一框、写入越界坐标，decode 均拒绝。仅开发标注，未训练、未验收部署。

以下依次为清单、增量包、预览、工具、联合索引、历史报告的 SHA256

- 8a5000dd7eb67ed2dccb53602feea5146afbafa7b68722eef1afb7a4c072e7ae
- 783d51fa88437f51b1c59622f8b37228541fb2e79ddb2d453bae528650c49d4f
- dac5ee443f68e22049860c62e374b12873540e6e106ba60db53c3e3212291cbd
- 48caf7fbe3b891bfc668ad511f0da572902384a41db8a82f93e885ebff28f4dd
- 44f808b37b887ad35c3b88f9f7e2877f716d5a0b8916d4bf46ec95915810fa33
- 7bf96787e020c280619b2a355209b107b8707e429c1a8c356478bfb90ef1e182
