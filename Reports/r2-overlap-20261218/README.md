# 家具、整树和盆栽的同类框去重对照

2026-12-18 07:11 +08，来源 mr/jc a97f8c1e64118e89b0eb0ca8c084e967a77e1901，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。接 [R2 配对回放](../six-r2-groups-20261218/README.md)。不调整生产开关或权重。

## 做法

Tools/replay_r2_overlap_bounded.ps1 使用 RunId six-win-compare-replay-overlap-r2-20261218-2。第一次临时配置启用 room 去重，被 scene_protocol.load_profile 拒绝，现有开关只允许 bugs 和 statue。保留该策略，第二次通过 SceneRouter 正常推理，Tools/check_r2_overlap.py 在帧输出上单独调用 suppress_overlaps。按置信度从高到低筛选，同类 IoU > 0.5 抑制，评分按同类 IoU ≥ 0.5。离线过滤不验证跟踪器的身份连续性。另以 unittest discover 执行 object-detection-demo/test_overlap_policy.py，4 项合成测试通过。

本地 .codex-tmp/yolo-training/artifacts 下运行号对应 report.json 与 Reports 下 resources.json 的摘要见 delta.json。6.92 秒，3 次外层采样最低可用 RAM 5.519 GiB。640、置信度 0.399、NMS 0.7、每帧上限 8。25 张家具、8 张整树、11 张盆栽，6 份开发权重共 88 帧与上一轮输出逐框相同。另跑当前公开基线 36 帧，以及 3 张家具训练图的 9 帧压力测试。无冻结图或打火机。

|验证任务与权重|原命中/误报/漏检|离线去重后|
|---|---|---|
|家具 public|33/7/19|32/6/20|
|家具 occlusion|37/10/15|37/6/15|
|家具 r2|34/11/18|34/5/18|
|树 confusers|6/0/1|6/0/1|
|树 r2|6/2/1|6/2/1|
|盆栽 public|8/2/7|8/2/7|
|盆栽 confusers、interior 各自|7/4/8|7/4/8|

## 画面与结论

已看本机 .codex-tmp/overlap-r2-{0,5,10}.jpg 全部 14 行，依次为真值、原始检测（粉色待移除）、过滤后结果。delta.json 含各类计数、变动帧、压力帧及匹配索引。

- 公开家具模型在 5563574 舍弃置信度 0.401 的餐桌框，保留 0.450 的局部框，导致丢失有效匹配。训练侧 8059435 左前椅也丢失有效匹配。不能直接对所有家具启用。
- 家具 occlusion 离线减少四个椅子误报。r2 减少三张床和三个椅子误报，但 13736393 同床三框仍剩两框。608fda8c976e0ac5 两张相邻床在 r2 原始检测中已合成一框，去重无法补回。压力图不计验证得分。
- R2 整树只有三对同图真值，最大 IoU 约 0.0083，不能验证重叠树冠安全性。51299314 两个预测框 IoU 约 0.441，去重无效。盆栽未改变。需要独立遮挡场景检验，现阶段不部署。

## SHA256

- Tools/replay_r2_overlap.py  789264bddbf28d1fc19808493d189629405283102093e3be09d48443a08062e1
- Tools/replay_r2_overlap_bounded.ps1  8b4a0d529ae0ca98254b23216564aa2a9126df338af0f03ed804ef44c168be3d
- Tools/check_r2_overlap.py  2962cb656b990c34994948e3a07c9fba713b2f8e5bfad4d256ce539a9d4bb460
- Reports/r2-overlap-20261218/delta.json  5da7f5f44d62d2fee30c4a7c4355b94e0b464e5f037f1d3bf557b96e1c68b866
