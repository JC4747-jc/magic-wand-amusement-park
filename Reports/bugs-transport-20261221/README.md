# 像素虫在线推理与施法回归

2026-12-21。父提交 f33ff660dd3b35bbdc7325436e98eba306cafa42，源 56933cefe396ed8e4d39308f34ebd811cd71e53b。对照 android-barkview-20261221 的 1860 项打包输入，只替换 HciBugOutcomeChecks 编辑器测试。未改变生产逻辑、配置或权重。隔离工程 1840 项已还原。

从保存的 BridgeStereoFusion 手动点 Bugs，使用原 AcceptPair、JPEG 发送、TCP 传输和接收器。测试服务在本机 5005 端口运行 CPU YOLO，单独配置 bugs-win-source-20261219-r1 候选 005097ff9bbf0657600b7f936a879d851b6fb9c7145e95c005d2f7f619dc8bbe。主配置为空，UNVALIDATED 不得用于自动发现。旧启动器的固定范围文案描述合成测试，在线推理证据以本轮服务日志、发送和回包逐帧比对为准。

r4 和 r7 各 116 个回包，帧号、时间戳、类别、权重哈希与实例连续性通过。各 115 帧完成定位，均在第 4 帧因头姿缺失仅识别。定位帧采集到回包中位 118.2 ms，P95 分别为 173.7、159.93 ms。两轮均在至少三次定位后指向捏合选中。已查看两张固定相机拼图，行是蟑螂、蜘蛛，列是像素化、六拍跳舞、旋转眩晕、16 金币与 8 碎片、撤销恢复。各招一次，重复 D 拒绝。

重复两张开发照片，模拟右眼平移 40 像素、头姿和手势，手动拟合。不能推算独立准确率或证明连续视频、实测双目、真手、PICO。测试数据和模型留在本机。

r1 拍摄预热导致定位过期，改为预热后等有效追踪再开始。r2 发现测试对照未启用连续掌心，r3 两端均拒绝低于 0.85 m/s 的旧轨迹。r4 在约 24 Hz 下 4 步扫过 16 cm。r5、r6 未达到 6 GiB 启动门槛，r7 仅回收自有空闲子进程工作集并短暂等待。两轮最低采样可用 3.853 GiB。复现从根目录用训练环境执行 live.py 加新标签，verify.py r4 r7 核查本地证据。原始输出位于 D:/MagicMRSourceCandidate/20261120/.codex-tmp/hci-bug-outcome-bugs-transport-20261221-r4 和 r7。

## SHA256

- Reports/bugs-transport-20261221/live.py  d03c58f8ad6457b18e5f661e985bd6a8e6b42249d8ddfe4afd7f39e69b2340b2
- Reports/bugs-transport-20261221/Replay.cs.txt  1d4848f942e789e7b91533a81dce37c561d96d071c0f2abea73897f5c2814cce
- Reports/bugs-transport-20261221/run.ps1  0b7e957183286f253c1fa886a9f5ce5a6a35b386db84c5cc5b39b028954c1ddf
- Reports/bugs-transport-20261221/verify.py  fee3b7a70d39a5b7c522c25cab2271fa3e6cab53d8324f1629422435b12c905f
- Reports/bugs-transport-20261221/r4-preview.png  dea8aefc9e15e57c06410bd4d9be25a7640ab519d1e5a32aa9cb80873ec9332b
- Reports/bugs-transport-20261221/r7-preview.png  ceb9a5766788f069340e1e5a899ff3491e0a8107a34d27b336c99b64e7100cce
- Reports/bugs-transport-20261221/r4-frames.csv  a30155276e7d95e95843c05f89cc81a55ced5102fd55af459e39976588cb6774
- Reports/bugs-transport-20261221/r7-frames.csv  b660bc8b8386a4c415da00cfd10b02079a2430b74400e12b0d964d5fa03f4d55
- Reports/bugs-transport-20261221/evidence.json  46bf0e055160a733395537f71a3bb9cfc58594f936a0fa84296b63d6005c95b3
