# 多动物增样与三版对照 · 2026-12-18

基于 5173fd1c715f57a95b3631acee43f715646e79e0。Wikimedia Commons 11 张候选逐图查看，采用 6 张共 14 框（马、鹿、狗、熊）。每图 2–3 个实例，按可见轮廓排除底座。BronzeBeast 为视觉类，材质未经鉴定。照片作者、原页、许可、像素框和哈希见清单。检索繁忙后使用已知文件元数据。二审待完成。仅发标签、工具与报告。

与此前候选及正式归档共做 23905 对核查，另查 94 条历史元数据和作者名。未发现新增冲突。开发训练包 .codex-tmp/yolo-training/statue-pack-dev-20261218.zip（5e16a7c7332c1bf67ebc0bcbf95e633b970e14c7ce8cecca7a2cc482afc05da4）95 张训练、20 张验证。原验证图和标签字节一致。正式库未改，冻结图仅参与隔离检查，未用于拟合或打分。

按原迁移配置独立训练 20 轮，480 批，1900 图次含 380 多目标图次。由本地训练启动器限制并发和资源。两阶段最低可用 RAM 采样 5.248 和 5.898 GiB。保留原有 EXIF 警告。新权重 15c86fc92424361a262bab3ea11e8a963f516e442ce490bd980b0f81eb739ce2 未发布。

## SceneRouter 离线结果

新模型回放 133 图 × 4 设置。以下仅统计三模型同哈希同标签的 38 张非训练图，默认 640、置信度 0.399，开发配置开启原同类去重，按同类 IoU ≥ 0.5 匹配。每格为命中 / 误报 / 漏检。

|数据|原迁移|骑乘增样|多动物增样|
|---|---|---|---|
|验证 20 图|15 / 3 / 3|14 / 2 / 4|15 / 2 / 3|
|动物 7 图|4 / 1 / 10|7 / 1 / 7|10 / 0 / 4|
|重叠 3 图|3 / 1 / 4|2 / 0 / 5|5 / 0 / 2|
|骑乘及背景 8 图|4 / 1 / 2|4 / 2 / 2|3 / 0 / 3|

48307920 双马、128079375 三马均命中全部实例。12978279 骑手相较骑乘版退步，2077751 骑手仍漏。下一步补更多不同姿态骑手、遮挡人像训练图，维持此批诊断隔离。不能用诊断结果代替盲测。未替换服务、未验 Unity 或 PICO。

复跑需要本地原始图片、历史包及报告。运行名 statue-win-pack-20261218 和 six-win-scale-pack-20261218 分别对应 Tools/train_statue_pack_bounded.ps1（Experiment statue）和 Tools/probe_statue_pack_bounded.ps1。运行记录在 .codex-tmp/yolo-training/artifacts/ 与 Reports/ 同名目录。Tools/check_statue_pack.py 从历史与新预测重新核对原去重和计分。

## SHA256

- TrainingData/statue-pack-20261218.json  a3088003abf0a2565cd0ed48a1bdd7f17b50c4fc5e674f7b5684942ffaee459f
- Tools/prepare_statue_pack.py  b335b92c84a71810d2c128cd9aeffdb958297e4f771eceff89c54cb5d6f53290
- Tools/train_statue_pack.py  bc6cf40f7ff3065b94d1692c9c7e7df48760eb3a6dfc7291e0df7faecfea7265
- Tools/train_statue_pack_bounded.ps1  ae3def975a1d0c441399e7728e650735c49fdfe069859e847c6d5df71c04c063
- Tools/probe_statue_pack.py  8f50b79fc0c261ef27e1e514701c558dd652f52c175cca865360c1c2b1d52875
- Tools/probe_statue_pack_bounded.ps1  11e5bcb411fe501abc4d066deea8731e1cbe8b9887efd993cb57725b8ba9f392
- Tools/check_statue_pack.py  90858ad68ebe615e55446a2cbd95ef5986d1c841dbaf329170eec86369c0d00b
- Reports/statue-pack-20261218/audit.json  9d2557b0d1bc9b460f86b1b5820b92fbb265c77b0e1cf3657f093b8a8501622e
- Reports/statue-pack-20261218/labels.zip  96020a3b0508a7108de85655d5490ad7e7f9b53235cc08dd22c6f9c961f0688d
- Reports/statue-pack-20261218/comparison.json  0c1a3c046d830b8abbf4070c7baf11546cb2bc4113fe48a466a1bf1e521f79ee
