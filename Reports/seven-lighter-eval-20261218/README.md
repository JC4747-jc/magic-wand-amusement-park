# 打火机评估集及 13 类尺寸检查 · 2026-12-18

基线 mr/jc 4bfc1fe29bd93f6b6ab10014169119a03a852505。Commons 查询 164 项元数据，下载 40 张 JPEG 共 2,217,737 字节，筛查缩略图，逐张查看入选照片及标签回绘。10 个账户各 1 张 1 框，验证增 6、测试增 4，各达到 11 框。其余 30 张暂存，含遮挡、裁切、密集货架、散件及不明确形态，未作负例。逐张文件页、许可证、作者及 SHA256 见 TrainingData/lighter-eval-20261218.json，增量 ZIP 含 ATTRIBUTION.txt，回绘图沿用各照片许可。

按可见外壳、点火部件和连体翻盖框选，排除火焰、手指、支架及投影。77118226 暗场仅可见上部，30188736 为支架上的侧面，117476344 盖子展开，均待独立二审。与已纳入的 12 月 17、18 日清单比对未命中相同作者名或来源组，仅两张有坐标，无法保证跨站点和地点独立。正向与水平翻转 dHash 最近距离 11。旧火机 v6 原图缺失，无法比对旧权重所见图像。

## 回读与复现

在仓库根目录运行 python -B Tools/extend_lighter_eval_20261218.py，依赖 .codex-tmp/yolo-training/seven-statue-eval-20261218.zip（03394d186309e197f98fc0b800e2a7645a0bfbb3336d4d30ed6280a6a37404bc）。本机合并包回读 1454 项，CRC 通过，10 框坐标还原，40 次损坏标签拒绝。保留历史 94 张隔离。706 对图签（505/99/102），809 框、117 背景。未训练或真机验证。

```
python -B Tools/audit_box_scale_20261218.py .codex-tmp/yolo-training/seven-lighter-eval-20261218.zip 8febe64544947c822d67c996f8dab405371b6d062e2d61e5f319d3bce6759f1d Reports/seven-lighter-eval-20261218/scale.csv
```

[分组明细](scale.csv) 按图像长边 640 等比例折算框面积，不改变图片。诊断分界为 32² 与 96²，未模拟头显视距或线上预处理。min_sqrt_area_px 为最小框的面积平方根，short_side_lt_16 表示框短边不足 16 像素的数量。

|划分|小于 32²|32² 至不足 96²|至少 96²|
|---|---:|---:|---:|
|训练|2|84|444|
|验证|0|12|120|
|测试|4|29|114|

基线同脚本结果 SHA256 71854ad5ebb4feb28c7e2d137ecf4867be89ed2afd0c972239c5324a3eea9b2b。打火机验证最小等面积边长 110.87 → 37.84，验证中档 0 → 4，测试中档 1 → 2。三组打火机均无小于 32² 的框。应补真实远景、桌面及手持小目标，优先独立 PICO 采集。

## 文件 SHA256

- Tools/audit_box_scale_20261218.py  6a2ca371ba77b8d3b0373e6740ba1d070c1c8d1fe9ec1d62f02a94a3ed2bceae
- Reports/seven-lighter-eval-20261218/scale.csv  37bc5c23aac549eb9cb14bf1385a22529578b915b46d1e0acfedd031b54ac4b8
- TrainingData/lighter-eval-20261218.json  9113387a525627dae5f42e90bd221afe51082f26527171bfe7ef37637c6bc0ba
- Reports/lighter-eval-20261218/lighter-eval.zip  987426dd4eb53491f5aedfbb230af17aadb8bdca2f8a2753cffa8ca42b720e96
- Reports/lighter-eval-20261218/review.jpg  75a4ecf7e2585c5b3c6badee075b452efe98f57b51700d4d401977d770638c47
- Tools/extend_lighter_eval_20261218.py  01548de00668e70f8130d4810da731bf35aa3516cbb1892be679d0a8fc6f58ed
- Reports/seven-lighter-eval-20261218/index.json  c6bc716b834fea88066f55d315d98963df2658acac14049d8efbd74ad0af2da3
