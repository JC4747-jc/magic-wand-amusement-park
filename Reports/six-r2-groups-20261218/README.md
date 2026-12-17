# R2 来源隔离与三组配对回放

2026-12-18 07:07 +08。来源 mr/jc d79eecddcd139e541c2adef53194076714e22cef，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。接 [R2 开发包](../six-r2-20261218/README.md)。仅发布开发证据与脚本，不替换生产配置与权重。

## 数据分组

Tools/audit_six_r2_groups.py 对 574 条原索引及 76 条增量进行跨分集匹配。90 条冻结及 94 条旧隔离记录只读元数据。可获得的来源组、作者别名、页面、ID 和哈希未命中跨集合冲突。开发训练与验证之间另比原像素、镜像及 53,184 对感知指纹。距离 ≤7 仅命中 733186495、744462912 对 15772326，均为 6。查看本机 .codex-tmp/six-r2-compare.jpg，纹理表面黑蛛、浅墙长足蛛及白底黑蛛在躯干和足形上可区分，保持划分。未重算测试图指纹，缺失作者信息或同一实物换角度仍可能漏检。各清单摘要见 check.json。

## CUDA 开发对照

Tools/train_six_r2_bounded.ps1 分别以 room、tree 为 Experiment，RunId 为对应场景加 -win-r2-20261218-1。YOLOv8n 相同初始权重，20 轮、640、batch 4、workers 0、冻结前 10 层、seed 42。盆栽沿用已完成的两份权重。Tools/replay_six_r2_bounded.ps1 使用 six-win-compare-replay-r2-20261218-2。第 1 次因配置路径变量 path 未定义退出，修成 dev 后换新运行号通过，失败日志保留在本机 Reports/six-win-compare-replay-r2-20261218-1。

Tools/check_six_r2_runs.py 核对本机 .codex-tmp/yolo-training/artifacts 下 report.json 和 best.pt、Reports 下资源日志、服务源码及每帧匹配。3 次成功任务顺序执行，采样可用 RAM 最低 5.029 GiB、GPU 4196 MiB，非连续峰值。paired.json 保存输入、权重、报告摘要、逐帧输出与分项统计。通过现有 SceneRouter 读取临时配置，开发照片本机离线推理，640、置信度 0.399、NMS 0.7、场景上限 8，同类 IoU ≥0.5 计命中。旧树模型也统一按 R2 的 7 框复算。

|验证图|旧开发权重|新开发权重|旧 命中/误报/漏检|新 命中/误报/漏检|
|---|---|---|---|---|
|家具 25|occlusion|r2|37/10/15|34/11/18|
|整树 8|confusers|r2|6/0/1|6/2/1|
|盆栽 11|confusers|interior|7/4/8|7/4/8|

已看 .codex-tmp/compare-r2-{0,5,10}.jpg 三页 14 张计数变化图。13736393 同床多框，40161940 漏床，5563574 漏餐桌，40489878 木柱误报，51299314 树冠上方重复框。盆栽 116617715 的插花误报减少，但 58925193 误检增加。当前无提升证据，保留原权重。独立二审、冻结集验收、实时链路和 PICO 均未在本轮完成。

## SHA256

- Tools/audit_six_r2_groups.py  5a4accc0c63e76ee39a208a654fd556c495a99140719449bd1c1b2bda288fcd8
- Tools/train_six_r2.py  030ea55836e1c203803e6c8bf23140b3713645787433b170abbf8ed5dbe58217
- Tools/train_six_r2_bounded.ps1  263fe777a77bd16956810fac0987bd051b60f8ef04d7dd8e6f23bb64f243890f
- Tools/replay_six_r2.py  fca251e22186482d7fefa5dfcad1f70a84620d8c8987215266f666cceb1cd72f
- Tools/replay_six_r2_bounded.ps1  1067ecccbc0490b2d877b22b72abde69ec15c2d36d11c6e56db7c008fcb2be24
- Tools/check_six_r2_runs.py  3e5cb3d9dffb19533ef3c4e00872c5f818ebafb8653a5c3f664377e134fbb57c
- Reports/six-r2-groups-20261218/check.json  1a56d23e25893ae60306dc62742da7fbee2dbc5b74f87a929172bbdf64200366
- Reports/six-r2-groups-20261218/paired.json  a5f75d73d653b52913d47857d40da7d0defaa8720d8956c10e4adf8265dd668f
