# 乐园 B 画圈时间窗

2026-12-21，来源 mr/jc c7d24fa238def320959f808e117553f768f070c0。git ls-remote 核对 pico-hci-yolo-vfx 的 eae26868f857a7607a9fa2973fe9bc88c0260740。该分支有 BridgeTest，无 BridgeStereoFusion。对照 BridgeTest、StudySpec 和 CircleGestureDetector 的 Awake 与 UpdateCircle，文件哈希见 sources.json。

ParkController 的 continuousPalm 模式使用 2.5 秒时间窗，轨迹长至少 9 厘米，两条最大坐标轴跨度至少 2.5 厘米，比例不超过 2.6。保留乐园指向、至少 0.5 秒和闭环限制，避免斜向直线触发。HCI 原检测器按跨度和路径通知，不额外要求闭环。其 B 重复限制为 0.8 秒，乐园现有 0.35 秒暂停后需重新积累至少 0.5 秒轨迹。默认构造路径保留原规则。

- 在改动前后分别运行 test.ps1 -ExpectBaselineFailure 与 test.ps1。以前 78 例中有 13 条 2.95 秒画圈误触，现 78/78 通过。使用真实规则和 Unity 数学库，依赖只提取枚举和有限值检查。覆盖 XY、XZ，顺逆，30/60/90 采样档、断点、开弧、小圆及中断后释放。测试轨迹基于样本，不代表设备帧率。
- live.py plant r1 后 verify.py plant r1。BridgeStereoFusion 固定双目素材、实时本机 CPU YOLO，模拟手与头姿。176 回包，稳定双盆，选右盆两轮 A/B/C/D，目标过期恢复后 B 成功。656 条间隔最大 114.96 毫秒，发生于第 6 次回包，低于 150 毫秒中断线。已看[拼图](plant-r1.png)，主视角文字仍偏小。最低可用内存采样 3.476 GiB。
- A 参考检测器要求捏合少于 0.5 秒，阈值 55 毫米。乐园目前为 0.04 至 0.85 秒，35/60 毫米滞回，需与点选及墙面标定分开复核。C 采用 0.85 米每秒、水平比 0.65、冷却 0.5 秒并加连续横挥约束。D 参考 README 的 Snap 与 GestureManager 禁用 Snap 冲突，按检测器和姿态桥使用握拳再张开，0.04 至 0.55 秒，重复间隔大于 0.65 秒。此处仅核对代码，未验证姿态桥在设备的实际所有权。旧 APK 未含 B 调整。

## SHA256

- Assets/Scripts/MagicMR/TabletopGestureRules.cs  949ce1b42650b286547128234d373033992b2c1b56e7a126d9b5409fe66605dc
- Reports/park-circle-20261221/baseline.json  2e2c6d0f189bbb6a32400b4387b01dcc5d17c9fed5d11182110a451ec07d4292
- Reports/park-circle-20261221/standalone.json  280b48dacbb3fca90227d52c9253526e3106b655fff10faee314d2418052fab8
- Reports/park-circle-20261221/test.ps1  3b4c190b5d97049e5428988d4e80eab279652d700ca6ca4ad8bb17c3fbe1a946
- Reports/park-circle-20261221/sources.json  223df7059f04518d34668b58b2ea03e8b51fd7cbe58a1fd1f35a53dd2ed85c15
- Reports/park-circle-20261221/live.py  655278cb6db6f4cf4db90e6e542a1e80257dfd44a498ca84542c5044c629cb72
- Reports/park-circle-20261221/run.ps1  44477bd208bd1731c1f35dac28f16415c4f0d2842ba37b4815cf55d2dd70bebe
- Reports/park-circle-20261221/verify.py  d4e4fcecce4d992a6a7b36bb58c0cb0ba713f2b8526cf9040efff5cfb1ee8d94
- Reports/park-circle-20261221/plant-r1-checks.json  776e1d0453f270eb63e91f21bac2ed76255e26e4f793ec0fe33def1c59bbc6dd
- Reports/park-circle-20261221/plant-r1-trace.txt  275aaee97bd86fb23e9acff40fd9af35e26bb4399c4f91270c784e93b46b4eac
- Reports/park-circle-20261221/plant-r1-result.txt  918c35797194ddcd26c2f8ea97c831c9dc7a979a8f11402939e8bf65657f7285
- Reports/park-circle-20261221/plant-r1.png  cc8b881ae7f0002a232dcdb4401bb5b86118fe45408ed64cc598ca3a819f28df
