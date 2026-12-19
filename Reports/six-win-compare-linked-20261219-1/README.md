# 家具、盆栽和树的开发样本回放

2026-12-19 14:42 +08。交付父提交 d9481aa89e851123aa10dd0de701c27229456634，工作区基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2。使用 review-linked-20261219 末尾 12 条暂存标注，共 11 张图 28 框。同一客厅的家具和盆栽共用照片。未使用 92 张盲审图，未训练、替换线上权重或验证 PICO。标注仍需独立复核。

|分组|原配置 命中/误检/漏检|候选 命中/误检/漏检|
|---|---|---|
|沙发及单椅|4/1/2|6/1/0|
|商品拼图|2/1/3|1/2/4|
|活动桌椅|7/1/3|8/0/2|
|盆栽|2/3/2|2/2/2|
|树|未配置|3/0/0|

按置信度从高到低，同类框 IoU ≥ 0.5 一对一匹配。score.json 的 events 依次记录类别、判定、标注下标和重叠度。已查看本机 .codex-tmp/yolo-training/linked-replay-qa.jpg，左原配置、右候选，青色标注、橙色预测。候选找回靠垫沙发并纠正白沙发被判为床的问题，但给单椅叠加了沙发框。同图右侧大盆栽出现多框，远处小盆栽漏检。另漏掉横向裁边盆景。商品图嵌图未标，活动桌类别用途及夜景树干下界待复核。活动图有 10 个标注，家具返回上限为 8，尚不能断定增加限额后能找回两框。小样本不足以决定部署。

## 复查

本机运行 python Tools/prepare_linked_replay.py 生成临时脚本，使用 powershell.exe -NoProfile -ExecutionPolicy Bypass -File Tools/local_linked_replay.ps1 -BugAudit -RunId six-win-compare-linked-20261219-1 完成单任务回放。复跑须另取唯一编号。通过原场景路由依次比较默认配置和 12 月 18 日候选，comparison.json 内记录输入、权重及前序报告哈希。settings 为全局初值，场景路由按 scene_profiles.json 覆盖检测上限。资源采样最低可用内存 5.835 GiB，任务进程树采样最高 1263.03 MiB。

已有本机数据及复核页时运行 python Tools/check_linked_replay.py 可校验来源、逐帧重新计数和生成对照图，无需推理。未上传照片、权重或本地复核页。

## SHA256

- Tools/prepare_linked_replay.py  ed5907a01a165d843dcb351c91ed38552a242e3588207a521eb90375fae7f571
- Tools/check_linked_replay.py  e01dee2f9238a41228a5934d46a75cdff243e2552c3b0c0f7e2cbf5ca33d0215
- Reports/six-win-compare-linked-20261219-1/comparison.json  8381b84e563689e6c390f3544f2886e699f3dbfdaf82b7ce39b302e64d4446a6
- Reports/six-win-compare-linked-20261219-1/score.json  84104d27f63abc21674f6b8ee07c7fe27150fceaea9a74cff67afc355115b11d
- Reports/six-win-compare-linked-20261219-1/resources.json  589a0642b1f1665c2b4f839b620a32960e71374c6e2b8a093ae3dc687f664d86
- Reports/six-win-compare-linked-20261219-1/preflight.json  af76f27f67e97962307c8dbf67568b2fe81086a62764cd1185206c18a8280e5b
