# 双盆跟踪与粒子花联测

来源 mr/jc 5fe11fd770a86e51ea42a6853c15f5f50afdbb9d。Unity 使用 [2b9216bb](../android-instance-20261222/README.md) 的 1860 个构建输入及六个编辑器测试文件。沿用上一轮隔离目录，服务与测试脚本逐项对照本次 Git 内容。旧启动脚本从旧工作树取 ParkHandEvidenceChecks.cs，预检拦截后改为按本版 Android 清单选择覆盖文件并核对哈希。隔离工程 1840 个文件已恢复。

## Unity 与 PC 实时回放

[结果](result.txt) · [检查摘要](checks.json) · [逐帧记录](trace.txt)

从保存的 BridgeStereoFusion 进入 ParkPlant，经 Unity JPEG 发送器与本机 TCP 连接预热的 CPU YOLO。重复使用同一张公开 Plants 左目图及配套双目数据。175 次回包均有两个不同且稳定的编号。模拟指向和捏合选择右盆，植物和粒子花各触发四种动作。断流后目标过期，恢复三次确认后再次触发 B。立方体、圆环和花形暂停恢复并聚回 2048 个点。回包中位 62.7 ms，P95 76.6 ms，最大 131.5 ms。可用内存采样最低 3.553 GiB。

抽看[选中右盆](main-plant-0.png)、[花形](flower-rest.png)、[散开](scatter.png)、[回收途中](return.png)。花形位于右盆上方，散开后金色外围粒子明显。回收完成由日志核对。只验证平移定位，手和头位均为合成输入。未验证 PICO、真实三盆遮挡、真人手势和实景透视。

## PC 发现模式

[发现结果](discovery.json) · [上一轮直接识别](../plant-pair-2b9216bb/README.md)

两次 TCP 连接发送 84 个发现请求，模型按原服务顺序轮换。42 次植物模型回包均有两个植物框，路由正确，逐框与相同 JPEG 输入的直接识别结果一致。两次连接没有复用编号。其余 42 帧由另一模型处理，未计入植物样本。平移来自同一图片，不能用于独立准确率评估。

verify_discovery.py 可离线复核原始回包，保留原始换行。live.py、verify.py 和 discover.py 依赖本机隔离目录、图像、权重及运行日志，重跑需新输出目录。
