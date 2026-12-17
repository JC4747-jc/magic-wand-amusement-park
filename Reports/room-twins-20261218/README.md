# 双床整图补充验证

2026-12-18 07:37 +08。基线 8359a0cb7c700a0d6f91b6804fae9cb6758c33b2，来源 mr/jc b97c53ac62e0618da8fe26fbd24e38955557153c。仅供开发，未改生产设置，未纳入训练或冻结测试。

从 [Wikimedia Commons 双床分类](https://commons.wikimedia.org/wiki/Category:Twin_beds) 筛选 16 张小图，保留 8 个不同署名的样本。原图、元数据、预测叠框位于 .codex-tmp/yolo-training/room-twin-20261218，来源、作者、许可、URL 和像素框见清单。按四类检查，标出 16 张床和 1 把椅子。分开的床垫和床架分别计，固定墙板不计，15176473 需要二审确认边界。已查看全部入选原图、标注及 audit-*.jpg 的 24 行三列对照。未独立复核。

先执行 Tools/prepare_room_twins.py 生成 lock.json，核对归一化回读、元数据与来源分组。与 650 开发图、7 张诊断、9 张家具增量及本批内部合计 5356 对，含镜像最小感知哈希距离 14。冻结 90 和历史 94 仅比元数据。未命中已知键不保证实际地点全部独立。room-twins-20261218.zip SHA256 2465c95c17c1a0840c8367bb2a5886981520d71b6b7d112d572b7d9bf28f2aec。

Tools/replay_room_twins_bounded.ps1 -RunId six-win-compare-replay-room-twins-20261218-1 经 SceneRouter 本机推理 24 次。Tools/audit_room_twins.py 按先前方案离线过滤同类床框 IoU > 0.5，不改原始输出。下表匹配阈值为 0.5，严格匹配为 0.75。箭头左侧为原始，右侧为过滤后。

|模型|匹配床 / 16|误报床|双床均匹配 / 8|严格匹配床 / 16|
|---|---|---|---|---|
|公开基线|13 → 13|2 → 1|6 → 6|12 → 12|
|R2|12 → 11|3 → 1|5 → 4|8 → 8|
|新增家具后|12 → 10|1 → 1|4 → 3|7 → 6|

34141919 中另有一把局部可见的椅子，三个模型均漏检，未计入床的数字。41072646 在两个开发模型上都因过滤损失左床，15176473 新版保留了覆盖两床的大框而丢失左床。33431703 三者都混成一个框。60580214 公开模型虽有两处匹配，左床框仍跨过右床。标准匹配数量不能直接视为可分别选择的证据。

该批否定了仅凭原有 25 张验证图启用床去重的建议。维持当前生产策略，不替换权重。后续开发应保留上述反例，不把此批加入训练。

## SHA256

- TrainingData/room-twins-20261218.json  068b6c9ce5acdbe8c33b9ec1517fcfa1b8f99b5901434b554ab66f6d19c24636
- Tools/prepare_room_twins.py  a496e6b3485c7271b5fa97bd417107948250d3ec538234bd4db0a0a22db32ba4
- Tools/replay_room_twins.py  90f6b870dee62550b1ab994847edd52181f5a34de08a6aa692ede1a0e89bd4c5
- Tools/replay_room_twins_bounded.ps1  89fd2588a8437ceb56a97ac9f86b33a981a14e509a46493d6f0453a64ca28cf9
- Tools/audit_room_twins.py  a01ebe77ae0f3906a07b85a4cc906f35e4057f72fcd4710471d22a18297466de
- Reports/room-twins-20261218/lock.json  d20a01778b0935253a3739ea4f4cd89d3066a3516b34dde2b12334f0b6005607
- Reports/room-twins-20261218/replay.json  c63f94b105002b6c1e331453dc812014580d2cca5dafd1a22eedea283153764b
- Reports/room-twins-20261218/resources.json  4e8912f986d2013ca763bbcb0f1fd8636ac1ee042449c16ad9222a21275ff097
- Reports/room-twins-20261218/scores.json  10b3695d4a6dabad9aea2fae34847c1e0ee6bc747b0bb0b3eac63dfe14330511
