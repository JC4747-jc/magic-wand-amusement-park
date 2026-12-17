# 远景及遮挡骑手开发对照 · 2026-12-18

基于 b0b30b6f53eb03fa2d7d0094998bdd892b030486。上版 12978279 骑手置信度 0.282，2077751 在 640 输入降至 0.01 仍未返回人物。新增 Wikimedia Commons 14 张候选，逐张查看后排除两个同源样本和一张远景背景雕像难辨的照片。采用 11 图 22 框，骑手和马分开标注，排除底座、武器和远侧孤立的脚部。未鉴定材质。清单含原页、作者、许可及哈希。查询服务繁忙后使用已取得的元数据。31,671 对检查无新增冲突，另查历史元数据 94 条。正式数据及冻结划分不变。

本地 .codex-tmp/yolo-training/statue-pose-dev-20261218.zip 的 SHA256 为 2e5b59364d198ac5ef99ac08fb4120ac4e767c6882f8437b15f1a2413d6aa0f5。106 训练、20 验证，验证图和标签未变。独立初始化后训练 20 轮 540 批，观察 2120 图次含 600 多目标。既有 EXIF 警告仍在。训练和回放采样最低可用 RAM 5.067 和 5.689 GiB。权重 ecf65a2cc7b72431dc492b31a07ec1c3ec810ce76f694da4e176db0c0448bc32 仅本地保留。

## 开发结果

新权重在原 SceneRouter 离线回放 144 图 × 四种设置。只比较四版共同的 38 张非训练图，核对图像哈希、类别、标签及去重输出。下表为 640 输入、0.399 置信度、同类 IoU ≥ 0.5 匹配，开发配置启用原去重。每格为命中 / 误报 / 漏检。

|子集|原迁移|骑乘|多动物|新增姿态|
|---|---|---|---|---|
|验证 20 图|15 / 3 / 3|14 / 2 / 4|15 / 2 / 3|15 / 2 / 3|
|动物 7 图|4 / 1 / 10|7 / 1 / 7|10 / 0 / 4|9 / 0 / 5|
|重叠 3 图|3 / 1 / 4|2 / 0 / 5|5 / 0 / 2|5 / 0 / 2|
|骑乘及背景 8 图|4 / 1 / 2|4 / 2 / 2|3 / 0 / 3|5 / 0 / 1|

相对多动物版，12978279 骑手、geo-788804 小马恢复，2077751 骑手仍漏。48307920 和 59182309 各少一处命中，31967387 多一处。验证集 16506855 人物退步、17617129 动物恢复。降到 0.15 后原验证集误报增至 9，不改服务阈值。诊断样本多次使用，不能代替盲测。暂缓继续针对个别照片调参，下一步汇总六套开发数据待复核项。未独立二审、未部署或验收 PICO。

运行名 statue-win-pose-20261218 和 six-win-scale-pose-20261218 对应 Tools/train_statue_pose_bounded.ps1（Experiment statue）及 Tools/probe_statue_pose_bounded.ps1。本地 .codex-tmp/yolo-training/artifacts/ 和 Reports/ 同名子目录保存模型运行记录与资源报告，Tools/check_statue_pose.py 依赖上述记录和三组历史输出。远端只含标签、工具和验证证据。

## SHA256

- TrainingData/statue-pose-20261218.json  076768c9f127c49aa2cfbb973ac395bdbbc27c69d6468bfb15c8c5c465b2987c
- Tools/prepare_statue_pose.py  bd2c227ad7c88b64580579225c19fb7a362f566dfda6e49e4d7dc57144ebc269
- Tools/train_statue_pose.py  18cedde402eceb7253f946b827dc13716a6d0c6d570a34fac1c29195b04bcbff
- Tools/train_statue_pose_bounded.ps1  3eca7ce50c25cc3b2d2989e50ed79cb86cf5a6a1fa4f2790357c39925726b05b
- Tools/probe_statue_pose.py  2745d45f44520cd05a3f964bcd3430727b7d2cfca032b5238fa7e8e9301cbfd1
- Tools/probe_statue_pose_bounded.ps1  4803cd2ed7d80a62a6d06891bc4a874004a0fc4588bfa93109ca552894285a3d
- Tools/check_statue_pose.py  71a470626ee98cef25747ad7856ec3c04b58619d2283bf9a36371ff9667c944b
- Reports/statue-pose-20261218/audit.json  1da0fff8efa5025f7a6a79eacdf6e07eddec174207a417ce0e33ee6702aedc79
- Reports/statue-pose-20261218/labels.zip  cd76c1ecb06371d1124f5cb108008afba680aefd39a6bdc93084bb47872a2108
- Reports/statue-pose-20261218/comparison.json  90612fa2c73680e4054e09cf6e48734266c5c06e24d949c47183b2000eda2a4b
