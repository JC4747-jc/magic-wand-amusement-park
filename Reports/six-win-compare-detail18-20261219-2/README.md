# 18 张增量开发照片的逐框检查

2026-12-19 18:45 +08。工作基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，交付父提交 mr/jc 1f395f425b1664a6196f7475197a9f78761f49e5。comparison.json 的 8 个输入文件逐一与该父提交的 Git blob 比对，SHA256 一致。

使用 [detail18](../sofa-detail-20261219/README.md) 的 18 张实拍与 23 个候选框。沿用 SceneRouter 和实际 YOLO 权重，逐帧检查响应状态和权重摘要。仅在运行目录临时指定候选模型。640 像素、置信度 0.399、NMS IoU 0.7，评分按同类置信度降序一对一匹配，IoU 至少 0.5。42 次照片推理，原配置只有家具任务指向现成权重。没有访问 110 张盲审图片，没有更改原 731 条开发记录、生产配置或训练权重。

|任务与权重|照片|命中|误报|漏检|
|---|---:|---:|---:|---:|
|整树 716|7|7|1|0|
|青铜兽 pose|3|4|0|0|
|家具原配置 yolov8n|8|9|1|3|
|家具 716|8|7|1|5|
|家具 indoor|8|9|2|3|
|家具 dining|8|8|4|4|

## 复看结论

复算所有帧并查看 17 个含错误的模型与照片组合，青色为候选标注，橙色为检测。52334821 同一树出现两个框。青铜兽样本只有三张，不能证明泛化能力。家具四套都漏掉 198848151 背景办公椅，也都没能按 IoU 要求单独命中 131581484 上层沙发。dining 对该堆叠家具给出跨层大框，在 36647819 暗光转角沙发上多报一框，53325357 连续转角沙发报三框。716 把 79485214 红沙发识别为椅子。保留原配置。

另查看 4 张同源放大图，复查缓存共 416512 字节，摘要见 audit.json。68925543 右侧截断的椅架可见，数量仍需复核。36647819 放大源宽只有 577 像素，暗部细节有限。97856261 右前木板用途不明，按原标注原配置报餐桌计一次误报。若排除此图，原配置 8/0/3，indoor 8/2/3，均按命中、误报、漏检排列。本次未按预测回改标签。只作开发诊断，未做独立测试、生产链路或头显验收。

## 复现与资源

首轮脚本残留旧分支导致缩进错误，工作进程在握手前退出。去除残段并检查语法后，以 Tools/compare_six_bounded.ps1 -Detail18 -RunId six-win-compare-detail18-20261219-2 重跑，复测需新编号。Tools/check_detail_probe.py 针对本次固定报告核对输入、权重、回执和逐框计数，依赖本地缓存与模型。复看图在 .codex-tmp/yolo-training/artifacts/six-win-compare-detail18-20261219-2/review.png。

运行退出 0，6.95 秒，外层采样最低可用内存 6.22 GiB，进程树最高采样 1322.2 MiB。未触发资源停止。

## SHA256

- Tools/compare_six_bounded.ps1  8f540dd248a3dd4a66a5346f65c0e8a28c89a0c65e207d053d02a9b52fa81e45
- Tools/detail_probe.py  e9fb7992a6a89149e27698eeb8c4a548ffa5dc09e23233a299790ab0406319d9
- Tools/check_detail_probe.py  aff89a0f3cca5b98a8d9c442dc8816547a689f3dc7a0d97ade19222ad989e7af
- Reports/six-win-compare-detail18-20261219-2/comparison.json  f00fb1bbcdb8d5f6a6617962ff59bdbbd75b59efcf6e53744bd580c4071a78d0
- Reports/six-win-compare-detail18-20261219-2/audit.json  c65488daf3ebe85d6470ca4de742de902fa57aaf49140ae13162ab987577c3cc
- Reports/six-win-compare-detail18-20261219-2/resources.json  33a03f4d01e7a419660388c6996bf7460ca8b5a960d6f1a93087a823a6ff5028
- Reports/six-win-compare-detail18-20261219-2/preflight.json  7e6adba0f5257494c59f76943a681ef3841347f5d0aa32a6edcce0290c0e0656
