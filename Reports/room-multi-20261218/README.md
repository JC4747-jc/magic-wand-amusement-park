# 家具重叠框与相邻实例复核

2026-12-18 07:32 +08，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，发布父提交 5118f375950f7c3e6a01e42443c0ab3daf87122b。开发诊断，不调整生产配置或模型。现有服务策略未开放家具去重。

用 Tools/replay_room_multi_bounded.ps1 -RunId six-win-compare-replay-room-multi-20261218-1 从本地 102 张家具开发包中取所有具有同类多实例的训练图 29 张、137 框，三个模型经 SceneRouter 共 87 次推理。仅作训练压力检查。外层 6.87 秒，采样最低可用 RAM 6.273 GiB。Tools/audit_room_multi.py 另读历史 25 张验证图和 5 张诊断图输出，按图像、服务配置、权重与输入哈希对齐。两张上下铺全图计分，另三张指定椅子只统计匹配和漏检。完全不读冻结图。

对每份输出调用现有 suppress_overlaps 按置信度降序过滤同类 IoU > 0.5 的框，原始输出、全部家具、仅 bed 三种处理使用同一批预测。按置信度排序逐一匹配同类标注，IoU ≥ 0.5。下表只统计验证集，数字为匹配 / 误报 / 漏检。

|模型|原始|全部家具|仅床|
|---|---|---|---|
|公开基线|33/7/19|32/6/20|33/7/19|
|R2|34/11/18|34/5/18|34/8/18|
|新增家具后|36/8/16|36/4/16|36/5/16|

已看 .codex-tmp/yolo-training/room-multi-review/0.jpg 至 7.jpg 全部 23 行，依次为标注、原始预测（红色为将移除的框）、全类别过滤。统一过滤损失四个原有匹配，分别是 public 的训练图 occlusion-8059435 和验证图 commons-5563574、R2 诊断图 1020914、新版诊断图 4784878。后者两个预测框都偏向前椅，匹配成功不能证明后椅定位稳定。仅床过滤能去掉新版 13736393、155128707、18028072 的重复床框，未处理 18028072 的右椅重复框。新版两张相邻床仍只匹配 2/4，三张遮挡椅 4/6。

将匹配阈值提高到 0.75 再检查所有变化，R2 的 33304121 和 13736393 在仅床过滤下均损失更准确的框。新版仅床未损失严格匹配，但多床样本太少，不能推断真机跟踪与选择稳定。iou75-changes.json 只记录匹配目标集合发生变化的行。下一步针对实际分开的两床补完整验证图，核对床架边界及混框情况。

## SHA256

- Tools/replay_room_multi.py  03d699f87e75d47b7059e2bc117101070176d7a9c83a469bf9cbb1e133c16b14
- Tools/replay_room_multi_bounded.ps1  b1ad932e4dbe3aa22bc86f24d81e280ebbb12e925b8699c3da2e2b7da65b362d
- Tools/audit_room_multi.py  fbdd49662d14648d919cd288fcdb37ce570f2a14d661a6a130bb383278c997c8
- Reports/room-multi-20261218/multi.json  c689e06a3832eb8d3b6bc730f287ef2de93a11daa6a6b7e49297859e23bfb820
- Reports/room-multi-20261218/resources.json  45a680db335867a107b8941617abf075ed02f0358518796d53959041c930f94a
- Reports/room-multi-20261218/audit.json  db51706fdef7736359c1c0cde37a6234cc03452e28d3f2af79622a3b1842988f
- Reports/room-multi-20261218/iou75-changes.json  15925b7a2ac39b0c8b07d2dbc15f3d13546e747e11bc444379b6b69f41ffa302
