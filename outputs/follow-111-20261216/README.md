# Virtual Lighter 跟随优化 1.10.11

2026-12-16 · [MagicMR-Follow-20261216.apk](../../Builds/Android/MagicMR-Follow-20261216.apk) · Magic MR Box Debug · versionCode 34

已通过 Unity 回归测试、Android 打包及 APK 签名校验。ADB 未发现头显，未安装新版，尚无 1.10.11 真机结果。现有数据能说明平滑器在同样的输入下如何响应，实际三维位置更新频率和跟错目标的次数还需真机测量。

## 变更和依据

1. [TabletopVisualFollow.Observe](../../Assets/Scripts/Perception/Stereo/TabletopVisualFollow.cs#L102) 把快速响应阈值从 0.26 调到 **0.23 m/s**，把低速显示时间常数从 42 调到 **37 ms**。保留 0.025 m/s 的低端速度、85 / 10 ms 的测量平滑、23 ms 的快速显示、2 / 0.5 mm 防抖、0.25 采样周期权重。
2. [StereoYoloLocator.TryRecoverOverlap](../../Assets/Scripts/Perception/Stereo/StereoYoloLocator.cs#L107) 对召唤后近期已验证的 VisualAverage 参考，在动态分数平局、原几何选择与参考有重叠且过滤后仅剩两个候选的情况下，检查两框 IoU。若达到 **0.92**，复用同一帧左右眼深度缓存，要求两点都在原来的移动范围内、相距最多 **15 mm**。通过后沿用原几何选择，再交给原位置验证及滤波流程。每个回包最多更新一次，未改 YOLO 模型、检测门槛、动态选框权重、相机档位或 PC 端。
3. [VisualAverageChecks](../../Assets/Editor/VisualAverageChecks.cs#L223) 新增三候选、单框深度缺失、两框深度不一致、共同跳到背景、重复框顺序交换、缓存命中和连续帧恢复测试。首次运行暴露了相邻帧走不同判定分支的问题，现已在 Competing 和 CheckStereo 两个分支复核重叠框，修正后整套测试通过。

## 平滑参数的联合验证

按[上一轮方法](../follow-p1-20261216/README.md)固定每组输入，联合扫描速度上限、低速显示时间常数和低速防抖，共 70 组 × 612 段。采用各工况的平均值进行筛选。抖动、速度波动、单帧步长 P95 增幅均不超过 5%，急停、反向、运动误差各增量不超过 0.5 mm，采用数不低于基准的 99.5%。这些是本次离线筛选线。

| 速度上限 m/s | 低速显示 ms | 慢速防抖 mm | 主组等效滞后减少 ms | 主组静止抖动变化 | 所有工况中抖动最大增幅 | 通过工况 |
|---:|---:|---:|---:|---:|---:|---:|
| 0.26 | 42 | 2 | 基准 | 基准 | 基准 | 10/10 |
| 0.22 | 35 | 2 | 4.44 | +6.29% | +6.38% | 2/10 |
| 0.22 | 35 | 1.5 | 4.46 | +6.82% | +7.92% | 2/10 |
| 0.24 | 35 | 2 | 3.33 | +4.87% | +4.97% | 10/10 |
| **0.23** | **37** | **2** | **3.32** | **+4.63%** | **+4.79%** | **10/10** |

与 0.24 / 35 组合相比，所选参数平均等效滞后只多约 0.005 ms，中速误差对应的滞后更低，静止抖动和速度波动也略小。采用的正式代码在原 612 段、862,641 个显示帧上和所选候选参数逐步一致。

| 主组指标 | 1.10.10 | 1.10.11 |
|---|---:|---:|
| 等效滞后均值 | 121.69 ms | 118.36 ms |
| 0.06 m/s 慢速 | 138.31 ms | 132.76 ms |
| 0.18 m/s 中速 | 118.11 ms | 113.78 ms |
| 0.36 m/s 快速 | 108.64 ms | 108.55 ms |
| 静止抖动 RMS | 2.538 mm | 2.655 mm |
| 运动平均位置误差 | 22.306 mm | 21.957 mm |
| 急停约 200 ms 后误差 | 2.775 mm | 2.790 mm |
| 反向后前 250 ms 误差 | 21.822 mm | 21.716 mm |

额外用 612 段新种子固定复测基准和所选配置，10 个工况均通过。新主组平均等效滞后减少 3.32 ms，静止抖动增加 4.31%。两批平滑回放的各工况平均三维采用次数均未变。平滑实验采用模拟输入，不包含重复框恢复，不能据此推算端到端实测延迟或 FPS。

[联合扫描结果](combined.csv) · [新种子复核](fresh.csv) · [复现程序](combined.py)。在项目根目录运行 `python -B outputs/follow-111-20261216/combined.py`，复用 P0 的 Replay.cs、发送间隔、P1 的编译工具和本机 Unity Mono。若临时基准缺失，程序仅在临时目录还原并校验旧版跟随类，不改 Assets。

## 选框验证和上机观察

[旧录像中的 79 次近重叠平局](pair-review.csv) 里，第一段 28 次、第二段 30 次在原始输出中恰有两框且 IoU 达到 0.92。这里按原始候选数量统计，运行时还会先过滤弱框。两段只保存了左目 JPEG，没有逐帧双目真值，不能把这 58 次当作实际恢复数。0.92 和 15 mm 是保守试验值。两个不同目标完全重合时可能采到同一前景，仍有误跟风险。没有候选框时，此分支不会运行。

- 在相同场景、距离、v6 设置下对照 1.10.10，召唤后重复静止、慢移、中速横移、急停和反向，另测两个目标交叉及遮挡。比较相同长度的完整日志窗口。
- 每 5 秒看一次 `[FollowPerf]`。应满足 `dupChecks = dupNoDepth + dupConflict + dupConfirmed` 和 `dupApplied ≤ dupConfirmed`。只有 `dupApplied` 表示跟随器接受，已计入 `yoloApplied` 和 `overlapApplied`。即使接受，微小运动也可能由防抖门槛保持原位。
- 同时核对 `acceptedHz`、`maxGapMs`、`emptyReplies`、`meanAcceptedAgeMs`、`p95Ms` 和实际身份。若误跟增加，应优先回查双目位置和交叉场景。旧录像中无候选的长空档仍需单独诊断。

[构建日志](../../.codex-tmp/follow-111-20261216/follow-retry.log) 包含 STEREO_DUPLICATE_RECOVERY_CHECKS_PASS、STEREO_INTEGRATION_CHECKS_PASS 和 PICO_CURRENT_TEST_BUILD=Succeeded。Android 包名为 `com.yn.picmagicmr.stereo.test20261112`，版本 `1.10.11-follow.20261216`，arm64-v8a，v2 签名验证通过，签名证书与上一版一致。主场景和项目设置的构建前后哈希一致。

APK SHA-256 为 `92953B17D7136A80950050BEA4EBDB157F8A75BE1BA05D880D6DE7AA1CEA9EB7`。
