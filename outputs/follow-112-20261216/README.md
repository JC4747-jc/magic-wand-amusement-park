# Virtual Lighter 跟随测试版 1.10.12

2026-12-16 · [新版 APK](../../Builds/Android/MagicMR-Track-20261216.apk) · [上版 APK](../../Builds/Android/MagicMR-Follow-20261216.apk)

本轮完成了 v6 与 v9 在同一批图像上的回放、显示预测和局部追踪优化。PC 默认模型已经是 v9，保留其配置。新 APK 已通过 Unity 集成检查和签名验证，构建后 ADB 未发现在线设备，未安装，尚无 1.10.12 真机成绩。

## 1. 检测连续性

[compare.py](compare.py) 使用 v9 重跑两段 PICO 左目 JPEG，共 3,718 张。复用上一轮对应的 v6 候选，逐帧确认编号和时间戳，抽查 96 帧的 v6 重推结果。两版都用 CUDA FP32、640、置信度 0.28、IoU 0.7、max_det 5。按历史召唤后区间统计，第一段 1,654 帧，第二段 1,266 帧。

| 录像 | 模型 | 有任意框 | 有蓝色实物候选 | 最高分框符合蓝色条件 | 蓝色候选间隔 P95 | 间隔超过 400 ms |
|---|---|---:|---:|---:|---:|---:|
| 1.10.10 | v6 | 720 | 446 | 380 | 349 ms | 20 |
| 1.10.10 | v9 | 906 | 848 | 784 | 131 ms | 9 |
| 1.10.9 | v6 | 761 | 642 | 626 | 133 ms | 13 |
| 1.10.9 | v9 | 947 | 910 | 897 | 67 ms | 8 |

蓝色条件沿用上轮的手持深蓝打火机像素占框面积至少 18%，只用于离线比较。它会受遮挡、背景和逆光影响。两次录像都没有完整的逐帧人工身份标注，不能由此计算准确率或实际三维采用率。间隔使用相邻符合条件帧的发送时间戳，包含目标可能离开视野的时间。主段第 1354 帧 v9 的最高分框仍偏向左侧干扰物，目标在第二个框内。保持原有动态匹配与双目验证。

[不同颜色门槛的结果](coverage.csv) · [主段候选](boxes110.csv) · [复核段候选](boxes109.csv)

## 2. 显示预测

[主场景](../../Assets/Scenes/BridgeStereoFusion.unity#L683) 启用 20 ms 的预测上限。[DisplayTarget](../../Assets/Scripts/Perception/Stereo/StereoYoloLocator.cs#L64) 使用原有连续方向和速度检查，把补偿位移限制在 2 mm，再按估计采样间隔衰减。100 ms 及以下使用完整补偿，125 ms 及以上关闭，中间线性过渡。没有可用速度、刚确认急停或反向、局部补测、出现更新但未验证的帧时不使用预测。临时预览有独立优先级。正式位置、目标身份和模板均不写入预测值。

[预测回放](prediction.py) 使用 1.10.11 的运动轨迹生成器和当前实际跟随器，按 5 ms 步长测试 0–35 ms。筛选沿用上一轮的各工况平均值限制，并补充停止后 300 ms 内沿运动方向的最大过冲。其均值相对基准增加不超过 0.5 mm，各段最大过冲的 P95 增加不超过 1 mm。改变的是显示分支，回放没有生成新的三维输入。

- 沿用内部 15 mm 的位移上限时，10 ms 以上在无预览工况中出现速度波动超限。试过逐步增加补偿及单独限制至 2、3、4、5 mm。
- 选择 20 ms 和 2 mm 后，附加的 6.2 Hz 稀疏输入组平均最大过冲从 1.923 增至 2.659 mm。第一次将衰减区间设为 100–160 ms，8 Hz 组的过冲 P95 增量仍有 1.011 mm。最后采用 100–125 ms。
- 最终参数对照 0 ms 共 5,220 段配对轨迹，含最后留出的 1,680 段，各工况均值和过冲 P95 通过筛选。最后留出组约 12 Hz 的等效滞后改善 1.74 ms，约 6.2 Hz 时预测关闭，20 Hz 时改善 0.28 ms。20 ms 是预测时间上限，不能理解为实测延迟减少 20 ms。

| 主组指标 | 上版无预测 | 新版 |
|---|---:|---:|
| 平均等效滞后 | 118.36 ms | 116.61 ms |
| 运动位置误差 | 21.96 mm | 21.62 mm |
| 静止抖动 RMS | 2.655 mm | 2.657 mm |
| 急停后平均最大过冲 | 2.35 mm | 2.47 mm |
| 反向后前 250 ms 误差 | 21.72 mm | 21.79 mm |

等效滞后按匀速段沿真实运动方向的滞后距离除以真实速度，三档等权。上述测量来自模拟输入和显示时序，主组约 11.98 Hz 三维输入、89 Hz 显示，沿用上版的预览假设。没有测量传感器到屏幕的实际延迟。

[原始预测](prediction.csv) · [固定 2 mm](prediction-cap2.csv) · [低频问题复现](prediction-confirm.csv) · [最终扫描](prediction-final.csv) · [低频复核](prediction-final-confirm.csv) · [8 Hz 复核](prediction-final-new.csv) · [留出数据](prediction-final-holdout.csv)

## 3. 局部追踪

[ShortVisualTrack](../../Assets/Scripts/Perception/Stereo/ShortVisualTrack.cs) 维持 36 像素半径和 400 ms 有效期。默认 5 次尝试，只有一次局部双目补测已被跟随器接受后，才允许第 6–8 次。在两个选框方法都找不到目标且未出现平局时，[SingleTargetManager](../../Assets/Scripts/Perception/SingleTargetManager.cs#L211) 允许复核远处干扰框。要求每个原始打火机框都与历史参考不重叠、中心相距超过 180 像素，仍需通过外观、当前帧双目、历史移动范围和跟随器校验。局部补测不改变 YOLO 身份，不刷新模板或失锁计时。保留 0.5 秒失锁宽限期。

[离线左目试验](local.csv) 在同一批 v9 参考上测试 36、48、60 像素半径，5、8、12、16 次尝试和 400–800 ms 有效期。空回包、允许远处候选的回包，以及刻意隐藏后续检测框的连续段分开比较。36 像素、400 ms、前 5 次在两段空回包中分别找到 333 和 106 个二维匹配，改为 60 像素为 328 和 109 个，未获得稳定收益。扩大有效期还可能超过现有身份宽限期。

| 左目回放估计 | 第一段二维匹配 | 第二段二维匹配 |
|---|---:|---:|
| 仅空回包，最多 5 次 | 333 | 106 |
| 前五次中有匹配时放宽到 8 次 | 382 | 117 |
| 同时允许只有远处框的回包 | 416 | 126 |

[估算表](policy.csv) 使用蓝色条件选取参考，并以早期二维匹配代替缺失的双目确认。远处框试验按原始框几何距离筛选，没有复原所有实际选框状态。两段左目回放合计多 103 个二维匹配机会，其中 2 个低于颜色门槛。该数字不能当作实际新增的三维位置数。原始 JPEG 经过压缩，和头显现场用于追踪的灰度图也有差异。更长的遮挡仍可能导致跟随中断。

## 4. 验证与复现

- [Unity 构建日志](../../.codex-tmp/follow-112-20261216/track-final.log) 包含 BOUNDED_DISTANT_CONTINUATION_PASS、BOUNDED_DISPLAY_LEAD_PASS、STEREO_DUPLICATE_RECOVERY_CHECKS_PASS、FOLLOW_PERFORMANCE_CHECKS_PASS、STEREO_INTEGRATION_CHECKS_PASS 及构建成功记录。[回归用例](../../Assets/Editor/VisualAverageChecks.cs) 覆盖第九次拒绝、模板过期、近处弱框阻止补测、两种回调顺序、预览互斥、低频预测关闭和身份保持。
- 测试包为 Magic MR Box Debug，`com.yn.picmagicmr.stereo.test20261112`，版本 `1.10.12-track.20261216`，versionCode 35，arm64-v8a。签名与 1.10.11 一致，APK SHA-256 为 `30F667AD6391B9AC532A4E280A3974AF667E8FD44EDED2FD8D1D669471DA470E`。
- 真机对照保持 PC v9 和动作不变，重复单目标慢移、急停、反向、短暂遮挡、两个实物交叉和视野内只有远处干扰物的情形。对照召唤后等长窗口的 `acceptedHz`、`maxGapMs`、`meanAcceptedAgeMs`、`p95Ms` 和误跟。新增的 `leadFrames` 只计显示帧。`bonusApplied` 和 `distantApplied` 都属于 `localApplied`，可能重合，勿直接相加。若关闭主场景的 predictionMs，可单独观察局部追踪变化。
- 在项目根目录用 GPU Python 环境依次运行 [compare.py](compare.py)、[local.py](local.py)、[summarize.py](summarize.py) 重放检测和局部搜索。需要历史 JPEG 和 P1 候选缓存。临时灰度数据可由 compare.py 重新生成。用 Python 运行 prediction.py，分别指定 final、final-confirm、final-new、final-holdout 复现最终预测对照。运行 [check.py](check.py) 可核对导出的结果和当前参数。
