# 骑乘增样对照 · 2026-12-18

来源 131df8f151f84a9111231cf2c83cf40dd16f4fc6。只作开发实验，未独立二审，未触及冻结测试，未替换服务权重。89 张训练含新增 10 张，原 20 张验证图与标签逐字节一致。迁移参数同原版，640、20 轮、460 批，实际观察 1780 图次含 260 多目标图次。两张旧图 met-253573、met-255392 有 EXIF 警告，109 图可解码且读取方向均为 1。训练及回放可用内存采样最低 5.146 / 6.461 GiB。

原服务 SceneRouter 离线回放 34 图，640、置信度 0.399、同类 IoU ≥ 0.5 一对一匹配。表中为命中/误报/漏检。历史报告按当时源码 8e8ea5ce、5451745c、cdfa52f3 验哈希。历史验证及训练对照使用既有计数，诊断预测和新增预测重新计分。

|子集|原迁移|增样去重前|增样去重后|
|---|---|---|---|
|验证 20 图|15/3/3|14/2/4|14/2/4|
|训练多目标 3 图|3/0/5|5/0/3|5/0/3|
|重叠诊断 3 图|3/1/4|2/1/5|2/0/5|
|骑乘与背景 8 图|4/1/2|5/3/1|4/2/2|

12978279 新命中骑手但多出整组人物框，2077751 仍漏骑手。geo-788804 双马去重前 2 命中 2 误报，之后 1 命中 1 误报。37505350 去重只消掉一个误报。保持原迁移对照。下一步用跨图回放区分紧邻实例与重复框，禁止直接放宽全局阈值。

本地 .codex-tmp/yolo-training/artifacts/ 下 statue-win-rider-20261218 和 six-win-scale-rider-20261218 保存报告，前者含 best.pt。资源记录位于 Reports/ 同名目录。检查依赖本地输入与历史报告。远端只含脚本与对照结果。未验证 Unity、Android 或 PICO。

## SHA256

- Tools/train_statue_rider.py  b755b06f1d5a0879207d668aadd612ac7f31edf3e8afcadd57ffde39878952b7
- Tools/train_statue_rider_bounded.ps1  5600391548eec6299119286cc434875179c1474c90abaaa2215a6e5cbd552340
- Tools/probe_statue_rider.py  c1fa6f5a86df8a4474e8f960c08315e069503025c14a10b2be69994298ecbfba
- Tools/probe_statue_rider_bounded.ps1  b4ef0d4ad304b4ffb9a5481c6b2de29096d754cf1b26b7b1a224e4306f23d7ba
- Tools/check_rider_fit.py  4b2eb85431d5b5c3b6d5de3cdf2c84cd3ca782c167a8c7fa949027937f5c34d7
- Reports/rider-fit-20261218/comparison.json  ceeacb290376a763c3b3cef0b12061acafab6088f8b4e7ba64b5b18f08543fa1
