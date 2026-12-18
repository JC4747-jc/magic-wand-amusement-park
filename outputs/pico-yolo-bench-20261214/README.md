# PICO + YOLO 性能实测

2026-12-14 在本机 RTX 5070 Laptop GPU 上运行。YOLO26n v6，FP32，batch 1，候选置信度 0.28，最多 5 框。没有在头显上安装或启动新版。本报告中的帧率不包含 PICO 采集、USB、Unity 定位或显示。

## 100 帧的证据

第一次对话中的 146.12 FPS 来自当时终端显示的 190 次 predict 平均 6.8438 ms，未保存原始逐帧文件。下表对应重新运行并保存的实验。电脑负载和送图间隔会影响测量，不能把一次结果当作保底帧率。

| 640 输入，常规推理 | 测量值 | 计算方法 |
|---|---:|---|
| 190 次 predict | 平均 9.5612 ms | 1000 / 平均耗时 = 104.59 FPS |
| 含提取框的 190 次连续调用 | 共 1.8469124 s | 190 / 总秒数 = **102.87 FPS** |
| 本机 TCP 连续往返两轮 | 90.17、88.15 FPS | 每轮 190 张，总时长含 JPEG 解码、推理、序列化和本机 TCP |

[原始控制台](run.log) · [逐次推理](direct.csv) · [逐次 TCP](loopback.csv) · [软硬件版本、样本哈希、预测框及计时](summary.json) · [基准脚本](../../Tools/benchmark_pico_yolo.py)

19 张历史 PICO 画面经上下翻转、JPEG 90 编解码后放在内存。先用空图和 19 张样本预热，再顺序循环 10 遍。直接测试从调用服务端 run_yolo_predict 前计时，torch.cuda.synchronize() 后记录 predict_end_ns，提取框后记录 boxes_end_ns。相对时间戳的单位为纳秒。infer_ms 由 Ultralytics 报告。TCP 测试预先备好 JPEG 字节，每张收到 JSON 后核对帧号和尺寸。warm 行单列，paced 行以 30 Hz 送图，应看实际往返时间，不能按其倒数推断实际送图频率。

## 优化前后同机对照

同一个模型先用常规推理，再启用 CUDA Graph。网络前向在同一输入形状上复用计算图，保留原预处理、后处理和检测阈值。下表是另一轮独立测试。

| 指标 | 常规 FP32 | CUDA Graph FP32 |
|---|---:|---:|
| 连续 190 次含提取框，按整段时间 | 93.72 FPS | 295.33 FPS |
| 两轮本机 TCP 连续往返 | 87.73、62.63 FPS | 211.98、187.16 FPS |
| 按 30 Hz 送 114 张，平均 TCP 往返 | 18.78 ms | **7.55 ms** |
| 同一测试的 P95 往返 | 23.58 ms | **9.26 ms** |

19 张回放图与 125 张缩放至 640×480 的测试图，144 张返回的检测列表完全相同。该检查验证同一输入的输出一致性，不能证明框的位置正确。测试记录了 886 次计算图重放。回到普通路径可使用 `--no-cuda-graph`。

[对照汇总](graph/graph.json) · [控制台](graph/run.log) · [常规逐帧](graph/eager_direct.csv) · [加速逐帧](graph/graph_direct.csv) · [常规 TCP](graph/eager_tcp.csv) · [加速 TCP](graph/graph_tcp.csv) · [脚本](../../Tools/compare_pico_graph.py)

## 等待回包时还能不能继续采样

本机真实 GPU、TCP 和 PICF 协议，使用 Python 模拟 30 Hz 采样时钟，每组 120 个时刻，常规推理。额外 25 ms 是人为推迟客户端采纳回复的时间，不能解释成实际 USB 延迟。每次只运行 4 秒，反映机制，不代表长时间稳定性。

| 发送目标及最多等待帧数 | 无额外延迟时收到回复 | 增加 25 ms 后收到回复 |
|---|---:|---:|
| 15 Hz，1 帧 | 60 | 59 |
| 30 Hz，1 帧 | 105 | 61 |
| 30 Hz，2 帧 | 120 | 120 |

[逐帧记录](pipeline/pipeline.csv) · [汇总](pipeline/pipeline.json) · [脚本](../../Tools/check_pico_pipeline.py)

## 定位和识别

- [双目测距对照](depth.log) 使用 Unity 桌面 Mono。100 组固定随机输入包含平坦纹理、边缘、随机噪声和已知视差。逐项比对深度结果及每组 9 个样点，全部一致。另用固定视差 24 像素交替各计时 120 次，版本 0 为本轮优化前，平均 5.723 ms。版本 1 为优化后，平均 1.868 ms。设备 IL2CPP 速度仍待实测。
- v6 从 640 改到 832，桌面 19 张指定目标命中从 6 张增至 9 张，30 Hz 本机 TCP 平均往返从 17.70 ms 增至 24.85 ms。旧 PICO 测试图命中从 13/14 降至 11/14，详见[独立尺寸实验](../pico-yolo-v9-plan-20261214/README.md)。暂用 640。
- 用 783 张旧训练图微调 12 轮，其中 186 张历史 PICO 图或含小目标的图额外抽样一次。没有新增拍摄。候选模型与 v6 在 125 张测试图的 153 个标注中分别命中 129、125 个，额外框 12、19 个。在 14 张 PICO 子集分别命中 12、13 个，桌面指定目标分别命中 5、6 个。均使用 0.28 置信度及 IoU > 0.45，桌面样本只评指定目标。保留 v6。候选在本机 [best.pt](../../Find%20lighter/runs/detect/pico-small-pilot/train/weights/best.pt)。
- [训练记录](results.csv) · [样本计数](samples.json) · [同图检测对照](comparison.json) · [训练脚本](../../Tools/train_pico_small.py)

## 构建及复核

[APK 版本、SHA-256 和签名](apk.txt) · [Unity 检查节选](unity-checks.log) · [PC 单元测试](pc-tests.log) · [Unity 本机构建日志](../../.codex-tmp/pipeline109-final.log) · [测试包](../../Builds/Android/MagicMR-Pipeline-20261214.apk)

从项目根目录用以下命令复核 CSV。只读校验可在没有 GPU 的环境运行。重新测速依赖本机的历史画面、测试图片和权重，输出目录须尚未使用，避免覆盖已有记录。

```powershell
$py = '.\object-detection-demo\.venv-gpu\Scripts\python.exe'
& $py outputs/pico-yolo-bench-20261214/verify.py
& $py Tools/benchmark_pico_yolo.py --out .codex-tmp/bench-repeat
& $py Tools/compare_pico_graph.py --out .codex-tmp/graph-repeat
& $py Tools/check_pico_pipeline.py --out .codex-tmp/pipeline-repeat
& $py Tools/train_pico_small.py --compare-only
```

[历史 1.10.7 真机日志](../../.codex-tmp/recover-live-20261214-185204.log) 可用于追溯旧版 13.6 Hz 回包和 9.25 Hz 有效位置更新。新版仍需同条件测量，不能从本机 TCP 数据换算出实机更新率。
