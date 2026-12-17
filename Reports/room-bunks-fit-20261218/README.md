# 家具新增 9 图后的开发对照

2026-12-18 07:28 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc 0df0ed4638e27fcf522335d143ddb0bc594e2066。仅开发试验。未接入生产，未打开冻结测试像素，未做 Unity、Android、头显验收。

1. 使用 Tools/train_six_r2_bounded.ps1 -RunId room-win-bunks-20261218-1 -Experiment room。与 room-win-r2-20261218-1 使用同一初始权重、选项、环境和 25 张验证图。20 轮，训练样本从 68 增至 77，因此优化步数也从 340 增至 400。单种子对照无法区分增加训练步数与新标注的影响。采样最低可用内存 4.78 GiB。候选 .codex-tmp/yolo-training/artifacts/room-win-bunks-20261218-1/best.pt 摘要 b7f6801a9f2640f5be10e2e4df42f582eb98b3448ecabb81fe75d61d7a17e1b8。
2. 使用 Tools/replay_r2_pairs_bounded.ps1 -RunId six-win-compare-replay-bunks-20261218-1。实际 SceneRouter 本地推理 62 次，640 像素、置信度 0.399、NMS IoU 0.7。Tools/verify_room_bunks.py 按同类 IoU ≥0.5 逐框一对一复算。R2 的 7 张诊断图与旧记录完全一致，其中树两张只回归旧模型。replay.json 中 classes 混合了验证与诊断图，分集结果使用 scores.json。

|25 张验证图|匹配 / 52|误报|漏检|椅 / 28|床 / 8|沙发 / 9|餐桌 / 7|
|---|---|---|---|---|---|---|---|
|R2|34|11|18|14|7|8|5|
|新增后|36|8|16|15|8|8|5|

另有 5 张家具诊断图仅统计指定目标。床 1/4 → 2/4，椅 3/6 → 4/6。59273565 右侧木床已正确识别，左侧仍漏检。验证图 155128707、18028072 各多一处误报，已查看本地 room-bunks-review 中相应叠框及 40161940、5563574。前两图分别对同一张床、同一把右椅重复预测。未改变抑制规则。

3. 本地运行 Tools/review_room_bunks.py 生成 .codex-tmp/yolo-training/room-review-102.html，摘要 babebb4d7b82142fbefa146f23136534862d2c32580b134584b4d0eaede65332。依赖原本机 654 家具模板、候选包、解包图片与推理结果。默认新增 9 图，可筛选 10 张有误报或漏检的验证图并勾选预测。导出后将 JSON 路径作为脚本参数汇总。Tools/check_room_bunks.py 已用隔离 Edge 和模拟回执验证筛选、导入及冲突拒绝，已看 edge.png，尚无独立复核回执。

## SHA256

- Tools/train_six_r2.py  82d38a57695d3764850743fe9937120b4130177a6cb57450dd95addc30b53b22
- Tools/replay_r2_pairs.py  c4cae78d1fd25738f686fc50ae4b8a9092e8424277aee97b673bc0ab4ad4d308
- Tools/review_room_bunks.py  d9cff6738eac3de76965fe0f494e06878ae9628a2a8ea547874c5a109ba7e03a
- Tools/check_room_bunks.py  0c718898a325e81a0048f31d4d20e554fd5aa48f5313d47306a90742ca2ce48f
- Tools/verify_room_bunks.py  d320c23b4e53cda09de6e39fd4dddfc15a09d046fc8486e9997294e27d4a3632
- Reports/room-bunks-fit-20261218/fit.json  081ec44d109278010b642dbcd117d4695cc5cd1ade75456ca2568678338d17c8
- Reports/room-bunks-fit-20261218/replay.json  881db69b5031b670252e247eb91d0573fab81e597e50b229ac05ee735522c39e
- Reports/room-bunks-fit-20261218/scores.json  f9a63288e7f8de533e8ae483b91c67d08697878f793f2be520e2db511a979ae5
