# 盆栽室内增量训练对照

2026-12-18 +08。来源 mr/jc 4d2ce95d6c7853a287a9fabc085494a18a9692c7。使用[652 开发包](../plant-interior-20261218/README.md) 3b291be6fb6e5715ada012730489b624e9f19b65de6df24a61645a2c8dfcac31 中的盆栽子集。无打火机、无冻结测试。开发标注待独立二审。保持生产配置和原权重不变。

## 训练与回放

- Tools/train_interior_bounded.ps1 的 Experiment 为 plant，RunId 为 plant-win-interior-20261218-1。与[负例候选](../confusers-20261218/README.md) 保持相同 YOLOv8n 初始权重和参数。训练图从 39 增到 47，66 框、16 张背景。640 输入、冻结前 10 层、batch 4、workers 0、无图像缓存、20 轮。训练批次随图量增加，本轮 240 次优化，参数已变化。峰值 Torch 分配 461074944 字节。
- Tools/probe_interior_bounded.ps1 的 RunId 为 six-win-compare-interior-20261218-1。串行经 SceneRouter 回放相同的 24 张公开开发图，使用真实候选和基线权重。置信度 0.399、NMS 0.7、盆栽上限 8。Tools/check_interior.py 复核训练来源、模型摘要、逐图回包与重叠过滤，同类 IoU 至少 0.5 一对一匹配。基线在 11 张验证图上的预测、上一候选在全部 24 张上的预测与历史一致。
- 训练和回放最低采样可用 RAM 分别 5.012、6.165 GiB。日志和资源在 Reports 下同名 RunId 目录，原始报告在 .codex-tmp/yolo-training/artifacts 下同名目录。训练目录 best.pt 为 6504106 字节，SHA256 c63b5896562d99de51a53a5a486a7c6c6de84f09ee70e05e3e0260a9b074750f。模型及原图仅留本机，未部署。

## 过滤后命中、误报、漏检

|权重|固定验证 11 图|其中短边低于 48 像素的命中数|隔离正例 3 图|器皿负例 10 图误报|
|---|---|---|---|---|
|生产配置基线|8 / 2 / 7|2 / 6|6 / 2 / 4|0|
|负例候选|7 / 4 / 8|0 / 6|9 / 0 / 1|0|
|室内增量|7 / 4 / 8|0 / 6|9 / 0 / 1|0|

短边按长边缩放到 640 后计算。已查看 .codex-tmp/interior-comparison.jpg，SHA256 e3478914ab5df03cfc0cf80a350fd70bcd35ce1d0fe7b469d36181e7c77d5068，青色为原框，粉色为过滤后预测。对比负例候选，室内版消除了 116617715 的桌花误报和 30320997 的吊灯误报，但在 58925193 的行人及绿篱处新增两处误报。16521592 右侧花器仍误报。增量未提高小目标命中，保留基线。以上不是独立评估或 PICO 验收。

## SHA256

- Tools/train_interior.py  e0729b48e4156a2bffcbf197bd76d62880e95679e3ecf1ae28b1feb53a7aab63
- Tools/train_interior_bounded.ps1  b790baac07ecfaa0b1049ceb1aca6ed25a102c43b6be8ad45b09a53903c05291
- Tools/probe_interior.py  3064f6a7e9ef774a4f4dbde8af910d6304f09b986885a0f13340ccca51c7cd2a
- Tools/probe_interior_bounded.ps1  9b7bd1ea452f1369e7cfc08f8d2d1b7d268b3f9a6286e956bb38fd6fb030b146
- Tools/check_interior.py  5efa5aaca4662f8ceb9bec925e799028226b8c0860b1ce935d1c2528cfed8b8d
- Reports/interior-fit-20261218/comparison.json  15e7dd494113d7f4f1e8837d83756176b155a6dd680010ee4a8450a124a2fefe
