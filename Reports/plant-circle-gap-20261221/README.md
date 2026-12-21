# 双盆植物断圈与对象重建

2026-12-21 21:50 +08，来源 mr/jc a61e627c6595fc5cd4245a1da4c25bb0e7172566。按 android-pet 清单核对 1860 个 Unity 输入，另加 6 项编辑器测试文件。只替换隔离测试副本，保留 GUID，恢复 1840 项。仓库根目录运行 live.py r2 和 verify.py r2 时须带此目录前缀，重跑另用新编号。原始记录在同名 r2 子目录、Reports/bridge-plant-live-20261123/plant-circle-gap-20261221-r2 及 D:/MagicMRSourceCandidate/20261120/.codex-tmp/park-plant-chain-checks-plant-circle-gap-20261221-r2。

BridgeStereoFusion 到 ParkPlant，公开双目静态图重复发送，真实 JPEG、TCP、CPU YOLO，模拟头手和局部灰度遮挡，仅平移定位。两套 A/B/C/D 完成。211 次回包的两盆 ID 一致，回包中位 120.3 ms，P95 161.9 ms，采样最低可用内存 4.026 GiB。第 175 次后遮挡右盆深度，第 178 次后完成左盆重选。第 182 到 184 次间停手 263.95 ms，超过 150 ms 连续阈值。第 188 次完成 35 个样本，未产生动作或语音。重置手势后完整重画一次，第 199 次后 B 成功。trace 内部分事件记录的是下一帧编号，checks.json 使用已处理回包数。

r1 失败于检查脚本用已销毁对象判断恢复阶段，回到旧的双盆断言。ParkController 会在失跟超过 5 秒时回收对象。r2 用识别 ID 记录阶段，等待对象回收后再恢复深度。第 207 次时旧对象已回收，第 208 次同一识别 ID 创建新对象，第三次确认才恢复跟踪。已查看 [左盆说话](left-voice.png) 和 [双盆恢复](both-restored.png)，定位计数 1 到 2，左盆仍选中，嘴型和对话卡可见，右盆未抢选或播放。未实听音频。

[独立复核队列](../field-110-20261219/README.md) 的 coverage.json 摘要 31590d53a64a0c245fa69b56cac2981a5efee611b5abf496828a2e6f520c5d54。盆栽原标 8 图 32 框，另有 3 张植物目录空标。仅核对统计，不对隔离样本推理。未验证动态实拍、生产权重、独立复核或 PICO。

## SHA256
- Chain.cs.txt 5d6645925cbf9a90577d2349448c4469c9e91195a429fd9022bec345652ed9a4
- live.py 0f30e69feea795065d3106759e672da5eab81dc2f6ce5cfc2e1448f70748b27d
- run.ps1 0e3ba8f96abd002bce1a5c857c7856e107fb2c7eb638462a22a63a1856c5c926
- verify.py 33420b98d0fa0e34b773a75eae52a4ef34db19f3df9b557e402d61cfd50d51bb
- checks.json a8d8a67d24abf7d9e7dd0244e27a3e94ee2a069e10628ccbff6db1fb228c026d
- trace.txt 7c42358680e714e6d04361d9cf8e68a11a89585798b186628dc50cc6d1e18aca
- result.txt 6bffb96bcf36f4b055a741e28f7ceb9651eddbc90d59af7a78525e874f660908
- left-voice.png 054f64b58e7a6cdf5c1b57d31bde5df81f1236b4f9c05c0818440de74e9cd6b9
- both-restored.png 325036b59d802ffd728aea6408f76499f340e153c78ec02a0b9c051816e58dc3
