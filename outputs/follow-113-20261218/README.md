# Virtual Lighter 1.10.13 跟随统计

[Android 测试包](../../Builds/Android/MagicMR-Metrics-20261218.apk) · [统计逻辑](../../Assets/Scripts/Perception/Stereo/VisualFollowMetrics.cs) · [Unity 回归](../../Assets/Editor/VisualAverageChecks.cs) · [日志汇总](summarize.py)

本版只增加观测和统计。沿用 PC 默认 v9、原双目采样、跟随滤波、预览与预测。使用同一只打火机、同一距离和光照进行后续对照。不要根据静止时的低 Move 数值判断跟随性能。

## 测试动作

1. 召唤后保持静止 10 秒，观察防抖保持次数和锚点是否抖动。
2. 以约 1 cm/s 横移 10 秒，再以正常速度来回移动 10 秒。每段记下时间，分别比较 3D 和 Move。
3. 做几次急停、快速反向和短暂遮挡。另做一组逐渐拉远距离的测试，观察窄框和深度失败次数。
4. 用项目内的重置功能结束本次召唤，输出最后一个未满 5 秒的窗口。强制终止进程可能丢失末段。采集本次运行的 Unity 日志，保留原有 FollowPerf、StereoPipeline 和新 FollowMotion 行。

在项目根目录执行下列命令。输入应是单次测试的 UTF-8 日志，按动作比较时可对分段日志分别运行。

```powershell
python -B outputs/follow-113-20261218/summarize.py .codex-tmp/pico-metrics.log
```

## 统计口径

头显进入跟随后，面板在下一次汇总时显示 TX/RX/3D/Move Hz。TX 和 RX 沿用原始窗口的发送、回包频率，3D 和 Move 只计算召唤后的视觉跟随时间。面板取整，日志保留小数。旧版 FollowPerf 的 acceptedHz 仍按整个窗口计算。

每条 FollowMotion 记录对应约 5 秒或一次跟随结束时的剩余时间。seconds 为有效时长，end=1 表示本次统计结束。汇总时用总次数除以总秒数，最长间隔取各窗口的最大值。

| 字段 | 含义 |
|---|---|
| visualAccepted、visualAcceptedHz | 已被位置滤波器接受的三维测量数和频率。localAccepted 是其中来自本地补测的数量 |
| positionChanged、positionChangedHz | 正式跟随目标位置发生变化的次数和频率。显示插值、预览和预测不计入 |
| deadbandHeld、unchanged | 前者是测量有差异但滤波输出未动，后者是测量与原位置完全相同且输出未动。两者与 positionChanged 之和等于 visualAccepted |
| maxPositionGapMs | 距上一次正式目标变化或本次召唤开始的最长间隔，含静止和失锁，跨窗口延续 |
| maxMotionGapMs | 运动间隔估计。原始采用位置相对参考累计偏移至少 2 mm 时记录运动证据，连续有采样但至少 350 ms 无新证据时退出。仅在出现新证据时更新间隔，缺少实物真值时无法区分噪声、遮挡和真实移动 |
| smallBoxRejected、depthRejected | 选中的 YOLO 框太小而未测距、已尝试测距但没有有效深度。其他候选的绘框、消歧及临时预览不计入 |
| frameRejected、invalidBoxRejected、duplicateRejected | 帧无效或过期、框无效、采集时间重复或倒退 |
| confidenceRejected、edgeRejected、travelRejected、confirming | 置信度或弱框续跟条件未通过、触边、关联移动距离不符、跟随器暂未接受位置 |
| localDepthRejected、localTravelRejected、localFollowRejected | 局部匹配后的双目失败、移动范围超限、跟随器未接受。无匹配和模板过期等可查 FollowPerf |
| previewEnds、previewRollback | 已完成观测的预览交接次数，以及其中锚点沿预览位移方向回退至少 0.1 mm 的次数。只统计实际进入显示的预览 |
| previewRollbackMm、maxPreviewRollbackMm | 从预览切回普通显示的前 100 ms 内，每次回退峰值之和及单次最大值。以预览期间的锚点净位移为上限，新预览会结束上次观测。真实反向也可能引起回退 |

2 mm、350 ms、100 ms 和 0.1 mm 只用于统计。拒绝计数以实际进入相应分支的尝试为单位，不能把所有计数相加当成丢帧数。使用 FollowPerf 的 emptyReplies、maxGapMs 和 StereoPipeline 的 expired、rejected 继续排查没有进入选框或测距的帧。
